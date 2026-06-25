"""Civic Connect USA — FastAPI backend.

Run:
    pip install -r requirements.txt
    python -m app.seed          # create + seed the SQLite database
    uvicorn app.main:app --reload --port 8000

Interactive docs at http://localhost:8000/docs
"""
from datetime import date
from typing import List

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import get_db, engine, Base
from . import models, schemas, ai, civic

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Civic Connect USA API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "llm": "configured" if ai._llm_available() else "fallback"}


# --------------------------------------------------------------------------
# Representative lookup
# --------------------------------------------------------------------------
@app.get("/api/lookup", response_model=schemas.LookupResult)
async def lookup(zip: str, db: Session = Depends(get_db)):
    zip = zip.strip()[:5]
    # Try live data first if configured; otherwise use seeded DB.
    live = await civic.live_lookup(zip)
    if live:
        return live

    mapping = db.query(models.ZipMapping).filter(models.ZipMapping.zip_code == zip).first()
    if not mapping:
        raise HTTPException(
            status_code=404,
            detail=f"ZIP {zip} is not in the sample dataset. Try 10001, 90012, 60601, 78701, or 02108.",
        )

    federal = db.query(models.Representative).filter(
        models.Representative.level == "federal",
        models.Representative.state == mapping.state,
    ).filter(
        (models.Representative.office == "US Senate")
        | (models.Representative.district == mapping.house_district)
    ).all()

    state_level = db.query(models.Representative).filter(
        models.Representative.level == "state",
        models.Representative.state == mapping.state,
    ).all()

    return schemas.LookupResult(
        zip_code=mapping.zip_code,
        city=mapping.city,
        state=mapping.state,
        state_name=mapping.state_name,
        house_district=mapping.house_district,
        federal=federal,
        state_level=state_level,
    )


@app.get("/api/representatives/{rep_id}", response_model=schemas.RepresentativeOut)
def get_representative(rep_id: int, db: Session = Depends(get_db)):
    rep = db.get(models.Representative, rep_id)
    if not rep:
        raise HTTPException(404, "Representative not found")
    return rep


# --------------------------------------------------------------------------
# Feedback & ratings  (public, transparent)
# --------------------------------------------------------------------------
def _feedback_summary(db, target_type, target_id) -> schemas.FeedbackSummary:
    items = db.query(models.Feedback).filter(
        models.Feedback.target_type == target_type,
        models.Feedback.target_id == target_id,
    ).order_by(models.Feedback.created_at.desc()).all()
    ratings = [i.rating for i in items if i.rating]
    avg = round(sum(ratings) / len(ratings), 2) if ratings else 0.0
    return schemas.FeedbackSummary(average_rating=avg, count=len(items), items=items)


@app.get("/api/representatives/{rep_id}/feedback", response_model=schemas.FeedbackSummary)
def get_rep_feedback(rep_id: int, db: Session = Depends(get_db)):
    return _feedback_summary(db, "representative", rep_id)


@app.post("/api/representatives/{rep_id}/feedback", response_model=schemas.FeedbackOut)
def post_rep_feedback(rep_id: int, body: schemas.FeedbackIn, db: Session = Depends(get_db)):
    if not db.get(models.Representative, rep_id):
        raise HTTPException(404, "Representative not found")
    if not body.rating and not (body.text or "").strip():
        raise HTTPException(400, "Provide a rating, a comment, or both.")
    fb = models.Feedback(target_type="representative", target_id=rep_id,
                         author=body.author or "Anonymous", rating=body.rating, text=body.text)
    db.add(fb); db.commit(); db.refresh(fb)
    return fb


@app.get("/api/candidates/{cand_id}/feedback", response_model=schemas.FeedbackSummary)
def get_cand_feedback(cand_id: int, db: Session = Depends(get_db)):
    return _feedback_summary(db, "candidate", cand_id)


@app.post("/api/candidates/{cand_id}/feedback", response_model=schemas.FeedbackOut)
def post_cand_feedback(cand_id: int, body: schemas.FeedbackIn, db: Session = Depends(get_db)):
    if not db.get(models.Candidate, cand_id):
        raise HTTPException(404, "Candidate not found")
    if not body.rating and not (body.text or "").strip():
        raise HTTPException(400, "Provide a rating, a comment, or both.")
    fb = models.Feedback(target_type="candidate", target_id=cand_id,
                         author=body.author or "Anonymous", rating=body.rating, text=body.text)
    db.add(fb); db.commit(); db.refresh(fb)
    return fb


# --------------------------------------------------------------------------
# Election mode
# --------------------------------------------------------------------------
@app.get("/api/election", response_model=schemas.ElectionOut | None)
def get_election(db: Session = Depends(get_db)):
    election = db.query(models.Election).filter(models.Election.active == True).first()  # noqa: E712
    if not election:
        return None
    try:
        d = date.fromisoformat(election.election_date)
        days = (d - date.today()).days
    except ValueError:
        days = 0
    out = schemas.ElectionOut(
        id=election.id, name=election.name, election_date=election.election_date,
        active=election.active, days_until=days, seats=election.seats,
    )
    return out


@app.get("/api/map/parties")
def get_map_parties(db: Session = Depends(get_db)):
    """Return senate party majority per state for map coloring."""
    senators = db.query(models.Representative).filter(
        models.Representative.office == "US Senate"
    ).all()
    # Count party seats per state
    from collections import Counter
    state_counts: dict[str, Counter] = {}
    for s in senators:
        state_counts.setdefault(s.state, Counter())[s.party] += 1
    result = {}
    for state, counts in state_counts.items():
        top = counts.most_common(1)[0]
        # split = both parties have equal seats
        total = sum(counts.values())
        is_split = len(counts) > 1 and top[1] == total / len(counts)
        result[state] = {
            "majority_party": "Split" if is_split else top[0],
            "counts": dict(counts),
        }
    return result


@app.get("/api/states/{state_code}")
def get_state(state_code: str, db: Session = Depends(get_db)):
    code = state_code.upper()[:2]
    reps = db.query(models.Representative).filter(
        models.Representative.state == code
    ).all()
    if not reps:
        raise HTTPException(404, f"No data for state {code}")
    from . import schemas as s
    election = db.query(models.Election).filter(models.Election.active == True).first()  # noqa: E712
    seats = []
    if election:
        seats = db.query(models.Seat).filter(models.Seat.state == code).all()
    return {
        "state": code,
        "state_name": reps[0].state_name if reps else code,
        "representatives": [s.RepresentativeOut.model_validate(r) for r in reps],
        "election_seats": [
            {
                "id": seat.id,
                "office": seat.office,
                "district": seat.district,
                "candidates": [s.CandidateOut.model_validate(c) for c in seat.candidates],
            }
            for seat in seats
        ],
    }


@app.get("/api/candidates/{cand_id}", response_model=schemas.CandidateOut)
def get_candidate(cand_id: int, db: Session = Depends(get_db)):
    c = db.get(models.Candidate, cand_id)
    if not c:
        raise HTTPException(404, "Candidate not found")
    return c


# --------------------------------------------------------------------------
# Questions to candidates + threaded comments
# --------------------------------------------------------------------------
@app.get("/api/candidates/{cand_id}/questions", response_model=List[schemas.QuestionOut])
def get_questions(cand_id: int, db: Session = Depends(get_db)):
    return db.query(models.Question).filter(
        models.Question.candidate_id == cand_id
    ).order_by(models.Question.created_at.desc()).all()


@app.post("/api/candidates/{cand_id}/questions", response_model=schemas.QuestionOut)
def post_question(cand_id: int, body: schemas.QuestionIn, db: Session = Depends(get_db)):
    if not db.get(models.Candidate, cand_id):
        raise HTTPException(404, "Candidate not found")
    q = models.Question(candidate_id=cand_id, author=body.author or "Anonymous", text=body.text)
    db.add(q); db.commit(); db.refresh(q)
    return q


@app.post("/api/questions/{question_id}/comments", response_model=schemas.CommentOut)
def post_comment(question_id: int, body: schemas.CommentIn, db: Session = Depends(get_db)):
    if not db.get(models.Question, question_id):
        raise HTTPException(404, "Question not found")
    c = models.Comment(question_id=question_id, author=body.author or "Anonymous", text=body.text)
    db.add(c); db.commit(); db.refresh(c)
    return c


# --------------------------------------------------------------------------
# AI features (served by the backend; pluggable LLM, works with no key)
# --------------------------------------------------------------------------
@app.post("/api/ai/voting-summary", response_model=schemas.AITextOut)
async def ai_voting_summary(representative_id: int, db: Session = Depends(get_db)):
    rep = db.get(models.Representative, representative_id)
    if not rep:
        raise HTTPException(404, "Representative not found")
    text, provider = await ai.summarize_voting_record(rep)
    return schemas.AITextOut(text=text, provider=provider)


@app.post("/api/ai/explain-role", response_model=schemas.AITextOut)
async def ai_explain_role(representative_id: int, db: Session = Depends(get_db)):
    rep = db.get(models.Representative, representative_id)
    if not rep:
        raise HTTPException(404, "Representative not found")
    text, provider = await ai.explain_role(rep)
    return schemas.AITextOut(text=text, provider=provider)


@app.post("/api/ai/draft-feedback", response_model=schemas.AITextOut)
async def ai_draft_feedback(body: schemas.DraftRequest, db: Session = Depends(get_db)):
    rep = db.get(models.Representative, body.representative_id)
    if not rep:
        raise HTTPException(404, "Representative not found")
    text, provider = await ai.draft_feedback(rep, body.topic, body.stance, body.tone, body.citizen_name)
    return schemas.AITextOut(text=text, provider=provider)
