from pathlib import Path

import pytest

from sovereign_ai.preflight import (
    _check_bom,
    _check_config,
    _ollama_model_available,
    preflight_summary,
    run_preflight,
)


def test_ollama_model_available_tag_suffix():
    names = {"nomic-embed-text:latest", "qwen2.5:7b-instruct-q4_K_M"}
    assert _ollama_model_available(names, "nomic-embed-text")
    assert _ollama_model_available(names, "qwen2.5:7b-instruct-q4_K_M")


def test_preflight_config_and_bom_missing(tmp_path: Path, monkeypatch):
    (tmp_path / "config").mkdir()
    (tmp_path / "sovereign_ai").mkdir()
    (tmp_path / "config" / "rag.yaml").write_text("collection: default\n", encoding="utf-8")
    (tmp_path / "config" / "models.example.yaml").write_text(
        "ollama_base_url: http://127.0.0.1:11434\n"
        "chat_model: c\nembed_model: e\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("sovereign_ai.preflight.repo_root", lambda: tmp_path)
    cfg = _check_config(tmp_path)
    assert any(c.name == "config_models" and c.level == "warn" for c in cfg)
    bom = _check_bom(tmp_path)
    assert bom.ok is False


def test_preflight_summary_fails_on_critical():
    from sovereign_ai.preflight import CheckResult

    results = [
        CheckResult("a", True, "ok", "ok"),
        CheckResult("b", False, "bad", "fail"),
    ]
    assert preflight_summary(results)["ok"] is False


def test_run_preflight_mock_ollama(tmp_path: Path, monkeypatch):
    (tmp_path / "config").mkdir()
    (tmp_path / "sovereign_ai").mkdir()
    (tmp_path / "storage" / "sqlite").mkdir(parents=True)
    (tmp_path / "storage" / "chroma").mkdir(parents=True)
    (tmp_path / "config" / "rag.yaml").write_text(
        "collection: default\nchunk_size: 512\nchunk_overlap: 64\n",
        encoding="utf-8",
    )
    (tmp_path / "config" / "models.yaml").write_text(
        "ollama_base_url: http://127.0.0.1:11434\n"
        "chat_model: chat:test\nembed_model: embed:test\n",
        encoding="utf-8",
    )
    # minimal sqlite with fan_model
    import sqlite3

    db = tmp_path / "storage" / "sqlite" / "fan_bom.db"
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE fan_model (model_id TEXT PRIMARY KEY)")
    conn.execute("INSERT INTO fan_model VALUES ('XF-120')")
    conn.commit()
    conn.close()

    monkeypatch.setattr("sovereign_ai.preflight.repo_root", lambda: tmp_path)

    class FakeStore:
        def list_chunk_ids(self):
            return ["c1"]

    monkeypatch.setattr(
        "sovereign_ai.preflight.ChromaStore",
        lambda *_a, **_k: FakeStore(),
    )
    monkeypatch.setattr(
        "sovereign_ai.preflight.manifest_health_fields",
        lambda _root=None: {"ingest_manifest": True, "ingest_manifest_files": 1},
    )

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "models": [
                    {"name": "chat:test"},
                    {"name": "embed:test"},
                ]
            }

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, url):
            return FakeResp()

    monkeypatch.setattr("sovereign_ai.preflight.httpx.Client", FakeClient)

    results = run_preflight(tmp_path)
    assert preflight_summary(results)["ok"] is True