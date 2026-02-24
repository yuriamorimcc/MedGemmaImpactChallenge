from __future__ import annotations

import json
import random
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .engine import analyze_text, rewrite_text


APP_ROOT = Path(__file__).resolve().parents[1]
CHECKLIST_PATH = (APP_ROOT / ".." / "artifacts" / "checklists" / "checklist_v1.2.yaml").resolve()
BASELINE_DATASET_PATH = (APP_ROOT / ".." / "artifacts" / "datasets" / "dataset_v1_1.jsonl").resolve()
ADVERSARIAL_DATASET_PATH = (APP_ROOT / ".." / "artifacts" / "datasets" / "dataset_v1_1_edge.jsonl").resolve()

app = FastAPI(title="SISREGINA MVP API", version="0.1.0")

# Serve UI (vanilla HTML/JS/CSS) as static files.
# Route: http://127.0.0.1:<port>/ui
app.mount(
    "/ui",
    StaticFiles(directory=str((APP_ROOT / ".." / "ui").resolve()), html=True),
    name="ui",
)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    queue: str = Field(..., min_length=1, description="GLAUCOMA|CATARATA|RETINA_DM|PEDIATRIA|DMRI")


class RewriteRequest(BaseModel):
    text: str = Field(..., min_length=1)
    queue: str = Field(..., min_length=1, description="GLAUCOMA|CATARATA|RETINA_DM|PEDIATRIA|DMRI")


def _load_demo_cases(path: Path) -> list[dict]:
    items: list[dict] = []
    if not path.exists():
        return items
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
                text = ((row.get("input") or {}).get("texto_solicitacao") or "").strip()
                queue = (((row.get("targets") or {}).get("target_queue") or "CATARATA")).strip().upper()
                sample_id = str(row.get("id") or "")
                if text:
                    items.append({"id": sample_id, "queue": queue, "text": text})
            except Exception:
                continue
    return items


_BASELINE_CASES = _load_demo_cases(BASELINE_DATASET_PATH)
_ADVERSARIAL_CASES = _load_demo_cases(ADVERSARIAL_DATASET_PATH)
_MIXED_DEMO_COUNTER = 0


def _pick_demo_case(cases: list[dict], *, seed: str | None, salt: str, index_hint: int = 0) -> dict:
    if not cases:
        return {
            "id": "",
            "queue": "CATARATA",
            "text": "Paciente com baixa visual progressiva. Completar campos clínicos obrigatórios.",
        }
    if seed:
        rng = random.Random(f"{seed}:{salt}:{index_hint}")
        idx = rng.randrange(len(cases))
    else:
        idx = index_hint % len(cases)
    return cases[idx]


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    result = analyze_text(text=req.text, queue=req.queue, checklist_path=CHECKLIST_PATH)
    return result.__dict__


@app.post("/rewrite")
def rewrite(req: RewriteRequest):
    return rewrite_text(text=req.text, queue=req.queue, checklist_path=CHECKLIST_PATH)


@app.get("/demo-case")
def demo_case(kind: str = "mixed", seed: str | None = None):
    k = (kind or "mixed").strip().lower()
    if k not in {"baseline", "adversarial", "mixed"}:
        raise HTTPException(status_code=400, detail="kind must be baseline|adversarial|mixed")

    if k == "baseline":
        case = _pick_demo_case(_BASELINE_CASES, seed=seed, salt="baseline")
        source_kind = "baseline"
    elif k == "adversarial":
        case = _pick_demo_case(_ADVERSARIAL_CASES, seed=seed, salt="adversarial")
        source_kind = "adversarial"
    else:
        global _MIXED_DEMO_COUNTER
        current = _MIXED_DEMO_COUNTER
        _MIXED_DEMO_COUNTER += 1
        source_kind = "baseline" if (current % 2 == 0) else "adversarial"
        cases = _BASELINE_CASES if source_kind == "baseline" else _ADVERSARIAL_CASES
        case = _pick_demo_case(
            cases,
            seed=seed,
            salt=source_kind,
            index_hint=current // 2,
        )

    return {
        "id": case["id"],
        "queue": case["queue"],
        "text": case["text"],
        "source_kind": source_kind,
        "label": "Demo only — synthetic case.",
    }
