#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_dataset.py

Gera dataset sintético supervisionado (JSONL) para o Copiloto SISREG Oftalmologia.

Fluxo (offline / dataset):
1) gera texto_solicitacao (templates + ruído)
2) (opcional) preenche extracted heurístico (MVP)
3) chama rules_engine.evaluate_request(...) => labels (ground truth do checklist)
4) salva rules_eval + labels + gold.*

Uso:
  pip install pyyaml
  python generate_dataset.py --yaml checklist_v1.yaml --out dataset_v1.jsonl --n 300 --seed 42

Obs: dataset é sintético (sem dados pessoais)."""

from __future__ import annotations

import argparse
import json
import random
import re
from typing import Any, Dict, List, Optional, Tuple

import yaml

import rules_engine


def load_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_jsonl(path: str, rows: List[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def pick_weighted(rng: random.Random, items: List[Tuple[str, float]]) -> str:
    total = sum(w for _, w in items)
    x = rng.random() * total
    cum = 0.0
    for v, w in items:
        cum += w
        if x <= cum:
            return v
    return items[-1][0]


def maybe(rng: random.Random, p: float) -> bool:
    return rng.random() < p


def contains_any_token(text: str, tokens: List[str]) -> bool:
    t = (text or "").lower()
    return any(tok.lower() in t for tok in (tokens or []) if tok)


def jitter_spaces(rng: random.Random, s: str) -> str:
    if maybe(rng, 0.15):
        s = s.replace(", ", ",  ")
    if maybe(rng, 0.10):
        s = s.replace(". ", ".\n")
    if maybe(rng, 0.08):
        s = s + "  "
    return s


def swap_order(rng: random.Random, parts: List[str]) -> List[str]:
    parts = parts[:]
    rng.shuffle(parts)
    return parts


def noisy_join(rng: random.Random, parts: List[str]) -> str:
    connectors = ["; ", ". ", " - ", " | ", ", "]
    out = ""
    for i, p in enumerate(parts):
        if not p:
            continue
        if i == 0 or out == "":
            out += p
        else:
            out += rng.choice(connectors) + p
    return jitter_spaces(rng, out)


def snellen_from_severity(rng: random.Random, severity: str) -> str:
    if severity == "mild":
        denom = rng.choice([25, 30, 40])
    elif severity == "moderate":
        denom = rng.choice([60, 80, 100])
    else:
        denom = rng.choice([160, 200, 400])
    return f"20/{denom}"


def maybe_decimal_va(rng: random.Random) -> Optional[str]:
    if maybe(rng, 0.10):
        val = round(rng.uniform(0.1, 0.8), 1)
        return str(val).replace(".", ",")
    return None


def make_age_text(rng: random.Random, min_age: int, max_age: int) -> str:
    age = rng.randint(min_age, max_age)
    return f"{age}a"


def lateral_label(rng: random.Random) -> str:
    return rng.choice(["OD", "OE", "AO"])


def evolution_text(rng: random.Random) -> str:
    unit = rng.choice(["dias", "semanas", "meses", "anos"])
    if unit == "dias":
        n = rng.choice([3, 7, 10, 14, 21])
    elif unit == "semanas":
        n = rng.choice([2, 3, 4, 6, 8])
    elif unit == "meses":
        n = rng.choice([2, 3, 4, 6, 9, 12])
    else:
        n = rng.choice([1, 2, 3, 5, 8])
    return f"há {n} {unit}"


def impact_text(rng: random.Random) -> Tuple[List[str], str]:
    impacts: List[str] = []
    phrases: List[str] = []
    if maybe(rng, 0.75):
        impacts.append("ler")
        phrases.append("dificuldade para ler")
    if maybe(rng, 0.55):
        impacts.append("dirigir")
        phrases.append("dificuldade para dirigir")
    if maybe(rng, 0.30):
        impacts.append("reconhecer_rostos")
        phrases.append("dificuldade para reconhecer rostos")
    if not phrases:
        impacts.append("outro")
        phrases.append("impacto funcional em atividades diárias")
    return impacts, " e ".join(phrases)


def therapy_text_glaucoma(rng: random.Random) -> str:
    meds = ["latanoprosta", "timolol", "brimonidina", "dorzolamida", "bimatoprosta", "travoprosta"]
    chosen = rng.sample(meds, k=rng.choice([1, 2]))
    if len(chosen) == 1:
        return f"Em uso de {chosen[0]}"
    return f"Em uso de {chosen[0]} + {chosen[1]}"


def fundoscopy_findings_dm(rng: random.Random) -> Tuple[List[str], str]:
    opts = [("exsudatos", "exsudatos"), ("hemorragias", "hemorragias puntiformes")]
    k = rng.choice([1, 2])
    chosen = rng.sample(opts, k=k)
    achados = [c[0] for c in chosen]
    phrase = " e ".join([c[1] for c in chosen])
    return achados, f"Fundoscopia: {phrase}"


def fundoscopy_disc_findings(rng: random.Random) -> Tuple[List[str], str]:
    if maybe(rng, 0.65):
        return ["escavacao"], f"Disco óptico com escavação {rng.choice(['0,6', '0,7', '0,8'])}"
    return ["assimetria"], "Assimetria de escavação papilar"


def pio_values(rng: random.Random) -> Tuple[float, float, str]:
    od = rng.choice([18, 20, 22, 24, 26, 28, 30])
    oe = rng.choice([16, 18, 20, 22, 24, 26])
    if maybe(rng, 0.7):
        return float(od), float(oe), f"PIO OD {od} mmHg, OE {oe} mmHg"
    return float(od), float(oe), f"PIO {max(od, oe)} mmHg"


def dm_status_text(rng: random.Random) -> Tuple[Dict[str, Any], str]:
    years = rng.choice([5, 8, 10, 12, 15, 20])
    insulin = maybe(rng, 0.55)
    hba1c = None
    if maybe(rng, 0.35):
        hba1c = rng.choice(["7,2", "8,1", "9,0", "6,8"])
    parts = [f"diabetes há {years} anos"]
    if insulin:
        parts.append("em insulina")
    if hba1c:
        parts.append(f"HbA1c {hba1c}")
    return (
        {"mencao": True, "tempo_doenca": f"{years} anos", "hba1c": hba1c, "insulina": insulin},
        "Paciente " + ", ".join(parts),
    )


def metamorphopsia_text(rng: random.Random) -> str:
    return rng.choice([
        "metamorfopsia (linhas tortas)",
        "queixa de linhas tortas",
        "distorção de imagem (metamorfopsia)",
    ])


def red_reflex_text(rng: random.Random, laterality: str) -> Tuple[str, str]:
    status = rng.choice(["alterado", "ausente", "duvidoso"])
    if laterality == "AO":
        lat_phrase = "em ambos os olhos"
    elif laterality == "OD":
        lat_phrase = "em OD"
    else:
        lat_phrase = "em OE"
    return status, f"Teste do olhinho (reflexo vermelho) {status} {lat_phrase}"


def maybe_make_typos(rng: random.Random, s: str) -> str:
    if maybe(rng, 0.08):
        s = s.replace("óculos", "oculos")
    if maybe(rng, 0.05):
        s = s.replace("Fundoscopia", "Fundo de olho")
    return s


# ----------------------------
# Template generators per queue
# ----------------------------

def build_case_catarata(rng: random.Random, complete: bool) -> Tuple[str, Dict[str, Any]]:
    age = make_age_text(rng, 55, 85)
    lat = lateral_label(rng)
    evo = evolution_text(rng)

    sev = rng.choice(["mild", "moderate", "severe"])
    od = snellen_from_severity(rng, sev)
    oe = snellen_from_severity(rng, rng.choice(["moderate", "severe"]))

    dec = maybe_decimal_va(rng)
    impacts, impact_phrase = impact_text(rng)

    c1 = f"Paciente {age}, baixa visão progressiva {evo}"

    if complete:
        if dec:
            c2 = f"AV c/c {lat}: {dec}"
            av_obj = {"od": None, "oe": None, "tipo": "decimal", "com_correcao": True}
        else:
            c2 = f"AV c/c OD {od}, OE {oe}"
            av_obj = {"od": od, "oe": oe, "tipo": "snellen", "com_correcao": True}

        c3 = rng.choice([
            "Refração atualizada sem melhora significativa",
            "Troca de grau sem melhora clínica",
            "Em uso de óculos, sem melhora",
        ])
        c4 = impact_phrase
        c5 = rng.choice(["Suspeita de catarata", "Catarata bilateral", "Opacidade de cristalino compatível com catarata"])
        parts = [c1, c2, c3, c4, c5]

        extracted = {
            "lateralidade": lat,
            "tempo_evolucao": evo,
            "acuidade_visual": av_obj,
            "refracao_mencao": True,
            "refratariedade_nao_melhora_com_oculos": True,
            "impacto_funcional": impacts,
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": None,
        }

    else:
        omit = rng.choice(["av", "tempo", "lateral", "impact", "refrat"])
        parts = [c1, "Suspeita de catarata, encaminhar."]

        if omit == "tempo":
            parts[0] = f"Paciente {age}, baixa visão progressiva"

        if omit != "av":
            parts.append(f"AV OD {od} OE {oe}" if not dec else f"AV {dec}")

        if omit != "impact":
            parts.append("Queixa de visão ruim para atividades")

        if omit != "refrat":
            parts.append(rng.choice(["Refração não descrita", "Óculos sem menção de melhora", "Refração/óculos sem detalhar"]))

        if omit == "lateral":
            parts = [re.sub(r"\bOD\b|\bOE\b|\bAO\b", "", p) for p in parts]

        extracted = {
            "lateralidade": None,
            "tempo_evolucao": evo if ("há" in evo and "há" in " ".join(parts) and omit != "tempo") else None,
            "acuidade_visual": {"od": od if "OD" in " ".join(parts) else None, "oe": oe if "OE" in " ".join(parts) else None, "tipo": "snellen" if "20/" in " ".join(parts) else None, "com_correcao": None},
            "refracao_mencao": True if contains_any_token(" ".join(parts), ["refração", "refracao", "óculos", "oculos", "grau"]) else None,
            "refratariedade_nao_melhora_com_oculos": True if contains_any_token(" ".join(parts), ["sem melhora", "não melhora", "nao melhora"]) else None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": None,
        }

    text = noisy_join(rng, swap_order(rng, parts))
    text = maybe_make_typos(rng, text)
    return text, extracted


def build_case_glaucoma(rng: random.Random, complete: bool) -> Tuple[str, Dict[str, Any]]:
    age = make_age_text(rng, 40, 80)
    lat = lateral_label(rng)
    evo = evolution_text(rng)
    p_od, p_oe, pio_phrase = pio_values(rng)
    disc_ach, disc_phrase = fundoscopy_disc_findings(rng)
    therapy = therapy_text_glaucoma(rng)

    c1 = f"Paciente {age} com glaucoma, {evo}"
    c2 = pio_phrase
    c3 = disc_phrase
    c4 = therapy
    c5 = "Solicito avaliação especializada em glaucoma"

    if complete:
        parts = [c1, c2, c3, c4, c5]
        extracted = {
            "lateralidade": lat,
            "tempo_evolucao": evo,
            "acuidade_visual": {"od": None, "oe": None, "tipo": None, "com_correcao": None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": p_od, "oe": p_oe},
            "fundoscopia": {"mencao": True, "achados": disc_ach},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": None,
        }
    else:
        omit = rng.choice(["pio", "disc", "therapy", "tempo", "lat"])
        parts = [c1, "Encaminho para avaliação."]
        if omit == "tempo":
            parts[0] = f"Paciente {age} com glaucoma"
        if omit != "pio":
            parts.append("PIO alta" if maybe(rng, 0.6) else c2)
        if omit != "disc":
            parts.append("Disco óptico alterado" if maybe(rng, 0.6) else c3)
        if omit != "therapy":
            parts.append("Em uso de colírio" if maybe(rng, 0.6) else c4)
        if omit == "lat":
            parts = [re.sub(r"\bOD\b|\bOE\b|\bAO\b", "", p) for p in parts]

        extracted = {
            "lateralidade": None,
            "tempo_evolucao": evo if (omit != "tempo" and maybe(rng, 0.3)) else None,
            "acuidade_visual": {"od": None, "oe": None, "tipo": None, "com_correcao": None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": True if contains_any_token(" ".join(parts), ["disco", "fundoscopia", "fundo de olho"]) else None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": None,
        }

    text = noisy_join(rng, swap_order(rng, parts))
    text = maybe_make_typos(rng, text)
    return text, extracted


def build_case_retina_dm(rng: random.Random, complete: bool) -> Tuple[str, Dict[str, Any]]:
    age = make_age_text(rng, 45, 85)
    evo = evolution_text(rng)
    lat = lateral_label(rng)

    sev = rng.choice(["mild", "moderate", "severe"])
    od = snellen_from_severity(rng, rng.choice(["mild", "moderate"]))
    oe = snellen_from_severity(rng, sev)

    dm_obj, dm_phrase = dm_status_text(rng)
    achados, fund_phrase = fundoscopy_findings_dm(rng)

    c1 = f"{dm_phrase}. Queixa de baixa visão {evo}."
    c2 = f"AV c/c OD {od}, OE {oe}."
    c3 = fund_phrase + f" em {lat}."
    c4 = "Solicito retina para avaliação de retinopatia diabética."

    if complete:
        parts = [c1, c2, c3, c4]
        extracted = {
            "lateralidade": lat,
            "tempo_evolucao": evo,
            "acuidade_visual": {"od": od, "oe": oe, "tipo": "snellen", "com_correcao": True},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": True, "achados": achados},
            "diabetes_status": dm_obj,
            "metamorfopsia": False,
            "teste_olhinho_reflexo_vermelho": None,
        }
    else:
        omit = rng.choice(["dm_detail", "fund", "av", "tempo", "lat"])
        parts = [dm_phrase + ".", "Encaminho para retina."]
        if omit == "tempo":
            parts.append(f"Queixa de baixa visão {evo}.")
        if omit != "av":
            parts.append(c2 if maybe(rng, 0.5) else f"AV {od}/{oe}")
        if omit != "fund":
            parts.append("Fundoscopia não realizada" if maybe(rng, 0.5) else fund_phrase)
        if omit == "lat":
            parts = [re.sub(r"\bOD\b|\bOE\b|\bAO\b", "", p) for p in parts]

        extracted = {
            "lateralidade": None,
            "tempo_evolucao": evo if (omit == "tempo") else None,
            "acuidade_visual": {"od": None, "oe": None, "tipo": "snellen" if "20/" in " ".join(parts) else None, "com_correcao": True if "c/c" in " ".join(parts) else None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": True if contains_any_token(" ".join(parts), ["fundoscopia", "fundo de olho", "mapeamento"]) else False, "achados": []},
            "diabetes_status": {"mencao": True, "tempo_doenca": None if omit == "dm_detail" else dm_obj.get("tempo_doenca"), "hba1c": None, "insulina": dm_obj.get("insulina")},
            "metamorfopsia": False,
            "teste_olhinho_reflexo_vermelho": None,
        }

    text = noisy_join(rng, swap_order(rng, parts))
    text = maybe_make_typos(rng, text)
    return text, extracted


def build_case_dmri(rng: random.Random, complete: bool) -> Tuple[str, Dict[str, Any]]:
    age = make_age_text(rng, 55, 90)
    evo = rng.choice(["há 3 dias", "há 7 dias", "há 10 dias", "há 2 semanas"])
    lat = lateral_label(rng)
    od = snellen_from_severity(rng, "severe")
    oe = snellen_from_severity(rng, rng.choice(["mild", "moderate"]))
    meta_phrase = metamorphopsia_text(rng)

    c1 = f"Paciente {age} com baixa visão central aguda {evo} em {lat}"
    c2 = meta_phrase
    c3 = f"AV c/c OD {od}, OE {oe}"
    c4 = "Suspeita de DMRI neovascular, solicito retina"

    if complete:
        parts = [c1, c2, c3, c4]
        extracted = {
            "lateralidade": lat,
            "tempo_evolucao": evo,
            "acuidade_visual": {"od": od, "oe": oe, "tipo": "snellen", "com_correcao": True},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": True,
            "teste_olhinho_reflexo_vermelho": None,
        }
    else:
        omit = rng.choice(["meta", "av", "tempo", "lat"])
        parts = [f"Paciente {age} com suspeita de DMRI.", "Solicito retina."]
        if omit == "tempo":
            parts.append(f"Baixa visão central {evo}.")
        if omit != "meta":
            parts.append(meta_phrase if maybe(rng, 0.5) else "Distorção visual.")
        if omit != "av":
            parts.append(c3 if maybe(rng, 0.5) else f"AV {od} / {oe}")
        if omit == "lat":
            parts = [re.sub(r"\bOD\b|\bOE\b|\bAO\b", "", p) for p in parts]

        extracted = {
            "lateralidade": None,
            "tempo_evolucao": evo if omit == "tempo" else None,
            "acuidade_visual": {"od": None, "oe": None, "tipo": "snellen" if "20/" in " ".join(parts) else None, "com_correcao": True if "c/c" in " ".join(parts) else None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": True if contains_any_token(" ".join(parts), ["metamorfopsia", "linhas tortas", "distorção", "distorcao"]) else None,
            "teste_olhinho_reflexo_vermelho": None,
        }

    text = noisy_join(rng, swap_order(rng, parts))
    text = maybe_make_typos(rng, text)
    return text, extracted


def build_case_pediatria(rng: random.Random, complete: bool) -> Tuple[str, Dict[str, Any]]:
    if maybe(rng, 0.5):
        age_text = f"{rng.choice([6, 12, 18, 24, 30])} meses"
    else:
        age_text = f"{rng.choice([1, 2])} anos"
    lat = rng.choice(["OD", "OE", "AO"])
    rr_status, rr_phrase = red_reflex_text(rng, lat)

    c1 = f"Criança {age_text}."
    c2 = rr_phrase
    c3 = "Encaminho com prioridade para oftalmopediatria."

    if complete:
        parts = [c1, c2, c3]
        extracted = {
            "lateralidade": lat,
            "tempo_evolucao": None,
            "acuidade_visual": {"od": None, "oe": None, "tipo": None, "com_correcao": None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": rr_status,
        }
    else:
        parts = [c1, "Encaminho para avaliação oftalmológica pediátrica."]
        if maybe(rng, 0.5):
            parts.append("Sem descrição do teste do olhinho.")
        if maybe(rng, 0.3):
            parts[0] = "Criança."

        extracted = {
            "lateralidade": None,
            "tempo_evolucao": None,
            "acuidade_visual": {"od": None, "oe": None, "tipo": None, "com_correcao": None},
            "refracao_mencao": None,
            "refratariedade_nao_melhora_com_oculos": None,
            "impacto_funcional": [],
            "pio_mmHg": {"od": None, "oe": None},
            "fundoscopia": {"mencao": None, "achados": []},
            "diabetes_status": {"mencao": False, "tempo_doenca": None, "hba1c": None, "insulina": None},
            "metamorfopsia": None,
            "teste_olhinho_reflexo_vermelho": None,
        }

    text = noisy_join(rng, swap_order(rng, parts))
    text = maybe_make_typos(rng, text)
    return text, extracted


QUEUE_BUILDERS = {
    "CATARATA": build_case_catarata,
    "GLAUCOMA": build_case_glaucoma,
    "RETINA_DM": build_case_retina_dm,
    "DMRI": build_case_dmri,
    "PEDIATRIA": build_case_pediatria,
}

DEFAULT_DISTRIBUTION = [
    ("CATARATA", 0.40),
    ("GLAUCOMA", 0.25),
    ("RETINA_DM", 0.25),
    ("PEDIATRIA", 0.07),
    ("DMRI", 0.03),
]

DEFAULT_PRIORITY = {
    "CATARATA": [("rotina", 0.8), ("preferencial", 0.2)],
    "GLAUCOMA": [("preferencial", 0.7), ("rotina", 0.2), ("urgente", 0.1)],
    "RETINA_DM": [("rotina", 0.6), ("preferencial", 0.35), ("urgente", 0.05)],
    "PEDIATRIA": [("urgente", 0.7), ("preferencial", 0.3)],
    "DMRI": [("urgente", 0.8), ("preferencial", 0.2)],
}


def simplistic_rewrite(text: str, missing: List[str]) -> str:
    if not missing:
        return (text or "").strip()
    wanted = ", ".join(missing)
    return f"PENDÊNCIA: Completar campos obrigatórios ({wanted}). Texto original: {(text or '').strip()}"


def build_row(
    *,
    rid: str,
    municipality: str,
    care_level: str,
    queue: str,
    priority: str,
    text: str,
    extracted: Dict[str, Any],
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    res = rules_engine.evaluate_request(text=text, target_queue=queue, extracted=extracted, cfg=cfg)

    gold = {
        "rewrite_justificativa": simplistic_rewrite(text, res.labels.get("missing_fields", [])),
        "feedback_para_solicitante": res.feedback,
    }

    return {
        "id": rid,
        "locale": "pt-BR",
        "context": {"system": "SISREG", "country": "BR", "municipality_hint": municipality, "care_level": care_level},
        "input": {"texto_solicitacao": text},
        "targets": {"target_queue": queue, "priority_hint": priority},
        "extracted": extracted,
        "rules_eval": res.rules_eval,
        "labels": res.labels,
        "gold": gold,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaml", required=True, help="Path to checklist_v1.yaml")
    ap.add_argument("--out", required=True, help="Output JSONL path")
    ap.add_argument("--n", type=int, default=300, help="Number of examples")
    ap.add_argument("--seed", type=int, default=42, help="Random seed")
    ap.add_argument("--municipality", default="Rio de Janeiro", help="Context municipality hint")
    ap.add_argument("--care_level", default="APS", help="APS|AMB|HOSP|OUTRO")
    ap.add_argument("--complete_ratio", type=float, default=0.5, help="Fraction of complete samples (0..1)")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    cfg = load_yaml(args.yaml)

    rows: List[Dict[str, Any]] = []

    n_complete = int(args.n * args.complete_ratio)
    n_incomplete = args.n - n_complete

    plan: List[Tuple[str, bool]] = []
    for _ in range(n_complete):
        q = pick_weighted(rng, DEFAULT_DISTRIBUTION)
        plan.append((q, True))
    for _ in range(n_incomplete):
        q = pick_weighted(rng, DEFAULT_DISTRIBUTION)
        plan.append((q, False))

    rng.shuffle(plan)

    for i, (queue, complete) in enumerate(plan, start=1):
        builder = QUEUE_BUILDERS[queue]
        text, extracted = builder(rng, complete)

        priority = pick_weighted(rng, DEFAULT_PRIORITY[queue])
        rid = f"oph_v1_{i:06d}"

        row = build_row(
            rid=rid,
            municipality=args.municipality,
            care_level=args.care_level,
            queue=queue,
            priority=priority,
            text=text,
            extracted=extracted,
            cfg=cfg,
        )
        rows.append(row)

    write_jsonl(args.out, rows)
    print(f"OK: generated {len(rows)} rows -> {args.out}")
    print(f"Complete: {n_complete} | Incomplete: {n_incomplete} | Seed: {args.seed}")


if __name__ == "__main__":
    main()
