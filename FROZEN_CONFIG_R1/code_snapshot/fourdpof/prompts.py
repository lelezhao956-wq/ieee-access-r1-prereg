"""
Prompt assembly for the three evaluation conditions.

VERBATIM copy of the prompt-construction logic from 7.19-four_d_pof.py
(_OUTPUT_FORMAT_FLAT, _OUTPUT_FORMAT_STRUCTURED, SYSTEM_PROMPT_BASE,
build_baseline_prompt, build_four_d_prompt, CONDITIONS). No wording,
ordering, or instruction content changed -- only relocated out of the
monolithic script so PromptManager can import it.
"""
from __future__ import annotations

from .dimensions import DIMENSIONS

_OUTPUT_FORMAT_FLAT = (
    "只输出一个 JSON 对象，不要有任何其他文字，格式如下：\n"
    '{"overall_score": <1到5的数字，可以有一位小数>}'
)

_OUTPUT_FORMAT_STRUCTURED = (
    "只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：\n"
    "{\n"
    '  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},\n'
    '  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},\n'
    '  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},\n'
    '  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},\n'
    '  "overall_score": <1-5，可以有一位小数>\n'
    "}"
)

SYSTEM_PROMPT_BASE = (
    "你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。"
)


def build_baseline_prompt(source: str, translation: str, src_lang="英语", tgt_lang="中文"):
    system = SYSTEM_PROMPT_BASE + " 请只给出一个整体质量分数，不需要分维度、不需要理由。"
    user = (
        f"源文（{src_lang}）：{source}\n"
        f"译文（{tgt_lang}）：{translation}\n\n"
        f"请给出该译文的整体质量评分。\n{_OUTPUT_FORMAT_FLAT}"
    )
    return system, user


def build_four_d_prompt(
    source: str,
    translation: str,
    src_lang="英语",
    tgt_lang="中文",
    include_contextual_grounding: bool = True,
):
    """
    完整4D-POF（include_contextual_grounding=True）或消融配置
    （include_contextual_grounding=False，对应论文 4.2.4 的 ablated 条件）。
    """
    dims = DIMENSIONS if include_contextual_grounding else DIMENSIONS[:3]

    system = (
        SYSTEM_PROMPT_BASE
        + " 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，"
          "最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，"
          "综合分数应反映你对译文的整体判断。"
    )
    instructions = "\n\n".join(d.instruction() for d in dims)
    user = (
        f"源文（{src_lang}）：{source}\n"
        f"译文（{tgt_lang}）：{translation}\n\n"
        f"{instructions}\n\n"
        f"{_OUTPUT_FORMAT_STRUCTURED}"
    )
    return system, user


CONDITIONS = {
    "baseline": lambda s, t: build_baseline_prompt(s, t),
    "four_d": lambda s, t: build_four_d_prompt(s, t, include_contextual_grounding=True),
    "ablated": lambda s, t: build_four_d_prompt(s, t, include_contextual_grounding=False),
}
