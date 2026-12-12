"""025 Deploy walkthrough (EX1-EX5). Python UTF-8 — safe on Windows PowerShell 5.1."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

L2_Q = "每批尺寸抽检至少几件？"
MARS_Q = "火星上风机检验标准是什么？"
SQL_Q = "做一台 XF-120 材料费多少钱？"

_PIECE_PAT = re.compile(r"(每批至少抽检\s*)5(\s*件)")


def _python() -> Path:
    for cand in (
        ROOT / ".venv" / "Scripts" / "python.exe",
        ROOT / ".venv" / "bin" / "python",
    ):
        if cand.is_file():
            return cand
    return Path(sys.executable)


def banner(msg: str) -> None:
    print(f"\n========== {msg} ==========", flush=True)


def run(cmd: list[str], *, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=ROOT, env=env)
    if r.returncode != 0:
        raise SystemExit(r.returncode)


def py(*args: str, env: dict[str, str] | None = None) -> None:
    run([str(_python()), *args], env=env)


def pwsh(script: str) -> None:
    run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "scripts" / script),
        ]
    )


def probe_dist(question: str) -> float:
    from sovereign_ai.ask.runner import probe_rag_top_distance

    d = probe_rag_top_distance(question)
    v = d.get("top_distance")
    if v is None:
        raise SystemExit(f"rag_probe missing top_distance for: {question!r}")
    return float(v)


def ex1() -> None:
    banner("025 EX1 re-ingest")
    sample = ROOT / "data" / "samples" / "incoming-inspection-sample.md"
    raw = ROOT / "data" / "raw" / "incoming-inspection-sample.md"
    shutil.copyfile(sample, raw)
    text = raw.read_text(encoding="utf-8")
    if not _PIECE_PAT.search(text):
        raise SystemExit("EX1: sample md missing 5-piece line")
    backup = text
    edited = _PIECE_PAT.sub(r"\g<1>6\2", text, count=1)
    raw.write_text(edited, encoding="utf-8")
    pwsh("ingest-status.ps1")
    py("-m", "sovereign_ai.ingest")
    py("-m", "sovereign_ai.ask", L2_Q)
    raw.write_text(backup, encoding="utf-8")
    py("-m", "sovereign_ai.ingest")
    print("EX1 OK", flush=True)


def ex2() -> None:
    banner("025 EX2 rag_max_distance")
    mars_d = probe_dist(MARS_Q)
    l2_d = probe_dist(L2_Q)
    print(f"mars top_distance={mars_d}  L2 top_distance={l2_d}", flush=True)
    cap = round(l2_d + (mars_d - l2_d) * 0.5, 4) if mars_d > l2_d else 0.35
    env = os.environ.copy()
    env["SOVEREIGN_RAG_MAX_DISTANCE"] = str(cap)
    try:
        pwsh("sovereign-health.ps1")
        py("-m", "sovereign_ai.ask", MARS_Q, env=env)
        py("-m", "sovereign_ai.eval", r"eval\qa.sample.jsonl", env=env)
    finally:
        env.pop("SOVEREIGN_RAG_MAX_DISTANCE", None)
    print("EX2 OK", flush=True)


def ex3() -> None:
    banner("025 EX3 SQL fan")
    py("-m", "sovereign_ai.ask", SQL_Q)
    py("-m", "sovereign_ai.eval", r"eval\fan_qa.example.jsonl")
    print("EX3 OK", flush=True)


def ex4() -> None:
    banner("025 EX4 sql_nl_format")
    env = os.environ.copy()
    env["SOVEREIGN_SQL_NL_FORMAT"] = "1"
    pwsh("sovereign-health.ps1")
    py("-m", "sovereign_ai.ask", SQL_Q, env=env)
    py("-m", "sovereign_ai.eval", "--all")
    print("EX4 OK", flush=True)


def ex5() -> None:
    banner("025 EX5 probe A+B")
    probe_src = ROOT / "data" / "samples" / "p1-synthetic-train-rule.md"
    probe_raw = ROOT / "data" / "raw" / "p1-synthetic-train-rule.md"
    verify = ROOT / "scripts" / "verify_p1_probe_walkthrough.py"
    shutil.copyfile(probe_src, probe_raw)
    try:
        py("-m", "sovereign_ai.ingest")
        py(str(verify), "--phase", "with-doc")
    finally:
        if probe_raw.is_file():
            probe_raw.unlink()
        py("-m", "sovereign_ai.ingest", "--prune")
    py(str(verify), "--phase", "after-base")
    print("EX5 OK (phase C adapter skipped)", flush=True)


class _Utf8Tee:
    """Mirror stdout/stderr to a UTF-8 log (fixes WinPS *> capturing as ANSI)."""

    def __init__(self, stream, file):
        self._stream = stream
        self._file = file

    def write(self, data: str) -> int:
        self._stream.write(data)
        self._file.write(data)
        return len(data)

    def flush(self) -> None:
        self._stream.flush()
        self._file.flush()


def _attach_log(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = path.open("w", encoding="utf-8", newline="\n")
    sys.stdout = _Utf8Tee(sys.stdout, fh)  # type: ignore[assignment]
    sys.stderr = _Utf8Tee(sys.stderr, fh)  # type: ignore[assignment]


def main() -> int:
    os.chdir(ROOT)
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-ex5", action="store_true")
    ap.add_argument("--skip-final-baseline", action="store_true")
    ap.add_argument(
        "--log",
        type=Path,
        default=None,
        help="UTF-8 log file (prefer over PowerShell *> redirect on Windows)",
    )
    args = ap.parse_args()
    if args.log:
        _attach_log(args.log if args.log.is_absolute() else ROOT / args.log)

    ex1()
    ex2()
    ex3()
    ex4()
    if not args.skip_ex5:
        ex5()
    else:
        print("SKIP EX5", flush=True)

    if not args.skip_final_baseline:
        banner("P1 baseline post walkthrough")
        pwsh("deploy-verify-p1-baseline.ps1")

    print("\n025 Deploy walkthrough FINISHED.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())