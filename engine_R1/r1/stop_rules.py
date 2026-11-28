"""
Automatic stop rules (STAGE1 3.5, R3 2.3), with the actions set by MASTER
(DECISIONS_LOG D-06, D-07):

  rule                                   trigger                          action
  model_mismatch                         response model != expected       HALT  (MASTER 5.2)
  fingerprint_change                     non-empty fingerprint changes    ALERT, record time + calls, continue (MASTER stage 6)
  parse_failure_rate                     >5% of the last 100 calls        ALERT
  consecutive_errors                     10 consecutive failed requests   ALERT (feeds the 30-min rule)
  budget_80                              spent >= 80% of budget           ALERT
  budget_100                             spent >= 100% of budget          HALT  (MASTER 5.3)
  auth_or_balance                        HTTP 401 / 402                   HALT  (MASTER 5.4; raised by the client)
  all_failing_30min                      no success for >= 30 min         PAUSE 30 min, retry once; still failing -> HALT (MASTER 5.6)

`record()` returns a list of Event(rule, action, detail); HALT events are
also raised as HardStop by `check_halt()`.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass, field

HALT, ALERT, PAUSE = "HALT", "ALERT", "PAUSE"


@dataclass
class Event:
    rule: str
    action: str
    detail: str
    t: float = field(default_factory=time.time)


class StopMonitor:
    def __init__(self, provider: str, expected_model: str, budget_cny: float,
                 parse_window: int = 100, parse_threshold: float = 0.05,
                 consecutive_error_threshold: int = 10, all_fail_seconds: float = 1800.0,
                 clock=time.time):
        self.provider = provider
        self.expected_model = expected_model
        self.budget = budget_cny
        self.parse_window = deque(maxlen=parse_window)
        self.parse_threshold = parse_threshold
        self.consecutive_error_threshold = consecutive_error_threshold
        self.all_fail_seconds = all_fail_seconds
        self.clock = clock
        self.consecutive_errors = 0
        self.last_success_t = clock()
        self.fingerprint = None
        self.fingerprint_changes = []          # (time_utc, old, new, call_key)
        self.events: list = []
        self._alerted = set()
        self._lock = threading.Lock()

    def _emit(self, rule, action, detail, once_key=None):
        if once_key is not None:
            if once_key in self._alerted:
                return None
            self._alerted.add(once_key)
        ev = Event(rule, action, detail)
        self.events.append(ev)
        return ev

    def record(self, *, api_ok: bool, response_model=None, fingerprint=None, parse_ok=None,
               spent_cny: float = 0.0, call_key: str = "", when_utc: str = "") -> list:
        out = []
        with self._lock:
            now = self.clock()
            if api_ok:
                self.consecutive_errors = 0
                self.last_success_t = now
                if response_model != self.expected_model:
                    out.append(self._emit("model_mismatch", HALT,
                                          f"{self.provider}: expected {self.expected_model!r}, got {response_model!r} ({call_key})"))
                if fingerprint:            # Qwen returns "" (DECISIONS_LOG D-08)
                    if self.fingerprint is None:
                        self.fingerprint = fingerprint
                    elif fingerprint != self.fingerprint:
                        self.fingerprint_changes.append((when_utc, self.fingerprint, fingerprint, call_key))
                        out.append(self._emit("fingerprint_change", ALERT,
                                              f"{self.provider}: {self.fingerprint} -> {fingerprint} at {when_utc} ({call_key})"))
                        self.fingerprint = fingerprint
                if parse_ok is not None:
                    self.parse_window.append(bool(parse_ok))
                    if len(self.parse_window) == self.parse_window.maxlen:
                        n_fail = len(self.parse_window) - sum(self.parse_window)
                        rate = n_fail / len(self.parse_window)
                        # integer comparison: avoids 1-95/100 = 0.05000000000000004 > 0.05
                        if n_fail * 1000 > round(self.parse_threshold * 1000) * len(self.parse_window):
                            out.append(self._emit("parse_failure_rate", ALERT,
                                                  f"{self.provider}: {rate:.1%} parse failures in last {len(self.parse_window)} calls",
                                                  once_key=("parse", int(now // 600))))
            else:
                self.consecutive_errors += 1
                if self.consecutive_errors >= self.consecutive_error_threshold:
                    out.append(self._emit("consecutive_errors", ALERT,
                                          f"{self.provider}: {self.consecutive_errors} consecutive request errors",
                                          once_key=("consec", self.consecutive_errors // self.consecutive_error_threshold)))
            if self.budget:
                frac = spent_cny / self.budget
                if frac >= 1.0:
                    out.append(self._emit("budget_100", HALT, f"{self.provider}: spent {spent_cny:.4f} >= budget {self.budget}"))
                elif frac >= 0.8:
                    out.append(self._emit("budget_80", ALERT, f"{self.provider}: spent {spent_cny:.4f} >= 80% of {self.budget}",
                                          once_key="budget80"))
        return [e for e in out if e is not None]

    def all_failing(self) -> bool:
        """True when nothing has succeeded for all_fail_seconds AND requests are failing."""
        return self.consecutive_errors > 0 and (self.clock() - self.last_success_t) >= self.all_fail_seconds

    @staticmethod
    def halts(events) -> list:
        return [e for e in events if e.action == HALT]
