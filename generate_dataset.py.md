Beleza. Sobre o **JSON Schema**: pra não te deixar confuso, vamos **congelar como “oficial” o schema\_v1.json que eu te entreguei na sessão anterior** (o que valida id/locale/context/input/targets/extracted/rules\_eval/labels/gold). O generate\_dataset.py abaixo **gera exatamente nesse formato**.

Se você já tem outro schema salvo, minha recomendação prática é: **não misturar** agora. Usa este como “V1 oficial do hackathon”, e se quiser, depois a gente faz um schema\_v1\_compat.json pra compatibilizar.

Agora o script.

---

## **generate\_dataset.py**

##  **(300 exemplos, templates \+ ruído, JSONL já rotulado)**

Requisitos: pip install pyyaml  
E ter o rules\_engine.py (o que te passei) no mesmo diretório.

\#\!/usr/bin/env python3  
\# \-\*- coding: utf-8 \-\*-  
"""  
generate\_dataset.py  
Gera dataset sintético supervisionado (JSONL) para Copilot SISREG Oftalmologia.

\- Cria N exemplos (default=300)  
\- Metade "completos" e metade "incompletos" (adversariais)  
\- Distribuição por fila (configurável)  
\- Adiciona ruído linguístico (sinônimos, ordem, pontuação, pequenas quebras)  
\- Preenche campos "extracted" (heurístico) \+ roda rules\_engine para labels/rules\_eval  
\- Emite no schema\_v1.json (estrutura compatível com a V1 que definimos)

Uso:  
  python generate\_dataset.py \--yaml checklist\_v1.yaml \--out dataset\_v1.jsonl \--n 300 \--seed 42

Opcional:  
  \--municipality "Rio de Janeiro"  
  \--care\_level APS

Obs:  
\- Este dataset é sintético: sem dados pessoais.  
"""

from \_\_future\_\_ import annotations

import argparse  
import json  
import random  
import re  
from typing import Any, Dict, List, Optional, Tuple

import yaml

\# Importa o motor determinístico real  
import rules\_engine

\# \----------------------------  
\# Utilities  
\# \----------------------------

def load\_yaml(path: str) \-\> Dict\[str, Any\]:  
    with open(path, "r", encoding="utf-8") as f:  
        return yaml.safe\_load(f)

def write\_jsonl(path: str, rows: List\[Dict\[str, Any\]\]) \-\> None:  
    with open(path, "w", encoding="utf-8") as f:  
        for r in rows:  
            f.write(json.dumps(r, ensure\_ascii=False) \+ "\\n")

def pick\_weighted(rng: random.Random, items: List\[Tuple\[str, float\]\]) \-\> str:  
    total \= sum(w for \_, w in items)  
    x \= rng.random() \* total  
    cum \= 0.0  
    for v, w in items:  
        cum \+= w  
        if x \<= cum:  
            return v  
    return items\[-1\]\[0\]

def maybe(rng: random.Random, p: float) \-\> bool:  
    return rng.random() \< p

def jitter\_spaces(rng: random.Random, s: str) \-\> str:  
    \# Introduz pequenos ruídos: espaços duplos, quebra de linha, vírgulas extras  
    if maybe(rng, 0.15):  
        s \= s.replace(", ", ",  ")  
    if maybe(rng, 0.10):  
        s \= s.replace(". ", ".\\n")  
    if maybe(rng, 0.08):  
        s \= s \+ "  "  
    return s

def swap\_order(rng: random.Random, parts: List\[str\]) \-\> List\[str\]:  
    parts \= parts\[:\]  
    rng.shuffle(parts)  
    return parts

def noisy\_join(rng: random.Random, parts: List\[str\]) \-\> str:  
    \# Junta partes com conectores variados  
    connectors \= \["; ", ". ", " \- ", " | ", ", "\]  
    out \= ""  
    for i, p in enumerate(parts):  
        if i \== 0:  
            out \+= p  
        else:  
            out \+= rng.choice(connectors) \+ p  
    return jitter\_spaces(rng, out)

def snellen\_from\_severity(rng: random.Random, severity: str) \-\> str:  
    \# severity: mild/moderate/severe  
    if severity \== "mild":  
        denom \= rng.choice(\[25, 30, 40\])  
    elif severity \== "moderate":  
        denom \= rng.choice(\[60, 80, 100\])  
    else:  
        denom \= rng.choice(\[160, 200, 400\])  
    return f"20/{denom}"

def maybe\_decimal\_va(rng: random.Random) \-\> Optional\[str\]:  
    if maybe(rng, 0.10):  
        \# 0,1 a 0,8  
        val \= round(rng.uniform(0.1, 0.8), 1\)  
        return str(val).replace(".", ",")  
    return None

def make\_age\_text(rng: random.Random, min\_age: int, max\_age: int) \-\> str:  
    age \= rng.randint(min\_age, max\_age)  
    return f"{age}a"

def lateral\_label(rng: random.Random) \-\> str:  
    return rng.choice(\["OD", "OE", "AO"\])

def evolution\_text(rng: random.Random) \-\> str:  
    unit \= rng.choice(\["dias", "semanas", "meses", "anos"\])  
    if unit \== "dias":  
        n \= rng.choice(\[3, 7, 10, 14, 21\])  
    elif unit \== "semanas":  
        n \= rng.choice(\[2, 3, 4, 6, 8\])  
    elif unit \== "meses":  
        n \= rng.choice(\[2, 3, 4, 6, 9, 12\])  
    else:  
        n \= rng.choice(\[1, 2, 3, 5, 8\])  
    return f"há {n} {unit}"

def impact\_text(rng: random.Random) \-\> Tuple\[List\[str\], str\]:  
    impacts \= \[\]  
    phrases \= \[\]  
    if maybe(rng, 0.75):  
        impacts.append("ler")  
        phrases.append("dificuldade para ler")  
    if maybe(rng, 0.55):  
        impacts.append("dirigir")  
        phrases.append("dificuldade para dirigir")  
    if maybe(rng, 0.30):  
        impacts.append("reconhecer\_rostos")  
        phrases.append("dificuldade para reconhecer rostos")  
    if not phrases:  
        impacts.append("outro")  
        phrases.append("impacto funcional em atividades diárias")  
    return impacts, " e ".join(phrases)

def therapy\_text\_glaucoma(rng: random.Random) \-\> str:  
    meds \= \["latanoprosta", "timolol", "brimonidina", "dorzolamida", "bimatoprosta", "travoprosta"\]  
    \# 1-2 medicações  
    chosen \= rng.sample(meds, k=rng.choice(\[1, 2\]))  
    if len(chosen) \== 1:  
        return f"Em uso de {chosen\[0\]}"  
    return f"Em uso de {chosen\[0\]} \+ {chosen\[1\]}"

def fundoscopy\_findings\_dm(rng: random.Random) \-\> Tuple\[List\[str\], str\]:  
    opts \= \[("exsudatos", "exsudatos"), ("hemorragias", "hemorragias puntiformes")\]  
    k \= rng.choice(\[1, 2\])  
    chosen \= rng.sample(opts, k=k)  
    achados \= \[c\[0\] for c in chosen\]  
    phrase \= " e ".join(\[c\[1\] for c in chosen\])  
    return achados, f"Fundoscopia: {phrase}"

def fundoscopy\_disc\_findings(rng: random.Random) \-\> Tuple\[List\[str\], str\]:  
    \# glaucoma: escavação/assimetria  
    if maybe(rng, 0.65):  
        return \["escavacao"\], f"Disco óptico com escavação {rng.choice(\['0,6', '0,7', '0,8'\])}"  
    return \["assimetria"\], "Assimetria de escavação papilar"

def pio\_values(rng: random.Random) \-\> Tuple\[Optional\[float\], Optional\[float\], str\]:  
    \# Generate OD/OE values  
    od \= rng.choice(\[18, 20, 22, 24, 26, 28, 30\])  
    oe \= rng.choice(\[16, 18, 20, 22, 24, 26\])  
    \# Sometimes mention per eye, sometimes general  
    if maybe(rng, 0.7):  
        return float(od), float(oe), f"PIO OD {od} mmHg, OE {oe} mmHg"  
    return float(od), float(oe), f"PIO {max(od, oe)} mmHg"

def dm\_status\_text(rng: random.Random) \-\> Tuple\[Dict\[str, Any\], str\]:  
    years \= rng.choice(\[5, 8, 10, 12, 15, 20\])  
    insulin \= maybe(rng, 0.55)  
    hba1c \= None  
    if maybe(rng, 0.35):  
        hba1c \= rng.choice(\["7,2", "8,1", "9,0", "6,8"\])  
    parts \= \[f"diabetes há {years} anos"\]  
    if insulin:  
        parts.append("em insulina")  
    if hba1c:  
        parts.append(f"HbA1c {hba1c}")  
    return {  
        "mencao": True,  
        "tempo\_doenca": f"{years} anos",  
        "hba1c": hba1c,  
        "insulina": insulin  
    }, "Paciente " \+ ", ".join(parts)

def metamorphopsia\_text(rng: random.Random) \-\> str:  
    return rng.choice(\[  
        "metamorfopsia (linhas tortas)",  
        "queixa de linhas tortas",  
        "distorção de imagem (metamorfopsia)"  
    \])

def red\_reflex\_text(rng: random.Random, laterality: str) \-\> Tuple\[str, str\]:  
    status \= rng.choice(\["alterado", "ausente", "duvidoso"\])  
    if laterality \== "AO":  
        lat\_phrase \= "em ambos os olhos"  
    elif laterality \== "OD":  
        lat\_phrase \= "em OD"  
    else:  
        lat\_phrase \= "em OE"  
    return status, f"Teste do olhinho (reflexo vermelho) {status} {lat\_phrase}"

def maybe\_make\_typos(rng: random.Random, s: str) \-\> str:  
    \# pequenas variações: ofatlmologia, oculos/óculos etc (controlado)  
    if maybe(rng, 0.08):  
        s \= s.replace("óculos", "oculos")  
    if maybe(rng, 0.05):  
        s \= s.replace("Fundoscopia", "Fundo de olho")  
    return s

\# \----------------------------  
\# Template generators per queue  
\# \----------------------------

def build\_case\_catarata(rng: random.Random, complete: bool) \-\> Tuple\[str, Dict\[str, Any\]\]:  
    age \= make\_age\_text(rng, 55, 85\)  
    lat \= lateral\_label(rng)  
    evo \= evolution\_text(rng)

    sev \= rng.choice(\["mild", "moderate", "severe"\])  
    od \= snellen\_from\_severity(rng, sev)  
    oe \= snellen\_from\_severity(rng, rng.choice(\["moderate", "severe"\]))

    \# sometimes decimal instead (rare)  
    dec \= maybe\_decimal\_va(rng)

    impacts, impact\_phrase \= impact\_text(rng)

    \# core clauses  
    c1 \= f"Paciente {age}, baixa visão progressiva {evo}"  
    if complete:  
        if dec:  
            c2 \= f"AV c/c {lat}: {dec}"  
            av\_obj \= {"od": None, "oe": None, "tipo": "decimal", "com\_correcao": True}  
        else:  
            c2 \= f"AV c/c OD {od}, OE {oe}"  
            av\_obj \= {"od": od, "oe": oe, "tipo": "snellen", "com\_correcao": True}  
        c3 \= rng.choice(\[  
            "Refração atualizada sem melhora significativa",  
            "Troca de grau sem melhora clínica",  
            "Em uso de óculos, sem melhora"  
        \])  
        c4 \= impact\_phrase  
        c5 \= rng.choice(\["Suspeita de catarata", "Catarata bilateral", "Opacidade de cristalino compatível com catarata"\])  
        parts \= \[c1, c2, c3, c4, c5\]  
    else:  
        \# omit typical required info  
        omit \= rng.choice(\["av", "tempo", "lateral", "impact", "refrat"\])  
        parts \= \[c1, "Suspeita de catarata, encaminhar."\]  
        if omit \!= "tempo":  
            \# maybe drop evo by removing it  
            parts\[0\] \= f"Paciente {age}, baixa visão progressiva"  
        if omit \== "av":  
            pass  
        else:  
            parts.append(f"AV OD {od} OE {oe}" if not dec else f"AV {dec}")  
        if omit \!= "impact":  
            parts.append("Queixa de visão ruim para atividades")  
        if omit \== "refrat":  
            \# no refraction info  
            pass  
        else:  
            parts.append(rng.choice(\["Refração não descrita", "Óculos sem menção de melhora", "Refração/óculos sem detalhar"\]))  
        if omit \== "lateral":  
            \# remove OD/OE cues sometimes  
            parts \= \[re.sub(r"\\bOD\\b|\\bOE\\b|\\bAO\\b", "", p) for p in parts\]

    text \= noisy\_join(rng, swap\_order(rng, parts))  
    text \= maybe\_make\_typos(rng, text)

    extracted \= {  
        "lateralidade": "AO" if lat \== "AO" else (lat if lat in \["OD", "OE"\] else None),  
        "tempo\_evolucao": evo if ("há" in c1 and complete) else (evo if ("há" in text and "Paciente" in text) else None),  
        "acuidade\_visual": av\_obj if complete else {"od": (od if "OD" in text else None), "oe": (oe if "OE" in text else None), "tipo": ("snellen" if "20/" in text else ("decimal" if re.search(r"\\b0\[,\\.\]\\d+\\b", text) else None)), "com\_correcao": True if "c/c" in text else None},  
        "refracao\_mencao": True if contains\_any\_token(text, \["refração", "refracao", "óculos", "oculos", "grau"\]) else None,  
        "refratariedade\_nao\_melhora\_com\_oculos": True if contains\_any\_token(text, \["sem melhora", "não melhora", "nao melhora"\]) else None,  
        "impacto\_funcional": impacts if (complete and "dificuldade" in text) else \[\],  
        "pio\_mmHg": {"od": None, "oe": None},  
        "fundoscopia": {"mencao": None, "achados": \[\]},  
        "diabetes\_status": {"mencao": False, "tempo\_doenca": None, "hba1c": None, "insulina": None},  
        "metamorfopsia": None,  
        "teste\_olhinho\_reflexo\_vermelho": None  
    }  
    return text, extracted

def build\_case\_glaucoma(rng: random.Random, complete: bool) \-\> Tuple\[str, Dict\[str, Any\]\]:  
    age \= make\_age\_text(rng, 40, 80\)  
    lat \= lateral\_label(rng)  
    evo \= evolution\_text(rng)  
    p\_od, p\_oe, pio\_phrase \= pio\_values(rng)  
    disc\_ach, disc\_phrase \= fundoscopy\_disc\_findings(rng)  
    therapy \= therapy\_text\_glaucoma(rng)

    c1 \= f"Paciente {age} com glaucoma, {evo}"  
    c2 \= pio\_phrase  
    c3 \= disc\_phrase  
    c4 \= therapy  
    c5 \= "Solicito avaliação especializada em glaucoma"

    if complete:  
        parts \= \[c1, c2, c3, c4, c5\]  
    else:  
        omit \= rng.choice(\["pio", "disc", "therapy", "tempo", "lat"\])  
        parts \= \[c1, "Encaminho para avaliação."\]  
        if omit \!= "tempo":  
            parts\[0\] \= f"Paciente {age} com glaucoma"  
        if omit \!= "pio":  
            parts.append("PIO alta" if maybe(rng, 0.6) else c2)  
        if omit \!= "disc":  
            parts.append("Disco óptico alterado" if maybe(rng, 0.6) else c3)  
        if omit \!= "therapy":  
            parts.append("Em uso de colírio" if maybe(rng, 0.6) else c4)  
        if omit \== "lat":  
            parts \= \[re.sub(r"\\bOD\\b|\\bOE\\b|\\bAO\\b", "", p) for p in parts\]

    text \= noisy\_join(rng, swap\_order(rng, parts))  
    text \= maybe\_make\_typos(rng, text)

    extracted \= {  
        "lateralidade": lat if complete else (lat if maybe(rng, 0.5) else None),  
        "tempo\_evolucao": evo if (complete and "há" in evo) else (evo if ("há" in text and maybe(rng, 0.3)) else None),  
        "acuidade\_visual": {"od": None, "oe": None, "tipo": None, "com\_correcao": None},  
        "refracao\_mencao": None,  
        "refratariedade\_nao\_melhora\_com\_oculos": None,  
        "impacto\_funcional": \[\],  
        "pio\_mmHg": {"od": (p\_od if ("OD" in text and complete) else (p\_od if (complete and maybe(rng, 0.3)) else None)),  
                    "oe": (p\_oe if ("OE" in text and complete) else (p\_oe if (complete and maybe(rng, 0.3)) else None))},  
        "fundoscopia": {"mencao": True if contains\_any\_token(text, \["disco", "fundoscopia", "fundo de olho"\]) else None, "achados": disc\_ach if complete else (disc\_ach if maybe(rng, 0.2) else \[\])},  
        "diabetes\_status": {"mencao": False, "tempo\_doenca": None, "hba1c": None, "insulina": None},  
        "metamorfopsia": None,  
        "teste\_olhinho\_reflexo\_vermelho": None  
    }  
    return text, extracted

def build\_case\_retina\_dm(rng: random.Random, complete: bool) \-\> Tuple\[str, Dict\[str, Any\]\]:  
    age \= make\_age\_text(rng, 45, 85\)  
    evo \= evolution\_text(rng)  
    lat \= lateral\_label(rng)

    sev \= rng.choice(\["mild", "moderate", "severe"\])  
    od \= snellen\_from\_severity(rng, rng.choice(\["mild", "moderate"\]))  
    oe \= snellen\_from\_severity(rng, sev)

    dm\_obj, dm\_phrase \= dm\_status\_text(rng)  
    achados, fund\_phrase \= fundoscopy\_findings\_dm(rng)

    c1 \= f"{dm\_phrase}. Queixa de baixa visão {evo}."  
    c2 \= f"AV c/c OD {od}, OE {oe}."  
    c3 \= fund\_phrase \+ f" em {lat}."  
    c4 \= "Solicito retina para avaliação de retinopatia diabética."

    if complete:  
        parts \= \[c1, c2, c3, c4\]  
    else:  
        omit \= rng.choice(\["dm\_detail", "fund", "av", "tempo", "lat"\])  
        parts \= \[dm\_phrase \+ ".", "Encaminho para retina."\]  
        if omit \!= "tempo":  
            \# remove evo mention  
            pass  
        else:  
            parts.append(f"Queixa de baixa visão {evo}.")  
        if omit \!= "av":  
            parts.append(f"AV {od}/{oe}" if maybe(rng, 0.4) else c2)  
        if omit \!= "fund":  
            parts.append("Fundoscopia não realizada" if maybe(rng, 0.5) else fund\_phrase)  
        if omit \== "lat":  
            parts \= \[re.sub(r"\\bOD\\b|\\bOE\\b|\\bAO\\b", "", p) for p in parts\]

    text \= noisy\_join(rng, swap\_order(rng, parts))  
    text \= maybe\_make\_typos(rng, text)

    extracted \= {  
        "lateralidade": lat if complete else (lat if maybe(rng, 0.4) else None),  
        "tempo\_evolucao": evo if (complete and "há" in evo) else (evo if ("há" in text and maybe(rng, 0.3)) else None),  
        "acuidade\_visual": {"od": od if ("OD" in text and complete) else None, "oe": oe if ("OE" in text and complete) else None, "tipo": "snellen" if "20/" in text else None, "com\_correcao": True if "c/c" in text else None},  
        "refracao\_mencao": None,  
        "refratariedade\_nao\_melhora\_com\_oculos": None,  
        "impacto\_funcional": \[\],  
        "pio\_mmHg": {"od": None, "oe": None},  
        "fundoscopia": {"mencao": True if contains\_any\_token(text, \["fundoscopia", "fundo de olho", "mapeamento"\]) else False, "achados": achados if (complete and contains\_any\_token(text, \["Fundoscopia", "Fundo de olho"\])) else \[\]},  
        "diabetes\_status": dm\_obj if complete else {"mencao": True, "tempo\_doenca": None if omit \== "dm\_detail" else dm\_obj.get("tempo\_doenca"), "hba1c": None, "insulina": dm\_obj.get("insulina")},  
        "metamorfopsia": False,  
        "teste\_olhinho\_reflexo\_vermelho": None  
    }  
    return text, extracted

def build\_case\_dmri(rng: random.Random, complete: bool) \-\> Tuple\[str, Dict\[str, Any\]\]:  
    age \= make\_age\_text(rng, 55, 90\)  
    evo \= rng.choice(\["há 3 dias", "há 7 dias", "há 10 dias", "há 2 semanas"\])  
    lat \= lateral\_label(rng)  
    od \= snellen\_from\_severity(rng, "severe")  
    oe \= snellen\_from\_severity(rng, rng.choice(\["mild", "moderate"\]))  
    meta\_phrase \= metamorphopsia\_text(rng)

    c1 \= f"Paciente {age} com baixa visão central aguda {evo} em {lat}"  
    c2 \= f"{meta\_phrase}"  
    c3 \= f"AV c/c OD {od}, OE {oe}"  
    c4 \= "Suspeita de DMRI neovascular, solicito retina"

    if complete:  
        parts \= \[c1, c2, c3, c4\]  
    else:  
        omit \= rng.choice(\["meta", "av", "tempo", "lat"\])  
        parts \= \[f"Paciente {age} com suspeita de DMRI.", "Solicito retina."\]  
        if omit \!= "tempo":  
            parts.append("Início recente" if maybe(rng, 0.6) else "")  
        else:  
            parts.append(f"Baixa visão central {evo}.")  
        if omit \!= "meta":  
            parts.append(meta\_phrase if maybe(rng, 0.5) else "Distorção visual.")  
        if omit \!= "av":  
            parts.append(f"AV {od} / {oe}" if maybe(rng, 0.5) else c3)  
        if omit \== "lat":  
            parts \= \[re.sub(r"\\bOD\\b|\\bOE\\b|\\bAO\\b", "", p) for p in parts\]

    parts \= \[p for p in parts if p\]  
    text \= noisy\_join(rng, swap\_order(rng, parts))  
    text \= maybe\_make\_typos(rng, text)

    extracted \= {  
        "lateralidade": lat if (complete and lat in \["OD", "OE", "AO"\]) else (lat if maybe(rng, 0.4) else None),  
        "tempo\_evolucao": evo if complete else (evo if ("há" in text and maybe(rng, 0.3)) else None),  
        "acuidade\_visual": {"od": od if ("OD" in text and complete) else None, "oe": oe if ("OE" in text and complete) else None, "tipo": "snellen" if "20/" in text else None, "com\_correcao": True if "c/c" in text else None},  
        "refracao\_mencao": None,  
        "refratariedade\_nao\_melhora\_com\_oculos": None,  
        "impacto\_funcional": \[\],  
        "pio\_mmHg": {"od": None, "oe": None},  
        "fundoscopia": {"mencao": None, "achados": \[\]},  
        "diabetes\_status": {"mencao": False, "tempo\_doenca": None, "hba1c": None, "insulina": None},  
        "metamorfopsia": True if contains\_any\_token(text, \["metamorfopsia", "linhas tortas", "distorção"\]) else None,  
        "teste\_olhinho\_reflexo\_vermelho": None  
    }  
    return text, extracted

def build\_case\_pediatria(rng: random.Random, complete: bool) \-\> Tuple\[str, Dict\[str, Any\]\]:  
    \# Age \< 3 years \-\> mention in months or years  
    if maybe(rng, 0.5):  
        age\_text \= f"{rng.choice(\[6, 12, 18, 24, 30\])} meses"  
    else:  
        age\_text \= f"{rng.choice(\[1, 2\])} anos"  
    lat \= rng.choice(\["OD", "OE", "AO"\])

    rr\_status, rr\_phrase \= red\_reflex\_text(rng, lat)

    c1 \= f"Criança {age\_text}."  
    c2 \= rr\_phrase  
    c3 \= "Encaminho com prioridade para oftalmopediatria."

    if complete:  
        parts \= \[c1, c2, c3\]  
    else:  
        \# omit red reflex  
        parts \= \[c1, "Encaminho para avaliação oftalmológica pediátrica."\]  
        if maybe(rng, 0.5):  
            parts.append("Sem descrição do teste do olhinho.")  
        \# sometimes omit age  
        if maybe(rng, 0.3):  
            parts\[0\] \= "Criança."  
    text \= noisy\_join(rng, swap\_order(rng, parts))  
    text \= maybe\_make\_typos(rng, text)

    extracted \= {  
        "lateralidade": lat if complete else None,  
        "tempo\_evolucao": None,  
        "acuidade\_visual": {"od": None, "oe": None, "tipo": None, "com\_correcao": None},  
        "refracao\_mencao": None,  
        "refratariedade\_nao\_melhora\_com\_oculos": None,  
        "impacto\_funcional": \[\],  
        "pio\_mmHg": {"od": None, "oe": None},  
        "fundoscopia": {"mencao": None, "achados": \[\]},  
        "diabetes\_status": {"mencao": False, "tempo\_doenca": None, "hba1c": None, "insulina": None},  
        "metamorfopsia": None,  
        "teste\_olhinho\_reflexo\_vermelho": rr\_status if complete else None  
    }  
    return text, extracted

\# \----------------------------  
\# "Gold" generation (rewrite \+ feedback)  
\# \----------------------------

def make\_gold(rewrite: str, feedback: List\[str\]) \-\> Dict\[str, Any\]:  
    return {  
        "rewrite\_justificativa": rewrite,  
        "feedback\_para\_solicitante": feedback  
    }

def simplistic\_rewrite(queue: str, text: str, missing: List\[str\]) \-\> str:  
    \# MVP: não inventa fatos; só pede complementação ou organiza o que existe.  
    if not missing:  
        return text.strip()  
    wanted \= ", ".join(missing)  
    return f"PENDÊNCIA: Completar campos obrigatórios ({wanted}). Texto original: {text.strip()}"

\# \----------------------------  
\# Row builder (schema\_v1)  
\# \----------------------------

def build\_row(  
    rid: str,  
    municipality: str,  
    care\_level: str,  
    queue: str,  
    priority: str,  
    text: str,  
    extracted: Dict\[str, Any\],  
    cfg: Dict\[str, Any\],  
) \-\> Dict\[str, Any\]:  
    \# Deterministic evaluation  
    res \= rules\_engine.evaluate\_request(text=text, target\_queue=queue, extracted=extracted, cfg=cfg)

    \# Gold  
    rewrite \= simplistic\_rewrite(queue, text, res.labels.get("missing\_fields", \[\]))  
    gold \= make\_gold(rewrite, res.feedback)

    return {  
        "id": rid,  
        "locale": "pt-BR",  
        "context": {  
            "system": "SISREG",  
            "country": "BR",  
            "municipality\_hint": municipality,  
            "care\_level": care\_level  
        },  
        "input": {  
            "texto\_solicitacao": text  
        },  
        "targets": {  
            "target\_queue": queue,  
            "priority\_hint": priority  
        },  
        "extracted": extracted,  
        "rules\_eval": res.rules\_eval,  
        "labels": res.labels,  
        "gold": gold  
    }

\# \----------------------------  
\# Main generation  
\# \----------------------------

QUEUE\_BUILDERS \= {  
    "CATARATA": build\_case\_catarata,  
    "GLAUCOMA": build\_case\_glaucoma,  
    "RETINA\_DM": build\_case\_retina\_dm,  
    "DMRI": build\_case\_dmri,  
    "PEDIATRIA": build\_case\_pediatria  
}

DEFAULT\_DISTRIBUTION \= \[  
    ("CATARATA", 0.40),  
    ("GLAUCOMA", 0.25),  
    ("RETINA\_DM", 0.25),  
    ("PEDIATRIA", 0.07),  
    ("DMRI", 0.03),  
\]

DEFAULT\_PRIORITY \= {  
    "CATARATA": \[("rotina", 0.8), ("preferencial", 0.2)\],  
    "GLAUCOMA": \[("preferencial", 0.7), ("rotina", 0.2), ("urgente", 0.1)\],  
    "RETINA\_DM": \[("rotina", 0.6), ("preferencial", 0.35), ("urgente", 0.05)\],  
    "PEDIATRIA": \[("urgente", 0.7), ("preferencial", 0.3)\],  
    "DMRI": \[("urgente", 0.8), ("preferencial", 0.2)\]  
}

def main():  
    ap \= argparse.ArgumentParser()  
    ap.add\_argument("--yaml", required=True, help="Path to checklist\_v1.yaml")  
    ap.add\_argument("--out", required=True, help="Output JSONL path")  
    ap.add\_argument("--n", type=int, default=300, help="Number of examples")  
    ap.add\_argument("--seed", type=int, default=42, help="Random seed")  
    ap.add\_argument("--municipality", default="Rio de Janeiro", help="Context municipality hint")  
    ap.add\_argument("--care\_level", default="APS", help="APS|AMB|HOSP|OUTRO")  
    ap.add\_argument("--complete\_ratio", type=float, default=0.5, help="Fraction of complete samples (0..1)")  
    args \= ap.parse\_args()

    rng \= random.Random(args.seed)  
    cfg \= load\_yaml(args.yaml)

    rows: List\[Dict\[str, Any\]\] \= \[\]

    n\_complete \= int(args.n \* args.complete\_ratio)  
    n\_incomplete \= args.n \- n\_complete

    \# Build plan: list of (queue, complete)  
    plan: List\[Tuple\[str, bool\]\] \= \[\]  
    for \_ in range(n\_complete):  
        q \= pick\_weighted(rng, DEFAULT\_DISTRIBUTION)  
        plan.append((q, True))  
    for \_ in range(n\_incomplete):  
        q \= pick\_weighted(rng, DEFAULT\_DISTRIBUTION)  
        plan.append((q, False))

    rng.shuffle(plan)

    for i, (queue, complete) in enumerate(plan, start=1):  
        builder \= QUEUE\_BUILDERS\[queue\]  
        text, extracted \= builder(rng, complete)

        priority \= pick\_weighted(rng, DEFAULT\_PRIORITY\[queue\])

        rid \= f"oph\_v1\_{i:06d}"  
        row \= build\_row(  
            rid=rid,  
            municipality=args.municipality,  
            care\_level=args.care\_level,  
            queue=queue,  
            priority=priority,  
            text=text,  
            extracted=extracted,  
            cfg=cfg  
        )  
        rows.append(row)

    write\_jsonl(args.out, rows)  
    print(f"OK: generated {len(rows)} rows \-\> {args.out}")  
    print(f"Complete: {n\_complete} | Incomplete: {n\_incomplete} | Seed: {args.seed}")

if \_\_name\_\_ \== "\_\_main\_\_":  
    main()

### 

### 

### 

### 

### 

### **Como rodar (no VPS)**

pip install pyyaml  
python generate\_dataset.py \--yaml checklist\_v1.yaml \--out dataset\_v1.jsonl \--n 300 \--seed 42  
---

Se você rodar isso e me disser **quantos exemplos caíram em DEVOLVER\_PENDENCIA vs APROVAR** (pode ser só no olho), eu ajusto rapidamente:

* proporção de incompletos por fila

* agressividade do “ruído”

* e o nível de “missing fields” (pra ficar mais parecido com a realidade).

Próximo arquivo: **validate\_dataset.py** (schema validation \+ stats \+ sanity checks).

