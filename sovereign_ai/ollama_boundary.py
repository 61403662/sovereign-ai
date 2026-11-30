"""Ollama endpoint visibility and optional loopback-only enforcement (AI-15 / A2)."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sovereign_ai.config_loaders import load_models_config, load_rag_config
from sovereign_ai.ollama_client import OllamaClient
from sovereign_ai.paths import repo_root

_ENV_LOCAL_ONLY = "SOVEREIGN_OLLAMA_LOCAL_ONLY"


def ollama_local_only_enabled() -> bool:
    v = (os.environ.get(_ENV_LOCAL_ONLY) or "").strip().lower()
    return v in ("1", "true", "yes", "on")


def _is_loopback_host(host: str | None) -> bool:
    h = (host or "").strip().lower()
    return h in ("localhost", "127.0.0.1", "::1", "[::1]", "0:0:0:0:0:0:0:1")


def validate_ollama_base_url(base_url: str) -> str:
    """Return normalized base URL; raise ValueError if LOCAL_ONLY rejects host."""
    url = (base_url or "").strip().rstrip("/")
    if not url:
        raise ValueError("config/models.yaml 缺少 ollama_base_url")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"ollama_base_url 须为 http(s)，当前: {url!r}")
    if ollama_local_only_enabled() and not _is_loopback_host(parsed.hostname):
        raise ValueError(
            f"{_ENV_LOCAL_ONLY}=1 时 ollama_base_url 必须为环回地址 "
            f"(127.0.0.1 / localhost / ::1)，当前: {url!r}"
        )
    return url


def make_ollama_client(root: Path | None = None) -> OllamaClient:
    root = root or repo_root()
    models = load_models_config(root)
    base = validate_ollama_base_url(str(models.get("ollama_base_url", "")))
    return OllamaClient(
        base,
        str(models["chat_model"]),
        str(models["embed_model"]),
    )


def ollama_url_is_allowed(base_url: str) -> bool:
    try:
        validate_ollama_base_url(base_url)
        return True
    except ValueError:
        return False


def ollama_health_fields(root: Path | None = None) -> dict[str, Any]:
    root = root or repo_root()
    models = load_models_config(root)
    base = str(models.get("ollama_base_url", ""))
    local_only = ollama_local_only_enabled()
    return {
        "ollama_base_url": base,
        "ollama_chat_model": str(models.get("chat_model", "")),
        "ollama_embed_model": str(models.get("embed_model", "")),
        "ollama_local_only": local_only,
        "ollama_local_ok": ollama_url_is_allowed(base) if local_only else True,
    }


def rag_health_fields(root: Path | None = None) -> dict[str, Any]:
    root = root or repo_root()
    rag = load_rag_config(root)
    return {"rag_collection": str(rag.get("collection", "default"))}


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    fields = ollama_health_fields(root)
    if fields["ollama_local_only"] and not fields["ollama_local_ok"]:
        print(
            "FAIL: SOVEREIGN_OLLAMA_LOCAL_ONLY=1 但 ollama_base_url 不是环回地址",
            file=sys.stderr,
        )
        print(f"  ollama_base_url={fields['ollama_base_url']!r}", file=sys.stderr)
        return 1
    for key in (
        "ollama_base_url",
        "ollama_chat_model",
        "ollama_embed_model",
        "ollama_local_only",
    ):
        print(f"{key}: {fields[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())