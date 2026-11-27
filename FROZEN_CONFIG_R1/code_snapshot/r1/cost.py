"""
Cost tracking from returned `usage` and official CNY prices (STAGE1 3.7).

Prices are passed in from run_config.yaml (sources and verbatim quotes are
in the config comments and STAGE1_REPORT.md):
  DeepSeek deepseek-flash, CNY / 1M tokens, https://api-docs.deepseek.com/zh-cn/quick_start/pricing
     off-peak: hit 0.02, miss 1, output 4;  peak: hit 0.04, miss 2, output 8
     "北京时间周一至周五（不含中国法定节假日）9:00 - 12:00、14:00 - 18:00 为高峰时段"
  Qwen qwen-plus-2025-12-01 (Beijing, 0<Token<=128K), https://help.aliyun.com/zh/model-studio/model-pricing
     input 0.8, output (non-thinking) 2; no cache discount listed for Beijing qwen-plus.
"""
from __future__ import annotations

import threading
from datetime import datetime

from .schedule import is_deepseek_peak


def usage_split(usage: dict) -> tuple:
    """(cache_hit, cache_miss, output) tokens from an OpenAI-style usage dict."""
    usage = usage or {}
    prompt = int(usage.get("prompt_tokens") or 0)
    out = int(usage.get("completion_tokens") or 0)
    if "prompt_cache_hit_tokens" in usage or "prompt_cache_miss_tokens" in usage:   # DeepSeek
        hit = int(usage.get("prompt_cache_hit_tokens") or 0)
        miss = int(usage.get("prompt_cache_miss_tokens") or 0)
    else:
        hit = int(((usage.get("prompt_tokens_details") or {}).get("cached_tokens")) or 0)
        miss = prompt - hit
    return hit, miss, out


def call_cost_cny(provider: str, usage: dict, prices: dict, when_utc: datetime, holidays=()) -> float:
    hit, miss, out = usage_split(usage)
    p = prices[provider]
    if provider == "deepseek":
        band = p["peak"] if is_deepseek_peak(when_utc, holidays) else p["offpeak"]
        return (hit * band["input_cache_hit"] + miss * band["input_cache_miss"] + out * band["output"]) / 1e6
    # qwen: no cache discount in Beijing for qwen-plus (DECISIONS_LOG D-10)
    return ((hit + miss) * p["input"] + out * p["output"]) / 1e6


class CostTracker:
    def __init__(self, budgets_cny: dict, spent: dict | None = None):
        self.budgets = dict(budgets_cny)
        self.spent = {k: 0.0 for k in budgets_cny}
        if spent:
            self.spent.update(spent)
        self._lock = threading.Lock()

    def add(self, provider: str, amount: float) -> float:
        with self._lock:
            self.spent[provider] = self.spent.get(provider, 0.0) + float(amount)
            return self.spent[provider]

    def fraction(self, provider: str) -> float:
        return self.spent.get(provider, 0.0) / self.budgets[provider]
