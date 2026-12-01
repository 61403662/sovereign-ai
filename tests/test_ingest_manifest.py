import json
import time

from sovereign_ai.ingest.manifest import (
    build_manifest_payload,
    load_ingest_manifest,
    manifest_health_fields,
    manifest_path,
    run_ingest_status,
    stale_files_vs_disk,
    write_ingest_manifest,
)


def test_write_and_load_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr("sovereign_ai.ingest.manifest.repo_root", lambda: tmp_path)
    raw = tmp_path / "data" / "raw"
    raw.mkdir(parents=True)
    md = raw / "sample.md"
    md.write_text("# T\n\nbody", encoding="utf-8")
    time.sleep(0.01)
    write_ingest_manifest(
        tmp_path,
        collection="default",
        chunk_size=512,
        chunk_overlap=64,
        file_chunk_counts={"data/raw/sample.md": 1},
        raw_paths=[md],
    )
    path = manifest_path(tmp_path)
    assert path.is_file()
    data = load_ingest_manifest(tmp_path)
    assert data is not None
    assert data["total_chunks"] == 1
    assert data["files"][0]["path"] == "data/raw/sample.md"
    assert data["files"][0]["chunks"] == 1
    assert "mtime" in data["files"][0]


def test_stale_detection(tmp_path):
    raw = tmp_path / "data" / "raw" / "a.md"
    raw.parent.mkdir(parents=True)
    raw.write_text("x", encoding="utf-8")
    data = build_manifest_payload(
        tmp_path,
        collection="c",
        chunk_size=10,
        chunk_overlap=0,
        file_chunk_counts={"data/raw/a.md": 1},
        raw_paths=[raw],
    )
    assert not stale_files_vs_disk(tmp_path, data)
    time.sleep(1.05)
    raw.write_text("xy", encoding="utf-8")
    assert stale_files_vs_disk(tmp_path, data) == ["data/raw/a.md"]


def test_ingest_status_human(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("sovereign_ai.ingest.manifest.repo_root", lambda: tmp_path)
    payload = {
        "ingested_at": "2025-01-01T00:00:00+00:00",
        "collection": "default",
        "total_chunks": 2,
        "file_count": 1,
        "files": [{"path": "data/raw/x.md", "chunks": 2, "mtime_iso": "2025-01-01T00:00:00+00:00"}],
    }
    manifest_path(tmp_path).parent.mkdir(parents=True, exist_ok=True)
    manifest_path(tmp_path).write_text(json.dumps(payload), encoding="utf-8")
    code = run_ingest_status()
    out = capsys.readouterr().out
    assert code == 0
    assert "total_chunks: 2" in out
    assert "data/raw/x.md" in out


def test_manifest_health_fields_missing(tmp_path, monkeypatch):
    monkeypatch.setattr("sovereign_ai.ingest.manifest.repo_root", lambda: tmp_path)
    fields = manifest_health_fields(tmp_path)
    assert fields["ingest_manifest"] is False


def test_manifest_health_fields_present(tmp_path, monkeypatch):
    monkeypatch.setattr("sovereign_ai.ingest.manifest.repo_root", lambda: tmp_path)
    manifest_path(tmp_path).parent.mkdir(parents=True, exist_ok=True)
    manifest_path(tmp_path).write_text(
        json.dumps({"ingested_at": "t", "file_count": 3, "total_chunks": 10, "collection": "default"}),
        encoding="utf-8",
    )
    fields = manifest_health_fields(tmp_path)
    assert fields["ingest_manifest"] is True
    assert fields["ingest_manifest_chunks"] == 10