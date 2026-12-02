import argparse
import sys
from typing import Any

from sovereign_ai.ask.citations import (
    citation_records,
    format_citations,
    select_citation_hits,
)
from sovereign_ai.ask.rerank import (
    coop_ids_from_question,
    effective_top_k,
    ensure_coop_coverage,
    merge_hits,
    missing_coop_ids,
    per_coop_fallback_queries,
    rerank_hits,
    supplemental_embed_queries,
)
from sovereign_ai.chroma_store import ChromaStore
from sovereign_ai.config_loaders import load_rag_config
from sovereign_ai.ollama_boundary import make_ollama_client
from sovereign_ai.paths import repo_root

SYSTEM_PROMPT = (
    "你是本地文档助手。仅根据用户提供的「检索上下文」回答问题。"
    "若上下文不足以回答，请明确说「上下文未包含相关信息」，不要编造。"
    "用户会用日常中文提问，不会指定 Markdown 小节名；请综合所有检索段落作答。"
    "问开发、后端、接口、实现或计划时，优先采用技术实现相关段落（如 Backend Plan、API、routes），"
    "不要把范围/不做什么（Scope）或子计划导航索引当成完整计划。"
    "问 COOP 总体目标或「目标与原则」小节时，以该节正文为准逐条概括；上下文中出现「目标与原则」段落时禁止回答「未直接提及」。"
    "若问题同时提到多个 COOP 工单，须分别根据其各自 plan 的范围/目标段落概括，不得把其一当成另一的子计划或猜测。"
    "上下文若含 Backend Plan / Frontend Plan 等技术小节，以其为准作答；能列条就列条，保留 API 路径与字段名等原文标识。"
    "回答使用简体中文，条理清晰。"
)


def format_context(hits: list[dict]) -> str:
    blocks = []
    for i, h in enumerate(hits, start=1):
        src = h.get("source") or ""
        heading = h.get("heading") or ""
        text = h.get("text") or ""
        blocks.append(f"[{i}] 来源: {src}#{heading}\n{text}")
    return "\n\n".join(blocks)


def retrieve_rag_hits(question: str) -> tuple[list[dict[str, Any]], str | None]:
    """Embed + query + rerank; return (hits, error). error if question empty."""
    question = (question or "").strip()
    if not question:
        return [], "question is required"
    root = repo_root()
    rag = load_rag_config(root)
    base_top_k = int(rag.get("top_k", 5))
    collection = str(rag.get("collection", "default"))
    store = ChromaStore(root / "storage" / "chroma", collection)
    client = make_ollama_client(root)
    q_emb = client.embed(question)
    top_k = effective_top_k(question, base_top_k)
    primary = store.query(q_emb, top_k)
    extra_groups = [
        store.query(client.embed(sq), 4) for sq in supplemental_embed_queries(question)
    ]
    merged = merge_hits(primary, *extra_groups)
    coop_ids = coop_ids_from_question(question)
    for cid in missing_coop_ids(merged, coop_ids):
        for fq in per_coop_fallback_queries(cid):
            merged = merge_hits(merged, store.query(client.embed(fq), 4))
    hits = rerank_hits(question, merged)
    if len(coop_ids) >= 2:
        hits = ensure_coop_coverage(hits, coop_ids)
    return hits, None


def probe_rag_top_distance(question: str) -> dict[str, Any]:
    """Print tuning aid: reranked top-1 cosine distance (requires Chroma + embed)."""
    hits, err = retrieve_rag_hits(question)
    if err:
        return {"ok": False, "error": err}
    from sovereign_ai.ask.rag_reject import rag_max_distance_config, top_hit_distance

    root = repo_root()
    return {
        "ok": True,
        "question": question,
        "top_distance": top_hit_distance(hits),
        "rag_max_distance": rag_max_distance_config(root),
        "top_source": (hits[0].get("source") if hits else None),
        "top_heading": (hits[0].get("heading") if hits else None),
    }


def ask_rag(question: str) -> dict[str, Any]:
    """RAG-only ask (Chroma + Ollama)."""
    question = (question or "").strip()
    if not question:
        return {"ok": False, "error": "question is required", "answer": "", "citations": []}

    root = repo_root()
    rag = load_rag_config(root)
    cite_k = int(rag.get("cite_k", 1))
    cite_same_source = bool(rag.get("cite_same_source_as_top", True))
    coop_ids = coop_ids_from_question(question)

    hits, err = retrieve_rag_hits(question)
    if err:
        return {"ok": False, "error": err, "answer": "", "citations": []}

    from sovereign_ai.ask.rag_reject import build_rag_reject_result, should_reject_rag

    reject, top_dist = should_reject_rag(hits, root)
    if reject:
        return build_rag_reject_result(top_dist)
    if not hits:
        return {
            "ok": False,
            "error": "向量库为空或无可命中段落，请先运行: python -m sovereign_ai.ingest",
            "answer": "",
            "citations": [],
        }

    context = format_context(hits)
    user_content = f"检索上下文:\n\n{context}\n\n问题: {question}"

    client = make_ollama_client(root)
    answer = client.chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]
    )
    cite_hits = select_citation_hits(
        hits,
        cite_k=cite_k,
        same_source_as_top=cite_same_source,
        coop_ids=coop_ids if len(coop_ids) >= 2 else None,
    )
    citations = citation_records(cite_hits)
    citations_text = format_citations(cite_hits)
    return {
        "ok": True,
        "error": None,
        "answer": answer,
        "citations": citations,
        "citations_text": citations_text,
    }


def _ask_compound(question: str) -> dict[str, Any]:
    from sovereign_ai.ask.compound import split_compound_parts
    from sovereign_ai.bom.runner import answer_bom_question

    doc_q, sql_q = split_compound_parts(question)
    rag = ask_rag(doc_q)
    bom = answer_bom_question(sql_q)
    if not rag.get("ok"):
        return rag
    if not bom.get("ok"):
        rag["route"] = "rag"
        return rag

    # Compound: keep SQL on verified template (no NL on the full dual-intent sentence).
    sql_text = str(bom.get("answer") or "")
    answer = (
        "【文档与规程】\n"
        f"{rag.get('answer') or ''}\n\n"
        "【BOM 与价钱】\n"
        f"{sql_text}"
    )
    cites = rag.get("citations_text") or format_citations(rag.get("citations") or [])
    from sovereign_ai.bom.db import bom_citation_text

    bom_line = bom_citation_text()
    citations_text = f"{cites}\n{bom_line}".strip() if cites else bom_line

    return {
        "ok": True,
        "route": "compound",
        "routes": ["rag", "sql"],
        "intent": bom.get("intent"),
        "error": None,
        "answer": answer,
        "data": bom.get("data"),
        "citations": rag.get("citations") or [],
        "citations_text": citations_text,
    }


def _ask_with_clarify_choice(question: str, choice: str) -> dict[str, Any]:
    choice = choice.strip().lower()
    if choice == "rag":
        rag = ask_rag(question)
        rag["route"] = "rag"
        return rag
    if choice == "compound":
        return _ask_compound(question)
    if choice == "sql":
        from sovereign_ai.bom.db import bom_citation_text
        from sovereign_ai.bom.runner import answer_bom_question
        from sovereign_ai.bom.nl_format import maybe_naturalize_sql_answer

        bom = answer_bom_question(question)
        if not bom.get("ok"):
            return {
                "ok": False,
                "route": "sql",
                "error": bom.get("error") or "BOM 查询失败",
                "answer": "",
                "citations": [],
                "citations_text": "",
            }
        answer = maybe_naturalize_sql_answer(question, bom)
        return {
            "ok": True,
            "route": "sql",
            "intent": bom.get("intent"),
            "error": None,
            "answer": answer,
            "data": bom.get("data"),
            "citations": [],
            "citations_text": bom_citation_text(),
        }
    return {
        "ok": False,
        "route": "clarify",
        "error": f"无效 --choice: {choice!r}，应为 rag | sql | compound",
        "answer": "",
        "citations": [],
    }


def _finalize_ask_result(
    question: str,
    result: dict[str, Any],
    clarify_choice: str | None,
) -> dict[str, Any]:
    from sovereign_ai.ask.audit import append_ask_audit

    append_ask_audit(question, result, clarify_choice=clarify_choice)
    return result


def ask_question(
    question: str,
    *,
    clarify_choice: str | None = None,
) -> dict[str, Any]:
    """Unified ask: BOM/SQL when matched, else RAG."""
    question = (question or "").strip()
    if not question:
        out = {
            "ok": False,
            "route": "rag",
            "error": "question is required",
            "answer": "",
            "citations": [],
        }
        return _finalize_ask_result(question, out, clarify_choice)

    if clarify_choice and str(clarify_choice).strip():
        out = _ask_with_clarify_choice(question, str(clarify_choice).strip())
        return _finalize_ask_result(question, out, clarify_choice)

    from sovereign_ai.ask.clarify import build_clarify_response, should_clarify
    from sovereign_ai.ask.compound import should_auto_compound, should_compound
    from sovereign_ai.ask.route import should_use_bom
    from sovereign_ai.bom.router import BomIntent, classify_bom_question
    from sovereign_ai.bom.runner import answer_bom_question

    if should_auto_compound(question):
        return _finalize_ask_result(question, _ask_compound(question), clarify_choice)

    if should_clarify(question):
        return _finalize_ask_result(question, build_clarify_response(question), clarify_choice)

    if should_compound(question):
        return _finalize_ask_result(question, _ask_compound(question), clarify_choice)

    if should_use_bom(question):
        bom = answer_bom_question(question)
        if bom.get("ok"):
            from sovereign_ai.bom.db import bom_citation_text
            from sovereign_ai.bom.nl_format import maybe_naturalize_sql_answer

            answer = maybe_naturalize_sql_answer(question, bom)
            return _finalize_ask_result(
                question,
                {
                    "ok": True,
                    "route": "sql",
                    "intent": bom.get("intent"),
                    "error": None,
                    "answer": answer,
                    "data": bom.get("data"),
                    "citations": [],
                    "citations_text": bom_citation_text(),
                },
                clarify_choice,
            )
        return _finalize_ask_result(
            question,
            {
                "ok": False,
                "route": "sql",
                "error": bom.get("error") or "BOM 查询失败",
                "answer": "",
                "citations": [],
                "citations_text": "",
            },
            clarify_choice,
        )

    if classify_bom_question(question) != BomIntent.UNKNOWN:
        from sovereign_ai.bom.db import database_ready
        from sovereign_ai.paths import repo_root

        if not database_ready(repo_root()):
            return _finalize_ask_result(
                question,
                {
                    "ok": False,
                    "route": "sql",
                    "error": "识别为 BOM 问题，但库未初始化。请运行: scripts\\bom-init.cmd",
                    "answer": "",
                    "citations": [],
                },
                clarify_choice,
            )

    rag = ask_rag(question)
    rag["route"] = "rag"
    return _finalize_ask_result(question, rag, clarify_choice)


def run_ask(question: str, *, clarify_choice: str | None = None) -> int:
    result = ask_question(question, clarify_choice=clarify_choice)
    if not result["ok"]:
        print(result["error"], file=sys.stderr)
        return 1
    route = result.get("route") or "rag"
    print(f"[route: {route}]")
    if result.get("clarify"):
        print(result.get("prompt") or "")
        for opt in result.get("options") or []:
            print(f"  {opt.get('id')}: {opt.get('label')}")
        if result.get("hint"):
            print(result["hint"])
        return 0
    print(result["answer"])
    footer = result.get("citations_text") or format_citations(result.get("citations") or [])
    if footer:
        print(footer)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ask a question using local RAG")
    parser.add_argument("question", nargs="?", help="Question text")
    parser.add_argument(
        "--choice",
        metavar="rag|sql|compound",
        default=None,
        help="AI-13: after clarify route, pick rag, sql, or compound",
    )
    args = parser.parse_args(argv)
    if not args.question:
        parser.error("question is required")
    return run_ask(args.question, clarify_choice=args.choice)