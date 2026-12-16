#!/usr/bin/env python3
"""Ollama probe via /api/chat (UTF-8 safe; same question as PEFT/merge verify)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
QUESTION_FILE = ROOT / "scripts" / "p1-probe-question.txt"
DEFAULT_MODEL = "qwen2.5:7b-instruct-q4_K_M-p1-zt"


def main() -> int:
    model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
    question = QUESTION_FILE.read_text(encoding="utf-8").strip()
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": question}],
        "stream": False,
        "options": {"temperature": 0, "num_predict": 64},
    }
    print(f"Model: {model}")
    print(f"Q: {question}")
    print("---")
    r = httpx.post("http://127.0.0.1:11434/api/chat", json=payload, timeout=120.0)
    r.raise_for_status()
    content = r.json().get("message", {}).get("content", "")
    print(content)
    ok = "ZT-" in content
    print("---")
    print("PASS (contains ZT-)" if ok else "FAIL (no ZT- in reply)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())