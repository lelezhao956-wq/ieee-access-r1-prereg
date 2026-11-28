"""
ResultWriter -- writes per-item outputs into the experiment/ directory tree.

    experiment/raw_response/  one JSON file per (item_id, condition, run):
                              exact raw text returned by the LLM, untouched
    experiment/results/       one CSV per condition, human-readable flattened
                              scores (mirrors the checkpoint schema, easier
                              to open in Excel for a quick look)
    experiment/logs/          plain-text run log lines (one file per run_id)

Does not call the LLM and does not decide skip/resume -- that is
CheckpointManager's job. ResultWriter only persists what it's given.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone


class ResultWriter:
    def __init__(self, experiment_dir: str = "experiment"):
        self.experiment_dir = experiment_dir
        self.results_dir = os.path.join(experiment_dir, "results")
        self.raw_response_dir = os.path.join(experiment_dir, "raw_response")
        self.logs_dir = os.path.join(experiment_dir, "logs")
        for d in (self.results_dir, self.raw_response_dir, self.logs_dir):
            os.makedirs(d, exist_ok=True)

    def write_raw_response(self, item_id: str, condition: str, run: int, raw_text: str) -> str:
        path = os.path.join(self.raw_response_dir, f"{item_id}_{condition}_run{run}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"item_id": item_id, "condition": condition, "run": run, "raw_response": raw_text}, f,
                      ensure_ascii=False, indent=2)
        return path

    def append_result_row(self, condition: str, row: dict) -> str:
        path = os.path.join(self.results_dir, f"{condition}.csv")
        file_exists = os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(row.keys()))
            if not file_exists or os.path.getsize(path) == 0:
                writer.writeheader()
            writer.writerow(row)
        return path

    def log(self, run_id: str, message: str) -> None:
        path = os.path.join(self.logs_dir, f"{run_id}.log")
        ts = datetime.now(timezone.utc).isoformat()
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {message}\n")
