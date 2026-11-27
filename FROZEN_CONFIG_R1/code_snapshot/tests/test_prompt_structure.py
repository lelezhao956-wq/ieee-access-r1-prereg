"""Prompt sample assertions: each condition differs only in its designed part; no human fields."""
import pytest

from conftest import ITEM_ENZH, ITEM_ZHEN
from fourdpof.conditions_r1 import REGISTRY
from r1.prompt_checks import check_item


@pytest.mark.parametrize("cond", list(REGISTRY))
@pytest.mark.parametrize("item", [ITEM_ENZH, ITEM_ZHEN], ids=["enzh", "zhen"])
def test_structure(cond, item):
    assert check_item(cond, item) == []


def test_check_detects_leak():
    bad = dict(ITEM_ENZH, source_clean="human_score=3 " + ITEM_ENZH["source_clean"])
    assert any("forbidden" in p for p in check_item("four_d_full", bad))
