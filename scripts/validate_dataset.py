#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_dataset.py

Valida JSONL contra JSON Schema + estatísticas + sanity checks.

Requisitos:
  pip install jsonschema

Uso:
  python validate_dataset.py --jsonl dataset_v1.jsonl --schema schema_v1.json
  python validate_dataset.py --jsonl dataset_v1.jsonl --schema schema_v1.json --report qa_report.md

Saídas:
  - imprime resumo no console
  - opcionalmente gera relatório em Markdown
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List

from jsonschema import Draft202012Validator


# ----------------------------
# IO Helpers
# ----------------------------

def read_jsonl(path: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for ln, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise SystemExit(f"JSON decode error at line {ln}: {e}")
    return rows


def read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_text(path: str, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ----------------------------
# Validation
# ----------------------------

@dataclass
class ValidationErrorItem:
    index: int
    id: str
    message: str
    path: str


def validate_rows(rows: List[Dict[str, Any]], schema: Dict[str, Any]) -> List[ValidationErrorItem]:
    validator = Draft202012Validator(schema)
    errors: List[ValidationErrorItem] = []

    for i, row in enumerate(rows):
        rid = str(row.get("id", f"row_{i}"))
        for err in sorted(validator.iter_errors(row), key=lambda e: list(e.path)):
            path = "/".join([str(p) for p in err.path]) if err.path else ""
            errors.append(ValidationErrorItem(index=i, id=rid, message=err.message, path=path))

    return errors


# ----------------------------
# Sanity checks (heuristics)
# ----------------------------

VA_SNELLEN_RE = re.compile(r"(?i)\b\d{1,2}\s*/\s*\d{2,3}\b")
VA_DECIMAL_RE = re.compile(r"(?i)\b0[\.,]\d+\b")
PIO_RE = re.compile(r"(?i)\bPIO\b[^\d]{0,20}(\d{1,2})\s*mmhg\b|\bpress[ãa]o\b[^\d]{0,20}(\d{1,2})\s*mmhg\b")
TIME_RE = re.compile(r"(?i)\bh[áa]\s*\d+\s*(dias?|semanas?|mes(es)?|anos?)\b|\bin[ií]cio\s*(s[úu]bito|agudo)\b")


def text_has_va(text: str) -> bool:
    return bool(VA_SNELLEN_RE.search(text or "") or VA_DECIMAL_RE.search(text or ""))


def text_has_pio(text: str) -> bool:
    return bool(PIO_RE.search(text or ""))


def text_has_time(text: str) -> bool:
    return bool(TIME_RE.search(text or ""))


def extracted_has_va(extracted: Dict[str, Any]) -> bool:
    av = extracted.get("acuidade_visual", {})
    return isinstance(av, dict) and bool(av.get("od") or av.get("oe"))


def extracted_has_pio(extracted: Dict[str, Any]) -> bool:
    p = extracted.get("pio_mmHg", {})
    return isinstance(p, dict) and ((p.get("od") is not None) or (p.get("oe") is not None))


def sanity_checks(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    contradictions: List[str] = []
    trigger_mismatches: List[str] = []
    extracted_mismatches: List[str] = []

    action_counts = Counter()
    queue_counts = Counter()
    missing_counts = Counter()
    ratio_bins = Counter()

    for row in rows:
        rid = str(row.get("id", ""))
        queue = (row.get("targets") or {}).get("target_queue", "UNKNOWN")
        queue_counts[queue] += 1

        labels = row.get("labels") or {}
        action = labels.get("regulatory_action", "UNKNOWN")
        action_counts[action] += 1

        missing = labels.get("missing_fields", [])
        if isinstance(missing, list):
            for m in missing:
                missing_counts[str(m)] += 1

        comp = labels.get("completeness", {})
        ratio = comp.get("ratio") if isinstance(comp, dict) else None
        if isinstance(ratio, (int, float)):
            if ratio >= 0.9:
                ratio_bins["0.9-1.0"] += 1
            elif ratio >= 0.7:
                ratio_bins["0.7-0.9"] += 1
            elif ratio >= 0.5:
                ratio_bins["0.5-0.7"] += 1
            elif ratio >= 0.3:
                ratio_bins["0.3-0.5"] += 1
            else:
                ratio_bins["0.0-0.3"] += 1

        # contradictions
        if action == "APROVAR" and isinstance(missing, list) and len(missing) > 0:
            contradictions.append(f"{rid}: APROVAR mas missing_fields={missing}")
        if action == "DEVOLVER_PENDENCIA" and isinstance(missing, list) and len(missing) == 0:
            contradictions.append(f"{rid}: DEVOLVER_PENDENCIA mas missing_fields=[]")

        text = ((row.get("input") or {}).get("texto_solicitacao")) or ""
        text_l = text.lower()

        # triggers sanity
        if ("glaucoma" in text_l or "pressão" in text_l or "pio" in text_l) and (not text_has_pio(text)):
            if isinstance(missing, list) and "pio_mmHg" not in [str(x) for x in missing]:
                trigger_mismatches.append(f"{rid}: menciona glaucoma/pressão mas missing_fields não inclui pio_mmHg")

        if ("diabetes" in text_l or " dm" in text_l or "diab" in text_l or "hipert" in text_l or "has" in text_l):
            if ("fundoscopia" not in text_l and "fundo de olho" not in text_l and "mapeamento" not in text_l):
                if isinstance(missing, list) and "fundoscopia" not in [str(x) for x in missing]:
                    trigger_mismatches.append(f"{rid}: menciona DM/HAS mas missing_fields não inclui fundoscopia")

        extracted = row.get("extracted") if isinstance(row.get("extracted"), dict) else {}
        if text_has_va(text) and not extracted_has_va(extracted):
            extracted_mismatches.append(f"{rid}: texto tem AV mas extracted.acuidade_visual vazio")
        if text_has_pio(text) and not extracted_has_pio(extracted):
            extracted_mismatches.append(f"{rid}: texto tem PIO mas extracted.pio_mmHg vazio")
        if text_has_time(text) and not extracted.get("tempo_evolucao"):
            extracted_mismatches.append(f"{rid}: texto tem tempo mas extracted.tempo_evolucao vazio")

    return {
        "action_counts": dict(action_counts),
        "queue_counts": dict(queue_counts),
        "missing_field_counts_top20": dict(missing_counts.most_common(20)),
        "ratio_bins": dict(ratio_bins),
        "contradictions_count": len(contradictions),
        "contradictions_samples": contradictions[:25],
        "trigger_mismatches_count": len(trigger_mismatches),
        "trigger_mismatches_samples": trigger_mismatches[:25],
        "extracted_mismatches_count": len(extracted_mismatches),
        "extracted_mismatches_samples": extracted_mismatches[:25],
    }


# ----------------------------
# Markdown report
# ----------------------------

def make_report(
    *,
    jsonl_path: str,
    schema_path: str,
    n_rows: int,
    schema_errors: List[ValidationErrorItem],
    sanity: Dict[str, Any],
) -> str:
    lines: List[str] = []
    lines.append("# QA Report — Dataset SISREG Oftalmologia (V1)\n")
    lines.append(f"- JSONL: `{jsonl_path}`")
    lines.append(f"- Schema: `{schema_path}`")
    lines.append(f"- Rows: **{n_rows}**\n")

    lines.append("## 1) JSON Schema Validation\n")
    if not schema_errors:
        lines.append("- ✅ Sem erros de schema.\n")
    else:
        lines.append(f"- ❌ Erros de schema: **{len(schema_errors)}**\n")
        lines.append("### Amostras (até 20)\n")
        for e in schema_errors[:20]:
            lines.append(f"- `{e.id}` path=`{e.path}` → {e.message}")

    lines.append("\n## 2) Distribuições\n")
    lines.append("### Ações regulatórias\n")
    for k, v in (sanity.get("action_counts") or {}).items():
        lines.append(f"- {k}: {v}")

    lines.append("\n### Filas\n")
    for k, v in (sanity.get("queue_counts") or {}).items():
        lines.append(f"- {k}: {v}")

    lines.append("\n### Score de completude (bins)\n")
    for k, v in (sanity.get("ratio_bins") or {}).items():
        lines.append(f"- {k}: {v}")

    lines.append("\n### Missing fields (Top 20)\n")
    for k, v in (sanity.get("missing_field_counts_top20") or {}).items():
        lines.append(f"- {k}: {v}")

    lines.append("\n## 3) Sanity Checks\n")
    lines.append(f"- Contradições (action vs missing_fields): **{sanity.get('contradictions_count', 0)}**")
    lines.append(f"- Mismatch de triggers: **{sanity.get('trigger_mismatches_count', 0)}**")
    lines.append(f"- Mismatch texto vs extracted: **{sanity.get('extracted_mismatches_count', 0)}**\n")

    def add_samples(title: str, key: str) -> None:
        samples = sanity.get(key) or []
        lines.append(f"### {title}\n")
        if not samples:
            lines.append("- (nenhum)\n")
            return
        for s in samples[:25]:
            lines.append(f"- {s}")
        lines.append("")

    add_samples("Contradições (amostras)", "contradictions_samples")
    add_samples("Mismatch de triggers (amostras)", "trigger_mismatches_samples")
    add_samples("Mismatch texto vs extracted (amostras)", "extracted_mismatches_samples")

    return "\n".join(lines).strip() + "\n"


# ----------------------------
# CLI
# ----------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Validate + QA stats for SISREG Ophthalmology dataset JSONL")
    ap.add_argument("--jsonl", required=True, help="Path to dataset JSONL")
    ap.add_argument("--schema", required=True, help="Path to schema_v1.json")
    ap.add_argument("--report", default=None, help="Optional markdown report output path")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any error/mismatch found")
    ap.add_argument("--max-errors", type=int, default=50, help="Max schema errors to print")
    args = ap.parse_args()

    rows = read_jsonl(args.jsonl)
    schema = read_json(args.schema)

    schema_errors = validate_rows(rows, schema)
    sanity = sanity_checks(rows)

    print("=== DATASET QA SUMMARY ===")
    print(f"Rows: {len(rows)}")
    print(f"Schema errors: {len(schema_errors)}")
    if schema_errors:
        print("Schema error samples:")
        for e in schema_errors[: args.max_errors]:
            print(f"- {e.id} path='{e.path}' :: {e.message}")

    print("\nAction counts:", sanity.get("action_counts", {}))
    print("Queue counts:", sanity.get("queue_counts", {}))
    print("Ratio bins:", sanity.get("ratio_bins", {}))
    print("Top missing fields:", sanity.get("missing_field_counts_top20", {}))

    print("\nSanity:")
    print("  contradictions_count:", sanity.get("contradictions_count", 0))
    print("  trigger_mismatches_count:", sanity.get("trigger_mismatches_count", 0))
    print("  extracted_mismatches_count:", sanity.get("extracted_mismatches_count", 0))

    if args.report:
        md = make_report(
            jsonl_path=args.jsonl,
            schema_path=args.schema,
            n_rows=len(rows),
            schema_errors=schema_errors,
            sanity=sanity,
        )
        write_text(args.report, md)
        print(f"\nOK: wrote report -> {args.report}")

    strict_fail = False
    if schema_errors:
        strict_fail = True
    if args.strict:
        if sanity.get("contradictions_count", 0) > 0:
            strict_fail = True
        if sanity.get("trigger_mismatches_count", 0) > 0:
            strict_fail = True
        if sanity.get("extracted_mismatches_count", 0) > 0:
            strict_fail = True

    if strict_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
