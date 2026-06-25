#!/usr/bin/env bash
# Civic Connect USA — start backend + frontend for local development.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "→ Backend: installing deps & seeding database…"
cd "$ROOT/backend"
python -m pip install -q -r requirements.txt
python -m app.seed
echo "→ Backend: starting on http://localhost:8000 (docs at /docs)"
uvicorn app.main:app --port 8000 --reload &
BACK=$!

echo "→ Frontend: installing deps…"
cd "$ROOT/frontend"
npm install --silent
echo "→ Frontend: starting on http://localhost:5173"
npm run dev &
FRONT=$!

trap "kill $BACK $FRONT 2>/dev/null" EXIT
wait
