# Fase 0 — Setup concluído

## Ambiente
- Projeto: `/data/projects/medgemma-impact-challenge`
- Venv ativa: `.venv` (persistente no volume)
- Dependências instaladas: `pyyaml`, `jsonschema`, `pandas`, `requests`, `beautifulsoup4`, `lxml`, `markdownify`
- `requirements.txt` gerado
- Smoke test: **OK**

## Estrutura criada
- `inputs/docs_raw/`
- `inputs/sources/`
- `artifacts/checklists/`
- `artifacts/schema/`
- `artifacts/datasets/`
- `artifacts/reports/`
- `artifacts/ui/`
- `scripts/`
- `logs/`

## Baseline técnico materializado
- `artifacts/checklists/checklist_v1.yaml`
- `artifacts/schema/schema_v1.json`
- `scripts/rules_engine.py`
- `scripts/generate_dataset.py`
- `scripts/validate_dataset.py`

## Observações
- `.venv` já existia parcialmente; foi reutilizada com sucesso.
- Próxima fase: ingestão dos insumos e mapeamento normativo (Camadas 1 e 2).
