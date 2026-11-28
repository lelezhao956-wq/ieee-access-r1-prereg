import json
import os
import sys

import pytest

ENGINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ENGINE)

ITEM_ENZH = {"item_id": "T_EN1", "direction": "enzh", "split": "dev",
             "source_clean": "The cat sat on the mat.", "candidate_mt_clean": "猫坐在垫子上。"}
ITEM_ZHEN = {"item_id": "T_ZH1", "direction": "zhen", "split": "dev",
             "source_clean": "猫坐在垫子上。", "candidate_mt_clean": "The cat sat on the mat."}

STRUCT_OK = json.dumps({
    "semantic_attribution": {"score": 4, "rationale": "ok"},
    "prompt_routing": {"score": 4, "rationale": "ok"},
    "cultural_mapping": {"score": 3, "rationale": "ok"},
    "contextual_grounding": {"score": 4, "rationale": "ok"},
    "overall_score": 3.8,
})


def envelope(content, model="deepseek-flash", fp="fp_A", finish="stop", reasoning=None, usage=None):
    msg = {"role": "assistant", "content": content}
    if reasoning is not None:
        msg["reasoning_content"] = reasoning
    return {"id": "chatcmpl-x", "object": "chat.completion", "created": 1764300000, "model": model,
            "system_fingerprint": fp,
            "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
            "usage": usage or {"prompt_tokens": 700, "completion_tokens": 200, "total_tokens": 900,
                               "prompt_cache_hit_tokens": 500, "prompt_cache_miss_tokens": 200}}


class FakeTransport:
    """Scripted transport: list of (status, body) or Exception; records payloads."""
    def __init__(self, script):
        self.script = list(script)
        self.payloads = []
        self.headers = []

    def __call__(self, url, headers, payload, timeout):
        self.payloads.append(json.loads(json.dumps(payload)))
        self.headers.append(dict(headers))
        nxt = self.script.pop(0) if self.script else (200, envelope(STRUCT_OK))
        if isinstance(nxt, Exception):
            raise nxt
        return nxt


@pytest.fixture
def ds_cfg(monkeypatch):
    from fourdpof.llm_client_dev import ProviderConfig
    monkeypatch.setenv("TEST_DS_KEY", "sk-test-not-real")
    return ProviderConfig(name="deepseek", base_url="https://example.invalid/v1/chat/completions",
                          model="deepseek-flash", expected_model="deepseek-flash", api_key_env="TEST_DS_KEY",
                          extra_body={"thinking": {"type": "disabled"}}, max_retries=5)


@pytest.fixture
def qw_cfg(monkeypatch):
    from fourdpof.llm_client_dev import ProviderConfig
    monkeypatch.setenv("TEST_QW_KEY", "sk-test-not-real-q")
    return ProviderConfig(name="qwen", base_url="https://example.invalid/v1/chat/completions",
                          model="qwen-plus-2025-12-01", expected_model="qwen-plus-2025-12-01",
                          api_key_env="TEST_QW_KEY", extra_body={"enable_thinking": False})
