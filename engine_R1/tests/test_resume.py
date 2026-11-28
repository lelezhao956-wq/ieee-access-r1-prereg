"""Test 4: resume after interruption never re-calls a completed combination."""
from conftest import ITEM_ENZH, ITEM_ZHEN, FakeTransport, envelope, STRUCT_OK
from fourdpof.checkpoint_manager import CheckpointManager
from fourdpof.llm_client_dev import HardStop
from fourdpof.run_engine import Task, RunContext, process_task


def _tasks():
    out = []
    for it in (ITEM_ENZH, ITEM_ZHEN):
        for c in ("baseline_flat", "four_d_full"):
            for run in (1, 2):
                out.append(Task("A", "deepseek", c, it, run, 0.7))
        out.append(Task("F", "deepseek", "four_d_full", it, 1, 0.0))   # same item/cond/run, other temperature
    return out


def _ctx(tmp_path, cfg, tr, on_call=None):
    return RunContext(provider_cfg=cfg, checkpoint=CheckpointManager(str(tmp_path / "checkpoint.csv")),
                      exp_dir=str(tmp_path), cost_fn=lambda u, w: 0.0,
                      on_call=on_call or (lambda r, ok, t: None), transport=tr, sleep=lambda s: None)


def _flat():
    return envelope('{"overall_score": 3.5}')


def test_resume_no_duplicate_calls(tmp_path, ds_cfg):
    tasks = _tasks()
    assert len(tasks) == 10
    tr1 = FakeTransport([(200, envelope(STRUCT_OK))] * 50)
    n = {"calls": 0}

    def crash_after_4(rec, ok, t):
        n["calls"] += 1
        if n["calls"] == 4:
            raise HardStop("simulated_interrupt", "")

    ctx = _ctx(tmp_path, ds_cfg, tr1, crash_after_4)
    done = 0
    try:
        for t in tasks:
            process_task(t, ctx)
            done += 1
    except HardStop:
        pass
    assert done == 3
    first = len(tr1.payloads)                                  # 4 calls made (4th task written, then interrupt)
    # restart: fresh checkpoint manager reading the same file
    tr2 = FakeTransport([(200, envelope(STRUCT_OK))] * 50)
    ctx2 = _ctx(tmp_path, ds_cfg, tr2)
    for t in tasks:
        process_task(t, ctx2)
    assert first == 4 and len(tr2.payloads) == 10 - 4
    keys = [(r["item_id"], r["condition"], r["run"], r["temperature"]) for r in CheckpointManager(str(tmp_path / "checkpoint.csv")).all_rows()]
    assert len(keys) == len(set(keys)) == 10
    # a third pass makes no calls at all
    tr3 = FakeTransport([])
    for t in tasks:
        assert process_task(t, _ctx(tmp_path, ds_cfg, tr3)) is None
    assert tr3.payloads == []


def test_failed_rows_are_retried(tmp_path, ds_cfg):
    t = Task("A", "deepseek", "four_d_full", ITEM_ZHEN, 1, 0.7)
    process_task(t, _ctx(tmp_path, ds_cfg, FakeTransport([(400, {"e": 1})])))
    tr = FakeTransport([(200, envelope(STRUCT_OK))])
    process_task(t, _ctx(tmp_path, ds_cfg, tr))
    assert len(tr.payloads) == 1
