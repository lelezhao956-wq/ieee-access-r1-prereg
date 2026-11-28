"""Test 2 (log fields complete, mocked API) + thinking-mode switch in the request body (M1) + retries."""
import json
import os

import pytest

from conftest import ITEM_ZHEN, FakeTransport, envelope, STRUCT_OK
from fourdpof.checkpoint_manager import CheckpointManager, SCHEMA_FIELDS
from fourdpof.llm_client_dev import call_chat, HardStop
from fourdpof.run_engine import Task, RunContext, process_task


def _ctx(tmp_path, cfg, transport, calls=None):
    calls = calls if calls is not None else []
    return RunContext(provider_cfg=cfg, checkpoint=CheckpointManager(str(tmp_path / "checkpoint.csv")),
                      exp_dir=str(tmp_path), cost_fn=lambda u, w: 0.001,
                      on_call=lambda rec, ok, t: calls.append((rec, ok)), transport=transport, sleep=lambda s: None)


def test_thinking_disabled_in_request_deepseek(ds_cfg):
    tr = FakeTransport([(200, envelope(STRUCT_OK))])
    call_chat([{"role": "user", "content": "x"}], ds_cfg, 0.7, 1.0, 1024, transport=tr, sleep=lambda s: None)
    assert tr.payloads[0]["thinking"] == {"type": "disabled"}
    assert tr.payloads[0]["max_tokens"] == 1024 and tr.payloads[0]["temperature"] == 0.7 and tr.payloads[0]["top_p"] == 1.0


def test_thinking_disabled_in_request_qwen(qw_cfg):
    tr = FakeTransport([(200, envelope(STRUCT_OK, model="qwen-plus-2025-12-01", fp=""))])
    call_chat([{"role": "user", "content": "x"}], qw_cfg, 0.7, 1.0, 1024, transport=tr, sleep=lambda s: None)
    assert tr.payloads[0]["enable_thinking"] is False


def test_full_log_fields(tmp_path, ds_cfg):
    tr = FakeTransport([(503, {"error": "busy"}), (200, envelope(STRUCT_OK))])
    ctx = _ctx(tmp_path, ds_cfg, tr)
    t = Task("A", "deepseek", "four_d_full", ITEM_ZHEN, 1, 0.7)
    row = process_task(t, ctx)
    raw = json.load(open(os.path.join(tmp_path, "raw_response", os.listdir(tmp_path / "raw_response")[0]), encoding="utf-8"))
    mc = raw["main_call"]
    # request side
    req = mc["request"]
    assert req["model"] == "deepseek-flash" and req["temperature"] == 0.7 and req["top_p"] == 1.0 and req["max_tokens"] == 1024
    assert req["thinking"] == {"type": "disabled"}
    assert [m["role"] for m in req["messages"]] == ["system", "user"] and "源文（中文）" in req["messages"][1]["content"]
    assert len(mc["prompt_sha256"]) == 64 and mc["request_sent_utc"] and mc["response_received_utc"]
    # response side
    env = mc["response_envelope"]
    for k in ["model", "system_fingerprint", "id", "created", "usage", "choices"]:
        assert k in env
    assert env["choices"][0]["finish_reason"] == "stop" and mc["http_status"] == 200
    # retries recorded
    assert [a["http_status"] for a in mc["attempts"]] == [503, 200]
    assert all(a["sent_utc"] and a["received_utc"] for a in mc["attempts"])
    # no key anywhere on disk
    blob = open(os.path.join(tmp_path, "raw_response", os.listdir(tmp_path / "raw_response")[0]), encoding="utf-8").read()
    blob += open(tmp_path / "checkpoint.csv", encoding="utf-8-sig").read()
    assert "sk-test-not-real" not in blob
    # checkpoint columns
    ck = CheckpointManager(str(tmp_path / "checkpoint.csv")).all_rows()[0]
    for c in ["response_model", "system_fingerprint", "request_sent_utc"]:
        assert c in SCHEMA_FIELDS and ck[c]
    assert ck["response_model"] == "deepseek-flash" and ck["system_fingerprint"] == "fp_A"
    assert row["overall_score"] == 3.8


def test_repair_logged(tmp_path, ds_cfg):
    broken = "评分如下：" + STRUCT_OK[:-1]     # truncated JSON -> invalid
    tr = FakeTransport([(200, envelope(broken)), (200, envelope(STRUCT_OK))])
    ctx = _ctx(tmp_path, ds_cfg, tr)
    row = process_task(Task("A", "deepseek", "four_d_full", ITEM_ZHEN, 1, 0.7), ctx)
    raw = json.load(open(os.path.join(tmp_path, "raw_response", os.listdir(tmp_path / "raw_response")[0]), encoding="utf-8"))
    assert raw["repair_attempted"] and raw["repair_used"]
    rc = raw["repair_call"]
    assert rc["request"]["messages"][0]["content"].startswith("你是一个JSON格式修复助手")
    assert rc["response_envelope"]["model"] == "deepseek-flash"
    assert raw["original_response"] == broken and row["overall_score"] == 3.8


def test_429_backoff_max_5_retries(ds_cfg):
    tr = FakeTransport([(429, {})] * 10)
    slept = []
    rec = call_chat([{"role": "user", "content": "x"}], ds_cfg, 0.7, 1.0, 1024, transport=tr, sleep=slept.append)
    assert not rec.ok and rec.n_attempts == 6 and len(slept) == 5
    assert all(b > a for a, b in zip(slept, slept[1:])) or len(set(slept)) > 1    # exponential (with jitter)


def test_400_not_retried(ds_cfg):
    tr = FakeTransport([(400, {"error": "bad"})])
    rec = call_chat([{"role": "user", "content": "x"}], ds_cfg, 0.7, 1.0, 1024, transport=tr, sleep=lambda s: None)
    assert not rec.ok and rec.n_attempts == 1


@pytest.mark.parametrize("code", [401, 402])
def test_auth_balance_hardstop(ds_cfg, code):
    tr = FakeTransport([(code, {"error": "x"})])
    with pytest.raises(HardStop):
        call_chat([{"role": "user", "content": "x"}], ds_cfg, 0.7, 1.0, 1024, transport=tr, sleep=lambda s: None)


def test_missing_key_hardstop(ds_cfg, monkeypatch):
    monkeypatch.delenv("TEST_DS_KEY")
    with pytest.raises(HardStop):
        call_chat([{"role": "user", "content": "x"}], ds_cfg, 0.7, 1.0, 1024, transport=FakeTransport([]))


def test_reasoning_content_flagged(tmp_path, ds_cfg):
    tr = FakeTransport([(200, envelope(STRUCT_OK, reasoning="thinking..."))])
    row = process_task(Task("A", "deepseek", "four_d_full", ITEM_ZHEN, 1, 0.7), _ctx(tmp_path, ds_cfg, tr))
    assert row["reasoning_present"] is True


def test_model_mismatch_stored_as_failed(tmp_path, ds_cfg):
    tr = FakeTransport([(200, envelope(STRUCT_OK, model="deepseek-v4-pro"))])
    ctx = _ctx(tmp_path, ds_cfg, tr)
    t = Task("A", "deepseek", "four_d_full", ITEM_ZHEN, 1, 0.7)
    process_task(t, ctx)
    assert not ctx.checkpoint.is_completed("T_ZH1", "four_d_full", 1, 0.7)
