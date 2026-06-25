import React, { useEffect, useState } from "react";
import { Modal, PartyBadge, Avatar, Spinner, timeAgo } from "./common.jsx";
import Feedback from "./Feedback.jsx";
import { api } from "../api.js";

export default function Election({ election, user, onRequireLogin }) {
  const [active, setActive] = useState(null); // candidate detail

  if (!election) {
    return (
      <div className="container section">
        <div className="empty">No active election right now. Check back as election day approaches.</div>
      </div>
    );
  }

  return (
    <div className="container section">
      <div className="section-head">
        <div className="eyebrow on-light">Election mode</div>
        <h2>{election.name}</h2>
        <span className="count">
          {election.days_until > 0 ? `${election.days_until} days away` : "Voting now"} · {election.election_date}
        </span>
      </div>

      <div className="banner-note">
        Candidates are listed for every contested seat in your area. Post public questions, discuss in the
        comments, and rate candidates. Incumbents are marked with a gold tag.
      </div>

      {election.seats.map((seat) => (
        <div className="seat" key={seat.id}>
          <div className="seat-head">
            <h3>{seat.office}</h3>
            {seat.district && <span className="dist">{seat.district}</span>}
            <span className="dist" style={{ marginLeft: "auto" }}>{seat.candidates.length} candidates</span>
          </div>
          <div className="cand-grid">
            {seat.candidates.map((c) => (
              <div className="cand" key={c.id} onClick={() => setActive(c)}>
                <span className={c.incumbent ? "tag-inc" : "tag-chal"}>
                  {c.incumbent ? "Incumbent" : "Challenger"}
                </span>
                <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
                  <Avatar name={c.name} src={c.photo_url} size={46} />
                  <div>
                    <div className="rep-name" style={{ fontSize: 16 }}>{c.name}</div>
                    <div style={{ marginTop: 5 }}><PartyBadge party={c.party} /></div>
                  </div>
                </div>
                <div className="platform">{c.platform}</div>
                <button className="btn sm" style={{ alignSelf: "flex-start" }}>View & discuss →</button>
              </div>
            ))}
          </div>
        </div>
      ))}

      {active && (
        <CandidateDetail
          candidate={active}
          user={user}
          onRequireLogin={onRequireLogin}
          onClose={() => setActive(null)}
        />
      )}
    </div>
  );
}

function CandidateDetail({ candidate, user, onRequireLogin, onClose }) {
  return (
    <Modal
      subtitle={candidate.incumbent ? "Incumbent candidate" : "Challenger"}
      title={candidate.name}
      onClose={onClose}
    >
      <div style={{ display: "flex", gap: 16, alignItems: "center", marginBottom: 18 }}>
        <Avatar name={candidate.name} src={candidate.photo_url} size={64} />
        <div>
          <PartyBadge party={candidate.party} />
          {candidate.website && (
            <div style={{ marginTop: 6 }}>
              <a href={candidate.website} target="_blank" rel="noreferrer" style={{ color: "var(--dem)", fontSize: 13 }}>
                Campaign site ↗
              </a>
            </div>
          )}
        </div>
      </div>

      <div className="block">
        <h3>Platform</h3>
        <div className="ai-out">{candidate.platform}</div>
        {candidate.bio && <p style={{ fontSize: 13.5, color: "var(--muted)", marginBottom: 0 }}>{candidate.bio}</p>}
      </div>

      <QuestionsBlock candidate={candidate} user={user} onRequireLogin={onRequireLogin} />

      <Feedback
        title="Rate this candidate"
        load={() => api.candFeedback(candidate.id)}
        submit={(body) => api.postCandFeedback(candidate.id, body)}
        user={user}
        onRequireLogin={onRequireLogin}
      />
    </Modal>
  );
}

function QuestionsBlock({ candidate, user, onRequireLogin }) {
  const [questions, setQuestions] = useState(null);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setQuestions(await api.questions(candidate.id));
  }
  useEffect(() => {
    refresh();
  }, []);

  async function ask() {
    if (!user) return onRequireLogin();
    if (!text.trim()) return;
    setBusy(true);
    try {
      await api.postQuestion(candidate.id, { author: user, text: text.trim() });
      setText("");
      await refresh();
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="block">
      <h3>Questions from citizens</h3>
      <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
        <input
          className="inp"
          placeholder={user ? "Ask this candidate a public question…" : "Sign in to ask a question"}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && ask()}
          disabled={!user}
        />
        <button className="btn primary sm" onClick={ask} disabled={busy}>
          {busy ? <Spinner light /> : "Ask"}
        </button>
      </div>

      {!questions && <div className="center-load"><Spinner /> Loading…</div>}
      {questions && questions.length === 0 && <div className="empty">No questions yet. Start the conversation.</div>}
      {questions &&
        questions.map((q) => (
          <QuestionThread key={q.id} q={q} user={user} onRequireLogin={onRequireLogin} onChange={refresh} />
        ))}
    </div>
  );
}

function QuestionThread({ q, user, onRequireLogin, onChange }) {
  const [reply, setReply] = useState("");
  const [busy, setBusy] = useState(false);

  async function send() {
    if (!user) return onRequireLogin();
    if (!reply.trim()) return;
    setBusy(true);
    try {
      await api.postComment(q.id, { author: user, text: reply.trim() });
      setReply("");
      await onChange();
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="question">
      <div className="q-text">{q.text}</div>
      <div className="q-meta">{q.author} · {timeAgo(q.created_at)}</div>
      {q.comments.map((c) => (
        <div className="comment" key={c.id}>
          <span className="c-author">{c.author}</span> {c.text}
          <div className="q-meta">{timeAgo(c.created_at)}</div>
        </div>
      ))}
      <div className="reply-box">
        <input
          className="inp"
          placeholder={user ? "Reply…" : "Sign in to reply"}
          value={reply}
          onChange={(e) => setReply(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          disabled={!user}
        />
        <button className="btn sm" onClick={send} disabled={busy}>
          {busy ? <Spinner /> : "Reply"}
        </button>
      </div>
    </div>
  );
}
