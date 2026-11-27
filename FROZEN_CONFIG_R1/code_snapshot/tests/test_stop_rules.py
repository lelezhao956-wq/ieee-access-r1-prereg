"""Test 3: every stop rule triggers (R3 2.3 with MASTER actions)."""
from r1.stop_rules import StopMonitor, HALT, ALERT


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def mon(**kw):
    return StopMonitor("deepseek", "deepseek-flash", 220.0, **kw)


def test_model_mismatch_halts():
    ev = mon().record(api_ok=True, response_model="deepseek-v4-pro", fingerprint="a", parse_ok=True)
    assert [(e.rule, e.action) for e in ev] == [("model_mismatch", HALT)]


def test_model_ok_no_event():
    assert mon().record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=True) == []


def test_fingerprint_change_alerts_and_records():
    m = mon()
    m.record(api_ok=True, response_model="deepseek-flash", fingerprint="fp1", parse_ok=True, when_utc="t1")
    ev = m.record(api_ok=True, response_model="deepseek-flash", fingerprint="fp2", parse_ok=True, when_utc="t2", call_key="k")
    assert [(e.rule, e.action) for e in ev] == [("fingerprint_change", ALERT)]
    assert m.fingerprint_changes == [("t2", "fp1", "fp2", "k")]


def test_empty_fingerprint_ignored():          # Qwen returns ""
    m = mon()
    m.record(api_ok=True, response_model="deepseek-flash", fingerprint="", parse_ok=True)
    assert m.record(api_ok=True, response_model="deepseek-flash", fingerprint="", parse_ok=True) == []


def test_parse_failure_rate():
    m = mon()
    evs = []
    for i in range(100):
        evs += m.record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=(i >= 6))
    assert any(e.rule == "parse_failure_rate" and e.action == ALERT for e in evs)
    m2 = mon()
    evs2 = []
    for i in range(100):
        evs2 += m2.record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=(i >= 5))
    assert not any(e.rule == "parse_failure_rate" for e in evs2)     # exactly 5% is not > 5%


def test_consecutive_errors():
    m = mon()
    evs = []
    for _ in range(9):
        evs += m.record(api_ok=False)
    assert not evs
    evs += m.record(api_ok=False)
    assert [(e.rule, e.action) for e in evs] == [("consecutive_errors", ALERT)]


def test_budget_80_alert_and_100_halt():
    m = mon()
    ev = m.record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=True, spent_cny=176.0)
    assert [(e.rule, e.action) for e in ev] == [("budget_80", ALERT)]
    ev = m.record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=True, spent_cny=220.0)
    assert [(e.rule, e.action) for e in ev] == [("budget_100", HALT)]


def test_all_failing_30_min():
    c = Clock()
    m = StopMonitor("deepseek", "deepseek-flash", 220.0, all_fail_seconds=1800, clock=c)
    m.record(api_ok=True, response_model="deepseek-flash", fingerprint="a", parse_ok=True)
    c.t += 1000
    m.record(api_ok=False)
    assert not m.all_failing()
    c.t += 900
    m.record(api_ok=False)
    assert m.all_failing()
