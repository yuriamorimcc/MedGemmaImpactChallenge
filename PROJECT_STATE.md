# PROJECT_STATE.md

ACTIVE VERSION
- rules_engine: `scripts/rules_engine_v1_2.py`
- checklist: `artifacts/checklists/checklist_v1.2.yaml`
- dataset_base: `artifacts/datasets/dataset_v1_1.jsonl`
- dataset_edge: `artifacts/datasets/dataset_v1_1_edge.jsonl`

RUN PATTERN
- `python scripts/rules_engine_v1_2.py --yaml artifacts/checklists/checklist_v1.2.yaml --text "..." --queue CATARATA`

LAST_VALIDATION_REPORT
- `artifacts/reports/07_rules_refactor_validation.md`

NOT ACTIVE (moved to discarded)
- `discarded/scripts/`
- `discarded/checklists/`
- `discarded/datasets/`
