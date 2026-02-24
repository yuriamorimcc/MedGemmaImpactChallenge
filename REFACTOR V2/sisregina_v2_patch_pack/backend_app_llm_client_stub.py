from __future__ import annotations

import time
from typing import Any, Dict, Optional, Tuple

class LLMError(Exception):
    pass

def llm_extract(*, text: str, queue: str, timeout_s: float = 4.0) -> Tuple[Optional[str], Dict[str, Any]]:
    """Stub for V2: returns (raw_llm_text, meta). Replace body with a real LLM call."""
    start = time.time()
    meta = {
        "llm_used": False,
        "latency_ms": int((time.time() - start) * 1000),
        "error": "LLM_NOT_CONFIGURED",
    }
    return None, meta

def llm_rewrite(*, text: str, queue: str, missing_fields: list[str], timeout_s: float = 8.0) -> Tuple[Optional[str], Dict[str, Any]]:
    """Stub for V2: returns (rewritten_text, meta). Replace body with a real LLM call."""
    start = time.time()
    meta = {
        "llm_used": False,
        "latency_ms": int((time.time() - start) * 1000),
        "error": "LLM_NOT_CONFIGURED",
    }
    return None, meta
