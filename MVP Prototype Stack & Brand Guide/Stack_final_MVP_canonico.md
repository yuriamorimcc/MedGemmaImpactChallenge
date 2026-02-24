
# Stack Final Canônico — SISREGINA Runtime Demo

## 0) Princípios de Projeto (Não‑negociáveis)
1. Offline-first real: a demo precisa funcionar com internet desligada.
2. Core determinístico: decisões sempre via rules_engine + checklist.
3. IA = turbo opcional (nunca requisito).
4. Stack mínimo e sem build.
5. Contratos estáveis de entrada/saída.

---

## 1) Escopo da Demo (Runtime Pipeline)
Fluxo:

texto → rules_engine_v1_2 → feedback → score → missing_fields → rewrite

A UI deve exibir:
- regulatory_action
- score_0_10
- score_pct (derivado)
- missing_fields
- flags
- next_best_action
- rewrite output

---

## 2) Stack Técnico (Cravado)

### Backend
- Python 3.11+
- FastAPI
- StaticFiles para UI

Dependências:
fastapi
uvicorn
pyyaml

Opcional:
python-multipart

### UI
HTML + JS vanilla + CSS simples

Sem build tools. Uma página.

### Persistência
Sem banco.
Log JSONL opcional.

---

## 3) Contrato da API

### POST /analyze

Entrada:
- raw_text (string)
- queue (string)
- context (object, opcional)
- mode ("offline" | "auto", opcional)

Saída:
Obrigatórios:
- ruleset_version
- regulatory_action
- score_0_10
- missing_fields
- flags
- structured
- next_best_action
- devolucao_motivo_texto

Opcionais:
- score_pct
- missing_field_codes
- flag_codes
- request_id
- latency_ms
- cache_hit

---

### POST /rewrite

Entrada:
- raw_text
- queue
- missing_fields
- mode ("template" | "llm")

Saída:
Obrigatórios:
- rewrite_text
- rewrite_mode_used
- fallback_reason

Opcionais:
- request_id
- latency_ms
- cache_hit

---

### GET /health

Retorno:
{
  "status": "ok",
  "ruleset_version": "1.2",
  "offline_capable": true
}

---

## 4) UX Modo Degradado

UI deve mostrar claramente:

- “Modo Offline — IA desativada”
- “Modo Turbo — IA ativa”
- fallback automático com motivo

---

## 5) Performance Edge

- Sem libs pesadas
- Timeout analyze: 2s
- Timeout rewrite: 5s
- Cache por hash (opcional)

---

## 6) Governança de Versão

Arquivos canônicos:

scripts/rules_engine_v1_2.py  
artifacts/checklists/checklist_v1.2.yaml  
artifacts/datasets/dataset_v1_1.jsonl  
artifacts/datasets/dataset_v1_1_edge.jsonl  

Legados → /discarded/

Criar:
PROJECT_STATE.md

---

## 7) Fixtures

Pasta fixtures/

5–10 casos teste + script smoke_test.py

---

## 8) Ritual Pré‑Demo

1. Rodar local
2. Testar APROVAR
3. Testar DEVOLVER
4. Desligar internet
5. Repetir fluxo

---

## 9) Estrutura de Pastas

project/
  app.py
  requirements.txt
  PROJECT_STATE.md

  scripts/
    rules_engine_v1_2.py
    smoke_test.py

  artifacts/
    checklists/
      checklist_v1.2.yaml
    datasets/
      dataset_v1_1.jsonl
      dataset_v1_1_edge.jsonl

  fixtures/
    cases.jsonl

  ui/
    index.html
    app.js
    styles.css

  logs/

---

## 10) Entregáveis MVP

- App roda com 1 comando
- UI funcional
- Endpoints analyze / rewrite / health
- Fallback automático
- Fixtures
- README com instruções

---

## 11) Códigos Estáveis

Adicionar paralelamente:

missing_fields → nomes internos  
missing_field_codes → códigos estáveis  

flags → texto  
flag_codes → códigos

Nunca remover os campos originais agora.

---

## 12) Telemetria Mínima

Todos endpoints retornam:

- request_id
- latency_ms

Opcional:
- cache_hit

---

## 13) Demo Script (90s)

1. Caso APROVAR
2. Caso DEVOLVER
3. Rewrite template
4. Toggle IA → fallback
5. Desligar internet → repetir

---

## Estado Final

Esse stack é:

- offline-first
- reproduzível
- explicável
- leve
- robusto
- pronto para demo

