"""Deploy walkthrough EX5: probe phases with-doc / after-base (no PowerShell Chinese argv)."""

from __future__ import annotations

import argparse
import sys

from sovereign_ai.ask.runner import ask_question


def _has_zt(answer: str) -> bool:
    return "ZT-" in answer or "zt-" in answer.lower()


def _cites_probe(citations: list) -> bool:
    for c in citations:
        src = str(c.get("source") or "").replace("\\", "/")
        if "p1-synthetic-train-rule.md" in src:
            return True
    return False


def phase_with_doc() -> int:
    q1 = "P1 探针里到货批号前缀是什么？"
    r1 = ask_question(q1)
    if not r1.get("ok"):
        print(f"FAIL: ask failed: {r1.get('error')}", file=sys.stderr)
        return 1
    a1 = str(r1.get("answer") or "")
    if not _has_zt(a1):
        print(f"FAIL: expected ZT- in answer, got: {a1[:200]!r}", file=sys.stderr)
        return 1
    if not _cites_probe(list(r1.get("citations") or [])):
        print(f"FAIL: expected citation p1-synthetic-train-rule.md, got {r1.get('citations')!r}", file=sys.stderr)
        return 1
    print("PASS with-doc:", q1)

    q2 = "没有 ZT- 前缀的批号能入库吗？"
    r2 = ask_question(q2)
    if not r2.get("ok"):
        print(f"FAIL: ask failed: {r2.get('error')}", file=sys.stderr)
        return 1
    a2 = str(r2.get("answer") or "")
    if not any(x in a2 for x in ("不得", "不能", "不可", "禁止")):
        print(f"FAIL: expected rejection wording in {a2[:200]!r}", file=sys.stderr)
        return 1
    if not _cites_probe(list(r2.get("citations") or [])):
        print(f"FAIL: expected citation on q2, got {r2.get('citations')!r}", file=sys.stderr)
        return 1
    print("PASS with-doc:", q2)
    return 0


def phase_after_base() -> int:
    q1 = "P1 探针里到货批号前缀是什么？"
    r1 = ask_question(q1)
    if not r1.get("ok"):
        print(f"FAIL: ask failed: {r1.get('error')}", file=sys.stderr)
        return 1
    a1 = str(r1.get("answer") or "")
    if _has_zt(a1):
        print(f"FAIL: base model must not answer ZT- after doc removed, got: {a1[:200]!r}", file=sys.stderr)
        return 1
    print("PASS after-base (no ZT-):", q1)
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--phase", choices=("with-doc", "after-base"), required=True)
    args = p.parse_args()
    if args.phase == "with-doc":
        return phase_with_doc()
    return phase_after_base()


if __name__ == "__main__":
    raise SystemExit(main())