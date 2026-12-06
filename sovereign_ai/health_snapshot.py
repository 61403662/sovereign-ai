"""Aggregate /health payload and config boundary fields (AI-20 / C3)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from sovereign_ai.ask.audit import audit_enabled
from sovereign_ai.ask.rag_reject import rag_max_distance_config, rag_reject_health_fields
from sovereign_ai.bom.db import (
    bom_db_is_external,
    bom_read_only_enforced,
    database_ready,
    db_path,
)
from sovereign_ai.bom.nl_format import sql_nl_format_enabled
from sovereign_ai.config_loaders import load_rag_config, models_config_source
from sovereign_ai.ingest.manifest import manifest_health_fields
from sovereign_ai.ollama_boundary import ollama_health_fields, rag_health_fields
from sovereign_ai.paths import repo_root


def config_health_fields(root: Path | None = None) -> dict[str, Any]:
    """Which config files and storage paths define runtime boundaries."""
    root = root or repo_root()
    rag = load_rag_config(root)
    src = models_config_source(root)
    cap = rag_max_distance_config(root)
    return {
        "models_config_file": f"config/{src}",
        "models_config_from_example": src == "models.example.yaml",
        "rag_config_file": "config/rag.yaml",
        "chroma_persist_dir": "storage/chroma",
        "rag_chunk_size": rag.get("chunk_size"),
        "rag_chunk_overlap": rag.get("chunk_overlap"),
        "rag_top_k": rag.get("top_k"),
        "rag_max_distance_effective": cap,
        "env_sovereign_bom_db": bool((os.environ.get("SOVEREIGN_BOM_DB") or "").strip()),
        "env_sovereign_rag_max_distance": bool(
            (os.environ.get("SOVEREIGN_RAG_MAX_DISTANCE") or "").strip()
        ),
        "env_sovereign_ask_audit": audit_enabled(),
        "env_sovereign_ollama_local_only": (
            (os.environ.get("SOVEREIGN_OLLAMA_LOCAL_ONLY") or "").strip().lower()
            in ("1", "true", "yes", "on")
        ),
    }


def collect_health_payload(root: Path | None = None) -> dict[str, Any]:
    root = root or repo_root()
    payload: dict[str, Any] = {
        "ok": True,
        "bom_db": database_ready(root),
        "bom_db_path": str(db_path(root)),
        "bom_db_external": bom_db_is_external(),
        "bom_read_only": bom_read_only_enforced(),
        "sql_nl_format": sql_nl_format_enabled(),
        "ask_audit": audit_enabled(),
    }
    payload.update(config_health_fields(root))
    payload.update(ollama_health_fields(root))
    payload.update(rag_health_fields(root))
    payload.update(manifest_health_fields(root))
    payload.update(rag_reject_health_fields(root))
    oll = payload.get("ollama_local_only")
    ok = payload.get("ollama_local_ok")
    if oll and ok is False:
        payload["ok"] = False
        payload["error"] = (
            "SOVEREIGN_OLLAMA_LOCAL_ONLY=1 但 ollama_base_url 非环回；"
            "请改 config/models.yaml 或关闭该环境变量"
        )
    return payload


def main(argv: list[str] | None = None) -> int:
    _ = argv
    try:
        payload = collect_health_payload()
    except FileNotFoundError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())