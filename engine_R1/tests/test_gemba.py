"""Test 5: GEMBA-MQM prompt is verbatim; parsing and scoring (5 hand-written mock replies)."""
import importlib.util
import os
import sys
import types

import pytest

from conftest import ITEM_ZHEN, FakeTransport, envelope
from fourdpof.prompts_gemba import build_gemba_messages, parse_mqm_answer, gemba_parse_ok, gemba_to_1_5

UPSTREAM = os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "GEMBA_a7a7eff", "gemba_mqm_utils.py")


def _upstream():
    sys.modules.setdefault("ipdb", types.ModuleType("ipdb"))       # upstream hard-imports ipdb (line 1)
    spec = importlib.util.spec_from_file_location("gemba_upstream", UPSTREAM)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_messages_identical_to_upstream():
    up = _upstream()
    data = {"source_lang": "Chinese", "source_seg": ITEM_ZHEN["source_clean"],
            "target_lang": "English", "target_seg": ITEM_ZHEN["candidate_mt_clean"]}
    expected = up.apply_template(up.TEMPLATE_GEMBA_MQM, data)
    got = build_gemba_messages(data["source_seg"], data["target_seg"], "Chinese", "English")
    assert got == expected


MOCKS = [
    # (reply, expected GEMBA score, expected 1-5 score, parse_ok)
    ("Critical:\nno-error\nMajor:\nno-error\nMinor:\nno-error\n", 0, 5.0, True),
    ("Critical:\nno-error\nMajor:\naccuracy/mistranslation - \"x\"\nMinor:\nfluency/grammar - \"y\"\nstyle/awkward - \"z\"\n", -7, 1 + 4 * (1 - 7 / 10), True),
    # 6 minors -> only first 5 counted
    ("Critical:\nno-error\nMajor:\nno-error\nMinor:\n" + "".join(f"fluency/punctuation - \"{i}\"\n" for i in range(6)), -5, 3.0, True),
    # critical + 2 major -> 25+5+5 = 35 -> capped 25 -> p=25 -> min(p,10)=10 -> 1.0
    ("Critical:\naccuracy/addition - \"a\"\nMajor:\naccuracy/omission - \"b\"\nterminology/inappropriate for context - \"c\"\nMinor:\nno-error\n", -25, 1.0, True),
    # non-translation under minor is counted as critical (upstream line 121-122)
    ("Critical:\nno-error\nMajor:\nno-error\nMinor:\nnon-translation - \"whole\"\n", -25, 1.0, True),
]


@pytest.mark.parametrize("reply,gs,s15,ok", MOCKS)
def test_scoring(reply, gs, s15, ok):
    assert gemba_parse_ok(reply) is ok
    assert parse_mqm_answer(reply) == gs
    assert gemba_to_1_5(parse_mqm_answer(reply)) == pytest.approx(s15)


@pytest.mark.parametrize("reply,gs,s15,ok", MOCKS)
def test_scoring_matches_upstream(reply, gs, s15, ok):
    assert _upstream().parse_mqm_answer(reply) == parse_mqm_answer(reply)


def test_unparseable_reply():
    assert gemba_parse_ok("I cannot evaluate this.") is False
    assert gemba_parse_ok("") is False


def test_gemba_truncation_retry(tmp_path, ds_cfg):
    from fourdpof.checkpoint_manager import CheckpointManager
    from fourdpof.run_engine import Task, RunContext, process_task
    tr = FakeTransport([(200, envelope("Critical:\nno-error\nMajor:\n", finish="length")),
                        (200, envelope("Critical:\nno-error\nMajor:\nno-error\nMinor:\nstyle/awkward - \"q\"\n"))])
    ctx = RunContext(provider_cfg=ds_cfg, checkpoint=CheckpointManager(str(tmp_path / "c.csv")), exp_dir=str(tmp_path),
                     cost_fn=lambda u, w: 0.0, on_call=lambda r, ok, t: None, transport=tr, sleep=lambda s: None)
    row = process_task(Task("E", "deepseek", "GEMBA-MQM", ITEM_ZHEN, 1, 0.0), ctx)
    assert [p["max_tokens"] for p in tr.payloads] == [1024, 1224]
    assert row["gemba_raw_score"] == -1 and row["overall_score"] == pytest.approx(4.6)
    assert tr.payloads[0]["temperature"] == 0.0
