"""
Shared execution engine for DEV and VALID runs.

Factored out of scripts/12_dev_run.py so DEV and VALID use IDENTICAL
per-call logic (checkpoint gating, retry, repair, incremental saving) --
only the dataset, output paths, and run_id differ between callers.

New in this module (VALID prep): a post-repair score-consistency check.
The repair instruction (fourdpof.llm_client_dev.REPAIR_SYSTEM_PROMPT) now
explicitly forbids the repair call from changing any score value. This
module cannot force compliance, but it CAN detect non-compliance: when a
repair is used, the original response's own best-effort overall_score
(whatever parse_response could salvage, even via its regex fallback) is
compared to the repaired overall_score. A mismatch is flagged
(`repair_score_changed`) and logged -- never silently discarded, but also
never silently trusted. It does not overwrite the repaired result; it only
makes the discrepancy visible for downstream filtering/audit.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from typing import Optional

import pandas as pd

from .checkpoint_manager import CheckpointManager, CheckpointRecord, STATUS_COMPLETED, STATUS_FAILED
from .llm_client import LLMConfig
from .llm_client_dev import call_with_retry, attempt_json_repair
from .parsing import parse_response, EvalResult
from .prompts_dev import DEV_CONDITIONS, DEV_CONDITION_SCHEMA
from .response_validator import validate_result
from .result_writer import ResultWriter

SCORE_MATCH_TOLERANCE = 1e-6

RAW_RESULTS_FIELDS = [
    "item_id", "condition", "run", "direction", "split", "quality_band", "domain", "system",
    "status", "api_ok", "n_api_attempts", "api_error",
    "parse_ok", "is_valid_schema", "overall_score",
    "repair_attempted", "repair_used", "repair_score_changed",
    "latency_seconds", "prompt_tokens", "completion_tokens", "total_tokens",
    "timestamp", "raw_response", "original_raw_response",
]


class RunPaths:
    def __init__(self, checkpoint_path: str, raw_results_csv: str, raw_response_dir: str, run_id: str):
        self.checkpoint_path = checkpoint_path
        self.raw_results_csv = raw_results_csv
        self.raw_response_dir = raw_response_dir
        self.run_id = run_id


def append_raw_results_row(paths: RunPaths, row: dict) -> None:
    file_exists = os.path.exists(paths.raw_results_csv)
    with open(paths.raw_results_csv, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=RAW_RESULTS_FIELDS)
        if not file_exists or os.path.getsize(paths.raw_results_csv) == 0:
            writer.writeheader()
        writer.writerow(row)


def write_raw_response_file(paths: RunPaths, item_id, condition, run, payload: dict) -> str:
    path = os.path.join(paths.raw_response_dir, f"{item_id}_{condition}_run{run}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    return path


def _scores_differ(a: Optional[float], b: Optional[float]) -> bool:
    if a is None or b is None:
        return False  # can't compare -- not itself evidence of a change
    return abs(float(a) - float(b)) > SCORE_MATCH_TOLERANCE


def process_one(item: dict, condition: str, cfg: LLMConfig, checkpoint: CheckpointManager,
                 result_writer: ResultWriter, paths: RunPaths) -> None:
    item_id = item["item_id"]
    run = 1
    if checkpoint.is_completed(item_id, condition, run):
        return  # already done -- NO API call

    schema = DEV_CONDITION_SCHEMA[condition]
    system, user = DEV_CONDITIONS[condition](item["source_clean"], item["candidate_mt_clean"])

    outcome = call_with_retry(system, user, cfg)

    if not outcome.api_ok:
        ts = datetime.now(timezone.utc).isoformat()
        write_raw_response_file(paths, item_id, condition, run, {
            "item_id": item_id, "condition": condition, "run": run,
            "api_ok": False, "error": outcome.error_message, "n_attempts": outcome.n_attempts,
        })
        checkpoint.append(CheckpointRecord(
            item_id=item_id, condition=condition, run=run,
            direction=item["direction"], split=item["split"],
            status=STATUS_FAILED, api_ok=False, parse_ok=False, overall_score=None,
            raw_json=f"__API_ERROR__: {outcome.error_message}", timestamp=ts,
            latency_seconds=outcome.latency_seconds,
        ))
        append_raw_results_row(paths, {
            "item_id": item_id, "condition": condition, "run": run,
            "direction": item["direction"], "split": item["split"],
            "quality_band": item.get("quality_band"), "domain": item.get("domain"), "system": item.get("system"),
            "status": STATUS_FAILED, "api_ok": False, "n_api_attempts": outcome.n_attempts,
            "api_error": outcome.error_message,
            "parse_ok": False, "is_valid_schema": False, "overall_score": "",
            "repair_attempted": False, "repair_used": False, "repair_score_changed": False,
            "latency_seconds": outcome.latency_seconds,
            "prompt_tokens": "", "completion_tokens": "", "total_tokens": "",
            "timestamp": ts, "raw_response": "", "original_raw_response": "",
        })
        result_writer.log(paths.run_id, f"API FAILURE item={item_id} condition={condition}: {outcome.error_message}")
        return

    original_content = outcome.content
    try:
        original_result = parse_response(original_content, condition)
    except Exception as exc:  # noqa: BLE001
        original_result = EvalResult(condition=condition, overall_score=None, raw_response=original_content, parse_ok=False)
        result_writer.log(paths.run_id, f"parse_response raised on ORIGINAL response, item={item_id} cond={condition}: {exc}")
    original_vr = validate_result(original_result, schema)

    repair_attempted = False
    repair_used = False
    repair_score_changed = False
    final_content = original_content
    final_result = original_result
    repaired_content = ""

    if not original_vr.is_valid:
        repair_attempted = True
        repair_outcome = attempt_json_repair(original_content, cfg)
        if repair_outcome.api_ok:
            repaired_content = repair_outcome.content
            try:
                repaired_result = parse_response(repaired_content, condition)
            except Exception as exc:  # noqa: BLE001
                repaired_result = EvalResult(condition=condition, overall_score=None, raw_response=repaired_content, parse_ok=False)
                result_writer.log(paths.run_id, f"parse_response raised on REPAIRED response, item={item_id} cond={condition}: {exc}")
            repaired_vr = validate_result(repaired_result, schema)

            # score-consistency check: repair must not change score values
            if _scores_differ(original_result.overall_score, repaired_result.overall_score):
                repair_score_changed = True
                result_writer.log(
                    paths.run_id,
                    f"REPAIR SCORE MISMATCH item={item_id} cond={condition}: "
                    f"original_overall_score={original_result.overall_score} "
                    f"repaired_overall_score={repaired_result.overall_score} "
                    f"-- repair instruction says scores must not change; flagged, not silently trusted."
                )
            for dim, orig_val in original_result.dimension_scores.items():
                rep_val = repaired_result.dimension_scores.get(dim)
                if _scores_differ(orig_val, rep_val):
                    repair_score_changed = True
                    result_writer.log(
                        paths.run_id,
                        f"REPAIR SCORE MISMATCH item={item_id} cond={condition} dim={dim}: "
                        f"original={orig_val} repaired={rep_val}"
                    )

            if repaired_vr.is_valid:
                repair_used = True
                final_content = repaired_content
                final_result = repaired_result
        else:
            result_writer.log(paths.run_id, f"REPAIR API call failed item={item_id} cond={condition}: {repair_outcome.error_message}")

    final_vr = validate_result(final_result, schema)
    ts = datetime.now(timezone.utc).isoformat()

    write_raw_response_file(paths, item_id, condition, run, {
        "item_id": item_id, "condition": condition, "run": run,
        "original_response": original_content,
        "repair_attempted": repair_attempted,
        "repaired_response": repaired_content,
        "repair_used": repair_used,
        "repair_score_changed": repair_score_changed,
        "final_response_used_for_scoring": final_content,
        "n_api_attempts": outcome.n_attempts,
        "latency_seconds": outcome.latency_seconds,
        "usage": {
            "prompt_tokens": outcome.prompt_tokens,
            "completion_tokens": outcome.completion_tokens,
            "total_tokens": outcome.total_tokens,
        },
    })

    checkpoint.append(CheckpointRecord(
        item_id=item_id, condition=condition, run=run,
        direction=item["direction"], split=item["split"],
        status=STATUS_COMPLETED, api_ok=True,
        parse_ok=bool(final_result.parse_ok), overall_score=final_result.overall_score,
        raw_json=final_content, timestamp=ts,
        latency_seconds=outcome.latency_seconds,
        prompt_tokens=outcome.prompt_tokens, completion_tokens=outcome.completion_tokens,
        total_tokens=outcome.total_tokens,
        repair_attempted=repair_attempted, repair_used=repair_used,
        original_raw_json=original_content,
    ))
    append_raw_results_row(paths, {
        "item_id": item_id, "condition": condition, "run": run,
        "direction": item["direction"], "split": item["split"],
        "quality_band": item.get("quality_band"), "domain": item.get("domain"), "system": item.get("system"),
        "status": STATUS_COMPLETED, "api_ok": True, "n_api_attempts": outcome.n_attempts, "api_error": "",
        "parse_ok": bool(final_result.parse_ok), "is_valid_schema": bool(final_vr.is_valid),
        "overall_score": final_result.overall_score if final_result.overall_score is not None else "",
        "repair_attempted": repair_attempted, "repair_used": repair_used, "repair_score_changed": repair_score_changed,
        "latency_seconds": outcome.latency_seconds,
        "prompt_tokens": outcome.prompt_tokens, "completion_tokens": outcome.completion_tokens,
        "total_tokens": outcome.total_tokens,
        "timestamp": ts, "raw_response": final_content, "original_raw_response": original_content,
    })
    result_writer.log(
        paths.run_id,
        f"item={item_id} condition={condition} status=completed score={final_result.overall_score} "
        f"repair_attempted={repair_attempted} repair_used={repair_used} "
        f"repair_score_changed={repair_score_changed} latency={outcome.latency_seconds:.2f}s"
    )


def rescale_1_5_to_100(score):
    if pd.isna(score):
        return None
    return (score - 1.0) / 4.0 * 100.0


def build_report_tables(df: pd.DataFrame) -> dict:
    df = df.copy()
    df["overall_score"] = pd.to_numeric(df["overall_score"], errors="coerce")
    df["score_0_100"] = df["overall_score"].apply(rescale_1_5_to_100)

    overview = pd.DataFrame([{
        "n_rows": len(df),
        "n_items": df["item_id"].nunique(),
        "api_success_rate": df["api_ok"].mean(),
        "first_pass_parse_success_rate": _first_pass_rate(df),
        "repair_attempted_rate": df["repair_attempted"].mean(),
        "repair_success_rate": _repair_success_rate(df),
        "repair_score_changed_count": int(df["repair_score_changed"].astype(bool).sum()) if "repair_score_changed" in df else 0,
        "mean_score_1_5": df["overall_score"].mean(),
        "sd_score_1_5": df["overall_score"].std(),
        "pct_score_rescaled_ge_90": (df["score_0_100"] >= 90).mean() * 100 if df["score_0_100"].notna().any() else None,
        "pct_score_rescaled_le_10": (df["score_0_100"] <= 10).mean() * 100 if df["score_0_100"].notna().any() else None,
        "mean_latency_seconds": df["latency_seconds"].mean(),
        "total_prompt_tokens": df["prompt_tokens"].sum(),
        "total_completion_tokens": df["completion_tokens"].sum(),
    }])

    by_condition = df.groupby("condition").agg(
        n=("item_id", "count"),
        api_success_rate=("api_ok", "mean"),
        mean_score=("overall_score", "mean"),
        sd_score=("overall_score", "std"),
        mean_latency_s=("latency_seconds", "mean"),
        total_prompt_tokens=("prompt_tokens", "sum"),
        total_completion_tokens=("completion_tokens", "sum"),
    ).reset_index()

    by_direction = df.groupby("direction").agg(
        n=("item_id", "count"),
        api_success_rate=("api_ok", "mean"),
        mean_score=("overall_score", "mean"),
        sd_score=("overall_score", "std"),
    ).reset_index()

    by_condition_direction = df.groupby(["condition", "direction"]).agg(
        n=("item_id", "count"),
        mean_score=("overall_score", "mean"),
        sd_score=("overall_score", "std"),
    ).reset_index()

    score_bins = pd.cut(df["overall_score"], bins=[1, 1.8, 2.6, 3.4, 4.2, 5.0001], include_lowest=True,
                         labels=["1.0-1.8", "1.8-2.6", "2.6-3.4", "3.4-4.2", "4.2-5.0"])
    score_distribution = (
        df.assign(score_bin=score_bins)
        .groupby(["condition", "score_bin"], observed=False).size()
        .reset_index(name="count")
    )

    return {
        "Overview": overview,
        "By_Condition": by_condition,
        "By_Direction": by_direction,
        "By_Cond_x_Direction": by_condition_direction,
        "Score_Distribution": score_distribution,
        "Raw_Rows": df.copy(),
    }


def _first_pass_rate(df: pd.DataFrame) -> float:
    ok = df[df["api_ok"] == True]  # noqa: E712
    if len(ok) == 0:
        return float("nan")
    return float((~ok["repair_attempted"].astype(bool)).mean())


def _repair_success_rate(df: pd.DataFrame) -> float:
    attempted = df[df["repair_attempted"] == True]  # noqa: E712
    if len(attempted) == 0:
        return float("nan")
    return float(attempted["repair_used"].astype(bool).mean())
