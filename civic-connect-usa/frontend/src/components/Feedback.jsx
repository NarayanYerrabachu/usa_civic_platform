import React, { useEffect, useState } from "react";
import { Stars, StarPicker, timeAgo, Spinner } from "./common.jsx";

// Generic feedback block. `load` returns {average_rating,count,items},
// `submit({author,rating,text})` posts new feedback.
export default function Feedback({ load, submit, user, onRequireLogin, title = "Public feedback" }) {
  const [data, setData] = useState(null);
  const [rating, setRating] = useState(0);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function refresh() {
    try {
      setData(await load());
    } catch (e) {
      setErr(e.message);
    }
  }
  useEffect(() => {
    refresh();
  }, []);

  async function send() {
    if (!user) return onRequireLogin();
    if (!rating && !text.trim()) {
      setErr("Add a rating, a comment, or both.");
      return;
    }
    setBusy(true);
    setErr("");
    try {
      await submit({ author: user, rating: rating || null, text: text.trim() || null });
      setRating(0);
      setText("");
      await refresh();
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="block">
      <h3>
        {title}
        {data && (
          <span style={{ marginLeft: "auto", fontWeight: 400, fontSize: 12.5, color: "var(--muted)" }}>
            {data.count} {data.count === 1 ? "entry" : "entries"}
          </span>
        )}
      </h3>

      {data && data.count > 0 && (
        <div className="rating-line" style={{ marginBottom: 12 }}>
          <Stars value={data.average_rating} />
          <strong style={{ color: "var(--ink)" }}>{data.average_rating.toFixed(1)}</strong>
          <span>average from constituents</span>
        </div>
      )}

      <div style={{ background: "var(--paper)", border: "1px solid var(--line)", borderRadius: 9, padding: 14, marginBottom: 14 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10, flexWrap: "wrap" }}>
          <StarPicker value={rating} onChange={setRating} />
          <span style={{ fontSize: 12.5, color: "var(--muted)" }}>Tap to rate (optional)</span>
        </div>
        <textarea
          className="inp"
          style={{ minHeight: 70 }}
          placeholder={user ? "Share public feedback for other citizens to see…" : "Sign in to post feedback"}
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={!user}
        />
        {err && <div className="error" style={{ marginTop: 10 }}>{err}</div>}
        <div style={{ display: "flex", gap: 10, marginTop: 10, alignItems: "center" }}>
          <button className="btn gold sm" onClick={send} disabled={busy}>
            {busy ? <Spinner /> : "Post feedback"}
          </button>
          {!user && (
            <button className="btn ghost sm" onClick={onRequireLogin}>
              Sign in to post
            </button>
          )}
          <span style={{ fontSize: 11.5, color: "var(--faint)", marginLeft: "auto" }}>
            Public &amp; visible to everyone
          </span>
        </div>
      </div>

      {!data && <div className="center-load"><Spinner /> Loading feedback…</div>}
      {data && data.count === 0 && <div className="empty">No feedback yet. Be the first to share your view.</div>}
      {data &&
        data.items.map((f) => (
          <div className="feedback-item" key={f.id}>
            <div className="fb-head">
              <span className="fb-author">{f.author}</span>
              {f.rating ? <Stars value={f.rating} size={12} /> : null}
              <span className="fb-time">{timeAgo(f.created_at)}</span>
            </div>
            {f.text && <div className="fb-text">{f.text}</div>}
          </div>
        ))}
    </div>
  );
}
