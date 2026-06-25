"""Generate architecture diagram for Civic Connect USA."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

BG      = "#0f172a"
C_FE    = "#0369a1"   # frontend
C_BE    = "#3730a3"   # backend
C_DB    = "#065f46"   # database
C_EXT   = "#7c1d6f"   # external
C_AI    = "#1e1b4b"   # ai module
C_SEED  = "#1c1917"   # seed
C_ROUTE = "#4338ca"   # route chips
EDGE    = "#475569"
TEXT    = "#f1f5f9"
MUTED   = "#94a3b8"

fig = plt.figure(figsize=(22, 14), facecolor=BG)
ax  = fig.add_axes([0.02, 0.02, 0.96, 0.94])
ax.set_facecolor(BG)
ax.set_xlim(0, 22)
ax.set_ylim(0, 14)
ax.axis("off")

# ── primitives ───────────────────────────────────────────────────────────────
def rbox(x, y, w, h, fc, ec=EDGE, lw=1.4, radius=0.2, alpha=1.0, zorder=3):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={radius}",
                       facecolor=fc, edgecolor=ec, linewidth=lw,
                       alpha=alpha, zorder=zorder)
    ax.add_patch(p)

def label(x, y, txt, fs=9, fw="normal", color=TEXT, ha="center", va="center", z=5):
    ax.text(x, y, txt, fontsize=fs, fontweight=fw, color=color,
            ha=ha, va=va, zorder=z)

def card(x, y, w, h, title, sub="", fc=C_BE, title_fs=9, sub_fs=7.5):
    rbox(x, y, w, h, fc=fc)
    ty = y + h/2 + (0.13 if sub else 0)
    label(x + w/2, ty, title, fs=title_fs, fw="bold")
    if sub:
        label(x + w/2, y + h/2 - 0.17, sub, fs=sub_fs, color=MUTED)

def section_bg(x, y, w, h, title, color, title_fs=8.5):
    rbox(x, y, w, h, fc=color, ec=color, lw=2, radius=0.3, alpha=0.13, zorder=1)
    label(x + 0.18, y + h - 0.22, title, fs=title_fs, fw="bold", color=color,
          ha="left", va="center", z=2)

def arr(x1, y1, x2, y2, color="#64748b", lw=1.6, dash=False, label_txt=""):
    style = "dashed" if dash else "solid"
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                linestyle=style, mutation_scale=13),
                zorder=6)
    if label_txt:
        mx, my = (x1+x2)/2, (y1+y2)/2
        label(mx, my + 0.14, label_txt, fs=6.8, color=MUTED, ha="center")

# ════════════════════════════════════════════════════════════════════════════
# TITLE
# ════════════════════════════════════════════════════════════════════════════
label(11, 13.55, "Civic Connect USA — System Architecture",
      fs=15, fw="bold", color=TEXT)

# ════════════════════════════════════════════════════════════════════════════
# COL 1  x=0.15..4.85   BROWSER + FRONTEND + EXTERNAL
# ════════════════════════════════════════════════════════════════════════════

# — Browser/User —
section_bg(0.15, 11.8, 4.7, 1.45, "User / Browser", "#38bdf8", title_fs=8)
card(0.4, 12.0, 4.2, 1.0,
     "React 18 SPA",
     "Vite + react-simple-maps",
     fc="#0c4a6e", title_fs=10, sub_fs=8)

# — Frontend Container —
section_bg(0.15, 7.9, 4.7, 3.65, "Frontend Container  (port 5173)", "#22d3ee", title_fs=8)
card(0.4, 10.5, 4.2, 0.72, "index.html + main.jsx", "App entry point", fc="#164e63")
card(0.4, 9.6,  4.2, 0.72, "App.jsx",
     "Tabs: Map · My Reps · Election · AI", fc="#164e63")
card(0.4, 8.7,  4.2, 0.72, "api.js",
     "fetch wrapper → /api/*  (Vite proxy in dev)", fc="#164e63")
card(0.4, 8.05, 4.2, 0.52, "Vite build → static dist", "", fc="#0e3a4a", title_fs=8)

# — External Services —
section_bg(0.15, 1.3, 4.7, 6.35, "External Services  (optional / env-gated)", "#e879f9", title_fs=8)
ext = [
    ("OpenAI-compatible LLM",    "CIVIC_LLM_BASE_URL + API_KEY\ngpt-4o-mini / Ollama / Groq / vLLM"),
    ("congress-legislators",     "github.com/unitedstates/…\nReal US senator + rep JSON (no key)"),
    ("Open States API",          "OPENSTATES_API_KEY\nLive state-level legislators"),
    ("Congress.gov API",         "CONGRESS_GOV_API_KEY\nVoting records"),
    ("DiceBear Avatars (CDN)",   "Placeholder photos for state reps\nhttps://api.dicebear.com/…"),
]
for i, (t, s) in enumerate(ext):
    card(0.4, 6.95 - i*1.13, 4.2, 0.95, t, s, fc="#4a044e", title_fs=8.5, sub_fs=7.2)

# ════════════════════════════════════════════════════════════════════════════
# COL 2  x=5.2..15.2   BACKEND
# ════════════════════════════════════════════════════════════════════════════
section_bg(5.2, 1.3, 10.2, 11.75, "Backend Container  (port 8000 → 8001 via Docker)", "#818cf8", title_fs=8.5)

# main.py header
card(5.45, 11.55, 9.7, 1.1,
     "main.py  —  FastAPI + CORS middleware",
     "REST router  ·  DB session injection  ·  health endpoint",
     fc="#312e81", title_fs=11, sub_fs=8.5)

# Route chips  (3 rows × 3 columns)
routes = [
    "GET  /api/lookup",
    "GET  /api/map/parties",
    "GET  /api/states/{code}",
    "GET  /api/representatives/{id}",
    "GET/POST  /api/representatives/{id}/feedback",
    "GET  /api/election",
    "POST /api/ai/voting-summary",
    "POST /api/ai/explain-role",
    "POST /api/ai/draft-feedback",
    "GET/POST  /api/candidates/{id}/feedback",
    "GET/POST  /api/candidates/{id}/questions",
    "POST /api/questions/{id}/comments",
]
cols, col_w, row_h = 3, 3.1, 0.48
for i, r in enumerate(routes):
    col = i % cols
    row = i // cols
    rx = 5.45 + col * (col_w + 0.07)
    ry = 10.95 - row * (row_h + 0.06)
    card(rx, ry, col_w, row_h, r, fc=C_ROUTE, title_fs=7, sub_fs=0)

# Modules row
card(5.45, 8.7, 3.0, 1.05,
     "civic.py",
     "live_lookup(zip)\nstub → returns None today",
     fc=C_AI, title_fs=9.5)
card(8.65, 8.7, 6.0, 1.05,
     "ai.py  —  AI Engine  (LLM + deterministic fallback)",
     "summarize_voting_record  ·  explain_role  ·  draft_feedback",
     fc=C_AI, title_fs=9.5)

# ORM / schema / db row
card(5.45, 7.45, 3.0, 1.0,
     "models.py",
     "SQLAlchemy ORM\n7 tables",
     fc="#1e1b4b", title_fs=9.5)
card(8.65, 7.45, 2.9, 1.0,
     "schemas.py",
     "Pydantic v2\nI/O contracts",
     fc="#1e1b4b", title_fs=9.5)
card(11.65, 7.45, 3.0, 1.0,
     "database.py",
     "Engine + SessionLocal\nCIVIC_DATABASE_URL",
     fc="#1e1b4b", title_fs=9.5)

# seed.py
card(5.45, 6.2, 9.2, 1.0,
     "seed.py  (one-shot CLI:  python -m app.seed)",
     "Drop/recreate tables  ·  fetch congress-legislators  ·  insert 5 ZIP mappings  ·  add 2026 election + candidates",
     fc=C_SEED, title_fs=9.5, sub_fs=7.5)

# ════════════════════════════════════════════════════════════════════════════
# COL 3  x=15.7..21.85   DB + CONFIG + DOCKER
# ════════════════════════════════════════════════════════════════════════════

# — Database —
section_bg(15.7, 1.3, 6.0, 11.75, "Database  (SQLite dev / Postgres prod)", "#34d399", title_fs=8)

db_tables = [
    ("representatives",  "party · level · office · state\ndistrict · committees · voting_record"),
    ("zip_mappings",     "zip_code · city · state\nhouse/state_senate/state_house_district"),
    ("elections",        "name · election_date · active\n→ seats (cascade)"),
    ("seats",            "election_id · office\nstate · district  →  candidates"),
    ("candidates",       "seat_id · name · party\nincumbent · platform · bio"),
    ("feedback",         "target_type + target_id\nauthor · rating (1-5) · text"),
    ("questions",        "candidate_id · author · text\n→ comments (cascade)"),
    ("comments",         "question_id · author · text\ncreated_at"),
]
for i, (t, s) in enumerate(db_tables):
    card(15.95, 10.3 - i * 1.12, 5.5, 0.95, t, s,
         fc="#064e3b", title_fs=8.5, sub_fs=7.2)

# ════════════════════════════════════════════════════════════════════════════
# ARROWS
# ════════════════════════════════════════════════════════════════════════════

# Browser → Frontend (down)
arr(2.5, 12.0, 2.5, 11.22, color="#38bdf8", lw=2, label_txt="renders")

# Frontend api.js → Backend main.py (right)
arr(4.6, 9.0, 5.45, 9.0, color="#38bdf8", lw=2.2, label_txt="HTTP /api/*")

# main.py → civic.py
arr(6.95, 10.95, 6.95, 9.75, color="#a5b4fc", lw=1.5)

# main.py → ai.py
arr(11.65, 10.95, 11.65, 9.75, color="#a5b4fc", lw=1.5)

# main.py → models.py
arr(6.95, 10.95, 6.95, 8.45, color="#a5b4fc", lw=1.2, dash=True)

# main.py → schemas.py
arr(10.1, 10.95, 10.1, 8.45, color="#a5b4fc", lw=1.2, dash=True)

# main.py → database.py
arr(14.65, 10.95, 13.15, 8.45, color="#a5b4fc", lw=1.2, dash=True)

# models → database (horizontal)
arr(8.45, 7.95, 11.65, 7.95, color="#a5b4fc", lw=1.2)

# database.py → DB section (right)
arr(14.65, 7.95, 15.7, 7.95, color="#34d399", lw=2, label_txt="SQLAlchemy")

# seed.py → DB
arr(14.65, 6.7, 15.7, 6.7, color="#34d399", lw=1.8, label_txt="populates")

# seed.py → congress-legislators (external, left + up)
arr(5.45, 6.7, 4.6, 5.85, color="#e879f9", lw=1.3, dash=True, label_txt="fetch on boot")

# civic.py → congress-legislators
arr(5.45, 9.22, 4.6, 5.85, color="#e879f9", lw=1.3, dash=True)

# civic.py → OpenStates
arr(5.45, 9.0, 4.6, 4.72, color="#e879f9", lw=1.2, dash=True)

# ai.py → LLM
arr(8.65, 9.22, 4.6, 7.42, color="#e879f9", lw=1.5, dash=True, label_txt="if LLM_KEY set")

# ════════════════════════════════════════════════════════════════════════════
# ENV VARS LEGEND  (bottom-left footer strip)
# ════════════════════════════════════════════════════════════════════════════
rbox(0.15, 0.05, 21.7, 1.1, fc="#1e293b", ec="#334155", lw=1.2, radius=0.2, zorder=2)
label(0.5, 0.92, "Env Vars:", fs=7.5, fw="bold", color="#c4b5fd", ha="left")
envs = [
    ("CIVIC_DATABASE_URL", "sqlite:///./civic.db"),
    ("CIVIC_LLM_BASE_URL", "OpenAI-compat URL"),
    ("CIVIC_LLM_API_KEY",  "provider key"),
    ("CIVIC_LLM_MODEL",    "gpt-4o-mini"),
    ("OPENSTATES_API_KEY", "state live data"),
    ("CONGRESS_GOV_API_KEY","voting records"),
    ("VITE_API_BASE",      "frontend→backend"),
]
for i, (k, v) in enumerate(envs):
    ex = 1.5 + i * 2.9
    label(ex, 0.83, k, fs=6.8, fw="bold", color="#c4b5fd", ha="left")
    label(ex, 0.58, v, fs=6.5, color=MUTED, ha="left")

# ════════════════════════════════════════════════════════════════════════════
# LEGEND chips
# ════════════════════════════════════════════════════════════════════════════
legend_x, legend_y = 5.5, 5.4
chips = [
    (C_FE,    "React Frontend"),
    (C_BE,    "FastAPI Backend"),
    (C_ROUTE, "API Routes"),
    (C_AI,    "Python Modules"),
    (C_DB,    "DB Tables"),  # wrong color var, fix:
    ("#064e3b","DB Tables"),
    (C_EXT,   "External Services"),
]
# dedupe
chips = [
    ("#0c4a6e", "React Frontend"),
    (C_BE,      "FastAPI Backend"),
    (C_ROUTE,   "API Routes"),
    (C_AI,      "Python Modules"),
    ("#064e3b",  "DB Tables"),
    ("#4a044e",  "External Services"),
]
for i, (fc, lbl) in enumerate(chips):
    cx = legend_x + i * 2.55
    rbox(cx, legend_y, 1.1, 0.38, fc=fc, radius=0.1, zorder=8)
    label(cx + 1.2, legend_y + 0.19, lbl, fs=7.5, color=MUTED, ha="left", z=9)

label(legend_x - 0.05, legend_y + 0.19, "Legend:", fs=7.5, fw="bold",
      color=MUTED, ha="right", z=9)

plt.savefig("architecture.png", dpi=150, bbox_inches="tight",
            facecolor=BG, pad_inches=0.1)
print("Saved architecture.png")
