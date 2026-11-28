"""
Single-dimension ablation conditions: ablate_D1, ablate_D2, ablate_D3, ablate_D4.

MECHANICAL construction only, per explicit instruction: each ablation is
built by removing exactly one dimension's instruction block from the
frozen four_d_full prompt (fourdpof.prompts.build_four_d_prompt) and
leaving everything else byte-identical -- same SYSTEM_PROMPT_BASE, same
methodological framing sentence, same _OUTPUT_FORMAT_STRUCTURED, same
per-dimension instruction() text for the 3 dimensions that remain, same
user-prompt template. Nothing is redesigned, added, or optimized.

This file does NOT modify fourdpof/prompts.py, fourdpof/dimensions.py, or
fourdpof/run_engine.py -- it only imports their frozen constants/functions
and calls the exact same construction logic build_four_d_prompt already
uses, with a different `dims` subset.

ablate_D4 is, by construction, BYTE-IDENTICAL to the pre-existing
`fourdpof.prompts.CONDITIONS["ablated"]` condition (both are
DIMENSIONS[:3], i.e. drop only contextual_grounding) -- this is verified
in scripts/21_ablation_schema_test.py as a regression check, not asserted
here.
"""
from __future__ import annotations

from .dimensions import DIMENSIONS
from .prompts import SYSTEM_PROMPT_BASE, _OUTPUT_FORMAT_STRUCTURED

_METHODOLOGICAL_FRAMING = (
    " 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，"
    "最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，"
    "综合分数应反映你对译文的整体判断。"
)


def _build_ablation_prompt(source: str, translation: str, exclude_index: int,
                            src_lang="英语", tgt_lang="中文"):
    """Identical mechanics to fourdpof.prompts.build_four_d_prompt, just
    with the dim at `exclude_index` removed from the instruction block."""
    dims = DIMENSIONS[:exclude_index] + DIMENSIONS[exclude_index + 1:]
    system = SYSTEM_PROMPT_BASE + _METHODOLOGICAL_FRAMING
    instructions = "\n\n".join(d.instruction() for d in dims)
    user = (
        f"源文（{src_lang}）：{source}\n"
        f"译文（{tgt_lang}）：{translation}\n\n"
        f"{instructions}\n\n"
        f"{_OUTPUT_FORMAT_STRUCTURED}"
    )
    return system, user


# DIMENSIONS index: 0=D1 semantic_attribution, 1=D2 prompt_routing,
# 2=D3 cultural_mapping, 3=D4 contextual_grounding
# R1 change (direction fix, F-1): language names are passed through.
ABLATE_CONDITIONS = {
    "ablate_D1": lambda s, t, sl="英语", tl="中文": _build_ablation_prompt(s, t, exclude_index=0, src_lang=sl, tgt_lang=tl),
    "ablate_D2": lambda s, t, sl="英语", tl="中文": _build_ablation_prompt(s, t, exclude_index=1, src_lang=sl, tgt_lang=tl),
    "ablate_D3": lambda s, t, sl="英语", tl="中文": _build_ablation_prompt(s, t, exclude_index=2, src_lang=sl, tgt_lang=tl),
    "ablate_D4": lambda s, t, sl="英语", tl="中文": _build_ablation_prompt(s, t, exclude_index=3, src_lang=sl, tgt_lang=tl),
}

# which 3 dimension field names remain (and are therefore REQUIRED in the
# JSON response) for each ablation -- used to register a schema variant
# with response_validator that doesn't wrongly demand the deliberately
# removed dimension's field.
ABLATE_REMAINING_DIMS = {
    "ablate_D1": [d.name for d in DIMENSIONS[1:]],
    "ablate_D2": [DIMENSIONS[0].name] + [d.name for d in DIMENSIONS[2:]],
    "ablate_D3": [d.name for d in DIMENSIONS[:2]] + [DIMENSIONS[3].name],
    "ablate_D4": [d.name for d in DIMENSIONS[:3]],
}

ABLATE_SCHEMA_NAMES = {cond: f"structured_no_{cond.split('_')[1]}" for cond in ABLATE_CONDITIONS}
