"""
PromptManager -- single point of access for prompt assembly + prompt sizing.

Wraps fourdpof.prompts.CONDITIONS (baseline / four_d / ablated). Content is
untouched (see prompts.py header); this module only adds a uniform
build()/list_conditions()/measure() interface so ExperimentRunner and the
prompt-audit script don't need to import prompt internals directly.
"""
from __future__ import annotations

from typing import Optional

from .prompts import CONDITIONS
from .data_loader import DataLoader


class PromptManager:
    def __init__(self, conditions: Optional[dict] = None):
        self.conditions = conditions if conditions is not None else CONDITIONS

    def list_conditions(self) -> list[str]:
        return list(self.conditions.keys())

    def build(self, condition: str, source: str, translation: str) -> tuple[str, str]:
        if condition not in self.conditions:
            raise ValueError(f"condition 必须是 {list(self.conditions)} 之一，收到 {condition!r}")
        return self.conditions[condition](source, translation)

    def measure(self, condition: str, source: str, translation: str) -> dict:
        """Character-length breakdown for a single (condition, source,
        translation) instantiation. Token counts are computed separately
        by scripts/05_prompt_audit.py (needs tiktoken)."""
        system, user = self.build(condition, source, translation)
        return {
            "condition": condition,
            "system_prompt": system,
            "user_prompt": user,
            "system_chars": len(system),
            "user_chars": len(user),
            "total_chars": len(system) + len(user),
        }
