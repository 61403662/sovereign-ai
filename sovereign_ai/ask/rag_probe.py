import json
import sys

from sovereign_ai.ask.runner import probe_rag_top_distance


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("usage: python -m sovereign_ai.ask.rag_probe <question>", file=sys.stderr)
        return 1
    question = " ".join(argv).strip()
    data = probe_rag_top_distance(question)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())