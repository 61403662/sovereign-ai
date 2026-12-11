"""Restore inspection sample md + re-ingest (Windows-safe alternative to .ps1)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    src = ROOT / "data" / "samples" / "incoming-inspection-sample.md"
    dst = ROOT / "data" / "raw" / "incoming-inspection-sample.md"
    shutil.copyfile(src, dst)
    print(f"Restored {dst.name} from samples.")
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    if not py.is_file():
        py = Path(sys.executable)
    r = subprocess.run([str(py), "-m", "sovereign_ai.ingest"], cwd=ROOT)
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())