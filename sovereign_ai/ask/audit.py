"""Append-only local ask audit (optional, gitignored under storage/)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_ai.paths import repo_root

_ENV = "SOVEREIGN_ASK_AUDIT"


def audit_enabled() -> bool:
    v = (os.environ.get(_ENV) or "0").strip().lower()
    return v in ("1", "true", "yes", "on")


def audit_log_path(root: Path | None = None) -> Path:
    root = root or repo_root()
    return root / "storage" / "audit" / "ask.jsonl"


def append_ask_audit(
    question: str,
    result: dict[str, Any],
    *,
    root: Path | None = None,
    clarify_choice: str | None = None,
) -> None:
    if not audit_enabled():
        return
    path = audit_log_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "clarify_choice": clarify_choice,
        "ok": result.get("ok"),
        "route": result.get("route"),
        "routes": result.get("routes"),
        "intent": result.get("intent"),
        "error": result.get("error"),
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")