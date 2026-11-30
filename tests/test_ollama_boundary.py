import pytest

from sovereign_ai.ollama_boundary import (
    make_ollama_client,
    ollama_health_fields,
    ollama_url_is_allowed,
    validate_ollama_base_url,
)


def test_loopback_allowed_when_local_only(monkeypatch):
    monkeypatch.setenv("SOVEREIGN_OLLAMA_LOCAL_ONLY", "1")
    assert validate_ollama_base_url("http://127.0.0.1:11434") == "http://127.0.0.1:11434"
    assert validate_ollama_base_url("http://localhost:11434") == "http://localhost:11434"


def test_lan_rejected_when_local_only(monkeypatch):
    monkeypatch.setenv("SOVEREIGN_OLLAMA_LOCAL_ONLY", "1")
    with pytest.raises(ValueError, match="环回"):
        validate_ollama_base_url("http://192.168.1.10:11434")
    assert not ollama_url_is_allowed("http://192.168.1.10:11434")


def test_lan_allowed_without_local_only(monkeypatch):
    monkeypatch.delenv("SOVEREIGN_OLLAMA_LOCAL_ONLY", raising=False)
    assert validate_ollama_base_url("http://192.168.1.10:11434") == "http://192.168.1.10:11434"


def test_make_ollama_client_uses_config(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "models.yaml").write_text(
        "ollama_base_url: http://127.0.0.1:11434\n"
        "chat_model: test-chat\n"
        "embed_model: test-embed\n",
        encoding="utf-8",
    )
    (tmp_path / "config" / "rag.yaml").write_text("collection: demo\n", encoding="utf-8")
    monkeypatch.setattr("sovereign_ai.ollama_boundary.repo_root", lambda: tmp_path)
    client = make_ollama_client(tmp_path)
    assert client.base_url == "http://127.0.0.1:11434"
    assert client.chat_model == "test-chat"


def test_health_fields_reflect_local_only(tmp_path, monkeypatch):
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "models.yaml").write_text(
        "ollama_base_url: http://192.168.0.2:11434\n"
        "chat_model: c\n"
        "embed_model: e\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("sovereign_ai.ollama_boundary.repo_root", lambda: tmp_path)
    monkeypatch.setenv("SOVEREIGN_OLLAMA_LOCAL_ONLY", "1")
    fields = ollama_health_fields(tmp_path)
    assert fields["ollama_local_only"] is True
    assert fields["ollama_local_ok"] is False