"""
Response parsing.

VERBATIM copy of EvalResult / _extract_json / parse_response from
7.19-four_d_pof.py. Parsing logic unchanged.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Optional

from .dimensions import DIMENSIONS


@dataclass
class EvalResult:
    condition: str
    overall_score: Optional[float]
    dimension_scores: dict = field(default_factory=dict)   # {dim_name: score}
    dimension_rationales: dict = field(default_factory=dict)
    raw_response: str = ""
    parse_ok: bool = True


def _extract_json(text: str) -> Optional[dict]:
    """从模型输出中稳健地抠出JSON（容忍前后多余文字/代码块围栏）。"""
    text = text.strip()
    text = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
    return None


def parse_response(raw_text: str, condition: str) -> EvalResult:
    data = _extract_json(raw_text)
    if data is None:
        # 兜底：正则硬找一个1-5的数字
        m = re.search(r"(?:overall[_ ]?score|总分|整体分)\D{0,10}([1-5](?:\.\d)?)", raw_text, re.I)
        score = float(m.group(1)) if m else None
        return EvalResult(condition=condition, overall_score=score, raw_response=raw_text, parse_ok=False)

    dim_scores, dim_rationales = {}, {}
    for dim in DIMENSIONS:
        entry = data.get(dim.name)
        if isinstance(entry, dict):
            if "score" in entry:
                dim_scores[dim.name] = float(entry["score"])
            if "rationale" in entry:
                dim_rationales[dim.name] = entry["rationale"]

    overall = data.get("overall_score")
    return EvalResult(
        condition=condition,
        overall_score=float(overall) if overall is not None else None,
        dimension_scores=dim_scores,
        dimension_rationales=dim_rationales,
        raw_response=raw_text,
        parse_ok=True,
    )
