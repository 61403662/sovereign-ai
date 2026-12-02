from sovereign_ai.ask.rag_reject import (
    build_rag_reject_result,
    rag_max_distance_config,
    should_reject_rag,
)


def test_reject_when_over_cap(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "rag.yaml").write_text("rag_max_distance: 0.3\n", encoding="utf-8")
    monkeypatch.setattr("sovereign_ai.ask.rag_reject.repo_root", lambda: tmp_path)
    hits = [{"distance": 0.45, "source": "a.md", "heading": "H", "text": "x"}]
    reject, dist = should_reject_rag(hits, tmp_path)
    assert reject is True
    assert dist == 0.45


def test_pass_when_under_cap(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "rag.yaml").write_text("rag_max_distance: 0.5\n", encoding="utf-8")
    monkeypatch.setattr("sovereign_ai.ask.rag_reject.repo_root", lambda: tmp_path)
    hits = [{"distance": 0.2}]
    assert should_reject_rag(hits, tmp_path)[0] is False


def test_env_disables(monkeypatch, tmp_path):
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "rag.yaml").write_text("rag_max_distance: 0.1\n", encoding="utf-8")
    monkeypatch.setattr("sovereign_ai.ask.rag_reject.repo_root", lambda: tmp_path)
    monkeypatch.setenv("SOVEREIGN_RAG_MAX_DISTANCE", "off")
    assert rag_max_distance_config(tmp_path) is None
    assert should_reject_rag([{"distance": 0.9}], tmp_path)[0] is False


def test_build_reject_result():
    r = build_rag_reject_result(0.88)
    assert r["rag_rejected"] is True
    assert "未包含" in r["answer"]
    assert r["rag_top_distance"] == 0.88