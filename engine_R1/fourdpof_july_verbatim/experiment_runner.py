"""
ExperimentRunner -- unified interface every condition (baseline / four_d /
ablated) goes through.

Wiring: DataLoader -> PromptManager -> [CheckpointManager skip-check] ->
llm_call_fn -> parsing.parse_response -> ResultWriter + CheckpointManager.append
+ StatisticsRecorder.record.

`llm_call_fn` defaults to fourdpof.llm_client.call_llm but is injectable so
this module can be unit-tested (and was self-tested, see
scripts/06_checkpoint_selftest.py) without ever making a network call.

CRITICAL invariant: if checkpoint.is_completed(item_id, condition, run) is
True, llm_call_fn is NEVER invoked for that record -- the loop `continue`s
straight past it. This is the resume-without-recall guarantee required by
Part 6 of the audit brief.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Callable, Optional

from .checkpoint_manager import CheckpointManager, CheckpointRecord, STATUS_COMPLETED, STATUS_FAILED
from .data_loader import DataLoader, EvalItem
from .llm_client import LLMConfig, call_llm as default_call_llm
from .parsing import EvalResult, parse_response
from .prompt_manager import PromptManager
from .result_writer import ResultWriter
from .statistics_recorder import StatisticsRecorder

LlmCallFn = Callable[[str, str, LLMConfig], str]


class ExperimentRunner:
    def __init__(
        self,
        data_loader: DataLoader,
        prompt_manager: PromptManager,
        checkpoint_manager: CheckpointManager,
        result_writer: ResultWriter,
        statistics_recorder: StatisticsRecorder,
        llm_cfg: LLMConfig,
        llm_call_fn: Optional[LlmCallFn] = None,
        run_id: str = "run",
    ):
        self.data_loader = data_loader
        self.prompt_manager = prompt_manager
        self.checkpoint = checkpoint_manager
        self.result_writer = result_writer
        self.stats = statistics_recorder
        self.llm_cfg = llm_cfg
        self.llm_call_fn = llm_call_fn or default_call_llm
        self.run_id = run_id

    def run_condition(
        self,
        condition: str,
        direction: Optional[str] = None,
        split: Optional[str] = None,
        n_runs: int = 1,
        limit: Optional[int] = None,
    ) -> dict:
        items = self.data_loader.load_items(direction=direction, split=split, limit=limit)
        n_skipped = 0
        n_called = 0
        n_failed = 0

        for item in items:
            for run_idx in range(1, n_runs + 1):
                if self.checkpoint.is_completed(item.item_id, condition, run_idx):
                    n_skipped += 1
                    self.stats.record(condition, item.direction, item.split, "skipped_completed")
                    continue

                self._evaluate_one(item, condition, run_idx)
                n_called += 1

        return {
            "condition": condition,
            "direction": direction,
            "split": split,
            "n_items": len(items),
            "n_runs": n_runs,
            "n_skipped_already_completed": n_skipped,
            "n_newly_called": n_called,
        }

    def _evaluate_one(self, item: EvalItem, condition: str, run_idx: int) -> None:
        system, user = self.prompt_manager.build(condition, item.source, item.translation)

        api_ok = True
        raw_text = ""
        try:
            raw_text = self.llm_call_fn(system, user, self.llm_cfg)
        except Exception as exc:  # noqa: BLE001 -- persist failure, keep going
            api_ok = False
            raw_text = f"__API_ERROR__: {exc}"

        if api_ok:
            try:
                result = parse_response(raw_text, condition)
            except Exception as exc:  # noqa: BLE001
                # parse_response (untouched, verbatim algorithm from the
                # original script) can raise -- e.g. ValueError when a score
                # field holds a non-numeric string like "high" instead of a
                # number (found by the schema stress test, see
                # SCHEMA_TEST_REPORT.md). Do not modify parse_response's
                # algorithm; instead degrade this one record to the same
                # parse_ok=False shape parse_response already uses for
                # recoverable failures, so one malformed response cannot
                # crash the whole run.
                result = EvalResult(
                    condition=condition, overall_score=None,
                    raw_response=raw_text, parse_ok=False,
                )
                self.result_writer.log(
                    self.run_id,
                    f"parse_response raised {type(exc).__name__}: {exc} "
                    f"(item_id={item.item_id}, condition={condition}, run={run_idx})",
                )
            status = STATUS_COMPLETED
        else:
            result = None
            status = STATUS_FAILED

        self.result_writer.write_raw_response(item.item_id, condition, run_idx, raw_text)

        record = CheckpointRecord(
            item_id=item.item_id,
            condition=condition,
            run=run_idx,
            direction=item.direction,
            split=item.split,
            status=status,
            api_ok=api_ok,
            parse_ok=bool(result.parse_ok) if result else False,
            overall_score=result.overall_score if result else None,
            raw_json=raw_text,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        self.checkpoint.append(record)

        self.result_writer.append_result_row(condition, record.as_row())
        self.stats.record(condition, item.direction, item.split, status)
