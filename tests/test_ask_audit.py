import json
import os
from pathlib import Path

from sovereign_ai.ask.audit import append_ask_audit, audit_log_path
from sovereign_ai.paths import repo_root


def test_ask_audit_writes_jsonl(tmp_path, monkeypatch):
    monkeypatch.setattr("sovereign_ai.ask.audit.repo_root", lambda: tmp_path)
    monkeypatch.setenv("SOVEREIGN_ASK_AUDIT", "1")
    append_ask_audit(
        "q",
        {"ok": True, "route": "sql", "intent": "estimate_cost"},
        root=tmp_path,
    )
    path = audit_log_path(tmp_path)
    assert path.is_file()
    row = json.loads(path.read_text(encoding="utf-8").strip())
    assert row["question"] == "q"
    assert row["route"] == "sql"