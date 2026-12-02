"""Distance-based RAG reject before LLM (AI-17 / A4)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from sovereign_ai.config_loaders import load_rag_config
from sovereign_ai.paths import repo_root

_ENV = "SOVEREIGN_RAG_MAX_DISTANCE"

# Matches eval / prompt wording; deterministic when retrieval is too weak.
RAG_REJECT_ANSWER = "上下文未包含相关信息。"


def rag_max_distance_config(root: Path | None = None) -> float | None:
    """Return max allowed top-1 distance, or None when rejection is disabled."""
    root = root or repo_root()
    override = (os.environ.get(_ENV) or "").strip()
    if override:
        low = override.lower()
        if low in ("0", "false", "off", "no"):
            return None
        return float(override)
    rag = load_rag_config(root)
    raw = rag.get("rag_max_distance")
    if raw is None:
        return None
    return float(raw)


def top_hit_distance(hits: list[dict[str, Any]]) -> float | None:
    if not hits:
        return None
    dist = hits[0].get("distance")
    if dist is None:
        return None
    return float(dist)


def should_reject_rag(hits: list[dict[str, Any]], root: Path | None = None) -> tuple[bool, float | None]:
    cap = rag_max_distance_config(root)
    if cap is None:
        return False, top_hit_distance(hits)
    dist = top_hit_distance(hits)
    if dist is None:
        return False, None
    return dist > cap, dist


def rag_reject_health_fields(root: Path | None = None) -> dict[str, Any]:
    cap = rag_max_distance_config(root)
    return {
        "rag_max_distance": cap,
        "rag_reject_enabled": cap is not None,
    }


def build_rag_reject_result(top_distance: float | None) -> dict[str, Any]:
    return {
        "ok": True,
        "error": None,
        "answer": RAG_REJECT_ANSWER,
        "citations": [],
        "citations_text": "",
        "rag_rejected": True,
        "rag_top_distance": top_distance,
    }