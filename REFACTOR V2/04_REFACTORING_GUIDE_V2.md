# SISREGINA — Refactoring Guide V2

## Architecture

Frontend → FastAPI → MedGemma (Ollama) → Repair → Rules → UI

## MedGemma Integration

### Extraction
Text → structured JSON

### Rewrite
Generate standardized justification

## Repair Pass
Must run after every LLM call:
- validate JSON
- normalize keys
- enforce schema

## Tunnel
Tunnel exposes FastAPI.
Model stays local.

## Fallback
If LLM fails:
Template rewrite still works.

## Logs
Include:
- request_id
- latency
- fallback reason

## Outcome
Model interprets semantics.
Rules enforce compliance.
