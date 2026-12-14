#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

echo "=== PathPilot AI - Starting Full Stack ==="

if [ ! -d "$BACKEND_DIR/.venv" ]; then
  python3 -m venv "$BACKEND_DIR/.venv"
  "$BACKEND_DIR/.venv/bin/pip" install -r "$BACKEND_DIR/requirements.txt"
fi

cd "$BACKEND_DIR"
if [ ! -f "$BACKEND_DIR/ml/performance_model.joblib" ]; then
  "$BACKEND_DIR/.venv/bin/python" ml/train_model.py
fi
"$BACKEND_DIR/.venv/bin/python" scripts/seed.py

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  cd "$FRONTEND_DIR"
  npm install
fi

cd "$BACKEND_DIR"
"$BACKEND_DIR/.venv/bin/python" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!

trap 'kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true' EXIT

echo "Frontend: http://localhost:3000"
echo "Backend Docs: http://localhost:8000/docs"
wait
