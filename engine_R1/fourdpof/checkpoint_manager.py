"""
CheckpointManager -- unified result schema + resume-skip logic.

Schema (fixed column order, used by every condition):
    item_id, condition, run, direction, split,
    status, api_ok, parse_ok, overall_score, raw_json, timestamp,
    latency_seconds, prompt_tokens, completion_tokens, total_tokens,
    repair_attempted, repair_used, original_raw_json

The last 7 fields were added for real DEV execution (per explicit DEV
execution rules requiring latency + token usage to be saved with every
response, and requiring both the original and any JSON-repaired response
to be kept). This is an additive, backward-compatible extension of the
Phase 1 schema -- the first 11 fields are unchanged and in the same order;
resume/skip logic (is_completed) only ever keyed off item_id/condition/run,
so it is unaffected by the new columns.

`raw_json` always holds the FINAL response actually used for scoring
(the repaired one if a repair was attempted and used, otherwise identical
to `original_raw_json`). `original_raw_json` always holds the first raw
response, even when no repair was needed -- so no response is ever
silently discarded, per the DEV execution rules.

Rules:
  - On construction, if the checkpoint CSV already exists, it is loaded and
    every row with status == "completed" is indexed into an in-memory set
    keyed by (item_id, condition, run). is_completed() is an O(1) lookup
    against that set -- callers MUST check it before calling the LLM.
  - Writes are append-only (one row per record, flushed immediately) so a
    crash mid-run loses at most the one in-flight record, never prior work.
  - No network / LLM calls happen inside this module.
"""
from __future__ import annotations

import csv
import os
import threading
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from typing import Optional

SCHEMA_FIELDS = [
    "item_id",
    "condition",
    "run",
    "direction",
    "split",
    "status",
    "api_ok",
    "parse_ok",
    "overall_score",
    "raw_json",
    "timestamp",
    "latency_seconds",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "repair_attempted",
    "repair_used",
    "original_raw_json",
    # --- R1 additions (STAGE1 step 3.3 / R3 2.2) ---
    "response_model",
    "system_fingerprint",
    "request_sent_utc",
    "temperature",
    "experiment",
    "provider",
    "response_received_utc",
    "http_status",
    "finish_reason",
    "n_api_attempts",
    "prompt_sha256",
    "prompt_cache_hit_tokens",
    "prompt_cache_miss_tokens",
    "cost_cny",
    "is_valid_schema",
    "repair_score_changed",
    "reasoning_present",
    "gemba_raw_score",
    "raw_response_path",
]

STATUS_COMPLETED = "completed"
STATUS_FAILED = "failed"
STATUS_PENDING = "pending"


@dataclass
class CheckpointRecord:
    item_id: str
    condition: str
    run: int
    direction: str
    split: str
    status: str
    api_ok: bool
    parse_ok: bool
    overall_score: Optional[float]
    raw_json: str = ""
    timestamp: str = ""
    latency_seconds: Optional[float] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    repair_attempted: bool = False
    repair_used: bool = False
    original_raw_json: str = ""
    # R1 additions
    response_model: str = ""
    system_fingerprint: str = ""
    request_sent_utc: str = ""
    temperature: float = 0.7
    experiment: str = ""
    provider: str = ""
    response_received_utc: str = ""
    http_status: Optional[int] = None
    finish_reason: str = ""
    n_api_attempts: Optional[int] = None
    prompt_sha256: str = ""
    prompt_cache_hit_tokens: Optional[int] = None
    prompt_cache_miss_tokens: Optional[int] = None
    cost_cny: Optional[float] = None
    is_valid_schema: Optional[bool] = None
    repair_score_changed: Optional[bool] = None
    reasoning_present: Optional[bool] = None
    gemba_raw_score: Optional[float] = None
    raw_response_path: str = ""

    def as_row(self) -> dict:
        row = {f.name: getattr(self, f.name) for f in fields(self)}
        if not row["timestamp"]:
            row["timestamp"] = datetime.now(timezone.utc).isoformat()
        if not row["original_raw_json"]:
            row["original_raw_json"] = row["raw_json"]
        return row


class CheckpointManager:
    """One CheckpointManager per checkpoint CSV file (typically one per
    experiment run, e.g. experiment/checkpoint/run_2026xxxx.csv)."""

    def __init__(self, checkpoint_path: str):
        self.checkpoint_path = checkpoint_path
        self._lock = threading.Lock()
        self._completed_keys: set[tuple] = set()
        self._all_rows: list[dict] = []
        self._load_existing()

    def _key(self, item_id, condition, run, temperature=0.7) -> tuple:
        # R1 change: resume key is (item, condition, run, temperature) (STAGE1 3.6)
        return (str(item_id), str(condition), int(run), round(float(temperature), 3))

    def _load_existing(self) -> None:
        if not os.path.exists(self.checkpoint_path):
            return
        with open(self.checkpoint_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self._all_rows.append(row)
                if row.get("status") == STATUS_COMPLETED:
                    self._completed_keys.add(
                        self._key(row["item_id"], row["condition"], row["run"], row.get("temperature") or 0.7)
                    )

    def is_completed(self, item_id, condition, run, temperature=0.7) -> bool:
        """True if this exact (item_id, condition, run) already has
        status == 'completed' in the checkpoint. Callers must skip the
        LLM call entirely when this returns True."""
        return self._key(item_id, condition, run, temperature) in self._completed_keys

    def n_completed(self) -> int:
        return len(self._completed_keys)

    def append(self, record: CheckpointRecord) -> None:
        row = record.as_row()
        file_exists = os.path.exists(self.checkpoint_path)
        with self._lock:
            os.makedirs(os.path.dirname(self.checkpoint_path) or ".", exist_ok=True)
            file_exists = os.path.exists(self.checkpoint_path)   # R1: re-check inside lock (no duplicate header, cf. July Q9)
            with open(self.checkpoint_path, "a", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=SCHEMA_FIELDS)
                if not file_exists or os.path.getsize(self.checkpoint_path) == 0:
                    writer.writeheader()
                writer.writerow(row)
            self._all_rows.append(row)
            if row["status"] == STATUS_COMPLETED:
                self._completed_keys.add(
                    self._key(row["item_id"], row["condition"], row["run"], row.get("temperature") or 0.7)
                )

    def all_rows(self) -> list[dict]:
        return list(self._all_rows)
