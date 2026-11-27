"""
R1 LLM client (replaces the July llm_client_dev.py; July file kept verbatim
in engine_R1/fourdpof_july_verbatim/llm_client_dev.py).

R1 changes (STAGE1 step 3.3, 3.8; R3 2.1-2.3, M1; MASTER stage 6):
  - full request logging: model, all parameters, every message, prompt
    SHA-256, send/receive time (UTC) per attempt; the API key is never
    stored (only the env-var NAME is).
  - full response logging: the complete JSON envelope (model,
    system_fingerprint, id, created, finish_reason, usage, ...), HTTP status.
  - every attempt recorded (time, status, error, latency).
  - retries: HTTP 429 / 5xx / network errors -> exponential backoff, at most
    5 retries (MASTER stage 6). 401/402 -> HardStop (MASTER 5.4). Other 4xx:
    not retried.
  - thinking mode explicitly disabled per provider through `extra_body`
    (DeepSeek: {"thinking": {"type": "disabled"}}; Qwen: {"enable_thinking": false}).
  - multi-provider config (endpoint, model, key env-var, limits) kept apart.

The JSON-repair prompt is unchanged from July (lines kept verbatim).
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Optional

# --- unchanged from July (fourdpof_july_verbatim/llm_client_dev.py:42-57) ---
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
# --- end unchanged block ---


class HardStop(Exception):
    """Raised for MASTER section-5 hard-stop conditions."""
    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


@dataclass
class ProviderConfig:
    name: str                      # "deepseek" | "qwen"
    base_url: str                  # full .../chat/completions URL
    model: str
    expected_model: str
    api_key_env: str
    extra_body: dict = field(default_factory=dict)
    timeout: int = 120
    max_retries: int = 5
    backoff_base: float = 2.0
    backoff_max: float = 64.0

    def api_key(self) -> Optional[str]:
        return os.environ.get(self.api_key_env)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def messages_sha256(messages: list) -> str:
    blob = json.dumps(messages, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def build_payload(messages: list, cfg: ProviderConfig, temperature: float, top_p: float, max_tokens: int) -> dict:
    payload = {
        "model": cfg.model,
        "messages": messages,
        "temperature": temperature,
        "top_p": top_p,
        "max_tokens": max_tokens,
        "stream": False,
    }
    payload.update(cfg.extra_body)       # thinking switch etc.
    return payload


@dataclass
class CallRecord:
    ok: bool
    request: dict                       # payload actually sent (no key)
    prompt_sha256: str
    content: str = ""
    reasoning_content: str = ""
    finish_reason: Optional[str] = None
    response_model: Optional[str] = None
    system_fingerprint: Optional[str] = None
    response_id: Optional[str] = None
    created: Optional[int] = None
    usage: dict = field(default_factory=dict)
    http_status: Optional[int] = None
    request_sent_utc: Optional[str] = None       # send time of the attempt that produced the result
    response_received_utc: Optional[str] = None
    first_request_sent_utc: Optional[str] = None
    latency_seconds: float = 0.0
    attempts: list = field(default_factory=list)
    envelope: dict = field(default_factory=dict)
    error: str = ""

    @property
    def n_attempts(self) -> int:
        return len(self.attempts)

    def to_log(self) -> dict:
        return {
            "ok": self.ok, "request": self.request, "prompt_sha256": self.prompt_sha256,
            "http_status": self.http_status, "request_sent_utc": self.request_sent_utc,
            "response_received_utc": self.response_received_utc,
            "first_request_sent_utc": self.first_request_sent_utc,
            "latency_seconds": self.latency_seconds, "attempts": self.attempts,
            "response_envelope": self.envelope, "error": self.error,
        }


def _default_transport(url: str, headers: dict, payload: dict, timeout: int):
    import requests
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    try:
        body = resp.json()
    except ValueError:
        body = {"_non_json_body": resp.text[:2000]}
    return resp.status_code, body


def call_chat(messages: list, cfg: ProviderConfig, temperature: float, top_p: float, max_tokens: int,
              transport: Optional[Callable] = None, sleep: Callable = time.sleep) -> CallRecord:
    transport = transport or _default_transport
    payload = build_payload(messages, cfg, temperature, top_p, max_tokens)
    rec = CallRecord(ok=False, request=payload, prompt_sha256=messages_sha256(messages))
    key = cfg.api_key()
    if not key:
        raise HardStop("missing_api_key", f"environment variable {cfg.api_key_env} is not set")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    t_start = time.perf_counter()
    for attempt in range(1, cfg.max_retries + 2):
        sent = utcnow()
        if rec.first_request_sent_utc is None:
            rec.first_request_sent_utc = sent
        t0 = time.perf_counter()
        status, body, err = None, None, ""
        try:
            status, body = transport(cfg.base_url, headers, payload, cfg.timeout)
        except Exception as exc:  # noqa: BLE001  network / timeout
            err = f"{type(exc).__name__}: {exc}"
        received = utcnow()
        att = {"attempt": attempt, "sent_utc": sent, "received_utc": received, "http_status": status,
               "latency_seconds": round(time.perf_counter() - t0, 3), "error": err}
        if status is not None and status != 200:
            att["error"] = f"HTTP {status}: {json.dumps(body, ensure_ascii=False)[:500]}"
        rec.attempts.append(att)

        if status == 200 and isinstance(body, dict) and body.get("choices"):
            try:
                msg = body["choices"][0].get("message", {}) or {}
                rec.content = msg.get("content") or ""
                rec.reasoning_content = msg.get("reasoning_content") or ""
                rec.finish_reason = body["choices"][0].get("finish_reason")
            except (KeyError, IndexError, TypeError, AttributeError) as exc:
                att["error"] = f"malformed envelope: {exc}"
                retryable = True
            else:
                rec.ok = True
                rec.envelope = body
                rec.response_model = body.get("model")
                rec.system_fingerprint = body.get("system_fingerprint")
                rec.response_id = body.get("id")
                rec.created = body.get("created")
                rec.usage = body.get("usage") or {}
                rec.http_status = status
                rec.request_sent_utc = sent
                rec.response_received_utc = received
                rec.latency_seconds = round(time.perf_counter() - t_start, 3)
                return rec
        elif status in (401, 402):
            rec.http_status = status
            rec.envelope = body if isinstance(body, dict) else {}
            rec.error = att["error"]
            raise HardStop("auth_or_balance", f"{cfg.name} HTTP {status}")
        if status == 200:
            retryable = True                        # 200 without choices: malformed
            att["error"] = att["error"] or "HTTP 200 without choices"
        elif status is None:
            retryable = True                        # network error / timeout
        else:
            retryable = status == 429 or status >= 500
        rec.http_status = status
        rec.error = att["error"]
        if not retryable or attempt > cfg.max_retries:
            break
        delay = min(cfg.backoff_max, cfg.backoff_base ** attempt) * (0.75 + 0.5 * random.random())
        sleep(delay)
    rec.latency_seconds = round(time.perf_counter() - t_start, 3)
    return rec


def call_repair(broken_content: str, cfg: ProviderConfig, temperature: float, top_p: float, max_tokens: int,
                transport: Optional[Callable] = None, sleep: Callable = time.sleep) -> CallRecord:
    msgs = [{"role": "system", "content": REPAIR_SYSTEM_PROMPT},
            {"role": "user", "content": _repair_user_prompt(broken_content)}]
    return call_chat(msgs, cfg, temperature, top_p, max_tokens, transport=transport, sleep=sleep)
