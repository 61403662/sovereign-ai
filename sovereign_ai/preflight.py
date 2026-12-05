"""Deploy stack preflight — quick readiness checks (AI-19 / C2)."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from sovereign_ai.bom.db import database_ready, db_path
from sovereign_ai.chroma_store import ChromaStore
from sovereign_ai.config_loaders import load_models_config, load_rag_config
from sovereign_ai.ingest.manifest import manifest_health_fields
from sovereign_ai.ollama_boundary import ollama_health_fields, validate_ollama_base_url
from sovereign_ai.paths import repo_root


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str
    level: str = "fail"  # fail | warn | ok


def _check_config(root: Path) -> list[CheckResult]:
    out: list[CheckResult] = []
    models_local = root / "config" / "models.yaml"
    if models_local.is_file():
        out.append(CheckResult("config_models", True, str(models_local), "ok"))
    else:
        example = root / "config" / "models.example.yaml"
        if example.is_file():
            out.append(
                CheckResult(
                    "config_models",
                    True,
                    f"using example (copy to models.yaml on Deploy): {example.name}",
                    "warn",
                )
            )
        else:
            out.append(CheckResult("config_models", False, "missing models.yaml", "fail"))
    rag = root / "config" / "rag.yaml"
    if rag.is_file():
        out.append(CheckResult("config_rag", True, str(rag.relative_to(root)), "ok"))
    else:
        out.append(CheckResult("config_rag", False, "missing config/rag.yaml", "fail"))
    return out


def _check_bom(root: Path) -> CheckResult:
    path = db_path(root)
    if not path.is_file():
        return CheckResult(
            "bom_sqlite",
            False,
            f"not found: {path}",
            "fail",
        )
    if not database_ready(root):
        return CheckResult(
            "bom_sqlite",
            False,
            f"empty or invalid schema: {path}",
            "fail",
        )
    return CheckResult("bom_sqlite", True, str(path), "ok")


def _check_chroma(root: Path) -> CheckResult:
    try:
        rag = load_rag_config(root)
        collection = str(rag.get("collection", "default"))
        store = ChromaStore(root / "storage" / "chroma", collection)
        n = len(store.list_chunk_ids())
    except Exception as e:  # noqa: BLE001 — report as preflight fail
        return CheckResult("chroma_index", False, f"{e!s}", "fail")
    if n < 1:
        return CheckResult(
            "chroma_index",
            False,
            f"collection {collection!r} has 0 chunks — run ingest",
            "fail",
        )
    return CheckResult("chroma_index", True, f"{collection}: {n} chunks", "ok")


def _check_manifest(root: Path) -> CheckResult:
    fields = manifest_health_fields(root)
    if not fields.get("ingest_manifest"):
        return CheckResult(
            "ingest_manifest",
            False,
            "no storage/ingest_manifest.json — run ingest",
            "warn",
        )
    files = fields.get("ingest_manifest_files")
    chunks = fields.get("ingest_manifest_chunks")
    return CheckResult(
        "ingest_manifest",
        True,
        f"files={files} chunks={chunks}",
        "ok",
    )


def _ollama_name_base(name: str) -> str:
    return (name or "").split(":", 1)[0].strip()


def _ollama_model_available(names: set[str], wanted: str) -> bool:
    """Match config name to Ollama tags (exact, or same base before ':')."""
    if not wanted:
        return True
    if wanted in names:
        return True
    base = _ollama_name_base(wanted)
    for n in names:
        if not n:
            continue
        if n == wanted or _ollama_name_base(n) == base:
            return True
    return False


def _check_ollama(root: Path) -> list[CheckResult]:
    out: list[CheckResult] = []
    fields = ollama_health_fields(root)
    base = str(fields.get("ollama_base_url", ""))
    chat = str(fields.get("ollama_chat_model", ""))
    embed = str(fields.get("ollama_embed_model", ""))
    try:
        validate_ollama_base_url(base)
        boundary_ok = True
    except ValueError as e:
        boundary_ok = False
        out.append(CheckResult("ollama_boundary", False, str(e), "fail"))
    if boundary_ok:
        local_only = fields.get("ollama_local_only")
        out.append(
            CheckResult(
                "ollama_boundary",
                True,
                f"{base} local_only={local_only}",
                "ok",
            )
        )
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.get(f"{base.rstrip('/')}/api/tags")
            r.raise_for_status()
            data = r.json()
    except Exception as e:  # noqa: BLE001
        out.append(
            CheckResult(
                "ollama_ping",
                False,
                f"cannot reach {base!r}: {e!s}",
                "fail",
            )
        )
        return out
    names = {
        str(m.get("name"))
        for m in data.get("models") or []
        if isinstance(m, dict) and m.get("name")
    }
    missing = [
        m for m in (chat, embed) if m and not _ollama_model_available(names, m)
    ]
    if missing:
        out.append(
            CheckResult(
                "ollama_models",
                False,
                f"pull missing: {', '.join(missing)}",
                "fail",
            )
        )
    else:
        out.append(
            CheckResult(
                "ollama_models",
                True,
                f"chat={chat!r} embed={embed!r}",
                "ok",
            )
        )
    out.append(CheckResult("ollama_ping", True, "GET /api/tags OK", "ok"))
    return out


def run_preflight(root: Path | None = None) -> list[CheckResult]:
    root = root or repo_root()
    results: list[CheckResult] = []
    results.extend(_check_config(root))
    results.append(_check_bom(root))
    results.append(_check_chroma(root))
    results.append(_check_manifest(root))
    results.extend(_check_ollama(root))
    return results


def preflight_summary(results: list[CheckResult]) -> dict[str, Any]:
    fails = [r for r in results if not r.ok and r.level == "fail"]
    warns = [r for r in results if r.level == "warn" or (not r.ok and r.level == "warn")]
    return {
        "ok": len(fails) == 0,
        "fail_count": len(fails),
        "warn_count": len(warns),
        "checks": results,
    }


def format_report(results: list[CheckResult]) -> str:
    lines: list[str] = []
    for r in results:
        if not r.ok and r.level == "fail":
            tag = "FAIL"
        elif r.level == "warn" or (not r.ok and r.level == "warn"):
            tag = "WARN"
        else:
            tag = "OK"
        lines.append(f"[{tag}] {r.name}: {r.detail}")
    summary = preflight_summary(results)
    lines.append("")
    if summary["ok"]:
        lines.append(
            f"preflight: OK ({len(results)} checks, {summary['warn_count']} warn)"
        )
    else:
        lines.append(
            f"preflight: FAIL ({summary['fail_count']} failed, "
            f"{summary['warn_count']} warn)"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    _ = argv
    try:
        root = repo_root()
    except FileNotFoundError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    results = run_preflight(root)
    print(format_report(results))
    return 0 if preflight_summary(results)["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())