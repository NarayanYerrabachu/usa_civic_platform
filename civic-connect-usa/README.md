# Civic Connect USA

A non-partisan civic-engagement web app: look up your elected representatives,
review their records, contact them, leave public feedback, and engage with
candidates during election season.

**Stack:** React (Vite) frontend · FastAPI (Python) backend · SQLite persistence.
AI features (plain-English voting summaries, role explainers, message drafting)
are served by the backend through a **pluggable LLM layer** that works with
**zero API keys** out of the box.

---

## Quick start

```bash
# from the project root
chmod +x run-dev.sh
./run-dev.sh
```

Then open **http://localhost:5173**. (Backend API + docs at http://localhost:8000/docs.)

Or run the two halves manually:

```bash
# backend
cd backend
pip install -r requirements.txt
python -m app.seed            # creates & seeds civic.db
uvicorn app.main:app --reload --port 8000

# frontend (new terminal)
cd frontend
npm install
npm run dev
```

Try sample ZIP codes: **10001, 90012, 60601, 78701, 02108**.

---

## Features

**Find My Representatives** — ZIP lookup returns federal officials (2 US
Senators + your US House member) and state officials (State Senator + State
Representative). Each card shows party, photo, phone, term end, committees, and
the running public rating.

**Feedback & Contact** — public ratings + comments on any official (visible to
everyone for transparency), pre-built topic templates (healthcare, taxes,
roads/infrastructure, education), and an AI-assisted message drafter that opens
the result straight in your email client.

**Election Mode** — when an election is active, a banner activates and a
Candidates view lists every contender per seat, labeled **Incumbent** vs
**Challenger**, with platform summaries. Citizens can post public questions,
reply in threaded comments, and rate candidates.

**AI features (backend-served)** — `POST /api/ai/voting-summary`,
`/api/ai/explain-role`, `/api/ai/draft-feedback`. With no key configured they
return grounded, deterministic output built from each official's structured
record. Set the env vars below to route the same endpoints through any
OpenAI-compatible model.

---

## Plugging in a real LLM (optional)

The AI layer (`backend/app/ai.py`) calls an OpenAI-compatible chat endpoint when
these are set, and silently falls back to the built-in summarizer otherwise:

```bash
export CIVIC_LLM_BASE_URL="https://api.openai.com/v1"
export CIVIC_LLM_API_KEY="sk-..."
export CIVIC_LLM_MODEL="gpt-4o-mini"     # or any compatible model / local gateway
```

Works with OpenAI, Together, Groq, Ollama (`/v1`), vLLM, and similar gateways.

## Plugging in live civic data (optional)

The app ships with seeded **sample** representatives so it runs offline. To use
real data, implement `live_lookup()` in `backend/app/civic.py` against:

- **Federal legislators** — the free `unitedstates/congress-legislators` dataset
- **ZIP → district** — `us-zipcodes-congress`
- **State legislators** — Open States v3 API (`OPENSTATES_API_KEY`)
- **Voting records** — Congress.gov API (`CONGRESS_GOV_API_KEY`)

Returning a result from `live_lookup()` makes `/api/lookup` use live data; returning
`None` keeps the seeded data.

---

## Project layout

```
backend/
  app/
    main.py        FastAPI app + all routes
    models.py      SQLAlchemy ORM
    schemas.py     Pydantic contracts
    database.py    engine/session (SQLite by default)
    seed.py        sample data loader
    ai.py          pluggable LLM + deterministic fallback
    civic.py       live-data integration point
  requirements.txt
frontend/
  src/
    App.jsx                 shell, hero lookup, routing, login
    api.js                  backend client
    index.css               navy/white/gold design system
    components/
      common.jsx            avatar, stars, party badge, modal, icons
      Representatives.jsx    federal + state grids and cards
      RepDetail.jsx          profile / record / contact tabs
      Election.jsx           seats, candidates, questions, comments
      Feedback.jsx           shared ratings + public feedback
  vite.config.js            dev proxy /api → :8000
```

## Notes

- Browsing requires no account. A lightweight optional sign-in (display name)
  gates posting; wire real auth (e.g. Login.gov) for production.
- Sample representative names are fictional placeholders so the demo carries no
  outdated claims about real officials. Real names arrive with the live data
  integration above.
- For production: set `CORSMiddleware` `allow_origins` to your domain, move off
  SQLite, and serve the built frontend (`npm run build`) behind the API.
