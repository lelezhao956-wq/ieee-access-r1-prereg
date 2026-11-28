"""
DEV-execution LLM calling: retry-on-API-failure + token-usage capture +
one-shot JSON repair.

This is NEW code, separate from fourdpof/llm_client.py (which stays
untouched, verbatim, per the algorithm-freeze rule). It exists because
call_llm() only returns the message content string -- it does not expose
the `usage` field the DEV execution rules require us to save. Rather than
modify call_llm, this module makes its own HTTP request (same endpoint,
same headers, same payload shape as call_llm) and additionally returns
token usage and wall-clock latency.

Two independent failure-handling mechanisms, per the DEV execution rules:
  - API failure (network error / non-2xx / malformed API envelope):
    retried up to 2 times (3 attempts total), same request each time.
  - JSON failure (the model's content isn't valid/complete JSON for the
    condition's schema): ONE repair attempt -- a second, separate API call
    asking the model to reformat its own prior output into valid JSON.
    The repair call itself is also subject to the same API-failure retry
    policy. Both the original and the repaired response are always kept
    (see CheckpointRecord.raw_json / original_raw_json).
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Optional

import requests

from .llm_client import LLMConfig

MAX_API_RETRIES = 2  # i.e. up to 3 total attempts
RETRY_DELAY_SECONDS = 2.0

# Updated per explicit VALID-prep instruction: this is the ONLY prompt
# touched in this phase (baseline_flat/matched_length_flat/four_d_full
# prompts, scoring criteria, model, temperature, and generation
# parameters are all unchanged). The four mandated sentences below are
# included verbatim, exactly as specified.
REPAIR_SYSTEM_PROMPT = (
    "你是一个JSON格式修复助手。你的唯一任务是把输入的文本转换成合法的JSON对象，"
    "修复格式问题（例如多余文字、代码块围栏、未转义的引号、缺失引号、多余逗号等）。\n"
    "Do not re-evaluate the translation.\n"
    "Do not change any score values.\n"
    "Do not add or remove evaluation judgments.\n"
    "Only repair JSON syntax, escaping, or schema formatting."
)


def _repair_user_prompt(broken_text: str) -> str:
    return (
        "以下内容本应是一个合法的JSON对象，但格式有误。"
        "请只输出修复后的合法JSON对象，不要输出任何其他文字、不要使用代码块围栏：\n\n"
        f"{broken_text}"
    )


@dataclass
class ApiCallOutcome:
    api_ok: bool
    content: str = ""
    error_message: str = ""
    n_attempts: int = 0
    latency_seconds: float = 0.0
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    raw_envelope: dict = field(default_factory=dict)


def _single_request(system_prompt: str, user_prompt: str, cfg: LLMConfig) -> dict:
    """One HTTP call. Raises on any failure (network, HTTP status, envelope
    shape) -- caller (call_with_retry) is responsible for retrying."""
    if not cfg.api_key:
        raise RuntimeError("no api_key on LLMConfig (LLM_API_KEY not set)")
    headers = {
        "Authorization": f"Bearer {cfg.api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": cfg.model,
        "temperature": cfg.temperature,
        "top_p": cfg.top_p,
        "max_tokens": cfg.max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    resp = requests.post(cfg.resolved_base_url(), headers=headers, json=payload, timeout=cfg.timeout)
    resp.raise_for_status()
    return resp.json()


def call_with_retry(system_prompt: str, user_prompt: str, cfg: LLMConfig) -> ApiCallOutcome:
    """Up to 1 + MAX_API_RETRIES attempts. Returns an ApiCallOutcome that is
    always populated (api_ok=False on total failure, never raises)."""
    last_error = ""
    t0 = time.perf_counter()
    for attempt in range(1, MAX_API_RETRIES + 2):
        try:
            data = _single_request(system_prompt, user_prompt, cfg)
            latency = time.perf_counter() - t0
            content = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {}) or {}
            return ApiCallOutcome(
                api_ok=True,
                content=content,
                n_attempts=attempt,
                latency_seconds=latency,
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                total_tokens=usage.get("total_tokens"),
                raw_envelope=data,
            )
        except Exception as exc:  # noqa: BLE001 -- network/HTTP/shape errors all retry the same way
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt <= MAX_API_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS)
    latency = time.perf_counter() - t0
    return ApiCallOutcome(
        api_ok=False, error_message=last_error, n_attempts=MAX_API_RETRIES + 1, latency_seconds=latency,
    )


def attempt_json_repair(broken_content: str, cfg: LLMConfig) -> ApiCallOutcome:
    """One repair attempt: a fresh API call (itself retried on API failure
    per call_with_retry) asking the model to reformat broken_content into
    valid JSON. Does not touch scoring content/instructions."""
    return call_with_retry(REPAIR_SYSTEM_PROMPT, _repair_user_prompt(broken_content), cfg)
