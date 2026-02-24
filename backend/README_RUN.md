# Backend (FastAPI) — Runbook (MVP)

## Rodar local

De dentro do projeto:

```bash
cd /data/projects/medgemma-impact-challenge
./.venv/bin/python -m uvicorn backend.app.main:app --reload --port 8000
```

## Teste rápido

```bash
curl -s http://127.0.0.1:8000/health

curl -s http://127.0.0.1:8000/analyze \
  -H 'content-type: application/json' \
  -d '{"queue":"CATARATA","text":"Paciente 72 anos. Hipótese diagnóstica: catarata. AV 20/60 OD há 2 meses. Lateralidade OD. Justificativa: devido a piora progressiva e impacto funcional."}'

curl -s http://127.0.0.1:8000/rewrite \
  -H 'content-type: application/json' \
  -d '{"queue":"GLAUCOMA","text":"Paciente 65 anos. Hipótese diagnóstica: glaucoma. AV 20/40 OD. Lateralidade OD. Justificativa: devido a piora progressiva da visão e suspeita clínica."}'
```

## Smoke test automatizado (sobe e testa a API)

```bash
cd /data/projects/medgemma-impact-challenge
chmod +x scripts/smoke_backend.sh
./scripts/smoke_backend.sh
```

Por padrão o smoke usa a porta 8001 (para não conflitar). Para trocar:

```bash
PORT=8002 ./scripts/smoke_backend.sh
```
