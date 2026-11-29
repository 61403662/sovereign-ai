import os

from sovereign_ai.ask.clarify import should_clarify
from sovereign_ai.ask.compound import should_auto_compound
from sovereign_ai.bom.db import init_database
from sovereign_ai.paths import repo_root


def test_auto_compound_off_still_clarify():
    root = repo_root()
    init_database(root, reset=True)
    q = "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
    prev = os.environ.get("SOVEREIGN_AUTO_COMPOUND")
    os.environ["SOVEREIGN_AUTO_COMPOUND"] = "0"
    try:
        assert should_auto_compound(q, root) is False
        assert should_clarify(q, root)
    finally:
        if prev is None:
            os.environ.pop("SOVEREIGN_AUTO_COMPOUND", None)
        else:
            os.environ["SOVEREIGN_AUTO_COMPOUND"] = prev


def test_auto_compound_on_skips_clarify():
    root = repo_root()
    init_database(root, reset=True)
    q = "扇叶划痕能否让步接收？做一台 XF-120 材料费多少钱？"
    prev = os.environ.get("SOVEREIGN_AUTO_COMPOUND")
    os.environ["SOVEREIGN_AUTO_COMPOUND"] = "1"
    try:
        assert should_auto_compound(q, root)
        assert not should_clarify(q, root)
    finally:
        if prev is None:
            os.environ.pop("SOVEREIGN_AUTO_COMPOUND", None)
        else:
            os.environ["SOVEREIGN_AUTO_COMPOUND"] = prev