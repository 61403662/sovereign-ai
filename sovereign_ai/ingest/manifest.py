"""Ingest manifest: which md files were indexed and when (AI-16 / A3)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_ai.config_loaders import load_rag_config
from sovereign_ai.paths import repo_root

MANIFEST_VERSION = 1
MANIFEST_REL = "storage/ingest_manifest.json"


def manifest_path(root: Path | None = None) -> Path:
    root = root or repo_root()
    return root / MANIFEST_REL


def _mtime_record(path: Path) -> dict[str, Any]:
    st = path.stat()
    mtime = float(st.st_mtime)
    return {
        "mtime": mtime,
        "mtime_iso": datetime.fromtimestamp(mtime, tz=timezone.utc).isoformat(),
        "size_bytes": int(st.st_size),
    }


def build_manifest_payload(
    root: Path,
    *,
    collection: str,
    chunk_size: int,
    chunk_overlap: int,
    file_chunk_counts: dict[str, int],
    raw_paths: list[Path],
) -> dict[str, Any]:
    files: list[dict[str, Any]] = []
    path_by_rel = {p.relative_to(root).as_posix(): p for p in raw_paths}
    for rel in sorted(file_chunk_counts):
        src = path_by_rel.get(rel)
        row: dict[str, Any] = {
            "path": rel,
            "chunks": int(file_chunk_counts[rel]),
        }
        if src is not None and src.is_file():
            row.update(_mtime_record(src))
        files.append(row)
    total = sum(file_chunk_counts.values())
    return {
        "version": MANIFEST_VERSION,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "collection": collection,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "total_chunks": total,
        "file_count": len(files),
        "files": files,
    }


def write_ingest_manifest(
    root: Path,
    *,
    collection: str,
    chunk_size: int,
    chunk_overlap: int,
    file_chunk_counts: dict[str, int],
    raw_paths: list[Path],
) -> Path:
    payload = build_manifest_payload(
        root,
        collection=collection,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        file_chunk_counts=file_chunk_counts,
        raw_paths=raw_paths,
    )
    out = manifest_path(root)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def load_ingest_manifest(root: Path | None = None) -> dict[str, Any] | None:
    path = manifest_path(root)
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid manifest in {path}")
    return data


def manifest_health_fields(root: Path | None = None) -> dict[str, Any]:
    root = root or repo_root()
    data = load_ingest_manifest(root)
    if data is None:
        return {
            "ingest_manifest": False,
            "ingest_manifest_path": str(manifest_path(root)),
        }
    return {
        "ingest_manifest": True,
        "ingest_manifest_path": str(manifest_path(root)),
        "ingest_manifest_at": data.get("ingested_at"),
        "ingest_manifest_files": data.get("file_count"),
        "ingest_manifest_chunks": data.get("total_chunks"),
        "ingest_manifest_collection": data.get("collection"),
    }


def _resolve_rel_path(root: Path, rel: str) -> Path:
    return root / rel.replace("\\", "/")


def stale_files_vs_disk(root: Path, data: dict[str, Any]) -> list[str]:
    stale: list[str] = []
    for row in data.get("files") or []:
        if not isinstance(row, dict):
            continue
        rel = str(row.get("path") or "")
        mtime = row.get("mtime")
        if not rel or mtime is None:
            continue
        path = _resolve_rel_path(root, rel)
        if not path.is_file():
            stale.append(rel)
            continue
        if abs(path.stat().st_mtime - float(mtime)) > 1e-6:
            stale.append(rel)
    return stale


def run_ingest_status(*, json_output: bool = False) -> int:
    root = repo_root()
    data = load_ingest_manifest(root)
    if data is None:
        print("尚无 ingest_manifest；请先运行: python -m sovereign_ai.ingest", file=sys.stderr)
        return 1
    if json_output:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    print(f"manifest: {manifest_path(root)}")
    print(f"ingested_at: {data.get('ingested_at')}")
    print(f"collection: {data.get('collection')!r}")
    print(f"total_chunks: {data.get('total_chunks')}  files: {data.get('file_count')}")
    stale = stale_files_vs_disk(root, data)
    if stale:
        print(f"stale_on_disk: {len(stale)} file(s) changed or missing since last ingest")
        for rel in stale[:20]:
            print(f"  - {rel}")
        if len(stale) > 20:
            print(f"  ... and {len(stale) - 20} more")
    else:
        print("stale_on_disk: none (mtimes match manifest)")
    print("files:")
    for row in data.get("files") or []:
        if not isinstance(row, dict):
            continue
        print(
            f"  {row.get('chunks', '?'):>4} chunks  "
            f"{row.get('mtime_iso', '')}  {row.get('path')}"
        )
    return 0