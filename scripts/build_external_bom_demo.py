"""Build data/samples/fan/fan_bom.external.example.db (fictional ERP snapshot)."""

from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path

from sovereign_ai.bom.db import db_path, init_database
from sovereign_ai.paths import repo_root


def main() -> int:
    root = repo_root()
    dest = root / "data" / "samples" / "fan" / "fan_bom.external.example.db"
    dest.parent.mkdir(parents=True, exist_ok=True)
    init_database(root, reset=True)
    src = db_path(root)
    shutil.copy2(src, dest)
    conn = sqlite3.connect(dest)
    try:
        conn.execute(
            """
            UPDATE supplier_offer SET unit_price = 3.50
            WHERE material_code = 'M-BLADE-ABS' AND supplier_code = 'SUP-ALPHA'
            """
        )
        conn.execute(
            """
            UPDATE supplier_offer SET unit_price = 3.60
            WHERE material_code = 'M-BLADE-ABS' AND supplier_code = 'SUP-BETA'
            """
        )
        conn.commit()
    finally:
        conn.close()
    print(f"Wrote {dest} (XF-120 total should be 27.4 vs default 26.7)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())