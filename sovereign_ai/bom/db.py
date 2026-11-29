from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from sovereign_ai.paths import repo_root

_ENV_BOM_DB = "SOVEREIGN_BOM_DB"
_ENV_BOM_READ_ONLY = "SOVEREIGN_BOM_READ_ONLY"


def db_path(root: Path | str | None = None) -> Path:
    override = (os.environ.get(_ENV_BOM_DB) or "").strip()
    if override:
        return Path(override).expanduser().resolve()
    if root is None:
        root = repo_root()
    else:
        root = Path(root)
    return root / "storage" / "sqlite" / "fan_bom.db"


def bom_db_is_external() -> bool:
    return bool((os.environ.get(_ENV_BOM_DB) or "").strip())


def bom_read_only_enforced() -> bool:
    if (os.environ.get(_ENV_BOM_READ_ONLY) or "").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    ):
        return True
    return bom_db_is_external()


def bom_citation_text() -> str:
    path = db_path()
    if bom_db_is_external():
        return f"引用来源: {path}（外部 BOM 只读 SQLite，非模型臆测）"
    return "引用来源: storage/sqlite/fan_bom.db（样例 BOM，非模型臆测）"


def connect(root: Path | str | None = None) -> sqlite3.Connection:
    path = db_path(root)
    if not bom_db_is_external():
        path.parent.mkdir(parents=True, exist_ok=True)
    if bom_read_only_enforced():
        conn = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    else:
        conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(root: Path | str | None = None, *, reset: bool = False) -> Path:
    root = Path(root) if root is not None else repo_root()
    path = db_path(root)
    if reset and path.is_file():
        path.unlink()
    path.parent.mkdir(parents=True, exist_ok=True)
    schema = (root / "schema" / "fan_bom.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(path)
    try:
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()
    return path


def init_database(root: Path | str | None = None, *, reset: bool = False) -> Path:
    root = Path(root) if root is not None else repo_root()
    path = init_schema(root, reset=reset)
    seed = (root / "data" / "samples" / "fan" / "seed.example.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(path)
    try:
        conn.executescript(seed)
        conn.commit()
    finally:
        conn.close()
    return path


def database_ready(root: Path | str | None = None) -> bool:
    path = db_path(root)
    if not path.is_file():
        return False
    conn = connect(root)
    try:
        row = conn.execute("SELECT COUNT(*) FROM fan_model").fetchone()
        return bool(row and row[0] > 0)
    finally:
        conn.close()