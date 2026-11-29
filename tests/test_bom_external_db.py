import os
import shutil
from pathlib import Path

from sovereign_ai.bom.db import bom_db_is_external, connect, database_ready, db_path
from sovereign_ai.bom.db import init_database
from sovereign_ai.bom.runner import answer_bom_question
from sovereign_ai.paths import repo_root


def test_external_bom_read_only(tmp_path):
    root = repo_root()
    init_database(root, reset=True)
    ext = tmp_path / "ext.db"
    shutil.copy2(db_path(root), ext)
    import sqlite3

    conn = sqlite3.connect(ext)
    conn.execute(
        "UPDATE supplier_offer SET unit_price = 3.50 "
        "WHERE material_code='M-BLADE-ABS' AND supplier_code='SUP-ALPHA'"
    )
    conn.execute(
        "UPDATE supplier_offer SET unit_price = 3.60 "
        "WHERE material_code='M-BLADE-ABS' AND supplier_code='SUP-BETA'"
    )
    conn.commit()
    conn.close()

    prev_db = os.environ.get("SOVEREIGN_BOM_DB")
    os.environ["SOVEREIGN_BOM_DB"] = str(ext)
    try:
        assert bom_db_is_external()
        assert database_ready(root)
        result = answer_bom_question("做一台 XF-120 材料费多少钱？", root)
        assert result["ok"]
        assert "27.4" in result["answer"]
    finally:
        if prev_db is None:
            os.environ.pop("SOVEREIGN_BOM_DB", None)
        else:
            os.environ["SOVEREIGN_BOM_DB"] = prev_db