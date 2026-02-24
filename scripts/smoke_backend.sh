#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT_DIR/.venv/bin/python"

# Note: many environments export PORT for unrelated reasons; we avoid reading it by default.
SMOKE_PORT_DEFAULT=8001
PORT="${MEDGEMMA_SMOKE_PORT:-${SMOKE_PORT_DEFAULT}}"
HOST="127.0.0.1"
BASE_URL="http://${HOST}:${PORT}"

cleanup() {
  if [[ -n "${UVICORN_PID:-}" ]] && kill -0 "$UVICORN_PID" 2>/dev/null; then
    kill "$UVICORN_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

cd "$ROOT_DIR"

echo "[smoke] starting uvicorn on ${BASE_URL}"
"$PY" -m uvicorn backend.app.main:app --host "$HOST" --port "$PORT" >/tmp/medgemma_uvicorn_${PORT}.log 2>&1 &
UVICORN_PID=$!

# Wait for /health
for i in {1..40}; do
  if curl -fsS "${BASE_URL}/health" >/dev/null 2>&1; then
    break
  fi
  sleep 0.25
  if ! kill -0 "$UVICORN_PID" 2>/dev/null; then
    echo "[smoke] uvicorn exited early; log: /tmp/medgemma_uvicorn_${PORT}.log" >&2
    exit 1
  fi
  if [[ "$i" -eq 40 ]]; then
    echo "[smoke] timeout waiting for /health; log: /tmp/medgemma_uvicorn_${PORT}.log" >&2
    exit 1
  fi
done

echo "[smoke] /health ok"

# Analyze - should devolve when missing pio_mmHg for glaucoma
RESP1=$(curl -fsS "${BASE_URL}/analyze" \
  -H 'content-type: application/json' \
  -d '{"queue":"GLAUCOMA","text":"Paciente 65 anos. Hipótese diagnóstica: glaucoma. AV 20/40 OD. Lateralidade OD. Justificativa: devido a piora progressiva da visão e suspeita clínica."}')

echo "$RESP1" | grep -q '"regulatory_action"' 
echo "$RESP1" | grep -q '"DEVOLVER"'

echo "[smoke] /analyze glaucoma missing-field => DEVOLVER ok"

# Analyze - catarata example should approve (if all required present per MVP heuristics)
RESP2=$(curl -fsS "${BASE_URL}/analyze" \
  -H 'content-type: application/json' \
  -d '{"queue":"CATARATA","text":"Paciente 72 anos. Hipótese diagnóstica: catarata. AV 20/60 OD há 2 meses. Lateralidade OD. Justificativa: devido a piora progressiva e impacto funcional nas atividades diárias."}')

echo "$RESP2" | grep -q '"regulatory_action"'

echo "[smoke] /analyze catarata response ok"

# Rewrite - should include missing fields section
RESP3=$(curl -fsS "${BASE_URL}/rewrite" \
  -H 'content-type: application/json' \
  -d '{"queue":"GLAUCOMA","text":"Paciente 65 anos. Hipótese diagnóstica: glaucoma. AV 20/40 OD. Lateralidade OD. Justificativa: devido a piora progressiva da visão e suspeita clínica."}')

echo "$RESP3" | grep -q '"rewritten_text"'

echo "[smoke] /rewrite response ok"

echo "[smoke] SUCCESS"
