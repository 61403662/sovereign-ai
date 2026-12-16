"""Run questions from eval/*.jsonl against ask_question and check expectations."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Callable

from sovereign_ai.eval.grading import QaCase, QaVerdict, grade_case, load_jsonl
from sovereign_ai.paths import repo_root


def run_qa_file(
    path: Path,
    ask_fn: Callable[[str], dict[str, Any]] | None = None,
) -> list[QaVerdict]:
    if ask_fn is None:
        from sovereign_ai.ask.runner import ask_question

        ask_fn = ask_question
    cases = load_jsonl(path)
    return [grade_case(c, ask_fn(c.question)) for c in cases]


def _disable_clarify_for_eval(paths: list[Path]) -> bool:
    """Regression qa/fan sets keep clarify off; clarify_trigger.jsonl tests clarify on."""
    return not any("clarify_trigger" in p.name for p in paths)


def _enable_auto_compound_for_eval(paths: list[Path]) -> bool:
    return any("auto_compound" in p.name for p in paths)


def _external_bom_db_for_eval(root: Path, paths: list[Path]) -> str | None:
    if not any("external_bom" in p.name for p in paths):
        return None
    db = root / "data" / "samples" / "fan" / "fan_bom.external.example.db"
    return str(db.resolve()) if db.is_file() else None


def _force_auto_compound_off_for_eval(paths: list[Path]) -> bool:
    """clarify_trigger / regression must not inherit AUTO_COMPOUND=1 from the shell."""
    if _enable_auto_compound_for_eval(paths):
        return False
    if any("clarify_trigger" in p.name for p in paths):
        return True
    return _disable_clarify_for_eval(paths)


def _make_model_only_ask(root: Path) -> Callable[[str], dict[str, Any]]:
    from sovereign_ai.ollama_boundary import make_ollama_client

    client = make_ollama_client(root)
    print(f"Model-only eval (no retrieval): {client.chat_model}")

    def ask(question: str) -> dict[str, Any]:
        answer = client.chat([{"role": "user", "content": question}], temperature=0)
        return {"ok": True, "route": "model_only", "answer": answer, "citations": []}

    return ask


def _run_paths(
    paths: list[Path],
    quiet: bool,
    ask_fn: Callable[[str], dict[str, Any]] | None = None,
) -> int:
    # Stable keyword checks: SQL uses template answers even when sql_nl_format: true
    # or SOVEREIGN_SQL_NL_FORMAT=1 is set in the shell.
    prev = os.environ.get("SOVEREIGN_SQL_NL_FORMAT")
    os.environ["SOVEREIGN_SQL_NL_FORMAT"] = "0"
    prev_clarify = os.environ.get("SOVEREIGN_CLARIFY")
    if _disable_clarify_for_eval(paths):
        os.environ["SOVEREIGN_CLARIFY"] = "0"
    prev_auto = os.environ.get("SOVEREIGN_AUTO_COMPOUND")
    if _enable_auto_compound_for_eval(paths):
        os.environ["SOVEREIGN_AUTO_COMPOUND"] = "1"
    elif _force_auto_compound_off_for_eval(paths):
        os.environ["SOVEREIGN_AUTO_COMPOUND"] = "0"
    prev_bom_db = os.environ.get("SOVEREIGN_BOM_DB")
    ext_db = _external_bom_db_for_eval(repo_root(), paths)
    if ext_db:
        os.environ["SOVEREIGN_BOM_DB"] = ext_db
    total_passed = 0
    total_cases = 0
    exit_code = 0
    try:
        for path in paths:
            if not path.is_file():
                print(f"missing file: {path}", file=sys.stderr)
                exit_code = 2
                break
            verdicts = run_qa_file(path, ask_fn=ask_fn)
            passed = sum(1 for v in verdicts if v.passed)
            failed = len(verdicts) - passed
            total_passed += passed
            total_cases += len(verdicts)
            if failed:
                exit_code = 1
            for v in verdicts:
                status = "PASS" if v.passed else "FAIL"
                if not quiet or not v.passed:
                    print(f"[{status}] L{v.case.line_no}: {v.case.question}")
                    if not v.passed:
                        print(f"        {v.detail}")
            print(f"\n{passed}/{len(verdicts)} passed, {failed} failed — {path.name}\n")
        print(f"=== total {total_passed}/{total_cases} passed ===")
    finally:
        if prev is None:
            os.environ.pop("SOVEREIGN_SQL_NL_FORMAT", None)
        else:
            os.environ["SOVEREIGN_SQL_NL_FORMAT"] = prev
        if prev_clarify is None:
            os.environ.pop("SOVEREIGN_CLARIFY", None)
        else:
            os.environ["SOVEREIGN_CLARIFY"] = prev_clarify
        if prev_auto is None:
            os.environ.pop("SOVEREIGN_AUTO_COMPOUND", None)
        else:
            os.environ["SOVEREIGN_AUTO_COMPOUND"] = prev_auto
        if prev_bom_db is None:
            os.environ.pop("SOVEREIGN_BOM_DB", None)
        else:
            os.environ["SOVEREIGN_BOM_DB"] = prev_bom_db
    return exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local QA evaluations")
    parser.add_argument(
        "jsonl",
        nargs="?",
        default=None,
        help="Path to qa JSONL (default: eval/qa.sample.jsonl)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run eval/qa.sample.jsonl then eval/fan_qa.example.jsonl",
    )
    parser.add_argument("-q", "--quiet", action="store_true", help="Only print summary")
    parser.add_argument(
        "--model-only",
        action="store_true",
        help="Send only the question to the configured chat model, without retrieval",
    )
    args = parser.parse_args(argv)
    if args.model_only and (args.all or args.jsonl is None):
        parser.error("--model-only requires an explicit JSONL path and cannot be used with --all")

    root = repo_root()
    if args.all:
        paths = [root / "eval" / "qa.sample.jsonl", root / "eval" / "fan_qa.example.jsonl"]
        return _run_paths(paths, args.quiet)

    path = Path(args.jsonl) if args.jsonl else root / "eval" / "qa.sample.jsonl"
    ask_fn = _make_model_only_ask(root) if args.model_only else None
    return _run_paths([path], args.quiet, ask_fn)