import React, { useEffect, useState, useCallback } from "react";
import { api } from "./api.js";
import { Spinner } from "./components/common.jsx";
import Representatives from "./components/Representatives.jsx";
import RepDetail from "./components/RepDetail.jsx";
import ElectionView from "./components/Election.jsx";
import USAMap from "./components/USAMap.jsx";

const SAMPLE_ZIPS = ["10001", "90012", "60601", "78701", "02108"];

function Seal() {
  return (
    <span className="seal" aria-hidden>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 4l1.6 3.3 3.6.5-2.6 2.5.6 3.6L12 16.7 8.8 14.4l.6-3.6L6.8 8.3l3.6-.5z" fill="currentColor" stroke="none" />
      </svg>
    </span>
  );
}

export default function App() {
  const [view, setView] = useState("home"); // home | reps | map | election
  const [zip, setZip] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [election, setElection] = useState(null);
  const [selected, setSelected] = useState(null); // {rep, tab}
  const [user, setUser] = useState(null);
  const [showLogin, setShowLogin] = useState(false);

  useEffect(() => {
    api.election().then(setElection).catch(() => {});
  }, []);

  const doLookup = useCallback(async (z) => {
    const code = (z || "").trim();
    if (!/^\d{5}$/.test(code)) {
      setError("Enter a 5-digit ZIP code.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const r = await api.lookup(code);
      setResult(r);
      setView("reps");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  function openRep(rep, tab = "profile") {
    setSelected({ rep, tab });
  }

  return (
    <div className="shell">
      <header className="masthead">
        <div className="container masthead-row">
          <a className="brand" href="#" onClick={(e) => { e.preventDefault(); setView("home"); }}>
            <Seal />
            <span>
              <div className="brand-name">Civic <b>Connect</b> USA</div>
              <div className="brand-sub">Know your representatives</div>
            </span>
          </a>
          <nav className="nav">
            <button className={`nav-link${view === "reps" || view === "home" ? " active" : ""}`} onClick={() => setView(result ? "reps" : "home")}>
              Representatives
            </button>
            <button className={`nav-link${view === "map" ? " active" : ""}`} onClick={() => setView("map")}>
              Map
            </button>
            {election?.active && (
              <button className={`nav-link${view === "election" ? " active" : ""}`} onClick={() => setView("election")}>
                Election
              </button>
            )}
            <button className={`signin${user ? " in" : ""}`} onClick={() => (user ? setUser(null) : setShowLogin(true))}>
              {user ? `${user} · Sign out` : "Sign in"}
            </button>
          </nav>
        </div>
      </header>

      {election?.active && (
        <div className="election-banner">
          <div className="container">
            <span className="eb-pulse" />
            <span className="eb-text">
              <strong>Election Mode is active.</strong> {election.name} is{" "}
              {election.days_until > 0 ? `${election.days_until} days away` : "happening now"}. See who's on your ballot.
            </span>
            <button className="eb-cta" onClick={() => setView("election")}>
              View candidates
            </button>
          </div>
        </div>
      )}

      <main className={`main${view === "map" ? " main--map" : ""}`}>
        {view === "home" && (
          <section className="hero">
            <div className="container">
              <div className="eyebrow">A non-partisan public service</div>
              <h1 style={{ marginTop: 10 }}>Find the people who represent you.</h1>
              <p>
                Enter your ZIP code to see your federal and state representatives, review their records,
                send them a message, and hold them accountable — no account required to browse.
              </p>
              <div className="lookup">
                <input
                  inputMode="numeric"
                  placeholder="Enter your ZIP code"
                  value={zip}
                  onChange={(e) => setZip(e.target.value.replace(/\D/g, "").slice(0, 5))}
                  onKeyDown={(e) => e.key === "Enter" && doLookup(zip)}
                  aria-label="ZIP code"
                />
                <button onClick={() => doLookup(zip)} disabled={loading}>
                  {loading ? <Spinner light /> : "Find representatives"}
                </button>
              </div>
              {error && <div className="error" style={{ marginTop: 12, maxWidth: 560 }}>{error}</div>}
              <div className="hint">
                Try a sample ZIP:{" "}
                {SAMPLE_ZIPS.map((z, i) => (
                  <React.Fragment key={z}>
                    <b onClick={() => { setZip(z); doLookup(z); }}>{z}</b>
                    {i < SAMPLE_ZIPS.length - 1 ? " · " : ""}
                  </React.Fragment>
                ))}
              </div>
            </div>
          </section>
        )}

        {view === "reps" && result && (
          <>
            <div style={{ height: 28 }} />
            <Representatives result={result} onOpen={openRep} />
            <div className="container" style={{ marginTop: 28 }}>
              <button className="btn ghost sm" onClick={() => setView("home")}>← Search another ZIP</button>
            </div>
          </>
        )}

        {view === "map" && (
          <USAMap
            onOpenRep={(rep) => openRep(rep)}
            onOpenCandidate={(c) => {
              // show election view with the candidate's seat context
              setView("election");
            }}
          />
        )}

        {view === "election" && (
          <ElectionView election={election} user={user} onRequireLogin={() => setShowLogin(true)} />
        )}
      </main>

      <footer className="footer">
        <div className="container">
          <span><b>Civic Connect USA</b> — open civic data for every American.</span>
          <span style={{ marginLeft: "auto" }}>
            Sample dataset. Wire Open States &amp; Congress.gov for live data.
          </span>
        </div>
      </footer>

      {selected && (
        <RepDetail
          key={selected.rep.id + selected.tab}
          rep={selected.rep}
          user={user}
          onRequireLogin={() => setShowLogin(true)}
          onClose={() => setSelected(null)}
        />
      )}

      {showLogin && <LoginModal onClose={() => setShowLogin(false)} onSignIn={(name) => { setUser(name); setShowLogin(false); }} />}
    </div>
  );
}

function LoginModal({ onClose, onSignIn }) {
  const [name, setName] = useState("");
  return (
    <div className="overlay" onClick={onClose} style={{ justifyContent: "center", alignItems: "center" }}>
      <div
        className="panel"
        style={{ height: "auto", width: "min(420px,100%)", borderRadius: 14, overflow: "hidden" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="panel-head" style={{ position: "static" }}>
          <button className="close" onClick={onClose}>×</button>
          <div className="eyebrow">Optional sign-in</div>
          <h2 style={{ fontSize: 22, marginTop: 4 }}>Post as yourself</h2>
        </div>
        <div className="panel-body" style={{ padding: 24 }}>
          <p style={{ marginTop: 0, fontSize: 13.5, color: "var(--muted)" }}>
            Browsing is always free and anonymous. To post public feedback or questions, choose a display name.
            (Demo sign-in — connect real auth such as Login.gov in production.)
          </p>
          <label className="field">
            <span>Display name</span>
            <input
              className="inp"
              value={name}
              autoFocus
              placeholder="e.g. Jordan from Austin"
              onChange={(e) => setName(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && name.trim() && onSignIn(name.trim())}
            />
          </label>
          <button className="btn primary" style={{ width: "100%" }} disabled={!name.trim()} onClick={() => onSignIn(name.trim())}>
            Continue
          </button>
        </div>
      </div>
    </div>
  );
}
