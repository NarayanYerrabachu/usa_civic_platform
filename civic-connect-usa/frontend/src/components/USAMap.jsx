import React, { useState, useEffect, useCallback, useRef } from "react";
import { ComposableMap, Geographies, Geography, ZoomableGroup } from "react-simple-maps";
import { api } from "../api.js";
import { PartyBadge, Avatar, Spinner, partyMeta } from "./common.jsx";

const GEO_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json";

const FIPS_TO_STATE = {
  "01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT",
  "10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL",
  "18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD",
  "25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE",
  "32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND",
  "39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD",
  "47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV",
  "55":"WI","56":"WY",
};

const STATE_NAMES = {
  AL:"Alabama",AK:"Alaska",AZ:"Arizona",AR:"Arkansas",CA:"California",
  CO:"Colorado",CT:"Connecticut",DE:"Delaware",DC:"D.C.",FL:"Florida",
  GA:"Georgia",HI:"Hawaii",ID:"Idaho",IL:"Illinois",IN:"Indiana",
  IA:"Iowa",KS:"Kansas",KY:"Kentucky",LA:"Louisiana",ME:"Maine",
  MD:"Maryland",MA:"Massachusetts",MI:"Michigan",MN:"Minnesota",
  MS:"Mississippi",MO:"Missouri",MT:"Montana",NE:"Nebraska",NV:"Nevada",
  NH:"New Hampshire",NJ:"New Jersey",NM:"New Mexico",NY:"New York",
  NC:"North Carolina",ND:"North Dakota",OH:"Ohio",OK:"Oklahoma",
  OR:"Oregon",PA:"Pennsylvania",RI:"Rhode Island",SC:"South Carolina",
  SD:"South Dakota",TN:"Tennessee",TX:"Texas",UT:"Utah",VT:"Vermont",
  VA:"Virginia",WA:"Washington",WV:"West Virginia",WI:"Wisconsin",WY:"Wyoming",
};

// Party → map fill colors (base, hover)
const PARTY_COLORS = {
  Democratic:  { base: "#1e5aa8", hover: "#164585" },
  Republican:  { base: "#c8102e", hover: "#a50d26" },
  Independent: { base: "#6e7b8a", hover: "#556070" },
  Split:       { base: "#7b5ea7", hover: "#624a88" },
  unknown:     { base: "#c8d5e3", hover: "#aebdcc" },
};

function partyFill(party, hovered, selected) {
  if (selected) return { base: "#c9a227", hover: "#e0b83a" };
  const c = PARTY_COLORS[party] || PARTY_COLORS.unknown;
  return c;
}

// All states now have data in the DB
const DETAIL_STATES = new Set(Object.keys({
  AL:1,AK:1,AZ:1,AR:1,CA:1,CO:1,CT:1,DE:1,FL:1,GA:1,HI:1,ID:1,IL:1,IN:1,
  IA:1,KS:1,KY:1,LA:1,ME:1,MD:1,MA:1,MI:1,MN:1,MS:1,MO:1,MT:1,NE:1,NV:1,
  NH:1,NJ:1,NM:1,NY:1,NC:1,ND:1,OH:1,OK:1,OR:1,PA:1,RI:1,SC:1,SD:1,TN:1,
  TX:1,UT:1,VT:1,VA:1,WA:1,WV:1,WI:1,WY:1,
}));

// ── State side-panel ──────────────────────────────────────────────────────────
function StatePanel({ stateCode, partyInfo, onClose, onOpenRep, onOpenCandidate }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState("reps");
  const hasDetail = DETAIL_STATES.has(stateCode);

  useEffect(() => {
    setLoading(true);
    setData(null);
    setTab("reps");
    if (!hasDetail) { setLoading(false); return; }
    api.stateData(stateCode)
      .then(setData)
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, [stateCode, hasDetail]);

  const federal = data?.representatives.filter((r) => r.level === "federal") ?? [];
  const state   = data?.representatives.filter((r) => r.level === "state")   ?? [];
  const seats   = data?.election_seats ?? [];

  const party   = partyInfo?.majority_party || "unknown";
  const counts  = partyInfo?.counts || {};
  const partyColor = PARTY_COLORS[party]?.base || PARTY_COLORS.unknown.base;

  return (
    <div className="map-panel">
      <div className="map-panel-head" style={{ borderBottomColor: partyColor }}>
        <button className="close" onClick={onClose} aria-label="Close">×</button>
        <div className="map-panel-title">
          <div className="eyebrow" style={{ color: partyColor === "#c9a227" ? "var(--gold)" : "#fff", opacity: 0.85 }}>
            State · Senate Majority
          </div>
          <h2 style={{ fontSize: 21, marginTop: 2 }}>{STATE_NAMES[stateCode] || stateCode}</h2>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginTop: 6, paddingBottom: 10 }}>
            {Object.entries(counts).map(([p, n]) => (
              <span key={p} className="party-badge" style={{ background: PARTY_COLORS[p]?.base || "#888" }}>
                <span className="party-dot" />
                {p.slice(0, 3).toUpperCase()} · {n}
              </span>
            ))}
            {Object.keys(counts).length === 0 && (
              <span style={{ fontSize: 12, color: "#aaa" }}>No senate data</span>
            )}
          </div>
        </div>

        {hasDetail && !loading && data && (
          <div className="map-tabs">
            <button className={`map-tab${tab === "reps" ? " active" : ""}`} onClick={() => setTab("reps")}>
              Representatives
            </button>
            {seats.length > 0 && (
              <button className={`map-tab${tab === "election" ? " active" : ""}`} onClick={() => setTab("election")}>
                Election
              </button>
            )}
          </div>
        )}
      </div>

      <div className="map-panel-body">
        {loading && (
          <div className="center-load"><Spinner /> Loading…</div>
        )}

        {!loading && !hasDetail && (
          <div style={{ textAlign: "center", padding: "32px 16px" }}>
            <div style={{ fontSize: 30, marginBottom: 12 }}>🗺</div>
            <div style={{ fontWeight: 600, color: "var(--navy)", fontSize: 15 }}>
              {STATE_NAMES[stateCode] || stateCode}
            </div>
            <div style={{ marginTop: 8, fontSize: 13, color: "var(--muted)", lineHeight: 1.6 }}>
              Senate composition shown on the map.<br />
              Full representative profiles are available for<br />
              <strong>NY · CA · IL · TX · MA</strong> in this demo.<br />
              <span style={{ fontSize: 11.5 }}>Wire the Open States + Congress.gov APIs to unlock all 50 states.</span>
            </div>
          </div>
        )}

        {!loading && hasDetail && !data && (
          <div className="empty" style={{ textAlign: "center", padding: 24 }}>Could not load state data.</div>
        )}

        {!loading && data && tab === "reps" && (
          <>
            {federal.length > 0 && (
              <section className="map-section">
                <div className="map-section-label">Federal</div>
                {federal.map((r) => <RepRow key={r.id} rep={r} onOpen={onOpenRep} />)}
              </section>
            )}
            {state.length > 0 && (
              <section className="map-section">
                <div className="map-section-label">State</div>
                {state.map((r) => <RepRow key={r.id} rep={r} onOpen={onOpenRep} />)}
              </section>
            )}
          </>
        )}

        {!loading && data && tab === "election" && (
          <section className="map-section">
            <div className="map-section-label">2026 Contested Seats</div>
            {seats.length === 0 && <div className="empty">No contested seats in this state.</div>}
            {seats.map((s) => (
              <SeatCard key={s.id} seat={s} onOpenCandidate={onOpenCandidate} />
            ))}
          </section>
        )}
      </div>
    </div>
  );
}

function RepRow({ rep, onOpen }) {
  return (
    <button className="map-rep-row" onClick={() => onOpen(rep)}>
      <Avatar name={rep.name} src={rep.photo_url} size={38} />
      <div className="map-rep-info">
        <div className="map-rep-name">{rep.name}</div>
        <div className="map-rep-office">
          {rep.office}{rep.district ? ` · ${rep.district}` : ""}
        </div>
      </div>
      <PartyBadge party={rep.party} />
    </button>
  );
}

function SeatCard({ seat, onOpenCandidate }) {
  return (
    <div className="map-seat">
      <div className="map-seat-head">
        {seat.office}{seat.district ? ` · ${seat.district}` : ""}
      </div>
      <div className="map-cand-row">
        {seat.candidates.map((c) => (
          <button key={c.id} className="map-cand-btn" onClick={() => onOpenCandidate(c)}>
            <Avatar name={c.name} src={c.photo_url} size={32} />
            <div className="map-cand-info">
              <div className="map-cand-name">{c.name}</div>
              <PartyBadge party={c.party} />
            </div>
            {c.incumbent && (
              <span className="tag-inc" style={{ position: "static", fontSize: 9 }}>INC</span>
            )}
          </button>
        ))}
      </div>
    </div>
  );
}

// ── Main map ──────────────────────────────────────────────────────────────────
export default function USAMap({ onOpenRep, onOpenCandidate }) {
  const [partyMap, setPartyMap]   = useState({});
  const [hovered, setHovered]     = useState(null);
  const [selected, setSelected]   = useState(null);
  const [tooltip, setTooltip]     = useState({ x: 0, y: 0, label: "", party: "" });
  const [zoom, setZoom]           = useState(1);
  const [center, setCenter]       = useState([-97, 38]);
  const stageRef = useRef(null);

  const MIN_ZOOM = 1;
  const MAX_ZOOM = 8;
  const zoomIn  = () => setZoom((z) => Math.min(z * 1.6, MAX_ZOOM));
  const zoomOut = () => setZoom((z) => Math.max(z / 1.6, MIN_ZOOM));
  const zoomReset = () => { setZoom(1); setCenter([-97, 38]); };

  useEffect(() => {
    fetch("/api/map/parties")
      .then((r) => r.json())
      .then(setPartyMap)
      .catch(() => {});
  }, []);

  const handleMouseEnter = useCallback((geo, evt) => {
    const code  = FIPS_TO_STATE[geo.id];
    const party = partyMap[code]?.majority_party || "unknown";
    setHovered(code);
    setTooltip({ x: evt.clientX, y: evt.clientY, label: STATE_NAMES[code] || code, party });
  }, [partyMap]);

  const handleMouseMove = useCallback((evt) => {
    setTooltip((t) => ({ ...t, x: evt.clientX, y: evt.clientY }));
  }, []);

  const handleMouseLeave = useCallback(() => setHovered(null), []);

  const handleClick = useCallback((geo) => {
    const code = FIPS_TO_STATE[geo.id];
    setSelected((prev) => prev === code ? null : code);
  }, []);

  // Build legend from actual data
  const legendEntries = [
    { party: "Democratic",  label: "Democratic majority" },
    { party: "Republican",  label: "Republican majority" },
    { party: "Split",       label: "Split / tied" },
    { party: "Independent", label: "Independent" },
    { party: "unknown",     label: "No data" },
  ];
  const presentParties = new Set(
    Object.values(partyMap).map((v) => v.majority_party).concat(["unknown"])
  );

  return (
    <div className="usa-map-shell">
      <div className="usa-map-header container">
        <div className="eyebrow on-light">Political Map</div>
        <h2 style={{ fontSize: 26, color: "var(--navy)", marginTop: 4 }}>
          United States Civic Platform
        </h2>
        <p style={{ color: "var(--muted)", fontSize: 14, marginTop: 6, marginBottom: 0 }}>
          Click any state to explore representatives, senate party control, and election candidates.
        </p>
      </div>

      <div className="usa-map-stage" ref={stageRef}>

        {/* Map area — flex:1, centers the inner canvas */}
        <div className="usa-map-wrap" onMouseMove={handleMouseMove}>
          <div className="usa-map-inner">
            <ComposableMap
              projection="geoAlbersUsa"
              projectionConfig={{ scale: 780 }}
              style={{ width: "100%", height: "auto", display: "block" }}
            >
              <ZoomableGroup
                zoom={zoom}
                center={center}
                onMoveEnd={({ zoom: z, coordinates }) => {
                  setZoom(z);
                  setCenter(coordinates);
                }}
                minZoom={MIN_ZOOM}
                maxZoom={MAX_ZOOM}
              >
                <Geographies geography={GEO_URL}>
                  {({ geographies }) =>
                    geographies.map((geo) => {
                      const code   = FIPS_TO_STATE[geo.id];
                      const party  = partyMap[code]?.majority_party || "unknown";
                      const isHov  = hovered === code;
                      const isSel  = selected === code;
                      const colors = partyFill(party, isHov, isSel);
                      const fill   = isSel ? "#c9a227" : isHov ? colors.hover : colors.base;
                      return (
                        <Geography
                          key={geo.rsmKey}
                          geography={geo}
                          onMouseEnter={(evt) => handleMouseEnter(geo, evt)}
                          onMouseLeave={handleMouseLeave}
                          onClick={() => handleClick(geo)}
                          style={{
                            default: { fill, stroke: "#fff", strokeWidth: 0.7 / zoom, outline: "none", cursor: "pointer" },
                            hover:   { fill: isSel ? "#e0b83a" : colors.hover, stroke: "#fff", strokeWidth: 1.2 / zoom, outline: "none", cursor: "pointer" },
                            pressed: { fill: "#c9a227", outline: "none" },
                          }}
                        />
                      );
                    })
                  }
                </Geographies>
              </ZoomableGroup>
            </ComposableMap>
          </div>

        </div>

        {/* Zoom controls — anchored to stage bottom-left */}
        <div className="map-zoom-controls">
          <button className="map-zoom-btn" onClick={zoomIn}  disabled={zoom >= MAX_ZOOM} title="Zoom in">+</button>
          <button className="map-zoom-btn" onClick={zoomOut} disabled={zoom <= MIN_ZOOM} title="Zoom out">−</button>
          <button className="map-zoom-btn map-zoom-reset" onClick={zoomReset} title="Reset view">⊙</button>
        </div>

        {/* Legend — anchored to stage bottom-left, always fully visible */}
        <div className="map-legend">
          <div style={{ fontWeight: 700, fontSize: 11, color: "var(--navy)", marginBottom: 6, letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Senate majority
          </div>
          {legendEntries
            .filter((e) => presentParties.has(e.party))
            .map((e) => (
              <div key={e.party} className="map-legend-item">
                <span className="map-legend-dot" style={{ background: PARTY_COLORS[e.party]?.base }} />
                {e.label}
              </div>
            ))}
          <div className="map-legend-item" style={{ marginTop: 4 }}>
            <span className="map-legend-dot" style={{ background: "#c9a227" }} />
            Selected
          </div>
        </div>

        {/* Tooltip — fixed so it escapes any overflow */}
        {hovered && tooltip.label && (
          <div className="map-tooltip" style={{ left: tooltip.x + 14, top: tooltip.y - 44 }}>
            <span style={{ fontWeight: 700 }}>{tooltip.label}</span>
            {tooltip.party && tooltip.party !== "unknown" && (
              <span style={{ marginLeft: 8, fontSize: 10.5, fontWeight: 600, color: PARTY_COLORS[tooltip.party]?.base || "#888", background: "#fff", borderRadius: 4, padding: "1px 5px" }}>
                {tooltip.party.slice(0, 3).toUpperCase()}
              </span>
            )}
          </div>
        )}

        {/* Side panel — flex sibling, slides in from the right */}
        {selected && (
          <StatePanel
            key={selected}
            stateCode={selected}
            partyInfo={partyMap[selected]}
            onClose={() => setSelected(null)}
            onOpenRep={(rep) => { setSelected(null); onOpenRep(rep); }}
            onOpenCandidate={(c) => { setSelected(null); onOpenCandidate(c); }}
          />
        )}
      </div>
    </div>
  );
}
