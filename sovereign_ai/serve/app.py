from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from sovereign_ai.ask.runner import ask_question

_STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(title="sovereign-ai", version="0.1.0")


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=8000)
    clarify_choice: str | None = Field(default=None, description="AI-13: rag | sql | compound")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(_STATIC / "index.html")


@app.post("/api/ask")
def api_ask(body: AskRequest) -> dict:
    try:
        result = ask_question(body.question, clarify_choice=body.clarify_choice)
    except Exception as e:  # noqa: BLE001 — surface to UI (local only)
        return {
            "ok": False,
            "error": f"服务端异常: {e!s}",
            "answer": "",
            "citations": [],
        }
    if result.get("clarify"):
        return {
            "ok": True,
            "clarify": True,
            "error": None,
            "route": "clarify",
            "question": result.get("question"),
            "prompt": result.get("prompt"),
            "options": result.get("options"),
            "hint": result.get("hint"),
            "answer": "",
            "citations": [],
        }
    if not result["ok"]:
        return {
            "ok": False,
            "error": result.get("error") or "ask failed",
            "answer": "",
            "citations": [],
        }
    return {
        "ok": True,
        "error": None,
        "route": result.get("route"),
        "routes": result.get("routes"),
        "intent": result.get("intent"),
        "data": result.get("data"),
        "answer": result["answer"],
        "citations": result["citations"],
        "citations_text": result.get("citations_text"),
    }


@app.get("/health")
def health() -> dict:
    from sovereign_ai.bom.db import (
        bom_db_is_external,
        bom_read_only_enforced,
        database_ready,
        db_path,
    )
    from sovereign_ai.ask.audit import audit_enabled
    from sovereign_ai.bom.nl_format import sql_nl_format_enabled
    from sovereign_ai.ask.rag_reject import rag_reject_health_fields
    from sovereign_ai.ingest.manifest import manifest_health_fields
    from sovereign_ai.ollama_boundary import ollama_health_fields, rag_health_fields

    payload: dict = {
        "ok": True,
        "bom_db": database_ready(),
        "bom_db_path": str(db_path()),
        "bom_db_external": bom_db_is_external(),
        "bom_read_only": bom_read_only_enforced(),
        "sql_nl_format": sql_nl_format_enabled(),
        "ask_audit": audit_enabled(),
    }
    payload.update(ollama_health_fields())
    payload.update(rag_health_fields())
    payload.update(manifest_health_fields())
    payload.update(rag_reject_health_fields())
    oll = payload.get("ollama_local_only")
    ok = payload.get("ollama_local_ok")
    if oll and ok is False:
        payload["ok"] = False
        payload["error"] = (
            "SOVEREIGN_OLLAMA_LOCAL_ONLY=1 但 ollama_base_url 非环回；"
            "请改 config/models.yaml 或关闭该环境变量"
        )
    return payload