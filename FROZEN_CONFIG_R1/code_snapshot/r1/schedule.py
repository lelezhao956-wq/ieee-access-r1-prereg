"""
DeepSeek peak / off-peak schedule (MASTER section 2, "运行时段").

Official: "Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, Monday through
Friday, excluding Chinese public holidays. All other hours are off-peak,
including weekends and Chinese public holidays in full."
(https://api-docs.deepseek.com/quick_start/pricing, read 2026-11-27)

Chinese public holidays are given as a list of dates (Beijing calendar date)
in run_config.yaml.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

PEAK_WINDOWS_UTC = [(1, 4), (6, 10)]   # [start_hour, end_hour)
BJ = timezone(timedelta(hours=8))


def is_deepseek_peak(when_utc: datetime, holidays=()) -> bool:
    if when_utc.tzinfo is None:
        when_utc = when_utc.replace(tzinfo=timezone.utc)
    when_utc = when_utc.astimezone(timezone.utc)
    bj_date = when_utc.astimezone(BJ).date().isoformat()
    if bj_date in set(holidays):
        return False
    if when_utc.weekday() >= 5:            # Sat/Sun (UTC weekday == BJ weekday inside the peak windows)
        return False
    return any(a <= when_utc.hour < b for a, b in PEAK_WINDOWS_UTC)


def seconds_until_offpeak(when_utc: datetime, holidays=()) -> float:
    """0 if already off-peak; else seconds to the end of the current peak window."""
    if when_utc.tzinfo is None:
        when_utc = when_utc.replace(tzinfo=timezone.utc)
    t = when_utc
    step = timedelta(minutes=1)
    n = 0
    while is_deepseek_peak(t, holidays):
        t = (t + step).replace(second=0, microsecond=0)
        n += 1
        if n > 24 * 60:
            break
    return max(0.0, (t - when_utc).total_seconds())
