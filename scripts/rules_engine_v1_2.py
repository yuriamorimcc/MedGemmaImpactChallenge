#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import yaml


def load_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _lower(s: Optional[str]) -> str:
    return (s or "").lower()


def contains_any_token(text: str, tokens: List[str]) -> bool:
    t = _lower(text)
    return any(_lower(tok) in t for tok in (tokens or []) if tok)


def regex_any(text: str, patterns: List[str]) -> bool:
    return any(re.search(p, text) for p in (patterns or []))


def detect_age(text: str, cfg: Dict[str, Any]) -> bool:
    pats = (cfg.get("detection", {}) or {}).get("age_patterns", []) or []
    return regex_any(text, pats)


def has_visual_acuity(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    det = cfg.get("detection", {}) or {}
    pats = (det.get("visual_acuity_patterns", {}).get("snellen", []) or []) + (det.get("visual_acuity_patterns", {}).get("decimal", []) or [])
    if regex_any(text, pats):
        return True
    av = extracted.get("acuidade_visual", {}) if isinstance(extracted, dict) else {}
    return bool(isinstance(av, dict) and (av.get("od") or av.get("oe")))


def has_time(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    pats = (cfg.get("detection", {}) or {}).get("time_patterns", []) or []
    return bool(regex_any(text, pats) or (extracted or {}).get("tempo_evolucao"))


def has_laterality(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    tokens = (cfg.get("detection", {}) or {}).get("laterality_tokens", []) or []
    lat = (extracted or {}).get("lateralidade")
    return bool(lat in ["OD", "OE", "AO"] or contains_any_token(text, tokens))


def has_pio(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    pats = (cfg.get("detection", {}) or {}).get("pio_patterns", []) or []
    if regex_any(text, pats):
        return True
    p = (extracted or {}).get("pio_mmHg", {})
    return bool(isinstance(p, dict) and (p.get("od") is not None or p.get("oe") is not None))


def has_fundoscopy(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    toks = (cfg.get("detection", {}) or {}).get("fundoscopy_tokens", []) or []
    if contains_any_token(text, toks):
        return True
    f = (extracted or {}).get("fundoscopia", {})
    return bool(isinstance(f, dict) and (f.get("mencao") is True or len(f.get("achados", [])) > 0))


def has_red_reflex(text: str, extracted: Dict[str, Any], cfg: Dict[str, Any]) -> bool:
    toks = (cfg.get("detection", {}) or {}).get("red_reflex_tokens", []) or []
    if contains_any_token(text, toks):
        return True
    rr = (extracted or {}).get("teste_olhinho_reflexo_vermelho")
    return rr in ["alterado", "ausente", "duvidoso", "normal"]


def has_diag_hypothesis(text: str, cfg: Dict[str, Any]) -> bool:
    toks = (cfg.get("detection", {}) or {}).get("diagnostic_hypothesis_tokens", []) or []
    return contains_any_token(text, toks)


def has_justification(text: str) -> bool:
    # usa comprimento mínimo como proxy robusto para campo justificativa
    return len((text or "").strip()) >= 30


def get_required_fields(queue: str, cfg: Dict[str, Any]) -> List[str]:
    base = list(((cfg.get("universal", {}) or {}).get("required_fields", []) or []))
    q = list((((cfg.get("queues", {}) or {}).get(queue, {}) or {}).get("required_fields", []) or []))
    # preserva ordem sem duplicar
    out = []
    for x in base + q:
        if x not in out:
            out.append(x)
    return out


FIELD_CHECKERS = {
    "idade": lambda t, e, c: detect_age(t, c),
    "hipotese_diagnostica": lambda t, e, c: has_diag_hypothesis(t, c),
    "tempo_evolucao": lambda t, e, c: has_time(t, e, c),
    "justificativa": lambda t, e, c: has_justification(t),
    "pio_mmHg": lambda t, e, c: has_pio(t, e, c),
    "acuidade_visual": lambda t, e, c: has_visual_acuity(t, e, c),
    "lateralidade": lambda t, e, c: has_laterality(t, e, c),
    "fundoscopia_descricao": lambda t, e, c: has_fundoscopy(t, e, c),
    "teste_olhinho_reflexo_vermelho": lambda t, e, c: has_red_reflex(t, e, c),
}


@dataclass
class EvalResult:
    rules_eval: Dict[str, Any]
    labels: Dict[str, Any]
    feedback: List[str]


def evaluate_request(*, text: str, target_queue: str, extracted: Optional[Dict[str, Any]], cfg: Dict[str, Any]) -> EvalResult:
    text = text or ""
    extracted = extracted or {}

    required = get_required_fields(target_queue, cfg)
    missing: List[str] = []
    eval_map: Dict[str, Any] = {"queue": target_queue}

    for field in required:
        checker = FIELD_CHECKERS.get(field)
        ok = checker(text, extracted, cfg) if checker else False
        eval_map[f"has_{field}"] = bool(ok)
        if not ok:
            missing.append(field)

    present = max(0, len(required) - len(set(missing)))
    ratio = 0.0 if len(required) == 0 else round(present / len(required), 3)
    action = "APROVAR" if len(missing) == 0 else "DEVOLVER_PENDENCIA"
    reason = "" if action == "APROVAR" else f"Informações clínicas incompletas: faltam {', '.join(missing)}."

    labels = {
        "missing_fields": missing,
        "completeness": {"present": present, "required": len(required), "ratio": ratio},
        "regulatory_action": action,
        "devolucao_motivo_texto": reason,
    }

    feedback = [f"Completude: {present}/{len(required)} ({int(ratio*100)}%)."]
    if action == "APROVAR":
        feedback.insert(0, "OK: Solicitação completa conforme checklist.")
    else:
        feedback.insert(0, "Pendência: completar campos obrigatórios antes de submeter.")

    return EvalResult(rules_eval=eval_map, labels=labels, feedback=feedback)


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaml", required=True)
    ap.add_argument("--text")
    ap.add_argument("--queue", default="CATARATA")
    args = ap.parse_args()

    cfg = load_yaml(args.yaml)
    if args.text:
        res = evaluate_request(text=args.text, target_queue=args.queue, extracted={}, cfg=cfg)
        print(json.dumps({"rules_eval": res.rules_eval, "labels": res.labels, "feedback": res.feedback}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
