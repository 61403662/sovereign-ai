#!/usr/bin/env python3
"""List duplicate GGUF tensor names (Ollama 0.40+ rejects duplicates at load)."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "storage" / "gguf" / "p1-zt-q4_K_M.gguf"


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    if not path.is_file():
        raise SystemExit(f"Missing GGUF: {path}")

    try:
        from gguf import GGUFReader
    except ImportError:
        raise SystemExit("Install gguf (same env as llama.cpp convert): pip install gguf")

    names = [bytes(t.name).decode("utf-8", errors="replace") for t in GGUFReader(str(path)).tensors]
    dups = sorted(n for n, c in Counter(names).items() if c > 1)
    print(f"file: {path}")
    print(f"tensors: {len(names)}")
    print(f"duplicate names: {dups if dups else 'none'}")
  # norms / output head sanity
    for key in ("output_norm.weight", "output.weight", "token_embd.weight"):
        print(f"  {key}: {sum(1 for n in names if n == key)}")
    return 1 if dups else 0


if __name__ == "__main__":
    raise SystemExit(main())