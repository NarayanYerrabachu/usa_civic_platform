import React, { useState } from "react";
import { Modal, PartyBadge, Avatar, Icon, Spinner } from "./common.jsx";
import Feedback from "./Feedback.jsx";
import { api } from "../api.js";

const TOPICS = [
  { id: "healthcare", label: "Healthcare" },
  { id: "taxes", label: "Taxes" },
  { id: "infrastructure", label: "Roads & infrastructure" },
  { id: "education", label: "Education" },
];

export default function RepDetail({ rep, user, onRequireLogin, onClose }) {
  const [tab, setTab] = useState("profile");

  return (
    <Modal subtitle={`${rep.office}${rep.district ? " · " + rep.district : ""}`} title={rep.name} onClose={onClose}>
      <div style={{ display: "flex", gap: 16, alignItems: "center", marginBottom: 18 }}>
        <Avatar name={rep.name} src={rep.photo_url} size={64} />
        <div>
          <PartyBadge party={rep.party} />
          <div style={{ marginTop: 6, fontSize: 13, color: "var(--muted)" }}>
            {rep.office} · {rep.state_name}
          </div>
        </div>
      </div>

      <div className="template-chips" role="tablist">
        {[
          ["profile", "Profile"],
          ["record", "Voting record"],
          ["contact", "Contact & feedback"],
        ].map(([id, label]) => (
          <button key={id} className={`tchip${tab === id ? " active" : ""}`} onClick={() => setTab(id)}>
            {label}
          </button>
        ))}
      </div>

      {tab === "profile" && <ProfileTab rep={rep} />}
      {tab === "record" && <RecordTab rep={rep} />}
      {tab === "contact" && (
        <ContactTab rep={rep} user={user} onRequireLogin={onRequireLogin} />
      )}
    </Modal>
  );
}

function ProfileTab({ rep }) {
  const [role, setRole] = useState(null);
  const [busy, setBusy] = useState(false);
  const newsUrl = `https://news.google.com/search?q=${encodeURIComponent(rep.name + " " + rep.state_name)}`;

  async function explain() {
    setBusy(true);
    try {
      const r = await api.explainRole(rep.id);
      setRole(r);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="block">
        <div className="rep-meta">
          {rep.address && <div className="row"><Icon.pin /> {rep.address}</div>}
          {rep.phone && <div className="row"><Icon.phone /> {rep.phone}</div>}
          {rep.website && (
            <div className="row">
              <Icon.globe />
              <a href={rep.website} target="_blank" rel="noreferrer" style={{ color: "var(--dem)" }}>
                {rep.website.replace(/^https?:\/\//, "")}
              </a>
            </div>
          )}
          {rep.term_end && <div className="row"><Icon.cal /> Term ends {rep.term_end}</div>}
        </div>
        {rep.committees?.length > 0 && (
          <>
            <div className="eyebrow on-light" style={{ margin: "14px 0 8px" }}>Committees</div>
            <div className="chips">
              {rep.committees.map((c) => (
                <span className="chip" key={c}>{c}</span>
              ))}
            </div>
          </>
        )}
      </div>

      <div className="block">
        <h3>
          What does this representative do?
          <span className="ai-tag">AI</span>
        </h3>
        {role ? (
          <>
            <div className="ai-out">{role.text}</div>
            <div className="ai-note">Generated {role.provider === "llm" ? "by the configured model" : "from the official's record"}.</div>
          </>
        ) : (
          <button className="btn primary" style={{ flex: "none" }} onClick={explain} disabled={busy}>
            {busy ? <Spinner light /> : "Explain this office in plain English"}
          </button>
        )}
      </div>

      <div className="block">
        <h3><Icon.news /> Recent news mentions</h3>
        <p style={{ fontSize: 13.5, color: "var(--muted)", marginTop: 0 }}>
          See the latest coverage mentioning {rep.name}.
        </p>
        <a className="btn gold sm" href={newsUrl} target="_blank" rel="noreferrer">
          Open news results ↗
        </a>
      </div>
    </>
  );
}

function RecordTab({ rep }) {
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState(false);

  async function summarize() {
    setBusy(true);
    try {
      setSummary(await api.votingSummary(rep.id));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="block">
        <h3>
          Voting record summary
          <span className="ai-tag">AI</span>
        </h3>
        {summary ? (
          <>
            <div className="ai-out">{summary.text}</div>
            <div className="ai-note">
              {summary.provider === "llm" ? "Summarized by the configured model" : "Summarized from the recorded votes below"}.
            </div>
          </>
        ) : (
          <button className="btn primary" style={{ flex: "none" }} onClick={summarize} disabled={busy}>
            {busy ? <Spinner light /> : "Summarize in plain English"}
          </button>
        )}
      </div>

      <div className="block">
        <h3>Recent recorded votes</h3>
        {(!rep.voting_record || rep.voting_record.length === 0) && (
          <div className="empty">No recorded votes in this dataset.</div>
        )}
        {rep.voting_record?.map((v, i) => {
          const yes = ["yes", "yea", "for"].includes(String(v.position).toLowerCase());
          return (
            <div className="vote" key={i}>
              <span className={`pos ${yes ? "yes" : "no"}`}>{v.position}</span>
              <div>
                <div className="bill">{v.bill}</div>
                <div className="desc">{v.summary} · {v.date}</div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
}

function ContactTab({ rep, user, onRequireLogin }) {
  const [topic, setTopic] = useState("healthcare");
  const [tone, setTone] = useState("respectful");
  const [stance, setStance] = useState("");
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);

  async function generate() {
    setBusy(true);
    try {
      const r = await api.draftFeedback({
        representative_id: rep.id,
        topic,
        stance,
        tone,
        citizen_name: user || "A constituent",
      });
      setDraft(r.text);
    } finally {
      setBusy(false);
    }
  }

  function copy() {
    navigator.clipboard?.writeText(draft);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  const mailto = `mailto:?subject=${encodeURIComponent(
    "Message for " + rep.name
  )}&body=${encodeURIComponent(draft)}`;

  return (
    <>
      <div className="block">
        <h3>
          Draft a message
          <span className="ai-tag">AI</span>
        </h3>
        <div className="eyebrow on-light" style={{ marginBottom: 8 }}>Choose a topic</div>
        <div className="template-chips">
          {TOPICS.map((t) => (
            <button key={t.id} className={`tchip${topic === t.id ? " active" : ""}`} onClick={() => setTopic(t.id)}>
              {t.label}
            </button>
          ))}
        </div>
        <div className="row-2">
          <label className="field">
            <span>Tone</span>
            <select className="inp" value={tone} onChange={(e) => setTone(e.target.value)}>
              <option value="respectful">Respectful</option>
              <option value="urgent">Urgent</option>
              <option value="supportive">Supportive</option>
            </select>
          </label>
          <label className="field">
            <span>Your name</span>
            <input className="inp" value={user || ""} disabled placeholder="Sign in to personalize" />
          </label>
        </div>
        <label className="field">
          <span>What do you want to say? (optional)</span>
          <textarea
            className="inp"
            placeholder="e.g. Please protect funding for community health clinics in our district."
            value={stance}
            onChange={(e) => setStance(e.target.value)}
          />
        </label>
        <button className="btn primary" style={{ flex: "none" }} onClick={generate} disabled={busy}>
          {busy ? <Spinner light /> : draft ? "Regenerate draft" : "Draft my message"}
        </button>

        {draft && (
          <div style={{ marginTop: 14 }}>
            <textarea className="inp" style={{ minHeight: 180 }} value={draft} onChange={(e) => setDraft(e.target.value)} />
            <div style={{ display: "flex", gap: 10, marginTop: 10 }}>
              <a className="btn gold sm" href={mailto}>Open in email</a>
              <button className="btn sm" onClick={copy}>{copied ? "Copied ✓" : "Copy text"}</button>
            </div>
          </div>
        )}
      </div>

      <Feedback
        title="Public feedback & ratings"
        load={() => api.repFeedback(rep.id)}
        submit={(body) => api.postRepFeedback(rep.id, body)}
        user={user}
        onRequireLogin={onRequireLogin}
      />
    </>
  );
}
