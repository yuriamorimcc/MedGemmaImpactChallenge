\#\!/usr/bin/env python3  
\# \-\*- coding: utf-8 \-\*-  
"""  
rules\_engine.py  
SISREG Oftalmologia (MVP) — Motor de regras determinísticas \+ score de completude (não probabilidade)

Uso rápido:  
  python rules\_engine.py \--yaml checklist\_v1.yaml \--text "Paciente 72a..." \--queue CATARATA

Avaliar JSONL:  
  python rules\_engine.py \--yaml checklist\_v1.yaml \--jsonl dataset\_v1.jsonl \--out dataset\_v1\_labeled.jsonl

Dependências:  
  pip install pyyaml  
"""

from \_\_future\_\_ import annotations

import argparse  
import json  
import re  
from dataclasses import dataclass  
from typing import Any, Dict, List, Optional, Tuple

import yaml

\# \----------------------------  
\# Config & Safe access helpers  
\# \----------------------------

def load\_yaml(path: str) \-\> Dict\[str, Any\]:  
    with open(path, "r", encoding="utf-8") as f:  
        return yaml.safe\_load(f)

def \_lower(s: str) \-\> str:  
    return (s or "").lower()

def contains\_any\_token(text: str, tokens: List\[str\]) \-\> bool:  
    t \= \_lower(text)  
    return any(\_lower(tok) in t for tok in tokens if tok)

def regex\_any(text: str, patterns: List\[str\]) \-\> bool:  
    for p in patterns:  
        if re.search(p, text):  
            return True  
    return False

def get\_detection(cfg: Dict\[str, Any\]) \-\> Dict\[str, Any\]:  
    return cfg.get("detection", {})

def get\_queue\_required(cfg: Dict\[str, Any\], queue: str) \-\> List\[str\]:  
    q \= cfg.get("queues", {}).get(queue, {})  
    return list(q.get("required\_fields", \[\]))

def get\_min\_chars(cfg: Dict\[str, Any\]) \-\> int:  
    \# assumes first universal item is min\_length, as in our yaml  
    items \= cfg.get("checklist\_universal", \[\])  
    for it in items:  
        if it.get("id") \== "min\_length":  
            return int(it.get("rule", {}).get("value", 20))  
    return 20

\# \-------------------------  
\# Pattern/token detectors  
\# \-------------------------

def detect\_age\_months(text: str) \-\> Optional\[int\]:  
    """  
    MVP heuristic:  
      \- "2 anos" \-\> 24  
      \- "18 meses" \-\> 18  
    Returns months or None if no age found.  
    """  
    m \= re.search(r"(?i)\\b(\\d+)\\s\*anos?\\b", text)  
    if m:  
        try:  
            return int(m.group(1)) \* 12  
        except ValueError:  
            return None  
    m \= re.search(r"(?i)\\b(\\d+)\\s\*mes(es)?\\b", text)  
    if m:  
        try:  
            return int(m.group(1))  
        except ValueError:  
            return None  
    return None

def has\_visual\_acuity(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    pats \= \[\]  
    pats \+= det.get("visual\_acuity\_patterns", {}).get("snellen", \[\]) or \[\]  
    pats \+= det.get("visual\_acuity\_patterns", {}).get("decimal", \[\]) or \[\]  
    return regex\_any(text, pats)

def has\_time(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    pats \= det.get("time\_patterns", \[\]) or \[\]  
    return regex\_any(text, pats)

def has\_laterality(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    lat \= det.get("laterality", {}).get("tokens", {}) or {}  
    return (  
        contains\_any\_token(text, lat.get("od", \[\]) or \[\]) or  
        contains\_any\_token(text, lat.get("oe", \[\]) or \[\]) or  
        contains\_any\_token(text, lat.get("ao", \[\]) or \[\])  
    )

def has\_pio(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    pats \= det.get("pio\_patterns", \[\]) or \[\]  
    return regex\_any(text, pats)

def has\_fundoscopy(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    toks \= det.get("fundoscopy\_tokens", \[\]) or \[\]  
    return contains\_any\_token(text, toks)

def has\_red\_reflex(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    toks \= det.get("red\_reflex\_tokens", \[\]) or \[\]  
    return contains\_any\_token(text, toks)

def should\_require\_pio(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    toks \= det.get("glaucoma\_tokens", \[\]) or \[\]  
    return contains\_any\_token(text, toks)

def should\_require\_fundoscopy(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    det \= get\_detection(cfg)  
    dm \= det.get("dm\_tokens", \[\]) or \[\]  
    has \= det.get("has\_tokens", \[\]) or \[\]  
    return contains\_any\_token(text, dm) or contains\_any\_token(text, has)

def should\_require\_red\_reflex(text: str) \-\> bool:  
    age\_m \= detect\_age\_months(text)  
    return (age\_m is not None and age\_m \< 36\)

\# \-------------------------  
\# Field presence evaluators  
\# \-------------------------

def \_safe\_get(d: Dict\[str, Any\], path: List\[str\], default=None):  
    cur: Any \= d  
    for p in path:  
        if not isinstance(cur, dict) or p not in cur:  
            return default  
        cur \= cur\[p\]  
    return cur

def field\_present(field\_key: str, text: str, extracted: Dict\[str, Any\], cfg: Dict\[str, Any\]) \-\> bool:  
    """  
    Determines if a required field is present.  
    Uses extracted when possible; falls back to text heuristics.  
    """  
    t \= text or ""

    if field\_key \== "visual\_acuity":  
        av \= extracted.get("acuidade\_visual", {}) if isinstance(extracted, dict) else {}  
        return bool(av.get("od") or av.get("oe") or has\_visual\_acuity(t, cfg))

    if field\_key \== "laterality":  
        lat \= extracted.get("lateralidade") if isinstance(extracted, dict) else None  
        return bool(lat in \["OD", "OE", "AO"\] or has\_laterality(t, cfg))

    if field\_key \== "evolution\_time":  
        ev \= extracted.get("tempo\_evolucao") if isinstance(extracted, dict) else None  
        return bool(ev or has\_time(t, cfg))

    if field\_key \== "pio\_mmHg":  
        p \= extracted.get("pio\_mmHg", {}) if isinstance(extracted, dict) else {}  
        od \= p.get("od") if isinstance(p, dict) else None  
        oe \= p.get("oe") if isinstance(p, dict) else None  
        return bool(od is not None or oe is not None or has\_pio(t, cfg))

    if field\_key in ("fundoscopy\_findings", "fundoscopy\_disc\_findings"):  
        f \= extracted.get("fundoscopia", {}) if isinstance(extracted, dict) else {}  
        mencao \= f.get("mencao") if isinstance(f, dict) else None  
        ach \= f.get("achados", \[\]) if isinstance(f, dict) else \[\]  
        return bool(mencao is True or (isinstance(ach, list) and len(ach) \> 0\) or has\_fundoscopy(t, cfg))

    if field\_key \== "diabetes\_status":  
        d \= extracted.get("diabetes\_status", {}) if isinstance(extracted, dict) else {}  
        mencao \= d.get("mencao") if isinstance(d, dict) else None  
        det \= get\_detection(cfg)  
        return bool(mencao is True or contains\_any\_token(t, det.get("dm\_tokens", \[\]) or \[\]))

    if field\_key \== "current\_therapy":  
        \# MVP: token heuristic  
        return contains\_any\_token(  
            t,  
            \["colírio", "colirio", "latanoprosta", "timolol", "brimonidina", "dorzolamida", "bimatoprosta", "travoprosta"\]  
        )

    if field\_key \== "refraction\_mentioned":  
        v \= extracted.get("refracao\_mencao") if isinstance(extracted, dict) else None  
        return bool(v is True or contains\_any\_token(t, \["refração", "refracao", "óculos", "oculos", "grau"\]))

    if field\_key \== "refractoriness\_no\_improvement":  
        v \= extracted.get("refratariedade\_nao\_melhora\_com\_oculos") if isinstance(extracted, dict) else None  
        return bool(v is True or contains\_any\_token(t, \["não melhora", "nao melhora", "sem melhora", "refratário", "refratario"\]))

    if field\_key \== "functional\_impact":  
        imp \= extracted.get("impacto\_funcional") if isinstance(extracted, dict) else None  
        if isinstance(imp, list) and len(imp) \> 0:  
            return True  
        return contains\_any\_token(t, \["dificuldade", "ler", "dirigir", "trabalhar", "quedas", "reconhecer", "avds", "atividades"\])

    if field\_key \== "metamorphopsia\_or\_equivalent":  
        v \= extracted.get("metamorfopsia") if isinstance(extracted, dict) else None  
        det \= get\_detection(cfg)  
        return bool(v is True or contains\_any\_token(t, det.get("metamorphopsia\_tokens", \[\]) or \[\]))

    if field\_key \== "red\_reflex\_test":  
        rr \= extracted.get("teste\_olhinho\_reflexo\_vermelho") if isinstance(extracted, dict) else None  
        return bool(rr in \["alterado", "ausente", "duvidoso", "normal"\] or has\_red\_reflex(t, cfg))

    return False

\# \-------------------------  
\# Core evaluation  
\# \-------------------------

@dataclass  
class EvalResult:  
    rules\_eval: Dict\[str, Any\]  
    labels: Dict\[str, Any\]  
    feedback: List\[str\]

def evaluate\_request(  
    text: str,  
    target\_queue: str,  
    extracted: Optional\[Dict\[str, Any\]\],  
    cfg: Dict\[str, Any\],  
) \-\> EvalResult:  
    text \= text or ""  
    extracted \= extracted or {}

    min\_chars \= get\_min\_chars(cfg)  
    min\_len\_ok \= len(text.strip()) \>= min\_chars

    \# Universal checks (from text; extraction only helps some downstream fields)  
    av\_ok \= has\_visual\_acuity(text, cfg)  
    lat\_ok \= has\_laterality(text, cfg)  
    time\_ok \= has\_time(text, cfg)

    \# Conditional triggers (from text, MVP)  
    requires\_pio \= should\_require\_pio(text, cfg)  
    has\_pio\_ok \= has\_pio(text, cfg) if requires\_pio else False

    requires\_fund \= should\_require\_fundoscopy(text, cfg)  
    has\_fund\_ok \= has\_fundoscopy(text, cfg) if requires\_fund else False

    requires\_rr \= should\_require\_red\_reflex(text)  
    has\_rr\_ok \= has\_red\_reflex(text, cfg) if requires\_rr else False

    rules\_eval \= {  
        "min\_length\_ok": bool(min\_len\_ok),  
        "has\_av": bool(av\_ok),  
        "has\_lateralidade": bool(lat\_ok),  
        "has\_tempo": bool(time\_ok),  
        "requires\_pio": bool(requires\_pio),  
        "has\_pio": bool(has\_pio\_ok),  
        "requires\_fundoscopia": bool(requires\_fund),  
        "has\_fundoscopia": bool(has\_fund\_ok),  
        "requires\_teste\_olhinho": bool(requires\_rr),  
        "has\_teste\_olhinho": bool(has\_rr\_ok),  
    }

    missing\_fields: List\[str\] \= \[\]  
    if not min\_len\_ok:  
        missing\_fields.append("min\_length")  
    if not av\_ok:  
        missing\_fields.append("acuidade\_visual")  
    if not lat\_ok:  
        missing\_fields.append("lateralidade")  
    if not time\_ok:  
        missing\_fields.append("tempo\_evolucao")  
    if requires\_pio and not has\_pio\_ok:  
        missing\_fields.append("pio\_mmHg")  
    if requires\_fund and not has\_fund\_ok:  
        missing\_fields.append("fundoscopia")  
    if requires\_rr and not has\_rr\_ok:  
        missing\_fields.append("teste\_olhinho\_reflexo\_vermelho")

    \# Queue required fields (uses extracted if present)  
    queue\_required \= get\_queue\_required(cfg, target\_queue) if target\_queue else \[\]  
    queue\_missing: List\[str\] \= \[\]  
    for req in queue\_required:  
        if not field\_present(req, text, extracted, cfg):  
            queue\_missing.append(req)

    \# Merge missing without dup  
    for m in queue\_missing:  
        if m not in missing\_fields:  
            missing\_fields.append(m)

    \# Completeness: universal(4) \+ queue\_required \+ triggered conditionals  
    required\_total \= 4 \+ len(queue\_required)  
    if requires\_pio:  
        required\_total \+= 1  
    if requires\_fund:  
        required\_total \+= 1  
    if requires\_rr:  
        required\_total \+= 1

    present \= max(0, required\_total \- len(set(missing\_fields)))  
    ratio \= 0.0 if required\_total \== 0 else round(present / required\_total, 3\)

    completeness \= {"present": present, "required": required\_total, "ratio": ratio}

    \# Deterministic action  
    regulatory\_action \= "APROVAR" if len(missing\_fields) \== 0 else "DEVOLVER\_PENDENCIA"  
    devolucao\_reason \= ""  
    if regulatory\_action \== "DEVOLVER\_PENDENCIA":  
        devolucao\_reason \= f"Informações clínicas incompletas: faltam {', '.join(missing\_fields)}."

    \# Feedback bullets (UI)  
    feedback: List\[str\] \= \[\]  
    if regulatory\_action \== "APROVAR":  
        feedback.append("OK: Solicitação completa conforme checklist (completude normativa).")  
        feedback.append(f"Completude: {present}/{required\_total} ({int(ratio\*100)}%).")  
    else:  
        top \= missing\_fields\[:5\]  
        feedback.append("Pendência: completar campos obrigatórios antes de submeter.")  
        feedback.append(f"Completude: {present}/{required\_total} ({int(ratio\*100)}%).")  
        feedback.append("Faltando: " \+ ", ".join(top) \+ ("..." if len(missing\_fields) \> 5 else ""))

    labels \= {  
        "missing\_fields": missing\_fields,  
        "completeness": completeness,  
        "regulatory\_action": regulatory\_action,  
        "devolucao\_motivo\_texto": devolucao\_reason,  
    }

    return EvalResult(rules\_eval=rules\_eval, labels=labels, feedback=feedback)

\# \-------------------------  
\# I/O helpers (JSONL)  
\# \-------------------------

def read\_jsonl(path: str) \-\> List\[Dict\[str, Any\]\]:  
    rows \= \[\]  
    with open(path, "r", encoding="utf-8") as f:  
        for line in f:  
            line \= line.strip()  
            if not line:  
                continue  
            rows.append(json.loads(line))  
    return rows

def write\_jsonl(path: str, rows: List\[Dict\[str, Any\]\]) \-\> None:  
    with open(path, "w", encoding="utf-8") as f:  
        for r in rows:  
            f.write(json.dumps(r, ensure\_ascii=False) \+ "\\n")

def label\_row(row: Dict\[str, Any\], cfg: Dict\[str, Any\]) \-\> Dict\[str, Any\]:  
    text \= \_safe\_get(row, \["input", "texto\_solicitacao"\], "")  
    queue \= \_safe\_get(row, \["targets", "target\_queue"\], None)  
    extracted \= row.get("extracted") if isinstance(row.get("extracted"), dict) else {}

    if not queue:  
        \# fallback: keep existing, but mark as pending with reason  
        queue \= "CATARATA"

    res \= evaluate\_request(text=text, target\_queue=queue, extracted=extracted, cfg=cfg)

    row\["rules\_eval"\] \= res.rules\_eval  
    row.setdefault("labels", {})  
    row\["labels"\].update(res.labels)

    \# keep gold if present; else write feedback in a neutral place  
    row\["gold\_feedback\_to\_requester"\] \= res.feedback  
    return row

\# \-------------------------  
\# CLI  
\# \-------------------------

def main():  
    ap \= argparse.ArgumentParser(description="SISREG Ophthalmology Rules Engine (MVP)")  
    ap.add\_argument("--yaml", required=True, help="Path to checklist\_v1.yaml")  
    ap.add\_argument("--text", default=None, help="Single text to evaluate")  
    ap.add\_argument("--queue", default=None, help="Queue: CATARATA|GLAUCOMA|RETINA\_DM|DMRI|PEDIATRIA")  
    ap.add\_argument("--extracted", default=None, help="Optional extracted JSON (string) for single eval")  
    ap.add\_argument("--jsonl", default=None, help="Path to JSONL file to label")  
    ap.add\_argument("--out", default=None, help="Output JSONL path (required if \--jsonl)")  
    args \= ap.parse\_args()

    cfg \= load\_yaml(args.yaml)

    if args.text is not None:  
        queue \= args.queue or "CATARATA"  
        extracted \= {}  
        if args.extracted:  
            try:  
                extracted \= json.loads(args.extracted)  
            except Exception:  
                extracted \= {}  
        res \= evaluate\_request(args.text, queue, extracted, cfg)  
        print(json.dumps({  
            "queue": queue,  
            "rules\_eval": res.rules\_eval,  
            "labels": res.labels,  
            "feedback": res.feedback  
        }, ensure\_ascii=False, indent=2))  
        return

    if args.jsonl:  
        if not args.out:  
            raise SystemExit("ERROR: \--out is required when using \--jsonl")  
        rows \= read\_jsonl(args.jsonl)  
        out\_rows \= \[label\_row(r, cfg) for r in rows\]  
        write\_jsonl(args.out, out\_rows)  
        print(f"OK: labeled {len(out\_rows)} rows \-\> {args.out}")  
        return

    raise SystemExit("ERROR: Provide either \--text or \--jsonl")

if \_\_name\_\_ \== "\_\_main\_\_":  
    main()

