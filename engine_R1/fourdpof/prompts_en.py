"""
R1 (Experiment H): English-language versions of the three main conditions.

DRAFT, NOT LOCKED -- awaiting author review (R3 plan B-6, 2.8). Each
constant below is a segment-by-segment translation of the Chinese constant
named in its comment; no content was added or removed. Paragraph numbering
used in ENGLISH_PROMPTS_DRAFT.md: P01 ... P17 (see EN_SEGMENTS at bottom).

Structure, field names (JSON keys), numbering and order are identical to
the Chinese prompts (fourdpof/prompts.py, dimensions.py, prompts_dev.py).
Only matched_length_flat's English filler body was re-tuned in length so
that the English matched_length_flat matches the English four_d_full in
token count (see ENGLISH_PROMPTS_DRAFT.md, section "Length matching").
"""
from __future__ import annotations

# P01  <- prompts.py:30-32 SYSTEM_PROMPT_BASE
SYSTEM_PROMPT_BASE_EN = (
    "You are a professional expert in machine translation quality evaluation. "
    "Scores range from 1 to 5 (5 = excellent, 1 = very poor)."
)

# P02  <- prompts.py:36 (baseline system addition)
_BASELINE_SYSTEM_ADDITION_EN = (
    " Please give only one overall quality score; no per-dimension scores and no rationale are needed."
)

# P03  <- prompts.py:40 (baseline user instruction)
_BASELINE_USER_INSTRUCTION_EN = "Please give an overall quality score for this translation."

# P04  <- prompts.py:14-17 _OUTPUT_FORMAT_FLAT
_OUTPUT_FORMAT_FLAT_EN = (
    "Output only one JSON object, with no other text, in the following format:\n"
    '{"overall_score": <a number from 1 to 5, may have one decimal place>}'
)

# P05  <- prompts.py:19-28 _OUTPUT_FORMAT_STRUCTURED
_OUTPUT_FORMAT_STRUCTURED_EN = (
    "Output only one JSON object, with no other text and without wrapping it in a markdown code block, "
    "in the following format:\n"
    "{\n"
    '  "semantic_attribution": {"score": <1-5>, "rationale": "<one-sentence summary>"},\n'
    '  "prompt_routing": {"score": <1-5>, "rationale": "<one-sentence summary>"},\n'
    '  "cultural_mapping": {"score": <1-5>, "rationale": "<one-sentence summary>"},\n'
    '  "contextual_grounding": {"score": <1-5>, "rationale": "<one-sentence summary> (omit this field if this dimension is not enabled)"},\n'
    '  "overall_score": <1-5, may have one decimal place>\n'
    "}"
)

# P06  <- prompts.py:60-62 (four_d system addition / methodological framing)
_FOUR_D_SYSTEM_ADDITION_EN = (
    " Please carry out a structured evaluation along each of the following dimensions in turn, "
    "giving each dimension its own score (1-5) and a brief rationale, and finally give one combined "
    "overall score. These dimensions are mutually coordinated evaluation constraints, not independent "
    "scores to be simply averaged; the combined score should reflect your overall judgement of the translation."
)

# P07  <- dimensions.py:17-24 D1
D1_EN = (
    "[Semantic Attribution]\n"
    "1) Compare the source text with the translation and point out whether there are semantic omissions "
    "(the specific elements of information that are lost);\n"
    "2) Identify mistranslated or incorrect words/phrases;\n"
    "3) Judge whether the translation accurately conveys the implied meaning of the source text, "
    "especially where the cultural background of the source language is involved;\n"
    "4) Check whether polysemous words are handled in a way that fits the context;\n"
    "5) Check whether the grammatical structure of the target language causes semantic ambiguity."
)

# P08  <- dimensions.py:34-41 D2
D2_EN = (
    "[Prompt Routing] Organize your evaluation process according to the following steps:\n"
    "1) First mark the key terms in the source text and state whether their translations are appropriate;\n"
    "2) Evaluate whether the translation accurately conveys the meaning of the source text;\n"
    "3) Give feedback separately by error type (mistranslation, loss of meaning, etc.);\n"
    "4) Check whether the paragraph structure clearly conveys the meaning of the source text;\n"
    "5) Give feedback in stages: grammar first, then accuracy, and finally overall consistency."
)

# P09  <- dimensions.py:51-58 D3
D3_EN = (
    "[Cultural Mapping]\n"
    "1) Identify the cultural idioms or specific expressions involved in the translation, and explain the "
    "reasoning behind that rendering;\n"
    "2) Judge whether the translation takes the background knowledge of the target culture into account "
    "and makes appropriate adjustments;\n"
    "3) Evaluate the cross-cultural adaptation, especially where there are cross-linguistic cultural conflicts;\n"
    "4) Check whether the translation conforms to the expressive norms of the target culture;\n"
    "5) Analyse how the target-culture background affects the way the translation is handled, "
    "especially where there is cultural conflict or ambiguity."
)

# P10  <- dimensions.py:68-75 D4
D4_EN = (
    "[Contextual Grounding]\n"
    "1) Judge whether the translation suits the task background, especially specialized terminology "
    "or domain knowledge;\n"
    "2) Judge whether the translation suits the linguistic style of the target culture (local culture, "
    "historical or social background);\n"
    "3) Check whether the translation is consistent in its handling of complex cultural/contextual elements;\n"
    "4) Judge whether enough background information is provided to help readers understand the details "
    "of the source text;\n"
    "5) Judge whether the translation meets the contextual requirements of the target language in "
    "academic or professional fields."
)

DIMENSIONS_EN = [D1_EN, D2_EN, D3_EN, D4_EN]

# P11  <- prompts_dev.py:65-70 _MLF_HEADERS (header lines of the real D1-D4 blocks)
_MLF_HEADERS_EN = [
    "[Semantic Attribution]",
    "[Prompt Routing]",
    "[Cultural Mapping]",
    "[Contextual Grounding]",
]

# P12  <- prompts_dev.py:56-63 _MLF_FILLER (content-free reading-process filler).
# Items 1-6 translate the Chinese items 1-6 one-to-one ("通读" = "read
# through"). LENGTH-TUNED: the only addition beyond a literal translation is
# the neutral phrase "from beginning to end" in item 1 (+16 tokens over the
# 4 blocks): English matched_length_flat = English four_d_full + 3 tokens
# (+0.4%); without it -13 tokens (-1.8%). See ENGLISH_PROMPTS_DRAFT.md
# "Length matching".
_MLF_FILLER_EN = (
    "1) Please carefully read through the entire source text from beginning to end;\n"
    "2) Please carefully read through the entire translation;\n"
    "3) Please compare the source text and the translation as a whole, rather than looking only at parts;\n"
    "4) Please give a score of 1-5 for this aspect based on your overall impression after reading;\n"
    "5) If the source text or the translation is long, please take particular care not to miss details;\n"
    "6) Please confirm your judgement once more before giving the score, and give a one-sentence summary."
)

_MLF_INSTRUCTIONS_EN = "\n\n".join(f"{h}\n{_MLF_FILLER_EN}" for h in _MLF_HEADERS_EN)

# P13  <- prompts_dev.py:74-77 _MLF_SYSTEM_ADDITION
_MLF_SYSTEM_ADDITION_EN = (
    " Please give sub-scores for the four aspects and one overall score in the JSON structure below, "
    "giving each aspect its own score (1-5) and a brief explanation."
)

# P14 / P15  <- prompts.py:38-39 user-message labels 源文（{src_lang}）：/ 译文（{tgt_lang}）：
def _user_header_en(source: str, translation: str, src_lang: str, tgt_lang: str) -> str:
    return (
        f"Source text ({src_lang}): {source}\n"
        f"Translation ({tgt_lang}): {translation}\n\n"
    )

# P16  <- data_loader.py:49-52 LANG_NAMES (English names)
LANG_NAMES_EN = {
    "enzh": ("English", "Chinese"),
    "zhen": ("Chinese", "English"),
}


def build_baseline_flat_prompt_en(source, translation, src_lang="English", tgt_lang="Chinese"):
    system = SYSTEM_PROMPT_BASE_EN + _BASELINE_SYSTEM_ADDITION_EN
    user = (
        _user_header_en(source, translation, src_lang, tgt_lang)
        + f"{_BASELINE_USER_INSTRUCTION_EN}\n{_OUTPUT_FORMAT_FLAT_EN}"
    )
    return system, user


def build_four_d_full_prompt_en(source, translation, src_lang="English", tgt_lang="Chinese"):
    system = SYSTEM_PROMPT_BASE_EN + _FOUR_D_SYSTEM_ADDITION_EN
    instructions = "\n\n".join(DIMENSIONS_EN)
    user = (
        _user_header_en(source, translation, src_lang, tgt_lang)
        + f"{instructions}\n\n{_OUTPUT_FORMAT_STRUCTURED_EN}"
    )
    return system, user


def build_matched_length_flat_prompt_en(source, translation, src_lang="English", tgt_lang="Chinese"):
    system = SYSTEM_PROMPT_BASE_EN + _MLF_SYSTEM_ADDITION_EN
    user = (
        _user_header_en(source, translation, src_lang, tgt_lang)
        + f"{_MLF_INSTRUCTIONS_EN}\n\n{_OUTPUT_FORMAT_STRUCTURED_EN}"
    )
    return system, user


EN_CONDITIONS = {
    "baseline_flat_EN": build_baseline_flat_prompt_en,
    "matched_length_flat_EN": build_matched_length_flat_prompt_en,
    "four_d_full_EN": build_four_d_full_prompt_en,
}

EN_SCHEMA = {
    "baseline_flat_EN": "flat",
    "matched_length_flat_EN": "structured",
    "four_d_full_EN": "structured",
}

# (segment id, Chinese source object, English object) -- used by the
# ENGLISH_PROMPTS_DRAFT.md generator and the automatic checks.
def en_segments():
    from . import prompts as P, dimensions as Dm, prompts_dev as PD
    return [
        ("P01", P.SYSTEM_PROMPT_BASE, SYSTEM_PROMPT_BASE_EN),
        ("P02", " 请只给出一个整体质量分数，不需要分维度、不需要理由。", _BASELINE_SYSTEM_ADDITION_EN),
        ("P03", "请给出该译文的整体质量评分。", _BASELINE_USER_INSTRUCTION_EN),
        ("P04", P._OUTPUT_FORMAT_FLAT, _OUTPUT_FORMAT_FLAT_EN),
        ("P05", P._OUTPUT_FORMAT_STRUCTURED, _OUTPUT_FORMAT_STRUCTURED_EN),
        ("P06", " 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，"
                "最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，"
                "综合分数应反映你对译文的整体判断。", _FOUR_D_SYSTEM_ADDITION_EN),
        ("P07", Dm.SemanticAttribution.instruction(), D1_EN),
        ("P08", Dm.PromptRouting.instruction(), D2_EN),
        ("P09", Dm.CulturalMapping.instruction(), D3_EN),
        ("P10", Dm.ContextualGrounding.instruction(), D4_EN),
        ("P11", "\n".join(PD._MLF_HEADERS), "\n".join(_MLF_HEADERS_EN)),
        ("P12", PD._MLF_FILLER, _MLF_FILLER_EN),
        ("P13", PD._MLF_SYSTEM_ADDITION, _MLF_SYSTEM_ADDITION_EN),
        ("P14", "源文（{src_lang}）：{source}", "Source text ({src_lang}): {source}"),
        ("P15", "译文（{tgt_lang}）：{translation}", "Translation ({tgt_lang}): {translation}"),
        ("P16", "英语 / 中文", "English / Chinese"),
    ]
