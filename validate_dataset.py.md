\#\!/usr/bin/env python3  
\# \-\*- coding: utf-8 \-\*-  
"""  
validate\_dataset.py  
Valida JSONL contra JSON Schema \+ gera estatísticas \+ sanity checks para o dataset SISREG Oftalmologia (V1).

Requisitos:  
  pip install jsonschema

Uso:  
  python validate\_dataset.py \--jsonl dataset\_v1.jsonl \--schema schema\_v1.json  
  python validate\_dataset.py \--jsonl dataset\_v1.jsonl \--schema schema\_v1.json \--report qa\_report.md

Opcional:  
  \--strict          \-\> falha se encontrar qualquer erro (exit code \!= 0\)  
  \--max-errors 50   \-\> limita impressão de erros

Saídas:  
  \- imprime resumo no console  
  \- opcionalmente gera relatório em Markdown (qa\_report.md)  
"""

from \_\_future\_\_ import annotations

import argparse  
import json  
import re  
from collections import Counter, defaultdict  
from dataclasses import dataclass  
from typing import Any, Dict, List, Optional, Tuple

from jsonschema import Draft202012Validator

\# \----------------------------  
\# IO Helpers  
\# \----------------------------

def read\_jsonl(path: str) \-\> List\[Dict\[str, Any\]\]:  
    rows: List\[Dict\[str, Any\]\] \= \[\]  
    with open(path, "r", encoding="utf-8") as f:  
        for ln, line in enumerate(f, start=1):  
            line \= line.strip()  
            if not line:  
                continue  
            try:  
                rows.append(json.loads(line))  
            except json.JSONDecodeError as e:  
                raise SystemExit(f"JSON decode error at line {ln}: {e}")  
    return rows

def read\_json(path: str) \-\> Dict\[str, Any\]:  
    with open(path, "r", encoding="utf-8") as f:  
        return json.load(f)

def write\_text(path: str, content: str) \-\> None:  
    with open(path, "w", encoding="utf-8") as f:  
        f.write(content)

\# \----------------------------  
\# Validation  
\# \----------------------------

@dataclass  
class ValidationErrorItem:  
    index: int  
    id: str  
    message: str  
    path: str

def validate\_rows(rows: List\[Dict\[str, Any\]\], schema: Dict\[str, Any\]) \-\> List\[ValidationErrorItem\]:  
    validator \= Draft202012Validator(schema)  
    errors: List\[ValidationErrorItem\] \= \[\]

    for i, row in enumerate(rows):  
        rid \= str(row.get("id", f"row\_{i}"))  
        for err in sorted(validator.iter\_errors(row), key=lambda e: e.path):  
            path \= "/".join(\[str(p) for p in err.path\]) if err.path else ""  
            errors.append(ValidationErrorItem(index=i, id=rid, message=err.message, path=path))

    return errors

\# \----------------------------  
\# Sanity checks (heuristics)  
\# \----------------------------

VA\_SNELLEN\_RE \= re.compile(r"(?i)\\b(\\d{1,2})\\s\*/\\s\*(\\d{2,3})\\b")  
VA\_DECIMAL\_RE \= re.compile(r"(?i)\\b0\[,\\.\]\\d+\\b")  
PIO\_RE \= re.compile(r"(?i)\\bPIO\\b.\*?(\\d{1,2})\\s\*mmhg\\b|\\bpress\[aã\]o\\b.\*?(\\d{1,2})\\s\*mmhg\\b")  
TIME\_RE \= re.compile(r"(?i)\\bh\[aá\]\\s\*\\d+\\s\*(dias?|semanas?|mes(es)?|anos?)\\b|\\bin\[ií\]cio\\s\*(s\[úu\]bito|agudo)\\b")

def text\_has\_va(text: str) \-\> bool:  
    return bool(VA\_SNELLEN\_RE.search(text) or VA\_DECIMAL\_RE.search(text))

def text\_has\_pio(text: str) \-\> bool:  
    return bool(PIO\_RE.search(text))

def text\_has\_time(text: str) \-\> bool:  
    return bool(TIME\_RE.search(text))

def extracted\_has\_va(extracted: Dict\[str, Any\]) \-\> bool:  
    av \= extracted.get("acuidade\_visual", {})  
    if not isinstance(av, dict):  
        return False  
    return bool(av.get("od") or av.get("oe"))

def extracted\_has\_pio(extracted: Dict\[str, Any\]) \-\> bool:  
    p \= extracted.get("pio\_mmHg", {})  
    if not isinstance(p, dict):  
        return False  
    return (p.get("od") is not None) or (p.get("oe") is not None)

def sanity\_checks(rows: List\[Dict\[str, Any\]\]) \-\> Dict\[str, Any\]:  
    """  
    Heurísticas para achar coisas suspeitas no dataset:  
      \- labels/regulatory\_action contradizendo missing\_fields  
      \- completeness ratio fora do esperado  
      \- texto menciona glaucoma/DM mas missing\_fields não inclui gatilhos esperados  
      \- extracted parece vazio demais vs texto  
    """  
    out: Dict\[str, Any\] \= {}  
    contradictions: List\[str\] \= \[\]  
    weird\_scores: List\[str\] \= \[\]  
    trigger\_mismatches: List\[str\] \= \[\]  
    extracted\_mismatches: List\[str\] \= \[\]

    \# stats counters  
    action\_counts \= Counter()  
    queue\_counts \= Counter()  
    missing\_counts \= Counter()  
    ratio\_bins \= Counter()

    for row in rows:  
        rid \= str(row.get("id", ""))  
        queue \= row.get("targets", {}).get("target\_queue", "UNKNOWN")  
        queue\_counts\[queue\] \+= 1

        action \= row.get("labels", {}).get("regulatory\_action", "UNKNOWN")  
        action\_counts\[action\] \+= 1

        missing \= row.get("labels", {}).get("missing\_fields", \[\])  
        if isinstance(missing, list):  
            for m in missing:  
                missing\_counts\[str(m)\] \+= 1

        comp \= row.get("labels", {}).get("completeness", {})  
        ratio \= None  
        if isinstance(comp, dict):  
            ratio \= comp.get("ratio", None)  
        if isinstance(ratio, (int, float)):  
            \# binning  
            if ratio \>= 0.9:  
                ratio\_bins\["0.9-1.0"\] \+= 1  
            elif ratio \>= 0.7:  
                ratio\_bins\["0.7-0.9"\] \+= 1  
            elif ratio \>= 0.5:  
                ratio\_bins\["0.5-0.7"\] \+= 1  
            elif ratio \>= 0.3:  
                ratio\_bins\["0.3-0.5"\] \+= 1  
            else:  
                ratio\_bins\["0.0-0.3"\] \+= 1

        \# 1\) Contradição básica: APROVAR com missing\_fields \!= \[\]  
        if action \== "APROVAR" and isinstance(missing, list) and len(missing) \> 0:  
            contradictions.append(f"{rid}: APROVAR mas missing\_fields={missing}")

        \# 2\) Contradição básica: DEVOLVER\_PENDENCIA com missing\_fields vazio  
        if action \== "DEVOLVER\_PENDENCIA" and isinstance(missing, list) and len(missing) \== 0:  
            contradictions.append(f"{rid}: DEVOLVER\_PENDENCIA mas missing\_fields=\[\]")

        \# 3\) Completeness fora do range  
        if ratio is not None and (ratio \< 0 or ratio \> 1):  
            weird\_scores.append(f"{rid}: ratio fora do range: {ratio}")

        \# 4\) Triggers esperados (heurístico a partir do texto)  
        text \= row.get("input", {}).get("texto\_solicitacao", "") or ""  
        text\_l \= text.lower()  
        \# Glaucoma \-\> espera PIO em missing se não houver PIO no texto  
        if "glaucoma" in text\_l or "pio" in text\_l or "pressão" in text\_l:  
            if not text\_has\_pio(text) and isinstance(missing, list) and "pio\_mmHg" not in \[str(x) for x in missing\]:  
                trigger\_mismatches.append(f"{rid}: menciona glaucoma/pressão mas missing\_fields não inclui pio\_mmHg")

        \# DM/HAS \-\> espera fundoscopia em missing se não houver fundoscopia no texto  
        if ("diabetes" in text\_l or "dm" in text\_l or "hipert" in text\_l or "has" in text\_l):  
            if ("fundoscopia" not in text\_l and "fundo de olho" not in text\_l and "mapeamento" not in text\_l):  
                if isinstance(missing, list) and "fundoscopia" not in \[str(x) for x in missing\]:  
                    trigger\_mismatches.append(f"{rid}: menciona DM/HAS mas missing\_fields não inclui fundoscopia")

        \# Pediatria: \<3 anos e sem reflexo vermelho  
        if ("meses" in text\_l or "1 ano" in text\_l or "2 anos" in text\_l) and ("reflexo vermelho" not in text\_l and "teste do olhinho" not in text\_l):  
            \# Só alertar se a fila é PEDIATRIA  
            if queue \== "PEDIATRIA" and isinstance(missing, list) and "teste\_olhinho\_reflexo\_vermelho" not in \[str(x) for x in missing\]:  
                trigger\_mismatches.append(f"{rid}: PEDIATRIA \<3 anos sem teste do olhinho, mas missing\_fields não inclui teste\_olhinho\_reflexo\_vermelho")

        \# 5\) extracted vs texto (se texto tem VA/PIO/tempo mas extracted está vazio)  
        extracted \= row.get("extracted", {}) if isinstance(row.get("extracted"), dict) else {}  
        if text\_has\_va(text) and not extracted\_has\_va(extracted):  
            extracted\_mismatches.append(f"{rid}: texto tem AV mas extracted.acuidade\_visual vazio")  
        if text\_has\_pio(text) and not extracted\_has\_pio(extracted):  
            extracted\_mismatches.append(f"{rid}: texto tem PIO mas extracted.pio\_mmHg vazio")  
        if text\_has\_time(text):  
            ev \= extracted.get("tempo\_evolucao", None)  
            if not ev:  
                extracted\_mismatches.append(f"{rid}: texto tem tempo mas extracted.tempo\_evolucao vazio")

    out\["action\_counts"\] \= dict(action\_counts)  
    out\["queue\_counts"\] \= dict(queue\_counts)  
    out\["missing\_field\_counts\_top20"\] \= dict(missing\_counts.most\_common(20))  
    out\["ratio\_bins"\] \= dict(ratio\_bins)

    out\["contradictions\_count"\] \= len(contradictions)  
    out\["contradictions\_samples"\] \= contradictions\[:25\]

    out\["weird\_scores\_count"\] \= len(weird\_scores)  
    out\["weird\_scores\_samples"\] \= weird\_scores\[:25\]

    out\["trigger\_mismatches\_count"\] \= len(trigger\_mismatches)  
    out\["trigger\_mismatches\_samples"\] \= trigger\_mismatches\[:25\]

    out\["extracted\_mismatches\_count"\] \= len(extracted\_mismatches)  
    out\["extracted\_mismatches\_samples"\] \= extracted\_mismatches\[:25\]

    return out

\# \----------------------------  
\# Markdown report  
\# \----------------------------

def make\_report(  
    jsonl\_path: str,  
    schema\_path: str,  
    n\_rows: int,  
    schema\_errors: List\[ValidationErrorItem\],  
    sanity: Dict\[str, Any\]  
) \-\> str:  
    lines: List\[str\] \= \[\]  
    lines.append("\# QA Report — Dataset SISREG Oftalmologia (V1)\\n")  
    lines.append(f"- JSONL: \`{jsonl\_path}\`")  
    lines.append(f"- Schema: \`{schema\_path}\`")  
    lines.append(f"- Rows: \*\*{n\_rows}\*\*\\n")

    lines.append("\#\# 1\) JSON Schema Validation\\n")  
    if not schema\_errors:  
        lines.append("- ✅ Sem erros de schema.\\n")  
    else:  
        lines.append(f"- ❌ Erros de schema: \*\*{len(schema\_errors)}\*\*\\n")  
        lines.append("\#\#\# Amostras (até 20)\\n")  
        for e in schema\_errors\[:20\]:  
            lines.append(f"- \`{e.id}\` path=\`{e.path}\` → {e.message}")

    lines.append("\\n\#\# 2\) Distribuições\\n")  
    lines.append("\#\#\# Ações regulatórias\\n")  
    for k, v in sanity.get("action\_counts", {}).items():  
        lines.append(f"- {k}: {v}")  
    lines.append("\\n\#\#\# Filas\\n")  
    for k, v in sanity.get("queue\_counts", {}).items():  
        lines.append(f"- {k}: {v}")

    lines.append("\\n\#\#\# Score de completude (bins)\\n")  
    for k, v in sanity.get("ratio\_bins", {}).items():  
        lines.append(f"- {k}: {v}")

    lines.append("\\n\#\#\# Missing fields (Top 20)\\n")  
    for k, v in sanity.get("missing\_field\_counts\_top20", {}).items():  
        lines.append(f"- {k}: {v}")

    lines.append("\\n\#\# 3\) Sanity Checks\\n")  
    lines.append(f"- Contradições (action vs missing\_fields): \*\*{sanity.get('contradictions\_count', 0)}\*\*")  
    lines.append(f"- Scores fora do range: \*\*{sanity.get('weird\_scores\_count', 0)}\*\*")  
    lines.append(f"- Mismatch de triggers: \*\*{sanity.get('trigger\_mismatches\_count', 0)}\*\*")  
    lines.append(f"- Mismatch texto vs extracted: \*\*{sanity.get('extracted\_mismatches\_count', 0)}\*\*\\n")

    def add\_samples(title: str, key: str):  
        samples \= sanity.get(key, \[\])  
        lines.append(f"\#\#\# {title}\\n")  
        if not samples:  
            lines.append("- (nenhum)\\n")  
        else:  
            for s in samples\[:25\]:  
                lines.append(f"- {s}")  
            lines.append("")

    add\_samples("Contradições (amostras)", "contradictions\_samples")  
    add\_samples("Mismatch de triggers (amostras)", "trigger\_mismatches\_samples")  
    add\_samples("Mismatch texto vs extracted (amostras)", "extracted\_mismatches\_samples")

    return "\\n".join(lines).strip() \+ "\\n"

\# \----------------------------  
\# CLI  
\# \----------------------------

def main():  
    ap \= argparse.ArgumentParser(description="Validate \+ QA stats for SISREG Ophthalmology dataset JSONL")  
    ap.add\_argument("--jsonl", required=True, help="Path to dataset JSONL")  
    ap.add\_argument("--schema", required=True, help="Path to schema\_v1.json")  
    ap.add\_argument("--report", default=None, help="Optional markdown report output path")  
    ap.add\_argument("--strict", action="store\_true", help="Exit non-zero if any error/mismatch found")  
    ap.add\_argument("--max-errors", type=int, default=50, help="Max schema errors to print")  
    args \= ap.parse\_args()

    rows \= read\_jsonl(args.jsonl)  
    schema \= read\_json(args.schema)

    schema\_errors \= validate\_rows(rows, schema)  
    sanity \= sanity\_checks(rows)

    \# Console summary  
    print("=== DATASET QA SUMMARY \===")  
    print(f"Rows: {len(rows)}")  
    print(f"Schema errors: {len(schema\_errors)}")  
    if schema\_errors:  
        print("Schema error samples:")  
        for e in schema\_errors\[: args.max\_errors\]:  
            print(f"- {e.id} path='{e.path}' :: {e.message}")

    print("\\nAction counts:", sanity.get("action\_counts", {}))  
    print("Queue counts:", sanity.get("queue\_counts", {}))  
    print("Ratio bins:", sanity.get("ratio\_bins", {}))  
    print("Top missing fields:", sanity.get("missing\_field\_counts\_top20", {}))

    print("\\nSanity:")  
    print("  contradictions\_count:", sanity.get("contradictions\_count", 0))  
    print("  trigger\_mismatches\_count:", sanity.get("trigger\_mismatches\_count", 0))  
    print("  extracted\_mismatches\_count:", sanity.get("extracted\_mismatches\_count", 0))  
    print("  weird\_scores\_count:", sanity.get("weird\_scores\_count", 0))

    if args.report:  
        md \= make\_report(  
            jsonl\_path=args.jsonl,  
            schema\_path=args.schema,  
            n\_rows=len(rows),  
            schema\_errors=schema\_errors,  
            sanity=sanity  
        )  
        write\_text(args.report, md)  
        print(f"\\nOK: wrote report \-\> {args.report}")

    \# Strict mode: fail if anything suspicious  
    strict\_fail \= False  
    if schema\_errors:  
        strict\_fail \= True  
    \# In strict mode, treat sanity mismatches as failures too  
    if args.strict:  
        if sanity.get("contradictions\_count", 0\) \> 0:  
            strict\_fail \= True  
        if sanity.get("weird\_scores\_count", 0\) \> 0:  
            strict\_fail \= True  
        if sanity.get("trigger\_mismatches\_count", 0\) \> 0:  
            strict\_fail \= True  
        \# extracted mismatches are more "soft"; still fail in strict  
        if sanity.get("extracted\_mismatches\_count", 0\) \> 0:  
            strict\_fail \= True

    if strict\_fail:  
        raise SystemExit(1)

if \_\_name\_\_ \== "\_\_main\_\_":  
    main()

### 

### **Como usar (sequência recomendada)**

pip install pyyaml jsonschema  
python generate\_dataset.py \--yaml checklist\_v1.yaml \--out dataset\_v1.jsonl \--n 300 \--seed 42  
python validate\_dataset.py \--jsonl dataset\_v1.jsonl \--schema schema\_v1.json \--report qa\_report.md

Se o validate\_dataset.py apontar muitos “mismatch texto vs extracted”, isso é esperado no seu gerador V1 (porque extracted é heurístico). A gente pode subir o nível do gerador para preencher extracted mais fielmente (ou então aceitar que o extracted final virá do MedGemma no pipeline real, e o dataset serve mais para “labels \+ gold”).

