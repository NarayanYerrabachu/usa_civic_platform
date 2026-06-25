"""AI features for Civic Connect USA.

Design goal: the AI endpoints must work with ZERO configuration so the app
runs out of the box. If you want real generative output, set the env vars
below and the same functions transparently call an OpenAI-compatible API
(works with OpenAI, Together, Groq, Ollama, vLLM, local gateways, etc.).

    CIVIC_LLM_BASE_URL   e.g. https://api.openai.com/v1
    CIVIC_LLM_API_KEY    your provider key
    CIVIC_LLM_MODEL      e.g. gpt-4o-mini  (default: gpt-4o-mini)

This module deliberately does NOT hard-code any single vendor. When no key is
present it falls back to a deterministic summarizer built from the
representative's own structured record, so output is always grounded in data
rather than invented.
"""
import os
import httpx

LLM_BASE_URL = os.getenv("CIVIC_LLM_BASE_URL", "").rstrip("/")
LLM_API_KEY = os.getenv("CIVIC_LLM_API_KEY", "")
LLM_MODEL = os.getenv("CIVIC_LLM_MODEL", "gpt-4o-mini")

TOPIC_LABELS = {
    "healthcare": "healthcare access and affordability",
    "taxes": "taxes and government spending",
    "infrastructure": "roads, transit, and infrastructure",
    "education": "public education and schools",
}


def _llm_available() -> bool:
    return bool(LLM_BASE_URL and LLM_API_KEY)


async def _call_llm(system: str, user: str) -> str:
    """Call an OpenAI-compatible chat completions endpoint."""
    url = f"{LLM_BASE_URL}/chat/completions"
    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": LLM_MODEL,
        "max_tokens": 700,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()


# --------------------------------------------------------------------------
# Feature 1: plain-English voting record summary
# --------------------------------------------------------------------------
async def summarize_voting_record(rep) -> tuple[str, str]:
    record = rep.voting_record or []
    if _llm_available():
        votes = "\n".join(
            f"- {v.get('bill')}: voted {v.get('position')} ({v.get('date')}). {v.get('summary','')}"
            for v in record
        ) or "No recorded votes available."
        system = (
            "You are a neutral, non-partisan civic explainer. Summarize a "
            "legislator's voting record in plain English for an ordinary citizen. "
            "Be factual, balanced, and concise. Do not editorialize or endorse."
        )
        user = (
            f"Legislator: {rep.name} ({rep.party}), {rep.office} for {rep.state_name}.\n"
            f"Recent votes:\n{votes}\n\n"
            "Write 3-4 short sentences a constituent can understand. End with one "
            "sentence noting which themes these votes touch on."
        )
        try:
            return await _call_llm(system, user), "llm"
        except Exception:
            pass  # fall through to deterministic

    return _fallback_voting_summary(rep), "fallback"


def _fallback_voting_summary(rep) -> str:
    record = rep.voting_record or []
    if not record:
        return (
            f"{rep.name} serves in the {rep.office} for {rep.state_name}. "
            "No recent recorded votes are available in this dataset yet. "
            "Connect a Congress.gov or Open States data source to populate this section."
        )
    yes = [v for v in record if str(v.get("position", "")).lower() in ("yes", "yea", "for")]
    no = [v for v in record if str(v.get("position", "")).lower() in ("no", "nay", "against")]
    themes = sorted({w for v in record for w in (v.get("summary", "").split()[:1])})
    lines = [
        f"{rep.name} ({rep.party}) has {len(record)} recent recorded votes in this dataset.",
        f"They voted in favor of {len(yes)} measure(s) and against {len(no)}.",
    ]
    notable = record[0]
    lines.append(
        f"For example, on {notable.get('bill')} they voted "
        f"{notable.get('position')} — {notable.get('summary','')}".strip()
    )
    lines.append(
        "These votes touch on budgets, services, and local priorities; "
        "review each bill for the full context."
    )
    return " ".join(lines)


# --------------------------------------------------------------------------
# Feature 2: draft a feedback message / letter
# --------------------------------------------------------------------------
async def draft_feedback(rep, topic: str, stance: str, tone: str, citizen_name: str) -> tuple[str, str]:
    topic_label = TOPIC_LABELS.get(topic, topic or "an issue that matters to me")
    if _llm_available():
        system = (
            "You help constituents write clear, respectful, effective messages to "
            "their elected representatives. Keep it concise (under 200 words), "
            "specific, and civil regardless of viewpoint. Output only the letter."
        )
        user = (
            f"Write a message to {rep.name}, {rep.office} for {rep.state_name}.\n"
            f"Topic: {topic_label}.\n"
            f"Tone: {tone}.\n"
            f"The constituent's view: {stance or 'wants the representative to prioritize this issue'}.\n"
            f"Sign it from: {citizen_name}."
        )
        try:
            return await _call_llm(system, user), "llm"
        except Exception:
            pass
    return _fallback_draft(rep, topic_label, stance, tone, citizen_name), "fallback"


def _fallback_draft(rep, topic_label, stance, tone, citizen_name) -> str:
    opener = {
        "urgent": "I am writing with real urgency",
        "supportive": "I am writing to thank you and to share my view",
    }.get(tone, "I am writing as one of your constituents")
    view = stance.strip() or f"I urge you to make {topic_label} a top priority this term."
    return (
        f"Dear {rep.name},\n\n"
        f"{opener} regarding {topic_label}. As a constituent in {rep.state_name}, "
        f"this issue directly affects my community.\n\n"
        f"{view}\n\n"
        f"I would appreciate knowing your current position and what action you plan "
        f"to take. Thank you for your service and for representing us.\n\n"
        f"Respectfully,\n{citizen_name}"
    )


# --------------------------------------------------------------------------
# Feature 3: "What does this representative do?"
# --------------------------------------------------------------------------
ROLE_BLURBS = {
    "US Senate": (
        "A U.S. Senator is one of two members representing the entire state in the "
        "U.S. Senate. Senators serve six-year terms, vote on federal laws, confirm "
        "judges and cabinet officials, and ratify treaties."
    ),
    "US House": (
        "A U.S. Representative serves a single congressional district in the U.S. "
        "House for two-year terms. They introduce and vote on federal legislation, "
        "control federal spending, and help constituents navigate federal agencies."
    ),
    "State Senate": (
        "A State Senator represents a district in the state legislature's upper "
        "chamber. They write and vote on state laws covering schools, transportation, "
        "public safety, and the state budget."
    ),
    "State House": (
        "A State Representative serves a district in the state legislature's lower "
        "chamber. They draft and vote on state laws and budgets that affect daily "
        "life close to home."
    ),
}


async def explain_role(rep) -> tuple[str, str]:
    base = ROLE_BLURBS.get(rep.office, "This official represents constituents in their chamber.")
    committees = rep.committees or []
    if _llm_available():
        system = (
            "You explain the role of an elected official to an ordinary citizen in a "
            "neutral, factual way. 3-4 sentences. No partisanship."
        )
        user = (
            f"{rep.name} is {rep.office} for {rep.state_name}"
            + (f", district {rep.district}" if rep.district else "")
            + f". Committees: {', '.join(committees) or 'none listed'}. "
            "Explain what this office does and what these committees mean for constituents."
        )
        try:
            return await _call_llm(system, user), "llm"
        except Exception:
            pass
    extra = ""
    if committees:
        extra = (
            f" {rep.name} sits on the {', '.join(committees)} committee(s), which "
            "shape policy and spending in those areas before it reaches a full vote."
        )
    return base + extra, "fallback"
