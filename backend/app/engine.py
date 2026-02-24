from __future__ import annotations

import os
import re
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple

import httpx
import yaml


@dataclass
class AnalyzeResult:
    queue: str
    regulatory_action: str  # "APROVAR" | "DEVOLVER"
    required_fields: List[str]
    present_fields: List[str]
    missing_fields: List[str]
    completeness: float  # 0..1
    feedback: str


def load_checklist(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _regex_any(text: str, patterns: List[str]) -> bool:
    for p in patterns:
        if re.search(p, text or ""):
            return True
    return False


def _contains_any(text: str, tokens: List[str]) -> bool:
    t = (text or "").lower()
    return any((tok or "").lower() in t for tok in tokens)


def _is_present(field_id: str, text: str, cfg: Dict[str, Any]) -> bool:
    det = cfg.get("detection", {})

    if field_id == "idade":
        return _regex_any(text, det.get("age_patterns", []) or [])

    if field_id == "hipotese_diagnostica":
        return _contains_any(text, det.get("diagnostic_hypothesis_tokens", []) or [])

    if field_id == "tempo_evolucao":
        return _regex_any(text, det.get("time_patterns", []) or [])

    if field_id == "justificativa":
        # MVP heuristic: some causal connector + reasonable length
        t = (text or "").lower()
        has_connector = any(k in t for k in ["devido", "pois", "por ", "porque", "justific"])
        return has_connector and len(t.strip()) >= 80

    if field_id == "pio_mmHg":
        return _regex_any(text, det.get("pio_patterns", []) or [])

    if field_id == "acuidade_visual":
        vap = det.get("visual_acuity_patterns", {}) or {}
        pats = (vap.get("snellen", []) or []) + (vap.get("decimal", []) or [])
        return _regex_any(text, pats)

    if field_id == "lateralidade":
        return _contains_any(text, det.get("laterality_tokens", []) or [])

    if field_id == "fundoscopia_descricao":
        return _contains_any(text, det.get("fundoscopy_tokens", []) or [])

    if field_id == "teste_olhinho_reflexo_vermelho":
        return _contains_any(text, det.get("red_reflex_tokens", []) or [])

    # Unknown field id: treat as absent (conservative)
    return False


def analyze_text(*, text: str, queue: str, checklist_path: str | Path) -> AnalyzeResult:
    cfg = load_checklist(checklist_path)

    q = (queue or "").strip().upper()
    universal_required = (cfg.get("universal", {}) or {}).get("required_fields", []) or []
    queue_required = (cfg.get("queues", {}) or {}).get(q, {}).get("required_fields", []) or []

    required_fields = list(dict.fromkeys([*universal_required, *queue_required]))

    present_fields: List[str] = []
    missing_fields: List[str] = []
    for fid in required_fields:
        if _is_present(fid, text, cfg):
            present_fields.append(fid)
        else:
            missing_fields.append(fid)

    completeness = (len(present_fields) / len(required_fields)) if required_fields else 0.0

    regulatory_action = "APROVAR" if not missing_fields else "DEVOLVER"

    if regulatory_action == "APROVAR":
        feedback = "Solicitação completa para a fila informada (MVP determinístico)."
    else:
        feedback = "Faltam itens obrigatórios do checklist: " + ", ".join(missing_fields)

    return AnalyzeResult(
        queue=q,
        regulatory_action=regulatory_action,
        required_fields=required_fields,
        present_fields=present_fields,
        missing_fields=missing_fields,
        completeness=round(completeness, 4),
        feedback=feedback,
    )


def _template_rewrite(text: str, missing_fields: List[str]) -> str:
    suggestions: Dict[str, str] = {
        "idade": "Idade: <preencher>",
        "hipotese_diagnostica": "Hipótese diagnóstica: <preencher>",
        "tempo_evolucao": "Tempo de evolução: <preencher> (ex.: 2 meses)",
        "justificativa": "Justificativa: <explicar motivo + impacto funcional>",
        "pio_mmHg": "PIO (mmHg): <preencher>",
        "acuidade_visual": "Acuidade visual: <preencher> (ex.: 20/60 ou 0,3)",
        "lateralidade": "Lateralidade: OD/OE/AO",
        "fundoscopia_descricao": "Fundoscopia: <descrição>",
        "teste_olhinho_reflexo_vermelho": "Teste do olhinho / reflexo vermelho: <normal/alterado>",
    }
    missing_lines = [suggestions.get(fid, f"{fid}: <preencher>") for fid in missing_fields]

    return (
        text.strip()
        + "\n\n---\n"
        + "COMPLEMENTO (campos obrigatórios):\n"
        + "\n".join(f"- {line}" for line in missing_lines)
    ).strip()


def _build_rewrite_prompt(*, queue: str, text: str, missing_fields: List[str]) -> str:
    missing = ", ".join(missing_fields) if missing_fields else "none"
    return (
        "You are a clinical assistant helping improve referral justification text for specialist triage.\n\n"
        "Rules:\n"
        "- Do NOT invent clinical facts.\n"
        "- Do NOT create values not present.\n"
        "- If information is missing, leave placeholders in brackets.\n"
        "- Keep tone clinical and concise.\n"
        "- Maintain responsibility with clinician.\n"
        "- Output only improved justification text.\n\n"
        f"Queue: {queue}\n\n"
        "Original text:\n"
        f"{text.strip()}\n\n"
        "Missing required fields:\n"
        f"{missing}\n\n"
        "Rewrite the justification so it becomes clearer, structured, and aligned with triage requirements without inventing data."
    )


def _is_non_textual_garbage(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True

    if re.fullmatch(r"[\W_]+", stripped):
        return True

    alnum = sum(ch.isalnum() for ch in stripped)
    symbols = sum((not ch.isalnum()) and (not ch.isspace()) for ch in stripped)
    if alnum == 0:
        return True
    if symbols > alnum * 3:
        return True
    return False


def _repair_and_validate_rewrite(raw_output: Any) -> Tuple[str | None, str | None]:
    try:
        if not isinstance(raw_output, str):
            return None, "invalid_non_textual_output"

        text = raw_output.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text).strip()

        if not text:
            return None, "invalid_empty_output"

        if any(ord(ch) < 32 and ch not in ("\n", "\t") for ch in text):
            return None, "invalid_unsafe_output"

        if _is_non_textual_garbage(text):
            return None, "invalid_non_textual_output"

        return text, None
    except Exception:
        return None, "invalid_repair_failed"


def _ollama_rewrite(*, queue: str, text: str, missing_fields: List[str], timeout_s: float) -> Tuple[str | None, str | None]:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "medgemma-1_5-4b-it")
    prompt = _build_rewrite_prompt(queue=queue, text=text, missing_fields=missing_fields)

    try:
        with httpx.Client(timeout=timeout_s) as client:
            resp = client.post(
                f"{base_url}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
            )
            resp.raise_for_status()
            payload = resp.json()
    except httpx.TimeoutException:
        return None, "timeout"
    except Exception:
        return None, "runtime_error"

    raw_output = payload.get("response")
    rewritten, invalid_reason = _repair_and_validate_rewrite(raw_output)
    if invalid_reason:
        return None, invalid_reason
    return rewritten, None


def rewrite_text(*, text: str, queue: str, checklist_path: str | Path) -> Dict[str, Any]:
    """Rewrite with Turbo-on LLM and deterministic fallback template."""

    analysis = analyze_text(text=text, queue=queue, checklist_path=checklist_path)
    q = (queue or "").strip().upper()
    request_id = uuid.uuid4().hex[:12]
    started = time.perf_counter()

    if analysis.regulatory_action == "APROVAR":
        rewritten_text, fallback_reason = _ollama_rewrite(
            queue=q,
            text=text,
            missing_fields=[],
            timeout_s=float(os.getenv("REWRITE_TIMEOUT_SECONDS", "10")),
        )
        llm_used = bool(rewritten_text)
        if not rewritten_text:
            rewritten_text = text.strip()
        return {
            "queue": analysis.queue,
            "regulatory_action": "APROVAR",
            "missing_fields": [],
            "rewritten_text": rewritten_text,
            "notes": "Rewrite generated.",
            "request_id": request_id,
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "llm_used": llm_used,
            "fallback_reason": fallback_reason,
        }

    rewritten, fallback_reason = _ollama_rewrite(
        queue=q,
        text=text,
        missing_fields=analysis.missing_fields,
        timeout_s=float(os.getenv("REWRITE_TIMEOUT_SECONDS", "10")),
    )
    llm_used = bool(rewritten)
    if not rewritten:
        rewritten = _template_rewrite(text, analysis.missing_fields)

    return {
        "queue": analysis.queue,
        "regulatory_action": "DEVOLVER",
        "missing_fields": analysis.missing_fields,
        "rewritten_text": rewritten,
        "notes": "Rewrite generated.",
        "request_id": request_id,
        "latency_ms": int((time.perf_counter() - started) * 1000),
        "llm_used": llm_used,
        "fallback_reason": fallback_reason,
    }
