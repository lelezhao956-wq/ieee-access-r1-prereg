"""Tests 6 (order reproducible), 7 (cost), backup checksums (P-1), peak schedule."""
import os
from datetime import datetime, timezone

import pytest

from conftest import ITEM_ENZH, ITEM_ZHEN
from fourdpof.run_engine import Task
from r1.backup import backup_tree, sha256_file
from r1.cost import call_cost_cny, usage_split
from r1.plan import order_tasks
from r1.schedule import is_deepseek_peak, seconds_until_offpeak

PRICES = {"deepseek": {"offpeak": {"input_cache_hit": 0.02, "input_cache_miss": 1.0, "output": 4.0},
                       "peak": {"input_cache_hit": 0.04, "input_cache_miss": 2.0, "output": 8.0}},
          "qwen": {"input": 0.8, "output": 2.0}}


def _tasks():
    items = [dict(ITEM_ENZH, item_id=f"E{i}") for i in range(5)] + [dict(ITEM_ZHEN, item_id=f"Z{i}") for i in range(5)]
    out = []
    for it in items:
        for c in ("baseline_flat", "matched_length_flat", "four_d_full"):
            out.append(Task("A", "deepseek", c, it, 1, 0.7))
            out.append(Task("Q", "qwen", c, it, 1, 0.7))
    return out


def test_order_reproducible_and_grouped():
    a = [t.key for t in order_tasks(_tasks(), 123)]
    b = [t.key for t in order_tasks(_tasks(), 123)]
    c = [t.key for t in order_tasks(_tasks(), 124)]
    assert a == b and a != c
    # grouping: within one provider, tasks of an item are contiguous
    ds = [t for t in order_tasks(_tasks(), 123) if t.provider == "deepseek"]
    ids = [t.item["item_id"] for t in ds]
    seen = []
    for i in ids:
        if not seen or seen[-1] != i:
            assert i not in seen
            seen.append(i)


def test_cost_deepseek_offpeak_peak():
    u = {"prompt_tokens": 700, "completion_tokens": 200, "prompt_cache_hit_tokens": 500, "prompt_cache_miss_tokens": 200}
    off = call_cost_cny("deepseek", u, PRICES, datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc))   # Saturday
    assert off == pytest.approx((500 * 0.02 + 200 * 1.0 + 200 * 4.0) / 1e6)
    peak = call_cost_cny("deepseek", u, PRICES, datetime(2026, 11, 30, 2, 0, tzinfo=timezone.utc))   # Monday 02:00 UTC
    assert peak == pytest.approx(2 * off)


def test_cost_qwen_cached_tokens_no_discount():
    u = {"prompt_tokens": 750, "completion_tokens": 300, "prompt_tokens_details": {"cached_tokens": 100}}
    assert usage_split(u) == (100, 650, 300)
    assert call_cost_cny("qwen", u, PRICES, datetime(2026, 11, 30, 2, tzinfo=timezone.utc)) == pytest.approx((750 * 0.8 + 300 * 2.0) / 1e6)


@pytest.mark.parametrize("when,peak", [
    (datetime(2026, 11, 30, 0, 59, tzinfo=timezone.utc), False),
    (datetime(2026, 11, 30, 1, 0, tzinfo=timezone.utc), True),
    (datetime(2026, 11, 30, 3, 59, tzinfo=timezone.utc), True),
    (datetime(2026, 11, 30, 4, 0, tzinfo=timezone.utc), False),
    (datetime(2026, 11, 30, 6, 0, tzinfo=timezone.utc), True),
    (datetime(2026, 11, 30, 10, 0, tzinfo=timezone.utc), False),
    (datetime(2026, 11, 28, 2, 0, tzinfo=timezone.utc), False),    # Saturday
])
def test_peak_windows(when, peak):
    assert is_deepseek_peak(when) is peak


def test_holiday_offpeak_and_wait():
    assert is_deepseek_peak(datetime(2027, 1, 1, 2, tzinfo=timezone.utc), ["2027-01-01"]) is False
    assert seconds_until_offpeak(datetime(2026, 11, 30, 3, 30, tzinfo=timezone.utc)) == pytest.approx(1800)


def test_backup_checksums(tmp_path):
    src = tmp_path / "EXP_X"
    (src / "raw_response").mkdir(parents=True)
    (src / "checkpoint.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (src / "raw_response" / "x.json").write_text('{"k": 1}', encoding="utf-8")
    r = backup_tree(str(src), str(tmp_path / "bk"), "t1")
    assert r["verified"] and r["files"] == 2 and r["copied"] == 2
    for rel in ("checkpoint.csv", "raw_response/x.json"):
        assert sha256_file(str(src / rel)) == sha256_file(str(tmp_path / "bk" / "EXP_X" / rel))
    lines = open(r["manifest"], encoding="utf-8").read().split("\n")
    assert any(l.endswith("EXP_X/checkpoint.csv") and l.split()[0] == sha256_file(str(src / "checkpoint.csv")) for l in lines)
    # incremental: unchanged -> nothing copied; changed -> 1 copied
    assert backup_tree(str(src), str(tmp_path / "bk"), "t2")["copied"] == 0
    (src / "checkpoint.csv").write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    r3 = backup_tree(str(src), str(tmp_path / "bk"), "t3")
    assert r3["copied"] == 1 and r3["verified"]
