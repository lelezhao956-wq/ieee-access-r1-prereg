"""
R1 execution engine (replaces the July run_engine.py; July file kept verbatim
in engine_R1/fourdpof_july_verbatim/run_engine.py).

R1 changes vs July process_one (run_engine.py:80-224 in July):
  - prompt built through conditions_r1.build_messages() with the language
    labels taken from item["direction"] (July line 88 passed no labels);
  - one task = (experiment, item, condition, run, temperature, provider);
    the resume key includes temperature (STAGE1 3.6);
  - full request + response logging per call, including the repair call
    and GEMBA truncation retries (STAGE1 3.3, R3 2.2);
  - new checkpoint columns (response_model, system_fingerprint,
    request_sent_utc, ...);
  - score rule (M2, verified on July code): the score is the model's own
    `overall_score` field (parsing.py:61-65), or the July regex fallback
    (parsing.py:46-50) when JSON cannot be parsed even after the one repair
    call -- exactly as July analysis consumed it (all non-null
    overall_score rows; e.g. scripts/17_valid_analysis.py:145,
    20_holdout_analysis.py:129). Same rule for every JSON condition.
    is_valid_schema is stored so a strict-validity sensitivity can be run.
  - GEMBA: no JSON repair; finish_reason == "length" -> max_tokens + 200,
    at most 2 times (gpt_api.py:116-122; DECISIONS_LOG D-12).
"""
from __future__ import annotations

import csv
import json
import os
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Optional

from .checkpoint_manager import CheckpointManager, CheckpointRecord, STATUS_COMPLETED, STATUS_FAILED
from .conditions_r1 import REGISTRY, build_messages, lang_labels
from .llm_client_dev import ProviderConfig, CallRecord, call_chat, call_repair, HardStop
from .parsing import parse_response, EvalResult
from .prompts_gemba import parse_mqm_answer, gemba_parse_ok, gemba_to_1_5
from .response_validator import validate_result

SCORE_MATCH_TOLERANCE = 1e-6
GEMBA_TRUNCATION_STEP = 200
GEMBA_MAX_TRUNCATION_RETRIES = 2

RESULTS_FIELDS = [
    "experiment", "provider", "item_id", "condition", "run", "temperature", "direction", "split",
    "status", "api_ok", "parse_ok", "is_valid_schema", "overall_score", "gemba_raw_score",
    "repair_attempted", "repair_used", "repair_score_changed", "finish_reason",
    "response_model", "system_fingerprint", "request_sent_utc", "response_received_utc",
    "prompt_tokens", "completion_tokens", "prompt_cache_hit_tokens", "prompt_cache_miss_tokens",
    "cost_cny", "n_api_attempts", "latency_seconds", "prompt_sha256", "src_lang_label", "tgt_lang_label",
    "reasoning_present", "raw_response_path",
]


@dataclass
class Task:
    experiment: str
    provider: str
    condition: str
    item: dict
    run: int
    temperature: float
    top_p: float = 1.0
    max_tokens: int = 1024

    @property
    def key(self) -> str:
        return f"{self.experiment}|{self.item['item_id']}|{self.condition}|run{self.run}|T{self.temperature}"


@dataclass
class RunContext:
    provider_cfg: ProviderConfig
    checkpoint: CheckpointManager
    exp_dir: str
    cost_fn: Callable            # (usage, when_utc: datetime) -> CNY
    on_call: Callable            # (CallRecord, parse_ok|None, task) -> None  (stop monitor + cost tracker)
    transport: Optional[Callable] = None
    sleep: Optional[Callable] = None
    lock: threading.Lock = field(default_factory=threading.Lock)


def _utc_dt(s: Optional[str]) -> datetime:
    if not s:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(s)


def _scores_differ(a, b) -> bool:
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) > SCORE_MATCH_TOLERANCE


def _raw_path(ctx: RunContext, t: Task) -> str:
    return os.path.join(ctx.exp_dir, "raw_response",
                        f"{t.item['item_id']}__{t.condition}__run{t.run}__T{t.temperature}.json")


def _append_results(ctx: RunContext, row: dict) -> None:
    path = os.path.join(ctx.exp_dir, "raw_results.csv")
    with ctx.lock:
        exists = os.path.exists(path) and os.path.getsize(path) > 0
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=RESULTS_FIELDS)
            if not exists:
                w.writeheader()
            w.writerow({k: row.get(k, "") for k in RESULTS_FIELDS})


def _kw(t: Task, ctx: RunContext):
    kw = {}
    if ctx.transport is not None:
        kw["transport"] = ctx.transport
    if ctx.sleep is not None:
        kw["sleep"] = ctx.sleep
    return kw


def _usage_tokens(rec: CallRecord):
    u = rec.usage or {}
    hit = u.get("prompt_cache_hit_tokens")
    miss = u.get("prompt_cache_miss_tokens")
    if hit is None and isinstance(u.get("prompt_tokens_details"), dict):
        hit = u["prompt_tokens_details"].get("cached_tokens")
        if hit is not None and u.get("prompt_tokens") is not None:
            miss = int(u["prompt_tokens"]) - int(hit)
    return u.get("prompt_tokens"), u.get("completion_tokens"), hit, miss


def process_task(t: Task, ctx: RunContext) -> Optional[dict]:
    """Run one task unless already completed. Returns the results row, or
    None if skipped. Raises HardStop for MASTER section-5 conditions."""
    item = t.item
    if ctx.checkpoint.is_completed(item["item_id"], t.condition, t.run, t.temperature):
        return None                                    # never re-call a completed combination
    spec = REGISTRY[t.condition]
    messages = build_messages(t.condition, item)
    src_label, tgt_label = lang_labels(t.condition, item["direction"])
    cfg = ctx.provider_cfg
    kw = _kw(t, ctx)

    calls = []                                         # every API call made for this task
    total_cost = 0.0

    def do_call(msgs, max_tokens, repair_of=None):
        nonlocal total_cost
        if repair_of is None:
            rec = call_chat(msgs, cfg, t.temperature, t.top_p, max_tokens, **kw)
        else:
            rec = call_repair(repair_of, cfg, t.temperature, t.top_p, max_tokens, **kw)
        c = ctx.cost_fn(rec.usage, _utc_dt(rec.request_sent_utc)) if rec.ok else 0.0
        total_cost += c
        calls.append((rec, c))
        return rec

    main = do_call(messages, t.max_tokens)
    parse_ok = None
    score = None
    gemba_raw = None
    final_valid = False
    repair_attempted = repair_used = repair_score_changed = False
    original_content = main.content
    final_content = main.content
    repair_rec = None
    truncation_retries = []

    if main.ok and spec["kind"] == "gemba":
        cur = main
        mt = t.max_tokens
        n = 0
        while cur.finish_reason == "length" and n < GEMBA_MAX_TRUNCATION_RETRIES:
            n += 1
            mt += GEMBA_TRUNCATION_STEP
            cur = do_call(messages, mt)
            truncation_retries.append(cur)
            if not cur.ok:
                break
        final_rec = cur if cur.ok else main
        final_content = final_rec.content
        parse_ok = gemba_parse_ok(final_content)
        if parse_ok:
            gemba_raw = parse_mqm_answer(final_content)
            score = gemba_to_1_5(gemba_raw)
        final_valid = bool(parse_ok)
    elif main.ok:
        try:
            orig = parse_response(original_content, t.condition)
        except Exception:  # noqa: BLE001
            orig = EvalResult(condition=t.condition, overall_score=None, raw_response=original_content, parse_ok=False)
        orig_vr = validate_result(orig, spec["schema"])
        final = orig
        if not orig_vr.is_valid:
            repair_attempted = True
            repair_rec = do_call(None, t.max_tokens, repair_of=original_content)
            if repair_rec.ok:
                try:
                    rep = parse_response(repair_rec.content, t.condition)
                except Exception:  # noqa: BLE001
                    rep = EvalResult(condition=t.condition, overall_score=None, raw_response=repair_rec.content, parse_ok=False)
                rep_vr = validate_result(rep, spec["schema"])
                if _scores_differ(orig.overall_score, rep.overall_score):
                    repair_score_changed = True
                for dim, v in orig.dimension_scores.items():
                    if _scores_differ(v, rep.dimension_scores.get(dim)):
                        repair_score_changed = True
                if rep_vr.is_valid:
                    repair_used = True
                    final = rep
                    final_content = repair_rec.content
        final_vr = validate_result(final, spec["schema"])
        final_valid = bool(final_vr.is_valid)
        parse_ok = bool(final.parse_ok)
        score = final.overall_score                    # M2: model's overall field (July rule)

    reasoning_present = any(bool(r.reasoning_content) for r, _ in calls if r.ok)
    used = main
    if spec["kind"] == "gemba" and truncation_retries and truncation_retries[-1].ok:
        used = truncation_retries[-1]
    pt, ct, hit, miss = _usage_tokens(used)
    raw_path = _raw_path(ctx, t)
    model_ok = (not main.ok) or main.response_model == cfg.expected_model
    status = STATUS_COMPLETED if (main.ok and model_ok) else STATUS_FAILED

    payload = {
        "experiment": t.experiment, "provider": t.provider, "item_id": item["item_id"],
        "condition": t.condition, "run": t.run, "temperature": t.temperature,
        "direction": item["direction"], "split": item["split"],
        "src_lang_label": src_label, "tgt_lang_label": tgt_label,
        "status": status, "main_call": main.to_log(),
        "gemba_truncation_retries": [r.to_log() for r in truncation_retries],
        "repair_attempted": repair_attempted,
        "repair_call": repair_rec.to_log() if repair_rec is not None else None,
        "repair_used": repair_used, "repair_score_changed": repair_score_changed,
        "original_response": original_content,
        "reasoning_content_main": main.reasoning_content,
        "final_response_used_for_scoring": final_content,
        "parse_ok": parse_ok, "is_valid_schema": final_valid,
        "overall_score": score, "gemba_raw_score": gemba_raw,
        "cost_cny_all_calls": round(total_cost, 8),
        "api_key_env_var": cfg.api_key_env,
    }
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)

    rec_row = CheckpointRecord(
        item_id=item["item_id"], condition=t.condition, run=t.run,
        direction=item["direction"], split=item["split"], status=status,
        api_ok=main.ok, parse_ok=bool(parse_ok), overall_score=score,
        raw_json=final_content if main.ok else f"__API_ERROR__: {main.error}",
        timestamp=main.response_received_utc or main.first_request_sent_utc or "",
        latency_seconds=main.latency_seconds, prompt_tokens=pt, completion_tokens=ct,
        total_tokens=(used.usage or {}).get("total_tokens"),
        repair_attempted=repair_attempted, repair_used=repair_used, original_raw_json=original_content,
        response_model=main.response_model or "", system_fingerprint=main.system_fingerprint or "",
        request_sent_utc=main.request_sent_utc or main.first_request_sent_utc or "",
        temperature=t.temperature, experiment=t.experiment, provider=t.provider,
        response_received_utc=main.response_received_utc or "", http_status=main.http_status,
        finish_reason=used.finish_reason or "", n_api_attempts=sum(r.n_attempts for r, _ in calls),
        prompt_sha256=main.prompt_sha256, prompt_cache_hit_tokens=hit, prompt_cache_miss_tokens=miss,
        cost_cny=round(total_cost, 8), is_valid_schema=final_valid, repair_score_changed=repair_score_changed,
        reasoning_present=reasoning_present, gemba_raw_score=gemba_raw, raw_response_path=os.path.relpath(raw_path, ctx.exp_dir),
    )
    ctx.checkpoint.append(rec_row)
    row = {k: getattr(rec_row, k, "") for k in RESULTS_FIELDS if hasattr(rec_row, k)}
    row.update({"src_lang_label": src_label, "tgt_lang_label": tgt_label,
                "status": status, "overall_score": "" if score is None else score})
    _append_results(ctx, row)

    # stop-rule / cost bookkeeping AFTER the record is safely on disk (a
    # model mismatch is stored as status=failed, so a resumed run redoes it)
    for rec, _c in calls:
        ctx.on_call(rec, (final_valid if rec is main else None), t)
    return row
