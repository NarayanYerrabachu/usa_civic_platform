import React, { useEffect, useState } from "react";
import { PartyBadge, Avatar, Stars, Icon, partyMeta } from "./common.jsx";
import { api } from "../api.js";

function RepCard({ rep, onOpen }) {
  const [rating, setRating] = useState(null);
  useEffect(() => {
    api.repFeedback(rep.id).then((d) => setRating(d)).catch(() => {});
  }, [rep.id]);
  const spine = partyMeta(rep.party).color;

  return (
    <div className="rep-card" style={{ "--spine": spine }}>
      <div className="rep-top">
        <Avatar name={rep.name} src={rep.photo_url} />
        <div style={{ minWidth: 0 }}>
          <div className="rep-name">{rep.name}</div>
          <div className="rep-office">
            {rep.office}
            {rep.district ? ` · ${rep.district}` : ""}
          </div>
          <div style={{ marginTop: 6 }}>
            <PartyBadge party={rep.party} />
          </div>
        </div>
      </div>

      <div className="rep-meta">
        {rep.phone && (
          <div className="row">
            <Icon.phone /> {rep.phone}
          </div>
        )}
        {rep.term_end && (
          <div className="row">
            <Icon.cal /> Term ends {rep.term_end}
          </div>
        )}
      </div>

      {rep.committees?.length > 0 && (
        <div className="chips">
          {rep.committees.slice(0, 3).map((c) => (
            <span className="chip" key={c}>{c}</span>
          ))}
        </div>
      )}

      <div className="rating-line">
        {rating && rating.count > 0 ? (
          <>
            <Stars value={rating.average_rating} size={13} />
            <span>{rating.average_rating.toFixed(1)} · {rating.count} feedback</span>
          </>
        ) : (
          <span>No ratings yet</span>
        )}
      </div>

      <div className="rep-actions">
        <button className="btn primary" onClick={() => onOpen(rep)}>
          View profile
        </button>
        <button className="btn" onClick={() => onOpen(rep, "contact")}>
          Contact
        </button>
      </div>
    </div>
  );
}

export default function Representatives({ result, onOpen }) {
  return (
    <div className="container">
      <div className="locale-bar">
        <Icon.pin style={{ color: "var(--navy)" }} />
        <span className="loc-where">{result.city}, {result.state}</span>
        <span className="loc-meta">
          {result.state_name} · Congressional district {result.house_district} · ZIP {result.zip_code}
        </span>
      </div>

      <section className="section">
        <div className="section-head">
          <div className="eyebrow on-light">Federal</div>
          <h2>Your representatives in Washington</h2>
          <span className="count">{result.federal.length} officials</span>
        </div>
        <div className="grid">
          {result.federal.map((r) => (
            <RepCard key={r.id} rep={r} onOpen={onOpen} />
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <div className="eyebrow on-light">State</div>
          <h2>Your representatives in {result.state_name}</h2>
          <span className="count">{result.state_level.length} officials</span>
        </div>
        <div className="grid">
          {result.state_level.map((r) => (
            <RepCard key={r.id} rep={r} onOpen={onOpen} />
          ))}
        </div>
      </section>
    </div>
  );
}
