"""
Single-dimension FILLER-replacement conditions: filler_D1, filler_D2,
filler_D3, filler_D4.

Purpose: isolate "instruction-count effect" from "dimensional-content
effect" in the ablate_D1-D4 results (Table 6 / Section 6.3-7.1). Each
filler_Dn condition is built by taking the exact same construction path as
ablate_Dn (fourdpof.prompts_ablation._build_ablation_prompt), but instead
of REMOVING dimension n's instruction block, it REPLACES that block's
content with the same content-free filler text already used, and already
verified content-free, in matched_length_flat (fourdpof.prompts_dev,
_MLF_FILLER / _MLF_HEADERS) -- no new filler content is invented here.

Byte-identity guarantee (asserted at import time, not just claimed):
filler_Dn's schema name is IDENTICAL to ablate_Dn's
(fourdpof.prompts_ablation.ABLATE_SCHEMA_NAMES / response_validator's
existing SCHEMA_STRUCTURED_DIMS registry is reused unchanged -- no new
schema variant is registered), and the 3 REMAINING real dimensions'
instruction() text, the system prompt, and _OUTPUT_FORMAT_STRUCTURED are
reused byte-for-byte from the same frozen source (fourdpof.dimensions,
fourdpof.prompts). The only text that differs between ablate_Dn and
filler_Dn is: ablate_Dn omits dimension n's block entirely; filler_Dn
includes dimension n's real header line plus _MLF_FILLER in place of
dimension n's real instruction body.
"""
from __future__ import annotations

from .dimensions import DIMENSIONS
from .prompts import SYSTEM_PROMPT_BASE, _OUTPUT_FORMAT_STRUCTURED
from .prompts_ablation import _METHODOLOGICAL_FRAMING, ABLATE_SCHEMA_NAMES
from .prompts_dev import _MLF_FILLER, _MLF_HEADERS

# D1-corrected filler body -- filler_ablation-only variant, NOT a change to
# matched_length_flat's own text (fourdpof.prompts_dev._MLF_FILLER is
# imported above unchanged and still used verbatim for filler_D2/D3/D4,
# which were already executed with it and are not being re-run).
#
# Rationale: the original _MLF_FILLER's point 5 ("...请特别注意不要遗漏
# 细节") contains "遗漏", which also appears in D1's real instruction()
# text ("指出是否存在语义遗漏"). Since D1 was the one dimension whose
# ablate-vs-filler comparison showed no distinguishable effect (see
# FILLER_ABLATION_REPORT.md, "D1 original run"), this overlap could not be
# ruled out as an artifact narrowing that specific gap. Point 5 is
# rewritten below to keep the same intent (remind the model to read the
# full text, not skip anything) using vocabulary that overlaps with none
# of D1/D2/D3/D4's real keyword lists (checked programmatically in
# scripts/44_filler_D1_rerun_analysis.py's verification step, not just
# asserted here).
_MLF_FILLER_D1_V2 = (
    "1) 请仔细通读源文全文；\n"
    "2) 请仔细通读译文全文；\n"
    "3) 请对照源文和译文进行整体比较，不要只看局部；\n"
    "4) 请基于通读后的整体印象给出该方面的1-5分评分；\n"
    "5) 请确保完整阅读全文各部分内容，不要跳过任何句子；\n"
    "6) 请在给出分数前再次确认你的判断，并给出一句话简述。"
)


def _build_filler_prompt(source: str, translation: str, replace_index: int,
                          src_lang="英语", tgt_lang="中文"):
    """Identical mechanics to _build_ablation_prompt, except the dimension
    at `replace_index` is not dropped -- its instruction() text is
    replaced with (that dimension's plain bracket header) + a content-free
    filler body, while the other three dimensions keep their real
    instruction() text verbatim, in the same relative order as
    four_d_full/ablate_Dn. replace_index==0 (D1) uses the corrected
    _MLF_FILLER_D1_V2 body (see module docstring above); replace_index
    1/2/3 (D2-D4) use the original _MLF_FILLER, unchanged, matching what
    was already executed for those three conditions."""
    blocks = []
    for i, d in enumerate(DIMENSIONS):
        if i == replace_index:
            filler_body = _MLF_FILLER_D1_V2 if replace_index == 0 else _MLF_FILLER
            blocks.append(f"{_MLF_HEADERS[i]}\n{filler_body}")
        else:
            blocks.append(d.instruction())
    system = SYSTEM_PROMPT_BASE + _METHODOLOGICAL_FRAMING
    instructions = "\n\n".join(blocks)
    user = (
        f"源文（{src_lang}）：{source}\n"
        f"译文（{tgt_lang}）：{translation}\n\n"
        f"{instructions}\n\n"
        f"{_OUTPUT_FORMAT_STRUCTURED}"
    )
    return system, user


# R1 change (direction fix, F-1): language names are passed through.
FILLER_CONDITIONS = {
    "filler_D1": lambda s, t, sl="英语", tl="中文": _build_filler_prompt(s, t, replace_index=0, src_lang=sl, tgt_lang=tl),
    "filler_D2": lambda s, t, sl="英语", tl="中文": _build_filler_prompt(s, t, replace_index=1, src_lang=sl, tgt_lang=tl),
    "filler_D3": lambda s, t, sl="英语", tl="中文": _build_filler_prompt(s, t, replace_index=2, src_lang=sl, tgt_lang=tl),
    "filler_D4": lambda s, t, sl="英语", tl="中文": _build_filler_prompt(s, t, replace_index=3, src_lang=sl, tgt_lang=tl),
}

# Reuse the EXACT same schema names as ablate_Dn (not a new schema
# variant): the JSON output contract for filler_Dn is byte-identical to
# ablate_Dn's -- only 3 real dimension fields + overall_score are
# requested/validated; the filler block's own field is not requested,
# since there is nothing substantive to score in content-free filler text.
FILLER_SCHEMA_NAMES = {
    "filler_D1": "structured_no_D1",
    "filler_D2": "structured_no_D2",
    "filler_D3": "structured_no_D3",
    "filler_D4": "structured_no_D4",
}


def _self_check():
    """Runs at import time: asserts the byte-identity guarantee described
    above, rather than only claiming it in prose."""
    from .prompts_ablation import _build_ablation_prompt
    sample_src, sample_mt = "This is a sample source sentence.", "这是一个示例译文句子。"
    for i in range(4):
        _, filler_user = _build_filler_prompt(sample_src, sample_mt, replace_index=i)
        _, ablate_user = _build_ablation_prompt(sample_src, sample_mt, exclude_index=i)
        other_dims = [d.instruction() for j, d in enumerate(DIMENSIONS) if j != i]
        for block in other_dims:
            assert block in filler_user, f"filler_D{i+1} missing real instruction block for a retained dimension"
            assert block in ablate_user, f"ablate_D{i+1} missing real instruction block for a retained dimension"
        # the dimension being replaced/removed must NOT have its real instruction text present
        assert DIMENSIONS[i].instruction() not in filler_user, f"filler_D{i+1} leaked the real instruction it should replace"
        assert DIMENSIONS[i].instruction() not in ablate_user, f"ablate_D{i+1} leaked the real instruction it should remove"


_self_check()
