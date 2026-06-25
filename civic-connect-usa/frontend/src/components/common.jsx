import React from "react";

export const PARTY = {
  Democratic: { color: "var(--dem)", abbr: "DEM" },
  Republican: { color: "var(--rep)", abbr: "REP" },
  Independent: { color: "var(--ind)", abbr: "IND" },
  Libertarian: { color: "var(--lib)", abbr: "LIB" },
  Green: { color: "var(--grn)", abbr: "GRN" },
};

export function partyMeta(party) {
  return PARTY[party] || { color: "var(--ind)", abbr: (party || "?").slice(0, 3).toUpperCase() };
}

export function PartyBadge({ party }) {
  const p = partyMeta(party);
  return (
    <span className="party-badge" style={{ background: p.color }}>
      <span className="party-dot" />
      {p.abbr}
    </span>
  );
}

export function Avatar({ name, src, size = 56 }) {
  const initials = (name || "?")
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
  // Deterministic navy-tinted background from the name.
  const hue = [...(name || "")].reduce((a, c) => a + c.charCodeAt(0), 0) % 40;
  const bg = `hsl(${210 + hue}, 38%, 32%)`;
  if (src) {
    return (
      <img
        className="avatar"
        src={src}
        alt={name}
        style={{ width: size, height: size }}
        onError={(e) => {
          e.currentTarget.style.display = "none";
        }}
      />
    );
  }
  return (
    <div
      className="avatar initials"
      style={{ width: size, height: size, background: bg, fontSize: size * 0.32 }}
    >
      {initials}
    </div>
  );
}

export function Stars({ value = 0, size = 14 }) {
  const full = Math.round(value);
  return (
    <span className="stars" style={{ fontSize: size }} aria-label={`${value} of 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <span key={n} className={n <= full ? "" : "empty"}>
          ★
        </span>
      ))}
    </span>
  );
}

export function StarPicker({ value, onChange }) {
  return (
    <span className="stars" style={{ fontSize: 22, cursor: "pointer" }}>
      {[1, 2, 3, 4, 5].map((n) => (
        <span
          key={n}
          role="button"
          aria-label={`${n} star`}
          className={n <= value ? "" : "empty"}
          onClick={() => onChange(n === value ? 0 : n)}
        >
          ★
        </span>
      ))}
    </span>
  );
}

export function Spinner({ light }) {
  return <span className={`spinner${light ? " light" : ""}`} />;
}

export function Modal({ title, subtitle, onClose, children }) {
  React.useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [onClose]);
  return (
    <div className="overlay" onClick={onClose}>
      <div className="panel" onClick={(e) => e.stopPropagation()} role="dialog" aria-modal="true">
        <div className="panel-head">
          <button className="close" onClick={onClose} aria-label="Close">
            ×
          </button>
          {subtitle && <div className="eyebrow">{subtitle}</div>}
          <h2 style={{ fontSize: 24, marginTop: 4 }}>{title}</h2>
        </div>
        <div className="panel-body">{children}</div>
      </div>
    </div>
  );
}

export function timeAgo(iso) {
  const d = new Date(iso);
  const s = Math.floor((Date.now() - d.getTime()) / 1000);
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return d.toLocaleDateString();
}

// Minimal inline icons (no dependency).
export const Icon = {
  pin: (p) => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <path d="M12 21s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12z" />
      <circle cx="12" cy="9" r="2.5" />
    </svg>
  ),
  phone: (p) => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3-8.6A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8.1 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z" />
    </svg>
  ),
  globe: (p) => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <circle cx="12" cy="12" r="9" />
      <path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18" />
    </svg>
  ),
  cal: (p) => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <rect x="3" y="4" width="18" height="17" rx="2" />
      <path d="M3 9h18M8 2v4M16 2v4" />
    </svg>
  ),
  news: (p) => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <path d="M4 5h16v14H4zM8 9h8M8 13h8M8 17h5" />
    </svg>
  ),
};
