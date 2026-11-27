"""
StatisticsRecorder -- run-level bookkeeping (counts, not score analysis).

Deliberately does NOT compute correlations, means, or any evaluative
statistic over scores -- this phase must not "evaluate any translation
quality". It only tallies how many items were attempted / skipped /
completed / failed, per condition x direction x split, for progress
tracking and for the checkpoint system to report itself as healthy.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from datetime import datetime, timezone


class StatisticsRecorder:
    def __init__(self, reports_dir: str = "experiment/reports"):
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        self.counts = Counter()

    def record(self, condition: str, direction: str, split: str, status: str) -> None:
        self.counts[(condition, direction, split, status)] += 1
        self.counts[("__TOTAL__", "__TOTAL__", "__TOTAL__", status)] += 1

    def summary(self) -> dict:
        rows = []
        for (condition, direction, split, status), n in sorted(self.counts.items()):
            rows.append({
                "condition": condition,
                "direction": direction,
                "split": split,
                "status": status,
                "count": n,
            })
        return {"generated_at": datetime.now(timezone.utc).isoformat(), "rows": rows}

    def write(self, run_id: str) -> str:
        path = os.path.join(self.reports_dir, f"{run_id}_stats.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.summary(), f, ensure_ascii=False, indent=2)
        return path
