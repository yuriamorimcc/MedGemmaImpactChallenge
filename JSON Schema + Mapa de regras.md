Claro. Abaixo vão **(1) um JSON Schema V1** para validar cada linha do seu JSONL e **(2) um “mapa de regras” em pseudo-código (estilo Python)** que implementa o checklist universal \+ condicionais \+ required fields por fila, gerando o score “7/10” (e **não** probabilidade).

Nota: mantive o schema **pragmático** (valida estrutura e tipos) e deixei validações “semânticas” (regex de AV/PIO/tempo) para o motor de regras — porque JSON Schema puro fica rapidamente complexo.  
---

## **1\)** 

## **schema\_v1.json**

##  **(JSON Schema para o JSONL)**

{  
  "$schema": "https://json-schema.org/draft/2020-12/schema",  
  "$id": "https://example.org/sisreg-oph-v1.schema.json",  
  "title": "SISREG Ophthalmology Regulation Dataset \- V1",  
  "type": "object",  
  "required": \["id", "locale", "context", "input", "targets", "extracted", "rules\_eval", "labels", "gold"\],  
  "properties": {  
    "id": { "type": "string", "minLength": 3 },  
    "locale": { "type": "string", "enum": \["pt-BR"\] },

    "context": {  
      "type": "object",  
      "required": \["system", "country"\],  
      "properties": {  
        "system": { "type": "string", "enum": \["SISREG"\] },  
        "country": { "type": "string", "enum": \["BR"\] },  
        "municipality\_hint": { "type": "string" },  
        "care\_level": { "type": "string", "enum": \["APS", "AMB", "HOSP", "OUTRO"\] }  
      },  
      "additionalProperties": true  
    },

    "input": {  
      "type": "object",  
      "required": \["texto\_solicitacao"\],  
      "properties": {  
        "texto\_solicitacao": { "type": "string", "minLength": 1 }  
      },  
      "additionalProperties": false  
    },

    "targets": {  
      "type": "object",  
      "required": \["target\_queue"\],  
      "properties": {  
        "target\_queue": {  
          "type": "string",  
          "enum": \["CATARATA", "GLAUCOMA", "RETINA\_DM", "DMRI", "PEDIATRIA"\]  
        },  
        "priority\_hint": { "type": "string", "enum": \["rotina", "preferencial", "urgente"\] }  
      },  
      "additionalProperties": true  
    },

    "extracted": {  
      "type": "object",  
      "required": \["lateralidade", "tempo\_evolucao", "acuidade\_visual", "pio\_mmHg", "fundoscopia", "diabetes\_status", "teste\_olhinho\_reflexo\_vermelho"\],  
      "properties": {  
        "lateralidade": { "type": \["string", "null"\], "enum": \["OD", "OE", "AO", null\] },  
        "tempo\_evolucao": { "type": \["string", "null"\] },

        "acuidade\_visual": {  
          "type": "object",  
          "required": \["od", "oe", "tipo", "com\_correcao"\],  
          "properties": {  
            "od": { "type": \["string", "null"\] },  
            "oe": { "type": \["string", "null"\] },  
            "tipo": { "type": \["string", "null"\], "enum": \["snellen", "decimal", "outro", null\] },  
            "com\_correcao": { "type": \["boolean", "null"\] }  
          },  
          "additionalProperties": true  
        },

        "refracao\_mencao": { "type": \["boolean", "null"\] },  
        "refratariedade\_nao\_melhora\_com\_oculos": { "type": \["boolean", "null"\] },  
        "impacto\_funcional": {  
          "type": "array",  
          "items": { "type": "string" }  
        },

        "pio\_mmHg": {  
          "type": "object",  
          "required": \["od", "oe"\],  
          "properties": {  
            "od": { "type": \["number", "null"\], "minimum": 0 },  
            "oe": { "type": \["number", "null"\], "minimum": 0 }  
          },  
          "additionalProperties": false  
        },

        "fundoscopia": {  
          "type": "object",  
          "required": \["mencao", "achados"\],  
          "properties": {  
            "mencao": { "type": \["boolean", "null"\] },  
            "achados": {  
              "type": "array",  
              "items": {  
                "type": "string",  
                "enum": \["exsudatos", "hemorragias", "escavacao", "assimetria", "outro"\]  
              }  
            }  
          },  
          "additionalProperties": true  
        },

        "diabetes\_status": {  
          "type": "object",  
          "required": \["mencao", "tempo\_doenca", "hba1c", "insulina"\],  
          "properties": {  
            "mencao": { "type": \["boolean", "null"\] },  
            "tempo\_doenca": { "type": \["string", "null"\] },  
            "hba1c": { "type": \["string", "null"\] },  
            "insulina": { "type": \["boolean", "null"\] }  
          },  
          "additionalProperties": true  
        },

        "metamorfopsia": { "type": \["boolean", "null"\] },  
        "teste\_olhinho\_reflexo\_vermelho": {  
          "type": \["string", "null"\],  
          "enum": \["alterado", "ausente", "duvidoso", "normal", null\]  
        }  
      },  
      "additionalProperties": true  
    },

    "rules\_eval": {  
      "type": "object",  
      "required": \[  
        "min\_length\_ok",  
        "has\_av",  
        "has\_lateralidade",  
        "has\_tempo",  
        "requires\_pio",  
        "has\_pio",  
        "requires\_fundoscopia",  
        "has\_fundoscopia",  
        "requires\_teste\_olhinho",  
        "has\_teste\_olhinho"  
      \],  
      "properties": {  
        "min\_length\_ok": { "type": "boolean" },  
        "has\_av": { "type": "boolean" },  
        "has\_lateralidade": { "type": "boolean" },  
        "has\_tempo": { "type": "boolean" },  
        "requires\_pio": { "type": "boolean" },  
        "has\_pio": { "type": "boolean" },  
        "requires\_fundoscopia": { "type": "boolean" },  
        "has\_fundoscopia": { "type": "boolean" },  
        "requires\_teste\_olhinho": { "type": "boolean" },  
        "has\_teste\_olhinho": { "type": "boolean" }  
      },  
      "additionalProperties": true  
    },

    "labels": {  
      "type": "object",  
      "required": \["missing\_fields", "completeness", "regulatory\_action", "devolucao\_motivo\_texto"\],  
      "properties": {  
        "missing\_fields": {  
          "type": "array",  
          "items": { "type": "string" }  
        },  
        "completeness": {  
          "type": "object",  
          "required": \["present", "required", "ratio"\],  
          "properties": {  
            "present": { "type": "integer", "minimum": 0 },  
            "required": { "type": "integer", "minimum": 0 },  
            "ratio": { "type": "number", "minimum": 0, "maximum": 1 }  
          },  
          "additionalProperties": false  
        },  
        "regulatory\_action": { "type": "string", "enum": \["APROVAR", "DEVOLVER\_PENDENCIA"\] },  
        "devolucao\_motivo\_texto": { "type": "string" }  
      },  
      "additionalProperties": true  
    },

    "gold": {  
      "type": "object",  
      "required": \["rewrite\_justificativa", "feedback\_para\_solicitante"\],  
      "properties": {  
        "rewrite\_justificativa": { "type": "string" },  
        "feedback\_para\_solicitante": {  
          "type": "array",  
          "items": { "type": "string" }  
        }  
      },  
      "additionalProperties": true  
    }  
  },  
  "additionalProperties": true  
}  
---

## **2\) Mapa de regras em pseudo-código (Python)**

Este pseudo-código assume que você já tem:

* yaml\_cfg carregado (do checklist\_v1.yaml)

* uma função extract\_with\_llm(text) que retorna o dicionário extracted no formato do schema

* e opcionalmente regex/token helpers.

Ele produz:

* rules\_eval

* missing\_fields

* completeness\_score (present/required/ratio)

* regulatory\_action e devolucao\_motivo\_texto

* e um feedback\_para\_solicitante com bullets.

import re  
from typing import Dict, Any, List, Tuple, Optional

\# \-------------------------  
\# Helpers (regex / tokens)  
\# \-------------------------

def contains\_any\_token(text: str, tokens: List\[str\]) \-\> bool:  
    t \= text.lower()  
    return any(tok.lower() in t for tok in tokens)

def regex\_any(text: str, patterns: List\[str\]) \-\> bool:  
    return any(re.search(p, text) for p in patterns)

def detect\_age\_months(text: str) \-\> Optional\[int\]:  
    """  
    MVP heuristic:  
    \- "2 anos" \-\> 24  
    \- "18 meses" \-\> 18  
    Returns months or None if no age found.  
    """  
    m \= re.search(r"(?i)\\b(\\d+)\\s\*anos?\\b", text)  
    if m:  
        return int(m.group(1)) \* 12  
    m \= re.search(r"(?i)\\b(\\d+)\\s\*mes(es)?\\b", text)  
    if m:  
        return int(m.group(1))  
    return None

def has\_visual\_acuity(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    pats \= \[\]  
    pats \+= cfg\["detection"\]\["visual\_acuity\_patterns"\]\["snellen"\]  
    pats \+= cfg\["detection"\]\["visual\_acuity\_patterns"\]\["decimal"\]  
    return regex\_any(text, pats)

def has\_time(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    return regex\_any(text, cfg\["detection"\]\["time\_patterns"\])

def has\_laterality(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    \# Token-based: any token from OD/OE/AO buckets  
    lat \= cfg\["detection"\]\["laterality"\]\["tokens"\]  
    return (  
        contains\_any\_token(text, lat\["od"\]) or  
        contains\_any\_token(text, lat\["oe"\]) or  
        contains\_any\_token(text, lat\["ao"\])  
    )

def has\_pio(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    return regex\_any(text, cfg\["detection"\]\["pio\_patterns"\])

def has\_fundoscopy(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    return contains\_any\_token(text, cfg\["detection"\]\["fundoscopy\_tokens"\])

def has\_red\_reflex(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    return contains\_any\_token(text, cfg\["detection"\]\["red\_reflex\_tokens"\])

\# \-------------------------  
\# Queue requirements map  
\# \-------------------------

QUEUE\_REQUIRED \= {  
    "CATARATA": \[  
        "visual\_acuity", "laterality", "evolution\_time",  
        "refraction\_mentioned", "refractoriness\_no\_improvement", "functional\_impact"  
    \],  
    "GLAUCOMA": \[  
        "pio\_mmHg", "fundoscopy\_disc\_findings", "current\_therapy",  
        "laterality", "evolution\_time"  
    \],  
    "RETINA\_DM": \[  
        "diabetes\_status", "fundoscopy\_findings", "visual\_acuity",  
        "laterality", "evolution\_time"  
    \],  
    "DMRI": \[  
        "metamorphopsia\_or\_equivalent", "laterality", "evolution\_time", "visual\_acuity"  
    \],  
    "PEDIATRIA": \[  
        "red\_reflex\_test"  
    \],  
}

\# \-------------------------  
\# Field presence evaluators  
\# \-------------------------

def field\_present(field\_key: str, text: str, extracted: Dict\[str, Any\], cfg: Dict\[str, Any\]) \-\> bool:  
    """  
    Determines if a required field is present.  
    Use extracted when possible; fallback to text heuristics.  
    """  
    if field\_key \== "visual\_acuity":  
        av \= extracted.get("acuidade\_visual", {})  
        return bool(av.get("od") or av.get("oe") or has\_visual\_acuity(text, cfg))

    if field\_key \== "laterality":  
        return bool(extracted.get("lateralidade") in \["OD", "OE", "AO"\] or has\_laterality(text, cfg))

    if field\_key \== "evolution\_time":  
        return bool(extracted.get("tempo\_evolucao") or has\_time(text, cfg))

    if field\_key \== "pio\_mmHg":  
        p \= extracted.get("pio\_mmHg", {})  
        return bool((p.get("od") is not None) or (p.get("oe") is not None) or has\_pio(text, cfg))

    if field\_key in ("fundoscopy\_findings", "fundoscopy\_disc\_findings"):  
        f \= extracted.get("fundoscopia", {})  
        return bool(f.get("mencao") is True or len(f.get("achados", \[\])) \> 0 or has\_fundoscopy(text, cfg))

    if field\_key \== "diabetes\_status":  
        d \= extracted.get("diabetes\_status", {})  
        \# For MVP: require at least mention of DM; richer details are optional  
        return bool(d.get("mencao") is True or contains\_any\_token(text, cfg\["detection"\]\["dm\_tokens"\]))

    if field\_key \== "current\_therapy":  
        \# MVP heuristic: look for "colírio", "latalanoprosta", "timolol", etc.  
        return contains\_any\_token(text, \["colírio", "colirio", "lata", "latanoprosta", "timolol", "brimonidina", "dorzolamida"\])

    if field\_key \== "refraction\_mentioned":  
        return bool(extracted.get("refracao\_mencao") is True or contains\_any\_token(text, \["refração", "refracao", "óculos", "oculos"\]))

    if field\_key \== "refractoriness\_no\_improvement":  
        return bool(extracted.get("refratariedade\_nao\_melhora\_com\_oculos") is True or contains\_any\_token(text, \["não melhora", "nao melhora", "sem melhora", "refratário", "refratario"\]))

    if field\_key \== "functional\_impact":  
        \# MVP: any AVD mention  
        if extracted.get("impacto\_funcional"):  
            return True  
        return contains\_any\_token(text, \["dificuldade", "ler", "dirigir", "trabalhar", "quedas", "reconhecer"\])

    if field\_key \== "metamorphopsia\_or\_equivalent":  
        return bool(extracted.get("metamorfopsia") is True or contains\_any\_token(text, cfg\["detection"\]\["metamorphopsia\_tokens"\]))

    if field\_key \== "red\_reflex\_test":  
        rr \= extracted.get("teste\_olhinho\_reflexo\_vermelho")  
        return bool(rr in \["alterado", "ausente", "duvidoso", "normal"\] or has\_red\_reflex(text, cfg))

    return False

\# \-------------------------  
\# Conditional rule triggers  
\# \-------------------------

def should\_require\_pio(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    return contains\_any\_token(text, cfg\["detection"\]\["glaucoma\_tokens"\])

def should\_require\_fundoscopy(text: str, cfg: Dict\[str, Any\]) \-\> bool:  
    \# MVP triggers: DM/HAS (can expand later with "baixa visão sem causa")  
    return (  
        contains\_any\_token(text, cfg\["detection"\]\["dm\_tokens"\]) or  
        contains\_any\_token(text, cfg\["detection"\]\["has\_tokens"\])  
    )

def should\_require\_red\_reflex(text: str) \-\> bool:  
    age\_m \= detect\_age\_months(text)  
    return (age\_m is not None and age\_m \< 36\)

\# \-------------------------  
\# Core evaluation  
\# \-------------------------

def evaluate\_request(  
    text: str,  
    target\_queue: str,  
    extracted: Dict\[str, Any\],  
    cfg: Dict\[str, Any\]  
) \-\> Dict\[str, Any\]:  
    """  
    Returns rules\_eval \+ labels \+ feedback  
    """

    \# 1\) Universal checks  
    min\_len\_ok \= len(text.strip()) \>= cfg\["checklist\_universal"\]\[0\]\["rule"\]\["value"\]  \# assumes first rule is min\_length  
    av\_ok \= has\_visual\_acuity(text, cfg)  
    lat\_ok \= has\_laterality(text, cfg)  
    time\_ok \= has\_time(text, cfg)

    \# 2\) Conditional requirements  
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

    \# 3\) Missing fields from universal \+ conditionals  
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

    \# 4\) Queue required fields  
    queue\_required \= QUEUE\_REQUIRED.get(target\_queue, \[\])  
    queue\_missing: List\[str\] \= \[\]  
    for req in queue\_required:  
        if not field\_present(req, text, extracted, cfg):  
            queue\_missing.append(req)

    \# Merge (avoid duplicates)  
    for m in queue\_missing:  
        if m not in missing\_fields:  
            missing\_fields.append(m)

    \# 5\) Completeness score (7/10 style)  
    required\_total \= len(queue\_required) \+ 4  \# universal: min\_length, AV, laterality, time  
    \# Add conditional requirements into "required\_total" only if triggered  
    if requires\_pio:  
        required\_total \+= 1  
    if requires\_fund:  
        required\_total \+= 1  
    if requires\_rr:  
        required\_total \+= 1

    present \= max(0, required\_total \- len(set(missing\_fields)))  
    ratio \= 0.0 if required\_total \== 0 else round(present / required\_total, 3\)

    completeness \= {"present": present, "required": required\_total, "ratio": ratio}

    \# 6\) Regulatory action (deterministic)  
    \# Policy: if any universal missing OR any triggered conditional missing OR any queue missing \=\> pendência  
    regulatory\_action \= "APROVAR" if len(missing\_fields) \== 0 else "DEVOLVER\_PENDENCIA"

    devolucao\_reason \= ""  
    if regulatory\_action \== "DEVOLVER\_PENDENCIA":  
        devolucao\_reason \= f"Informações clínicas incompletas: faltam {', '.join(missing\_fields)}."

    \# 7\) Feedback bullets (UI)  
    feedback \= \[\]  
    if regulatory\_action \== "APROVAR":  
        feedback.append("OK: Solicitação completa conforme checklist.")  
    else:  
        \# Show top 3 missing first  
        top \= missing\_fields\[:3\]  
        feedback.append(f"Pendência: faltam {', '.join(top)}" \+ ("..." if len(missing\_fields) \> 3 else ""))

    \# Important: do NOT output 'probability'. Output only completeness  
    return {  
        "rules\_eval": rules\_eval,  
        "labels": {  
            "missing\_fields": missing\_fields,  
            "completeness": completeness,  
            "regulatory\_action": regulatory\_action,  
            "devolucao\_motivo\_texto": devolucao\_reason  
        },  
        "gold\_feedback\_to\_requester": feedback  
    }  
---

### **Como isso encaixa no seu pipeline (sem travar)**

* **LLM (MedGemma)**: gera extracted (JSON)

* **Regras**: evaluate\_request(text, queue, extracted, cfg) → gera score \+ missing \+ ação

* **UI**: mostra “7/10” \+ lista de campos faltantes \+ sugestão de rewrite (gold/LLM)

Se você quiser, eu também posso te gerar:

* um rules\_engine.py mais “código de verdade” (com leitura do YAML, logging e testes)

* e um validate\_dataset.py que valida seu JSONL com jsonschema usando o schema acima.

