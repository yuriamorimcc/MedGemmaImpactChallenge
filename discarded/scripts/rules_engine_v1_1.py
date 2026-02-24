#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rules_engine.py
SISREG Oftalmologia (MVP) — Motor de regras determinísticas + score de completude (não probabilidade)

- Fonte de verdade: checklist determinístico.
- Dataset: labels.* são gerados determinísticamente por este motor.
- Runtime demo: este motor calcula output na hora.

Uso rápido:
  python rules_engine.py --yaml checklist_v1.yaml --text "Paciente 72a..." --queue CATARATA

Rotular um JSONL (recalcular labels/rules_eval):
  python rules_engine.py --yaml checklist_v1.yaml --jsonl dataset.jsonl --out dataset_labeled.jsonl

Dependências:
  pip install pyyaml
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import yaml


# ----------------------------
# Config helpers
# ----------------------------

def load_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _lower(s: Optional[str]) -> str:
    return (s or "").lower()


def contains_any_token(text: str, tokens: List[str]) -> bool:
    t = _lower(text)
    return any(_lower(tok) in t for tok in (tokens or []) if tok)


def regex_any(text: str, patterns: List[str]) -> bool:
    for p in patterns or []:
        if re.search(p, text):
            return True
    return False


def get_detection(cfg: Dict[str, Any]) -> Dict[str, Any]:
    return cfg.get("detection", {}) or {}


def get_queue_required(cfg: Dict[str, Any], queue: str) -> List[str]:
    return list((cfg.get("queues", {}) or {}).get(queue, {}).get("required_fields", []) or [])


def get_min_chars(cfg: Dict[str, Any]) -> int:
    for it in (cfg.get("checklist_universal", []) or []):
        if it.get("id") == "min_length":
            return int((it.get("rule", {}) or {}).get("value", 20))
    return 20


# -------------------------
# Detectors
# -------------------------

def detect_age_months(text: str) -> Optional[int]:
    """MVP heuristic: "2 anos" -> 24; "18 meses" -> 18."""
    m = re.search(r"(?i)\b(\d+)\s*anos?\b", text)
    if m:
        try:
            return int(m.group(1)) * 12
        except ValueError:
            return None
    m = re.search(r"(?i)\b(\d+)\s*mes(es)?\b", text)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    return None


def has_visual_acuity(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    pats = []
    pats += det.get("visual_acuity_patterns", {}).get("snellen", []) or []
    pats += det.get("visual_acuity_patterns", {}).get("decimal", []) or []
    return regex_any(text, pats)


def has_time(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return regex_any(text, det.get("time_patterns", []) or [])


def has_laterality(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    lat = (det.get("laterality", {}) or {}).get("tokens", {}) or {}
    return (
        contains_any_token(text, lat.get("od", []) or [])
        or contains_any_token(text, lat.get("oe", []) or [])
        or contains_any_token(text, lat.get("ao", []) or [])
    )


def has_pio(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return regex_any(text, det.get("pio_patterns", []) or [])


def has_fundoscopy(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return contains_any_token(text, det.get("fundoscopy_tokens", []) or [])


def has_red_reflex(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return contains_any_token(text, det.get("red_reflex_tokens", []) or [])


def should_require_pio(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return contains_any_token(text, det.get("glaucoma_tokens", []) or [])


def should_require_fundoscopy(text: str, cfg: Dict[str, Any]) -> bool:
    det = get_detection(cfg)
    return contains_any_token(text, det.get("dm_tokens", []) or []) or contains_any_token(text, det.get("has_tokens", []) or [])


def should_require_red_reflex(text: str) -> bool:
    age_m = detect_age_months(text)
    return (age_m is not None) and (age_m < 36)


# -------------------------
# Field presence (queue requirements)
# -------------------------

def field_present(field_key: str, text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    t = text or ""
    extracted = extracted or {}

    if field_key == "visual_acuity":
        av = extracted.get("acuidade_visual", {}) if isinstance(extracted, dict) else {}
        return bool((av.get("od") if isinstance(av, dict) else None) or (av.get("oe") if isinstance(av, dict) else None) or has_visual_acuity(t, cfg))

    if field_key == "laterality":
        lat = extracted.get("lateralidade") if isinstance(extracted, dict) else None
        return bool(lat in ["OD", "OE", "AO"] or has_laterality(t, cfg))

    if field_key == "evolution_time":
        ev = extracted.get("tempo_evolucao") if isinstance(extracted, dict) else None
        return bool(ev or has_time(t, cfg))

    if field_key == "pio_mmHg":
        p = extracted.get("pio_mmHg", {}) if isinstance(extracted, dict) else {}
        od = p.get("od") if isinstance(p, dict) else None
        oe = p.get("oe") if isinstance(p, dict) else None
        return bool(od is not None or oe is not None or has_pio(t, cfg))

    if field_key in ("fundoscopy_findings", "fundoscopy_disc_findings"):
        f = extracted.get("fundoscopia", {}) if isinstance(extracted, dict) else {}
        mencao = f.get("mencao") if isinstance(f, dict) else None
        ach = f.get("achados", []) if isinstance(f, dict) else []
        return bool(mencao is True or (isinstance(ach, list) and len(ach) > 0) or has_fundoscopy(t, cfg))

    if field_key == "diabetes_status":
        d = extracted.get("diabetes_status", {}) if isinstance(extracted, dict) else {}
        mencao = d.get("mencao") if isinstance(d, dict) else None
        det = get_detection(cfg)
        return bool(mencao is True or contains_any_token(t, det.get("dm_tokens", []) or []))

    if field_key == "current_therapy":
        return contains_any_token(
            t,
            [
                "colírio",
                "colirio",
                "latanoprosta",
                "timolol",
                "brimonidina",
                "dorzolamida",
                "bimatoprosta",
                "travoprosta",
            ],
        )

    if field_key == "refraction_mentioned":
        v = extracted.get("refracao_mencao") if isinstance(extracted, dict) else None
        return bool(v is True or contains_any_token(t, ["refração", "refracao", "óculos", "oculos", "grau"]))

    if field_key == "refractoriness_no_improvement":
        v = extracted.get("refratariedade_nao_melhora_com_oculos") if isinstance(extracted, dict) else None
        return bool(v is True or contains_any_token(t, ["não melhora", "nao melhora", "sem melhora", "refratário", "refratario"]))

    if field_key == "functional_impact":
        imp = extracted.get("impacto_funcional") if isinstance(extracted, dict) else None
        if isinstance(imp, list) and len(imp) > 0:
            return True
        return contains_any_token(t, ["dificuldade", "ler", "dirigir", "trabalhar", "quedas", "reconhecer", "atividades", "avds"])

    if field_key == "metamorphopsia_or_equivalent":
        v = extracted.get("metamorfopsia") if isinstance(extracted, dict) else None
        det = get_detection(cfg)
        return bool(v is True or contains_any_token(t, det.get("metamorphopsia_tokens", []) or []))

    if field_key == "red_reflex_test":
        rr = extracted.get("teste_olhinho_reflexo_vermelho") if isinstance(extracted, dict) else None
        return bool(rr in ["alterado", "ausente", "duvidoso", "normal"] or has_red_reflex(t, cfg))

    return False


# -------------------------
# Core evaluation
# -------------------------

@dataclass
class EvalResult:
    rules_eval: Dict[str, Any]
    labels: Dict[str, Any]
    feedback: List[str]


def evaluate_request(
    *,
    text: str,
    target_queue: str,
    extracted: Optional[Dict[str, Any]],
    cfg: Dict[str, Any],
) -> EvalResult:
    text = text or ""
    extracted = extracted or {}

    min_chars = get_min_chars(cfg)
    min_length_ok = len(text.strip()) >= min_chars

    # Universal checks
    has_av = has_visual_acuity(text, cfg)
    has_lat = has_laterality(text, cfg)
    has_tempo = has_time(text, cfg)

    # Conditional triggers
    requires_pio = should_require_pio(text, cfg)
    has_pio_val = has_pio(text, cfg) if requires_pio else False

    requires_fund = should_require_fundoscopy(text, cfg)
    has_fund_val = has_fundoscopy(text, cfg) if requires_fund else False

    requires_rr = should_require_red_reflex(text)
    has_rr_val = has_red_reflex(text, cfg) if requires_rr else False

    rules_eval = {
        "min_length_ok": bool(min_length_ok),
        "has_av": bool(has_av),
        "has_lateralidade": bool(has_lat),
        "has_tempo": bool(has_tempo),
        "requires_pio": bool(requires_pio),
        "has_pio": bool(has_pio_val),
        "requires_fundoscopia": bool(requires_fund),
        "has_fundoscopia": bool(has_fund_val),
        "requires_teste_olhinho": bool(requires_rr),
        "has_teste_olhinho": bool(has_rr_val),
    }

    missing_fields: List[str] = []
    if not min_length_ok:
        missing_fields.append("min_length")
    if not has_av:
        missing_fields.append("acuidade_visual")
    if not has_lat:
        missing_fields.append("lateralidade")
    if not has_tempo:
        missing_fields.append("tempo_evolucao")
    if requires_pio and not has_pio_val:
        missing_fields.append("pio_mmHg")
    if requires_fund and not has_fund_val:
        missing_fields.append("fundoscopia")
    if requires_rr and not has_rr_val:
        missing_fields.append("teste_olhinho_reflexo_vermelho")

    # Queue required fields (uses extracted and/or text heuristics)
    # Map queue keys to canonical names to avoid double counting in completeness.
    canonical_map = {
        "visual_acuity": "acuidade_visual",
        "laterality": "lateralidade",
        "evolution_time": "tempo_evolucao",
        "pio_mmHg": "pio_mmHg",
        "fundoscopy_findings": "fundoscopia",
        "fundoscopy_disc_findings": "fundoscopia",
        "red_reflex_test": "teste_olhinho_reflexo_vermelho",
        "refraction_mentioned": "refraction_mentioned",
        "refractoriness_no_improvement": "refractoriness_no_improvement",
        "functional_impact": "functional_impact",
        "current_therapy": "current_therapy",
        "diabetes_status": "diabetes_status",
        "metamorphopsia_or_equivalent": "metamorphopsia_or_equivalent",
    }

    queue_required = get_queue_required(cfg, target_queue) if target_queue else []
    required_keys = {"min_length", "acuidade_visual", "lateralidade", "tempo_evolucao"}

    for req in queue_required:
        canon = canonical_map.get(req, req)
        required_keys.add(canon)
        if not field_present(req, text, extracted, cfg) and canon not in missing_fields:
            missing_fields.append(canon)

    if requires_pio:
        required_keys.add("pio_mmHg")
    if requires_fund:
        required_keys.add("fundoscopia")
    if requires_rr:
        required_keys.add("teste_olhinho_reflexo_vermelho")

    required_total = len(required_keys)
    missing_unique = set(missing_fields)
    present = max(0, required_total - len(missing_unique))
    ratio = 0.0 if required_total == 0 else round(present / required_total, 3)

    completeness = {"present": present, "required": required_total, "ratio": ratio}

    regulatory_action = "APROVAR" if len(missing_fields) == 0 else "DEVOLVER_PENDENCIA"
    devolucao_motivo_texto = "" if regulatory_action == "APROVAR" else (
        "Informações clínicas incompletas: faltam " + ", ".join(missing_fields) + "."
    )

    feedback: List[str] = []
    if regulatory_action == "APROVAR":
        feedback.append("OK: Solicitação completa conforme checklist (completude normativa).")
        feedback.append(f"Completude: {present}/{required_total} ({int(ratio * 100)}%).")
    else:
        top = missing_fields[:5]
        feedback.append("Pendência: completar campos obrigatórios antes de submeter.")
        feedback.append(f"Completude: {present}/{required_total} ({int(ratio * 100)}%).")
        feedback.append("Faltando: " + ", ".join(top) + ("..." if len(missing_fields) > 5 else ""))

    labels = {
        "missing_fields": missing_fields,
        "completeness": completeness,
        "regulatory_action": regulatory_action,
        "devolucao_motivo_texto": devolucao_motivo_texto,
    }

    return EvalResult(rules_eval=rules_eval, labels=labels, feedback=feedback)


# -------------------------
# JSONL helpers
# -------------------------

def read_jsonl(path: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: str, rows: List[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def label_row(row: Dict[str, Any], cfg: Dict[str, Any]) -> Dict[str, Any]:
    text = ((row.get("input") or {}).get("texto_solicitacao")) or ""
    queue = ((row.get("targets") or {}).get("target_queue")) or "CATARATA"
    extracted = row.get("extracted") if isinstance(row.get("extracted"), dict) else {}

    res = evaluate_request(text=text, target_queue=queue, extracted=extracted, cfg=cfg)
    row["rules_eval"] = res.rules_eval
    row.setdefault("labels", {})
    row["labels"].update(res.labels)
    row["gold_feedback_to_requester"] = res.feedback
    return row


# -------------------------
# CLI
# -------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="SISREG Ophthalmology Rules Engine (MVP)")
    ap.add_argument("--yaml", required=True, help="Path to checklist_v1.yaml")
    ap.add_argument("--text", default=None, help="Single text to evaluate")
    ap.add_argument("--queue", default=None, help="Queue: CATARATA|GLAUCOMA|RETINA_DM|DMRI|PEDIATRIA")
    ap.add_argument("--extracted", default=None, help="Optional extracted JSON (string) for single eval")
    ap.add_argument("--jsonl", default=None, help="Path to JSONL file to label")
    ap.add_argument("--out", default=None, help="Output JSONL path (required if --jsonl)")
    args = ap.parse_args()

    cfg = load_yaml(args.yaml)

    if args.text is not None:
        queue = args.queue or "CATARATA"
        extracted = {}
        if args.extracted:
            try:
                extracted = json.loads(args.extracted)
            except Exception:
                extracted = {}
        res = evaluate_request(text=args.text, target_queue=queue, extracted=extracted, cfg=cfg)
        print(
            json.dumps(
                {"queue": queue, "rules_eval": res.rules_eval, "labels": res.labels, "feedback": res.feedback},
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    if args.jsonl:
        if not args.out:
            raise SystemExit("ERROR: --out is required when using --jsonl")
        rows = read_jsonl(args.jsonl)
        out_rows = [label_row(r, cfg) for r in rows]
        write_jsonl(args.out, out_rows)
        print(f"OK: labeled {len(out_rows)} rows -> {args.out}")
        return

    raise SystemExit("ERROR: Provide either --text or --jsonl")


if __name__ == "__main__":
    main()
