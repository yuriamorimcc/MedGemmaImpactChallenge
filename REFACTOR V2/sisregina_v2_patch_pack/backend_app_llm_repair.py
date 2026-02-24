from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional, Tuple, List

CANON_KEYS = [
    "queue",
    "diagnosis_hypothesis",
    "laterality",
    "visual_acuity",
    "time_of_evolution",
    "justification",
    "exams",
    "red_flags",
]

QUEUE_ALIASES = {
    "CATARATA": "CATARATA",
    "CATARACT": "CATARATA",
    "GLAUCOMA": "GLAUCOMA",
    "RETINA_DM": "RETINA_DM",
    "RETINA DM": "RETINA_DM",
    "RETINOPATIA DIABÉTICA": "RETINA_DM",
    "RETINOPATIA DIABETICA": "RETINA_DM",
    "DMRI": "DMRI",
    "AMD": "DMRI",
    "PEDIATRIA": "PEDIATRIA",
    "PEDIATRIC": "PEDIATRIA",
    "OUTRA": "OUTRA",
    "OTHER": "OUTRA",
}

LATERALITY_ALIASES = {
    "OD": "OD",
    "RE": "OD",
    "RIGHT": "OD",
    "DIREITO": "OD",
    "OLHO DIREITO": "OD",
    "OE": "OE",
    "LE": "OE",
    "LEFT": "OE",
    "ESQUERDO": "OE",
    "OLHO ESQUERDO": "OE",
    "AO": "AO",
    "OU": "AO",
    "BILATERAL": "AO",
    "AMBOS": "AO",
    "BOTH": "AO",
}

MISSING_SENTINELS = {
    "", "n/a", "na", "none", "null", "nil",
    "não especificado", "nao especificado", "não informado", "nao informado",
    "not specified", "not provided", "unknown", "unspecified",
}

KEY_MAP = {
    "queue": "queue",
    "fila": "queue",
    "specialty_queue": "queue",

    "diagnosis_hypothesis": "diagnosis_hypothesis",
    "hypothesis": "diagnosis_hypothesis",
    "hipotese": "diagnosis_hypothesis",
    "hipótese": "diagnosis_hypothesis",
    "diagnostico": "diagnosis_hypothesis",
    "diagnóstico": "diagnosis_hypothesis",

    "laterality": "laterality",
    "lateralidade": "laterality",
    "lado": "laterality",

    "visual_acuity": "visual_acuity",
    "visual acuity": "visual_acuity",
    "acuidade_visual": "visual_acuity",
    "acuidade visual": "visual_acuity",
    "av": "visual_acuity",

    "time_of_evolution": "time_of_evolution",
    "time of evolution": "time_of_evolution",
    "tempo_evolucao": "time_of_evolution",
    "tempo de evolucao": "time_of_evolution",
    "tempo de evolução": "time_of_evolution",
    "duration": "time_of_evolution",

    "justification": "justification",
    "justificativa": "justification",
    "motivo": "justification",
    "rationale": "justification",

    "exams": "exams",
    "exames": "exams",
    "tests": "exams",

    "red_flags": "red_flags",
    "red flags": "red_flags",
    "sinais de alarme": "red_flags",
    "alertas": "red_flags",
}

def _extract_first_json_object(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Return (obj, parse_mode). parse_mode: strict|extracted_json_block|unrecoverable|json_not_object"""
    if text is None:
        return None, "unrecoverable"

    s = str(text).strip()
    try:
        obj = json.loads(s)
        if isinstance(obj, dict):
            return obj, "strict"
        return None, "json_not_object"
    except Exception:
        pass

    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if not m:
        return None, "unrecoverable"

    candidate = m.group(0)
    try:
        obj = json.loads(candidate)
        if isinstance(obj, dict):
            return obj, "extracted_json_block"
        return None, "json_not_object"
    except Exception:
        return None, "unrecoverable"

def _norm_str(v: Any) -> Optional[str]:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return str(v)
    if not isinstance(v, str):
        return None
    s = v.strip()
    if s.lower() in MISSING_SENTINELS:
        return None
    return s

def _norm_queue(v: Any) -> str:
    s = _norm_str(v)
    if not s:
        return "OUTRA"
    s2 = s.strip().upper().replace("-", " ").replace("_", " ").strip()
    if s2 in QUEUE_ALIASES:
        return QUEUE_ALIASES[s2]
    if "GLAU" in s2:
        return "GLAUCOMA"
    if "CATAR" in s2:
        return "CATARATA"
    if "RETIN" in s2 and ("DIAB" in s2 or "DM" in s2):
        return "RETINA_DM"
    if "DMRI" in s2 or "AMD" in s2:
        return "DMRI"
    if "PED" in s2:
        return "PEDIATRIA"
    return "OUTRA"

def _norm_laterality(v: Any) -> Optional[str]:
    s = _norm_str(v)
    if not s:
        return None
    s2 = s.strip().upper()
    s2 = s2.replace(".", "").replace("/", " ").strip()
    if s2 in LATERALITY_ALIASES:
        return LATERALITY_ALIASES[s2]
    if "DIREIT" in s2 or "RIGHT" in s2:
        return "OD"
    if "ESQUERD" in s2 or "LEFT" in s2:
        return "OE"
    if "BILAT" in s2 or "AMBOS" in s2 or "BOTH" in s2:
        return "AO"
    return None

def _norm_list(v: Any) -> List[str]:
    if v is None:
        return []
    if isinstance(v, list):
        out: List[str] = []
        for item in v:
            s = _norm_str(item)
            if s:
                out.append(s)
        return out
    s = _norm_str(v)
    return [s] if s else []

def repair_llm_extraction_with_meta(raw_text: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Returns (extracted, repair_metadata). Never returns non-canon keys in extracted."""
    obj, parse_mode = _extract_first_json_object(raw_text)

    warnings: List[str] = []
    dropped_keys_count = 0
    normalized_fields_count = 0

    if obj is None:
        extracted = {
            "queue": "OUTRA",
            "diagnosis_hypothesis": None,
            "laterality": None,
            "visual_acuity": None,
            "time_of_evolution": None,
            "justification": None,
            "exams": [],
            "red_flags": [],
        }
        meta = {
            "parse_mode": parse_mode,
            "dropped_keys_count": 0,
            "normalized_fields_count": 0,
            "warnings": ["UNRECOVERABLE_JSON"],
        }
        return extracted, meta

    normalized: Dict[str, Any] = {}
    for k, v in obj.items():
        if not isinstance(k, str):
            dropped_keys_count += 1
            continue
        key = re.sub(r"\s+", " ", k.strip().lower())
        mapped = KEY_MAP.get(key) or KEY_MAP.get(key.replace(" ", "_"))
        if not mapped:
            dropped_keys_count += 1
            continue
        normalized[mapped] = v

    if dropped_keys_count > 0:
        warnings.append("NON_CANON_KEYS_DROPPED")

    extracted = {
        "queue": _norm_queue(normalized.get("queue")),
        "diagnosis_hypothesis": _norm_str(normalized.get("diagnosis_hypothesis")),
        "laterality": _norm_laterality(normalized.get("laterality")),
        "visual_acuity": _norm_str(normalized.get("visual_acuity")),
        "time_of_evolution": _norm_str(normalized.get("time_of_evolution")),
        "justification": _norm_str(normalized.get("justification")),
        "exams": _norm_list(normalized.get("exams")),
        "red_flags": _norm_list(normalized.get("red_flags")),
    }

    for k in ["diagnosis_hypothesis", "laterality", "visual_acuity", "time_of_evolution", "justification"]:
        if extracted.get(k) is not None:
            normalized_fields_count += 1
    if extracted.get("exams"):
        normalized_fields_count += 1
    if extracted.get("red_flags"):
        normalized_fields_count += 1

    if extracted["queue"] == "OUTRA" and _norm_str(normalized.get("queue")) is None:
        warnings.append("MISSING_QUEUE_DEFAULTED")

    meta = {
        "parse_mode": parse_mode,
        "dropped_keys_count": dropped_keys_count,
        "normalized_fields_count": normalized_fields_count,
        "warnings": warnings,
    }
    return extracted, meta
