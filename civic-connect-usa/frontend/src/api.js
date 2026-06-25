// Thin client for the FastAPI backend. In dev, Vite proxies /api -> :8000.
// In production set VITE_API_BASE to your backend URL.
const BASE = import.meta.env.VITE_API_BASE || "";

async function req(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body.detail) detail = body.detail;
    } catch (_) {}
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  health: () => req("/api/health"),
  lookup: (zip) => req(`/api/lookup?zip=${encodeURIComponent(zip)}`),
  stateData: (code) => req(`/api/states/${encodeURIComponent(code)}`),

  repFeedback: (id) => req(`/api/representatives/${id}/feedback`),
  postRepFeedback: (id, body) =>
    req(`/api/representatives/${id}/feedback`, { method: "POST", body: JSON.stringify(body) }),

  election: () => req("/api/election"),
  candFeedback: (id) => req(`/api/candidates/${id}/feedback`),
  postCandFeedback: (id, body) =>
    req(`/api/candidates/${id}/feedback`, { method: "POST", body: JSON.stringify(body) }),
  questions: (id) => req(`/api/candidates/${id}/questions`),
  postQuestion: (id, body) =>
    req(`/api/candidates/${id}/questions`, { method: "POST", body: JSON.stringify(body) }),
  postComment: (qid, body) =>
    req(`/api/questions/${qid}/comments`, { method: "POST", body: JSON.stringify(body) }),

  votingSummary: (id) =>
    req(`/api/ai/voting-summary?representative_id=${id}`, { method: "POST" }),
  explainRole: (id) =>
    req(`/api/ai/explain-role?representative_id=${id}`, { method: "POST" }),
  draftFeedback: (body) =>
    req(`/api/ai/draft-feedback`, { method: "POST", body: JSON.stringify(body) }),
};
