"""
DEV-phase condition prompts.

Scope, per explicit user instruction during DEV preparation:
    - Only 3 conditions are built here: baseline_flat, matched_length_flat,
      four_d_full. These are the only 3 conditions that will actually run
      in DEV.
    - The remaining 4 conditions of the eventual 7-condition full study
      (named ablate_D1, ablate_D2, ablate_D3, ablate_D4 per the user's
      naming) are OUT OF SCOPE for this phase and are deliberately NOT
      implemented here. Do not add them without an explicit go-ahead --
      see NOT_YET_IMPLEMENTED_CONDITIONS below.

baseline_flat and four_d_full are plain aliases of the existing,
untouched fourdpof.prompts.build_baseline_prompt / build_four_d_prompt --
zero wording changes, just a DEV-phase name mapping.

matched_length_flat is NEW (did not exist before DEV prep) and is a
length-and-schema-matched structural control for four_d_full:
    - same output JSON schema as four_d_full (same 4 field names +
      overall_score), per explicit instruction ("matched_length_flat must
      use the same output schema as four_d_full, because it is a
      length-controlled structural comparison")
    - same field HEADERS as the real D1-D4 blocks (so the model maps its
      answer to the correct JSON key, and so the prompt is close in shape
      to four_d_full's)
    - but the instructional CONTENT under each header is generic reading-
      process filler, not the real dimension-specific evaluation criteria
      -- this isolates "does asking for 4 labeled sub-scores + a longer
      prompt help" from "does the actual D1-D4 expert content help"
    - filler length was hand-tuned to be close to (not necessarily exactly
      equal to) the real D1-D4 instruction block's fixed length (672 chars
      for the real block vs. 656 chars for the filler block, using the
      sample sentence in fourdpof/prompts.py's docstring context)

This file's content is genuinely NEW and was DESIGNED (not extracted
verbatim from an existing document) -- unlike dimensions.py/prompts.py
which are byte-identical ports of the original script. That distinction
is intentional and is called out here for audit purposes.
"""
from __future__ import annotations

from .prompts import (
    SYSTEM_PROMPT_BASE,
    _OUTPUT_FORMAT_STRUCTURED,
    build_baseline_prompt,
    build_four_d_prompt,
)

NOT_YET_IMPLEMENTED_CONDITIONS = ["ablate_D1", "ablate_D2", "ablate_D3", "ablate_D4"]

# ---------------------------------------------------------------------------
# matched_length_flat -- neutral, content-free filler under real field headers
# ---------------------------------------------------------------------------

_MLF_FILLER = (
    "1) 请仔细通读源文全文；\n"
    "2) 请仔细通读译文全文；\n"
    "3) 请对照源文和译文进行整体比较，不要只看局部；\n"
    "4) 请基于通读后的整体印象给出该方面的1-5分评分；\n"
    "5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；\n"
    "6) 请在给出分数前再次确认你的判断，并给出一句话简述。"
)

_MLF_HEADERS = [
    "【语义归因 Semantic Attribution】",
    "【提示路由 Prompt Routing】",
    "【文化映射 Cultural Mapping】",
    "【语境锚定 Contextual Grounding】",
]

_MLF_INSTRUCTIONS = "\n\n".join(f"{h}\n{_MLF_FILLER}" for h in _MLF_HEADERS)

_MLF_SYSTEM_ADDITION = (
    " 请按下列JSON结构给出四个方面的分项评分和一个整体评分，"
    "每个方面独立给出分数(1-5)和简要说明。"
)


def build_matched_length_flat_prompt(source: str, translation: str, src_lang="英语", tgt_lang="中文"):
    system = SYSTEM_PROMPT_BASE + _MLF_SYSTEM_ADDITION
    user = (
        f"源文（{src_lang}）：{source}\n"
        f"译文（{tgt_lang}）：{translation}\n\n"
        f"{_MLF_INSTRUCTIONS}\n\n"
        f"{_OUTPUT_FORMAT_STRUCTURED}"
    )
    return system, user


def build_baseline_flat_prompt(source: str, translation: str, src_lang="英语", tgt_lang="中文"):
    """Alias -- identical to fourdpof.prompts.build_baseline_prompt, renamed for DEV."""
    return build_baseline_prompt(source, translation, src_lang, tgt_lang)


def build_four_d_full_prompt(source: str, translation: str, src_lang="英语", tgt_lang="中文"):
    """Alias -- identical to fourdpof.prompts.build_four_d_prompt(include_contextual_grounding=True)."""
    return build_four_d_prompt(source, translation, src_lang, tgt_lang, include_contextual_grounding=True)


# R1 change (direction fix, F-1): every builder now receives the source /
# target language names. Defaults stay "英语"/"中文" so a 2-argument call
# reproduces the July behaviour byte-for-byte (used only by *_WRONGLABEL).
DEV_CONDITIONS = {
    "baseline_flat": lambda s, t, sl="英语", tl="中文": build_baseline_flat_prompt(s, t, sl, tl),
    "matched_length_flat": lambda s, t, sl="英语", tl="中文": build_matched_length_flat_prompt(s, t, sl, tl),
    "four_d_full": lambda s, t, sl="英语", tl="中文": build_four_d_full_prompt(s, t, sl, tl),
}

# which JSON schema each DEV condition's response is expected to follow
DEV_CONDITION_SCHEMA = {
    "baseline_flat": "flat",         # {"overall_score": <1-5>}
    "matched_length_flat": "structured",  # same schema as four_d_full
    "four_d_full": "structured",
}

# --- Ablation-phase addition (additive only) ---------------------------
# The 3 entries above are untouched (verified byte-identical in
# scripts/21_ablation_schema_test.py). This merges in the 4 single-
# dimension ablation conditions so fourdpof.run_engine (unmodified) can
# run them through the exact same DEV_CONDITIONS/DEV_CONDITION_SCHEMA
# lookup it already uses for baseline_flat/matched_length_flat/four_d_full.
from .prompts_ablation import ABLATE_CONDITIONS, ABLATE_SCHEMA_NAMES  # noqa: E402

DEV_CONDITIONS.update(ABLATE_CONDITIONS)
DEV_CONDITION_SCHEMA.update(ABLATE_SCHEMA_NAMES)
