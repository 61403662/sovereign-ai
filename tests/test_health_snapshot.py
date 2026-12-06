from pathlib import Path

from sovereign_ai.health_snapshot import collect_health_payload, config_health_fields


def _minimal_root(tmp_path: Path) -> Path:
    (tmp_path / "config").mkdir()
    (tmp_path / "storage" / "sqlite").mkdir(parents=True)
    (tmp_path / "config" / "models.yaml").write_text(
        "ollama_base_url: http://127.0.0.1:11434\n"
        "chat_model: c\nembed_model: e\n",
        encoding="utf-8",
    )
    (tmp_path / "config" / "rag.yaml").write_text(
        "collection: demo\nchunk_size: 512\nchunk_overlap: 64\ntop_k: 8\n"
        "rag_max_distance: null\n",
        encoding="utf-8",
    )
    return tmp_path


def test_config_health_fields_models_path(tmp_path: Path):
    root = _minimal_root(tmp_path)
    fields = config_health_fields(root)
    assert fields["models_config_file"] == "config/models.yaml"
    assert fields["models_config_from_example"] is False
    assert fields["rag_config_file"] == "config/rag.yaml"
    assert fields["chroma_persist_dir"] == "storage/chroma"
    assert fields["rag_chunk_size"] == 512


def test_config_health_uses_example_flag(tmp_path: Path):
    root = _minimal_root(tmp_path)
    (root / "config" / "models.yaml").unlink()
    (root / "config" / "models.example.yaml").write_text(
        "ollama_base_url: http://127.0.0.1:11434\nchat_model: c\nembed_model: e\n",
        encoding="utf-8",
    )
    fields = config_health_fields(root)
    assert fields["models_config_from_example"] is True


def test_collect_health_includes_config_block(tmp_path: Path, monkeypatch):
    root = _minimal_root(tmp_path)
    import sqlite3

    db = root / "storage" / "sqlite" / "fan_bom.db"
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE fan_model (model_id TEXT PRIMARY KEY)")
    conn.execute("INSERT INTO fan_model VALUES ('XF-120')")
    conn.commit()
    conn.close()
    monkeypatch.setattr("sovereign_ai.health_snapshot.repo_root", lambda: root)
    monkeypatch.setattr(
        "sovereign_ai.ingest.manifest.load_ingest_manifest",
        lambda _root=None: None,
    )
    payload = collect_health_payload(root)
    assert "models_config_file" in payload
    assert payload["bom_db"] is True
    assert payload["rag_collection"] == "demo"