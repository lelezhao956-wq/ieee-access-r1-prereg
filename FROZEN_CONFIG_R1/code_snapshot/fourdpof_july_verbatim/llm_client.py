"""
LLM backend config + call function.

VERBATIM copy of LLMConfig / call_llm from 7.19-four_d_pof.py.
Not modified, not called anywhere in this audit/refactor phase.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LLMConfig:
    """
    对应论文 4.2.1 的解码配置：temperature=0.7, top_p=1.0, max_tokens=512。
    backend 支持任何 OpenAI-compatible /chat/completions 接口
    （DeepSeek、OpenAI、Moonshot、通义千问兼容模式等都可以直接用）。
    """
    backend: str = "deepseek"          # "deepseek" | "openai" | "custom"
    api_key: Optional[str] = field(default_factory=lambda: os.environ.get("LLM_API_KEY"))
    base_url: Optional[str] = None     # 不填则按 backend 用默认值
    model: str = "deepseek-chat"
    temperature: float = 0.7
    top_p: float = 1.0
    max_tokens: int = 512
    timeout: int = 60

    def resolved_base_url(self) -> str:
        if self.base_url:
            return self.base_url
        defaults = {
            "deepseek": "https://api.deepseek.com/v1/chat/completions",
            "openai": "https://api.openai.com/v1/chat/completions",
        }
        if self.backend not in defaults:
            raise ValueError(
                f"backend='{self.backend}' 没有默认 base_url，请显式传入 base_url"
            )
        return defaults[self.backend]


def call_llm(system_prompt: str, user_prompt: str, cfg: LLMConfig) -> str:
    """调用 OpenAI-compatible chat completions 接口，返回原始文本。"""
    if not cfg.api_key:
        raise RuntimeError(
            "没有找到 API key。请设置环境变量 LLM_API_KEY，"
            "或在 LLMConfig(api_key=...) 里直接传入。"
        )

    import requests  # 延迟导入，避免没装 requests 时连 --help 都跑不了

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
    resp = requests.post(
        cfg.resolved_base_url(), headers=headers, json=payload, timeout=cfg.timeout
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]
