# SISREGINA V2 Patch Pack (LLM + repair_metadata minimal)

This pack assumes your repo structure:

- Endpoints: `backend/app/main.py` call into `backend/app/engine.py`
- Checklist: `artifacts/checklists/checklist_v1.2.yaml`
- Rewrite currently template-based.

## Files

1) `backend_app_llm_repair.py`
- Copy to: `backend/app/llm_repair.py`
- Provides: `repair_llm_extraction_with_meta(raw_text) -> (extracted, repair_metadata)`

2) `backend_app_llm_client_stub.py`
- Copy to: `backend/app/llm_client.py`
- Provides stubs:
  - `llm_extract(text, queue) -> (raw_llm_text, meta)`
  - `llm_rewrite(text, queue, missing_fields) -> (rewritten_text, meta)`
- Replace internals later with the real MedGemma runtime.

3) `V2_llm_integration.patch`
- Contextual unified diff illustrating minimal insertions into `backend/app/engine.py`.
- Apply manually if patch does not match your exact file content.

## Minimal steps (Duprat)

A) Add two new modules:
- `backend/app/llm_repair.py`
- `backend/app/llm_client.py`

B) Edit `backend/app/engine.py`:
- Add imports:
  - `import time`
  - `from backend.app.llm_repair import repair_llm_extraction_with_meta`
  - `from backend.app.llm_client import llm_extract, llm_rewrite`

- In `analyze_text`, compute and *include in result payload*:
  - `llm_extracted`
  - `repair_metadata`
  - `llm_runtime_metadata` (optional)

- In `rewrite_text`, implement:
  - attempt LLM rewrite
  - fallback to current template
  - return `rewrite_mode_used`, `fallback_reason`, `llm_rewrite_runtime` (optional)

Keep UI stable: extra fields can be ignored.
