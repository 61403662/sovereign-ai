from pathlib import Path
from unittest.mock import Mock, call

import pytest

from sovereign_ai import ollama_boundary
from sovereign_ai.eval.grading import QaCase, grade_case
from sovereign_ai.eval.qa_runner import (
    _disable_clarify_for_eval,
    _force_auto_compound_off_for_eval,
    main,
)


def _case(**kwargs) -> QaCase:
    defaults = {
        "line_no": 1,
        "question": "q",
        "expected_contains": [],
        "expected_source": None,
        "expected_route": None,
    }
    defaults.update(kwargs)
    return QaCase(**defaults)


def test_disable_clarify_for_regression_not_clarify_eval():
    assert _disable_clarify_for_eval([Path("eval/fan_qa.example.jsonl")])
    assert not _disable_clarify_for_eval([Path("eval/clarify_trigger.example.jsonl")])


def test_force_auto_compound_off_for_clarify_and_regression():
    assert _force_auto_compound_off_for_eval([Path("eval/clarify_trigger.example.jsonl")])
    assert _force_auto_compound_off_for_eval([Path("eval/fan_qa.example.jsonl")])
    assert not _force_auto_compound_off_for_eval([Path("eval/auto_compound_qa.example.jsonl")])


def test_grade_passes_contains_and_source():
    c = _case(
        expected_contains=["5", "抽检"],
        expected_source="data/samples/incoming-inspection-sample.md",
    )
    result = {
        "ok": True,
        "answer": "每批尺寸抽检至少 5 件。",
        "citations": [{"source": "data/raw/incoming-inspection-sample.md", "heading": "尺寸"}],
    }
    v = grade_case(c, result)
    assert v.passed
    assert v.detail == "ok"


def test_grade_fails_missing_substring():
    c = _case(expected_contains=["火星"])
    result = {"ok": True, "answer": "上下文未包含相关信息。", "citations": []}
    v = grade_case(c, result)
    assert not v.passed
    assert "missing expected" in v.detail


def test_grade_fails_wrong_source():
    c = _case(expected_contains=[], expected_source="data/raw/foo.md")
    result = {
        "ok": True,
        "answer": "ok",
        "citations": [{"source": "other.md", "heading": ""}],
    }
    v = grade_case(c, result)
    assert not v.passed
    assert "do not include" in v.detail


def test_grade_ask_error():
    c = _case()
    v = grade_case(c, {"ok": False, "error": "chroma empty", "answer": "", "citations": []})
    assert not v.passed
    assert "chroma empty" in v.detail


def test_grade_sql_route():
    c = _case(expected_contains=["26.7"], expected_route="sql")
    result = {"ok": True, "route": "sql", "answer": "合计 26.7 CNY", "citations": []}
    assert grade_case(c, result).passed


def test_grade_route_mismatch():
    c = _case(expected_route="sql")
    result = {"ok": True, "route": "rag", "answer": "x", "citations": []}
    v = grade_case(c, result)
    assert not v.passed
    assert "route" in v.detail


def test_grade_must_not_contain_fails():
    c = _case(expected_must_not_contain=["ZT-"])
    result = {"ok": True, "answer": "前缀 ZT- 必填", "citations": []}
    v = grade_case(c, result)
    assert not v.passed
    assert "must not contain" in v.detail


def test_grade_expect_no_citation_fails():
    c = _case(expected_contains=["ZT-"], expect_no_citation=True)
    result = {
        "ok": True,
        "answer": "前缀 ZT-",
        "citations": [{"source": "data/raw/foo.md", "heading": ""}],
    }
    v = grade_case(c, result)
    assert not v.passed
    assert "no citations" in v.detail


def test_grade_contains_any_one_match():
    c = QaCase(
        line_no=7,
        question="q",
        expected_contains=[],
        expected_source=None,
        expected_contains_any=["未包含", "无法", "没有"],
    )
    v = grade_case(c, {"ok": True, "answer": "上下文未包含相关信息。", "citations": []})
    assert v.passed


@pytest.mark.parametrize(
    ("answers", "code", "summary"),
    [
        (["必须使用 ZT- 前缀。", "不能入库。"], 0, "2/2"),
        (["不知道。", "不能入库。"], 1, "1/2"),
    ],
)
def test_model_only_probe_sends_original_questions(monkeypatch, capsys, answers, code, summary):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    client = Mock(chat_model="qwen2.5:7b-instruct-p1-zt-intact")
    client.chat.side_effect = answers
    factory = Mock(return_value=client)
    monkeypatch.setattr(ollama_boundary, "make_ollama_client", factory)
    cases = root / "eval" / "p1_weight_rule_probe.after_doc_removed.adapter.example.jsonl"

    assert main([str(cases), "--model-only"]) == code
    factory.assert_called_once_with(root)
    assert client.mock_calls == [
        call.chat([{"role": "user", "content": "P1 探针里到货批号前缀是什么？"}], temperature=0),
        call.chat([{"role": "user", "content": "没有 ZT- 前缀的批号能入库吗？"}], temperature=0),
    ]
    output = capsys.readouterr().out
    assert f"Model-only eval (no retrieval): {client.chat_model}" in output
    assert f"=== total {summary} passed ===" in output


@pytest.mark.parametrize("args", [[], ["--all", "eval/qa.sample.jsonl"]])
def test_model_only_requires_explicit_individual_file(args):
    with pytest.raises(SystemExit) as exc:
        main(["--model-only", *args])
    assert exc.value.code == 2


def test_legacy_eval_keeps_default_app_runner(monkeypatch):
    from sovereign_ai.eval import qa_runner

    run_paths = Mock(return_value=0)
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    monkeypatch.setattr(qa_runner, "_run_paths", run_paths)
    assert main(["eval/qa.sample.jsonl"]) == 0
    run_paths.assert_called_once_with([Path("eval/qa.sample.jsonl")], False, None)