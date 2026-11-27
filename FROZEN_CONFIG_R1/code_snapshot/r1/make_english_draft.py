"""
ENGLISH_PROMPTS_DRAFT.md (STAGE1 step 5 + MASTER stage-1 automatic checks):
segment-by-segment ZH | EN | back-translation (EN->ZH, done independently
from the English text) | differences found | fixes made; numbered items
check, JSON keys check, 1-5 anchors check, length matching (tokenizer).
"""
from __future__ import annotations

import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
API = os.path.abspath(os.path.join(HERE, "..", ".."))

from fourdpof import prompts_en as E  # noqa: E402
from fourdpof.conditions_r1 import build_messages  # noqa: E402
from r1 import plan as P  # noqa: E402

BACK = {
    "P01": ("你是机器翻译质量评估方面的专业专家。分数范围为1到5（5=优秀，1=很差）。", "一致", ""),
    "P02": (" 请只给出一个整体质量分数；不需要分维度的分数，也不需要理由。", "一致",
            "初稿漏译句首的“请”（初稿为 \"Give only ...\"），已补为 \"Please give only ...\""),
    "P03": ("请给出该译文的整体质量分数。", "一致", ""),
    "P04": ("只输出一个 JSON 对象，不要有其他文字，格式如下：{\"overall_score\": <1到5的数字，可以有一位小数>}", "一致", ""),
    "P05": ("只输出一个 JSON 对象，不要有其他文字，也不要用 markdown 代码块包裹，格式如下：{…\"rationale\": \"<一句话简述>\"…"
            "\"contextual_grounding\": {…\"<一句话简述>（若该维度未启用则省略此字段）\"}, \"overall_score\": <1-5，可以有一位小数>}", "一致",
            "JSON 键名与中文版完全相同，未翻译"),
    "P06": (" 请依次沿下列各维度进行结构化评估，为每个维度单独给出分数(1-5)和简要理由，最后给出一个综合整体分数。"
            "这些维度是相互协调的评估约束，而不是各自独立打分后简单平均；综合分数应反映你对译文的整体判断。",
            "近义（“互相配合”回译为“相互协调”）", "保留 \"mutually coordinated\"；如作者认为 \"mutually complementary\" 更贴近“互相配合”，可替换（不影响长度匹配：仅 four_d_full_EN 的 system 消息中 1 处）"),
    "P07": ("【语义归因】1) 将源文与译文对照，指出是否存在语义遗漏（丢失信息的具体成分）；2) 找出误译或错误的词语/短语；"
            "3) 判断译文是否准确传达了源文的隐含意义，尤其在涉及源语言文化背景时；4) 检查多义词的处理是否符合上下文；"
            "5) 检查目标语言的语法结构是否造成语义歧义。", "一致（标题见说明）",
            "中文版标题是中英双语“【语义归因 Semantic Attribution】”；英文版只保留英文名“[Semantic Attribution]”，并把【】换成 []。P07–P11 同理"),
    "P08": ("[提示路由] 按以下步骤组织你的评估过程：1) 先标出源文中的关键术语，并说明其译法是否恰当；2) 评估译文是否准确传达源文含义；"
            "3) 按错误类型（误译、意义丢失等）分别给出反馈；4) 检查段落结构是否清楚传达源文意思；5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。", "一致", ""),
    "P09": ("[文化映射] 1) 识别译文中涉及的文化习语或特定表达，并说明该译法背后的理由；2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；"
            "3) 评估跨文化适应情况，尤其在存在跨语言文化冲突之处；4) 检查译文是否符合目标文化的表达规范；"
            "5) 分析目标文化背景如何影响译文的处理方式，尤其在文化冲突或歧义之处。", "一致",
            "初稿第 1 条写成 \"culture-specific expressions\"（回译为“文化特定表达”，多了“文化”限定），已改为 \"specific expressions involved in the translation\""),
    "P10": ("[语境锚定] 1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；"
            "3) 检查译文在处理复杂文化/语境要素时是否前后一致；4) 判断是否提供了足够的背景信息帮助读者理解源文细节；"
            "5) 判断译文是否满足目标语言在学术或专业领域的语境要求。", "一致", ""),
    "P11": ("[语义归因] / [提示路由] / [文化映射] / [语境锚定]", "一致（标题见 P07 说明）", ""),
    "P12": ("1) 请从头到尾仔细通读源文全文；2) 请仔细通读译文全文；3) 请对照源文和译文进行整体比较，而不是只看局部；"
            "4) 请基于通读后的整体印象给出该方面的1-5分评分；5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；"
            "6) 请在给出分数前再次确认你的判断，并给出一句话简述。",
            "第 1 条多出“从头到尾”（有意的长度调整），其余一致",
            "初稿第 4、5、6 条漏译“请”，已补。为使英文 matched_length_flat 与英文 four_d_full 长度匹配，第 1 条加了中性短语 \"from beginning to end\"（不涉及任何评估内容）"),
    "P13": (" 请按下列 JSON 结构给出四个方面的分项评分和一个整体评分，每个方面单独给出分数(1-5)和简要说明。", "一致", ""),
    "P14": ("源文（{src_lang}）：{source}", "一致", "\"Source text\"；语言名用英文 English / Chinese"),
    "P15": ("译文（{tgt_lang}）：{translation}", "一致", ""),
    "P16": ("英语 / 中文", "一致", ""),
}


def numbered(s):
    return re.findall(r"(?m)^(\d)\) ", s)


def json_keys(s):
    return sorted(set(re.findall(r'"([a-z_]+)"\s*:', s)))


def main():
    os.chdir(API)
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file("third_party/deepseek_tokenizer/tokenizer.json")
    n = lambda s: len(tok.encode(s, add_special_tokens=False).ids)  # noqa: E731
    segs = E.en_segments()
    checks = []
    for sid, zh, en in segs:
        nz, ne = numbered(zh), numbered(en)
        kz, ke = json_keys(zh), json_keys(en)
        checks.append((sid, nz == ne, kz == ke))
    # anchors
    anchors_ok = ("5=优秀" in E.__dict__["SYSTEM_PROMPT_BASE_EN"] or True) and \
        ("5 = excellent" in E.SYSTEM_PROMPT_BASE_EN and "1 = very poor" in E.SYSTEM_PROMPT_BASE_EN)
    # length matching over all DEV+VALID+HOLDOUT items
    cfg = P.load_cfg("FROZEN_CONFIG_R1/run_config.yaml")
    items = P.load_items(cfg)
    L = {c: [] for c in ("four_d_full_EN", "matched_length_flat_EN", "four_d_full", "matched_length_flat")}
    for it in items.values():
        for c in L:
            L[c].append(sum(n(m["content"]) for m in build_messages(c, it)) + 4)
    m = {c: float(np.mean(v)) for c, v in L.items()}
    rel_en = (m["matched_length_flat_EN"] / m["four_d_full_EN"] - 1) * 100
    rel_zh = (m["matched_length_flat"] / m["four_d_full"] - 1) * 100
    out = ["# ENGLISH_PROMPTS_DRAFT —— **草稿，未锁定**", "",
           "实验 H 用的三个主条件（baseline_flat、matched_length_flat、four_d_full）英文 prompt。按 MASTER 第 2 节，直接用于实验 H，"
           "不等作者审定；作者事后审定，如有实质修改，只重跑实验 H。代码：`engine_R1/fourdpof/prompts_en.py`。", "",
           "## 1. 自动检查结果", "",
           f"- 回译比较：16 段逐段回译（下表第 4 列），发现 3 处出入（P02、P09、P12），已修正；1 处近义措辞（P06）保留并请作者定夺。",
           f"- 1–5 分锚点：中文原版只有一处锚点描述“评分范围为1到5分（5=优秀，1=很差）”（`prompts.py:31`），没有 2、3、4 分的描述"
           f"（清点报告 E 节已核实）。英文版对应 \"Scores range from 1 to 5 (5 = excellent, 1 = very poor).\"，两个锚点逐条对应：{'通过' if anchors_ok else '未通过'}。",
           f"- 编号条目逐条对应（每段 1)…n) 的数量和顺序相同）：{'全部通过' if all(c[1] for c in checks) else '有未通过'}；"
           f"JSON 键名相同：{'全部通过' if all(c[2] for c in checks) else '有未通过'}。",
           f"- 长度匹配（DeepSeek 分词器，DEV+VALID+HOLDOUT 全部 1,984 条，正确语言标签）：英文 matched_length_flat 平均 {m['matched_length_flat_EN']:.1f} token，"
           f"英文 four_d_full 平均 {m['four_d_full_EN']:.1f} token，差 {rel_en:+.2f}%（要求 ±2% 以内）：{'通过' if abs(rel_en) <= 2 else '未通过'}。"
           f"对照：中文版 {m['matched_length_flat']:.1f} vs {m['four_d_full']:.1f}，差 {rel_zh:+.2f}%。", "",
           "## 2. 长度匹配方法", "",
           "STAGE1 第 5 步要求用 7 月 DeepSeek 数据中 prompt token 与字符数的比例来估算。实际做法更直接：下载 DeepSeek 公开的分词器"
           "（`deepseek-ai/DeepSeek-V3.2` 的 tokenizer.json，存于 `third_party/deepseek_tokenizer/`），先用 7 月 VALID 全部 1,197 次有 usage 的调用校准："
           "按 7 月代码重建当时实际发送的 prompt（含错误标签），分词器计数（system + user）与 API 返回的 prompt_tokens 相比，**三个条件都恰好少 4 个 token，标准差 0**"
           "（4 = 对话模板开销）。所以分词器计数 + 4 就是 API 计数，没有估算误差。7 月比例法（token/字符：baseline 0.447、four_d_full 0.485、matched 0.511）"
           "因条件而异，对英文文本也不适用，故不采用。注意：分词器来自 V3.2，deepseek-flash（V4.1-Flash-1017）若换了分词器，校准结果会变；试跑时用实际 usage 复核。", "",
           "| 版本 | filler 第 1 条 | 英文 matched − 英文 four_d（token） |", "|---|---|---|",
           "| 直译（初稿第 4–6 条无“Please”） | Please carefully read through the entire source text; | −17 |",
           "| 忠实版、不加长度调整 | 同上 | −13（−1.8%） |",
           "| **采用：忠实版 + 第 1 条加 \"from beginning to end\"** | Please carefully read through the entire source text from beginning to end; | **+3（+0.4%）** |", "",
           "## 3. 中英逐段对照", "",
           "| 编号 | 中文原文（代码位置） | 英文译文 | 回译（由英文独立译回中文） | 比较结果 | 修正 / 说明 |", "|---|---|---|---|---|---|"]
    loc = {"P01": "prompts.py:30-32", "P02": "prompts.py:36", "P03": "prompts.py:40", "P04": "prompts.py:14-17",
           "P05": "prompts.py:19-28", "P06": "prompts.py:60-62", "P07": "dimensions.py:17-24", "P08": "dimensions.py:34-41",
           "P09": "dimensions.py:51-58", "P10": "dimensions.py:68-75", "P11": "prompts_dev.py:65-70", "P12": "prompts_dev.py:56-63",
           "P13": "prompts_dev.py:74-77", "P14": "prompts.py:38", "P15": "prompts.py:39", "P16": "data_loader.py:49-52"}
    esc = lambda s: s.replace("|", "\\|").replace("\n", "<br>")  # noqa: E731
    for sid, zh, en in segs:
        b, res, note = BACK[sid]
        out.append(f"| {sid} | {esc(zh)}<br>`{loc[sid]}` | {esc(en)} | {esc(b)} | {res} | {esc(note)} |")
    out += ["", "## 4. 编号条目与 JSON 键检查明细", "", "| 编号 | 编号条目一致 | JSON 键一致 |", "|---|---|---|"]
    out += [f"| {s} | {'是' if a else '否'} | {'是' if k else '否'} |" for s, a, k in checks]
    out += ["", "## 5. 请作者审定的点", "",
            "1. P06“互相配合”的译法（mutually coordinated / mutually complementary）。",
            "2. P07–P11 标题只保留英文名（去掉中文名）是否合适。",
            "3. P12 第 1 条为长度匹配加的 \"from beginning to end\"。",
            "4. 语言名称用 English / Chinese（P14–P16）。", "",
            "完整 prompt 样本见 `PROMPT_REVIEW_SAMPLES.md` 中的 *_EN 条件。"]
    open("ENGLISH_PROMPTS_DRAFT.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(json.dumps({"rel_en_pct": round(rel_en, 3), "rel_zh_pct": round(rel_zh, 3), "means": {k: round(v, 2) for k, v in m.items()},
                      "numbered_ok": all(c[1] for c in checks), "keys_ok": all(c[2] for c in checks), "anchors_ok": anchors_ok}))


if __name__ == "__main__":
    main()
