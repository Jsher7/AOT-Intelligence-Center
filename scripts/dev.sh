#!/usr/bin/env bash
# Bring up backend (:8000) + frontend (:3000) together.
# Ctrl+C cleans both up.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

B=$'\e[34m'; G=$'\e[32m'; Y=$'\e[33m'; R=$'\e[31m'; N=$'\e[0m'
say() { printf '%b\n' "$*"; }

# --- Sanity checks ---------------------------------------------------------
if ! curl -sf http://localhost:11434/api/tags >/dev/null 2>&1; then
  say "${Y}Ollama is not responding on http://localhost:11434${N}"
  say "Start it via the Ollama app, or run: ${B}ollama serve${N}"
  exit 1
fi
say "${G}✓${N} Ollama reachable"

if [[ ! -x "$BACKEND/venv/bin/python" ]]; then
  say "${R}Missing $BACKEND/venv/bin/python — did you create the venv?${N}"
  exit 1
fi

if [[ ! -d "$FRONTEND/node_modules" ]]; then
  say "${R}Missing $FRONTEND/node_modules — run 'npm install' in frontend/${N}"
  exit 1
fi

# Refuse to start if ports are already taken.
for port in 8000 3000; do
  if lsof -ti:"$port" >/dev/null 2>&1; then
    say "${R}Port :$port is already in use.${N} Run ${B}make stop${N} first."
    exit 1
  fi
done

# --- Process management ----------------------------------------------------
PIDS=()
cleanup() {
  local code=$?
  trap - INT TERM EXIT
  say "\n${Y}Stopping servers...${N}"
  for pid in "${PIDS[@]:-}"; do
    [[ -n "$pid" ]] && kill -TERM "$pid" 2>/dev/null || true
  done
  # Belt-and-braces in case child uvicorn/vite outlived the parent shells.
  lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true
  lsof -ti:3000 2>/dev/null | xargs kill -9 2>/dev/null || true
  exit "$code"
}
trap cleanup INT TERM EXIT

# --- Backend ---------------------------------------------------------------
(
  cd "$BACKEND"
  PYTHONPATH=. ./venv/bin/python -m uvicorn app.main:app \
    --reload --host 0.0.0.0 --port 8000 2>&1 \
    | sed -u "s/^/${B}[backend ]${N} /"
) &
PIDS+=($!)

say "${B}[backend ]${N} waiting for /health..."
ready=0
for _ in $(seq 1 90); do
  if curl -sf http://localhost:8000/health >/dev/null 2>&1; then
    ready=1; break
  fi
  sleep 1
done
if [[ $ready -ne 1 ]]; then
  say "${R}Backend never became healthy.${N} Check the log above."
  exit 1
fi
say "${G}✓${N} backend ready on http://localhost:8000"

# --- Frontend --------------------------------------------------------------
(
  cd "$FRONTEND"
  npm run dev 2>&1 | sed -u "s/^/${G}[frontend]${N} /"
) &
PIDS+=($!)

say ""
say "${G}Open http://localhost:3000${N}"
say "Press Ctrl+C to stop both."
say ""

wait
