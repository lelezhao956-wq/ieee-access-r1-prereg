"""
Structural assertions on built prompts (MASTER stage 1 "prompt 样本的自动检查"):
for one item, every condition must differ from its reference condition ONLY
in the part the design says it differs in. Used by tests/test_prompt_structure.py
and by make_samples.py on the real sample items.
"""
from __future__ import annotations

from fourdpof import dimensions as Dm
from fourdpof import prompts as Pz
from fourdpof import prompts_dev as PD
from fourdpof import prompts_en as E
from fourdpof.conditions_r1 import build_messages, lang_labels
from fourdpof.prompts_filler_ablation import _MLF_FILLER_D1_V2

FRAMING = (" 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，"
           "最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，"
           "综合分数应反映你对译文的整体判断。")


def _zh_header(item, cond):
    sl, tl = lang_labels(cond, item["direction"])
    return f"源文（{sl}）：{item['source_clean']}\n译文（{tl}）：{item['candidate_mt_clean']}\n\n"


def _en_header(item, cond):
    sl, tl = lang_labels(cond, item["direction"])
    return f"Source text ({sl}): {item['source_clean']}\nTranslation ({tl}): {item['candidate_mt_clean']}\n\n"


def expected_messages(cond: str, item: dict):
    """Re-derive the expected (system, user) from the design description,
    independently of the builder code path."""
    dims = [d.instruction() for d in Dm.DIMENSIONS]
    if cond in ("baseline_flat", "baseline_flat_WRONGLABEL"):
        return (Pz.SYSTEM_PROMPT_BASE + " 请只给出一个整体质量分数，不需要分维度、不需要理由。",
                _zh_header(item, cond) + "请给出该译文的整体质量评分。\n" + Pz._OUTPUT_FORMAT_FLAT)
    if cond in ("four_d_full", "four_d_full_WRONGLABEL"):
        return (Pz.SYSTEM_PROMPT_BASE + FRAMING, _zh_header(item, cond) + "\n\n".join(dims) + "\n\n" + Pz._OUTPUT_FORMAT_STRUCTURED)
    if cond in ("matched_length_flat", "matched_length_flat_WRONGLABEL"):
        blocks = "\n\n".join(f"{h}\n{PD._MLF_FILLER}" for h in PD._MLF_HEADERS)
        return (Pz.SYSTEM_PROMPT_BASE + PD._MLF_SYSTEM_ADDITION, _zh_header(item, cond) + blocks + "\n\n" + Pz._OUTPUT_FORMAT_STRUCTURED)
    if cond.startswith("ablate_D"):
        i = int(cond[-1]) - 1
        return (Pz.SYSTEM_PROMPT_BASE + FRAMING,
                _zh_header(item, cond) + "\n\n".join(d for j, d in enumerate(dims) if j != i) + "\n\n" + Pz._OUTPUT_FORMAT_STRUCTURED)
    if cond.startswith("filler_D"):
        i = int(cond[-1]) - 1
        body = _MLF_FILLER_D1_V2 if i == 0 else PD._MLF_FILLER
        bl = [f"{PD._MLF_HEADERS[j]}\n{body}" if j == i else d for j, d in enumerate(dims)]
        return (Pz.SYSTEM_PROMPT_BASE + FRAMING, _zh_header(item, cond) + "\n\n".join(bl) + "\n\n" + Pz._OUTPUT_FORMAT_STRUCTURED)
    if cond == "baseline_flat_EN":
        return (E.SYSTEM_PROMPT_BASE_EN + E._BASELINE_SYSTEM_ADDITION_EN,
                _en_header(item, cond) + E._BASELINE_USER_INSTRUCTION_EN + "\n" + E._OUTPUT_FORMAT_FLAT_EN)
    if cond == "four_d_full_EN":
        return (E.SYSTEM_PROMPT_BASE_EN + E._FOUR_D_SYSTEM_ADDITION_EN,
                _en_header(item, cond) + "\n\n".join(E.DIMENSIONS_EN) + "\n\n" + E._OUTPUT_FORMAT_STRUCTURED_EN)
    if cond == "matched_length_flat_EN":
        blocks = "\n\n".join(f"{h}\n{E._MLF_FILLER_EN}" for h in E._MLF_HEADERS_EN)
        return (E.SYSTEM_PROMPT_BASE_EN + E._MLF_SYSTEM_ADDITION_EN, _en_header(item, cond) + blocks + "\n\n" + E._OUTPUT_FORMAT_STRUCTURED_EN)
    raise KeyError(cond)


FORBIDDEN_FIELDS = ["human_score", "mqm_penalty", "quality_band", "dominant_dim", "severity_sum", "n_raters",
                    "rater_", "annotation_reliability", "seg_key", "anti_saturation", "n_minor", "n_major", "n_critical"]


def check_item(cond: str, item: dict) -> list:
    """Return a list of problems (empty = pass)."""
    probs = []
    msgs = build_messages(cond, item)
    text = "\n".join(m["content"] for m in msgs).lower()
    for f in FORBIDDEN_FIELDS:
        if f in text:
            probs.append(f"forbidden field {f!r} in prompt")
    if cond == "GEMBA-MQM":
        return probs
    sys_exp, user_exp = expected_messages(cond, item)
    if msgs[0]["content"] != sys_exp:
        probs.append("system message differs from design")
    if msgs[1]["content"] != user_exp:
        probs.append("user message differs from design")
    if cond.endswith("_WRONGLABEL"):
        if not msgs[1]["content"].startswith("源文（英语）："):
            probs.append("WRONGLABEL does not reproduce July labels")
        # identical to the correctly-labelled prompt except the two label words
        base = cond.replace("_WRONGLABEL", "")
        good = build_messages(base, item)[1]["content"]
        sl, tl = lang_labels(base, item["direction"])
        if msgs[1]["content"].replace("源文（英语）", f"源文（{sl}）", 1).replace("译文（中文）", f"译文（{tl}）", 1) != good:
            probs.append("WRONGLABEL differs from correct-label prompt beyond the labels")
    return probs
