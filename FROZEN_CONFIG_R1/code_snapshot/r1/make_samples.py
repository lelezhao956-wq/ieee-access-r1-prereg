"""
STAGE1 step 8: PROMPT_REVIEW_SAMPLES.md -- for every condition x prompt
language x direction, 2 complete system+user messages (GEMBA: the full
message list), with condition, direction, item_id, prompt SHA-256.
Sample items: the first 2 DEV items (by item_id) of each direction, so the
file never shows VALID/HOLDOUT text. Every sample is checked with
r1.prompt_checks.check_item(); the result table is written at the top.
Nothing is printed to the terminal except counts.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
API = os.path.abspath(os.path.join(HERE, "..", ".."))

from fourdpof.conditions_r1 import REGISTRY, build_messages, lang_labels  # noqa: E402
from fourdpof.llm_client_dev import messages_sha256  # noqa: E402
from r1 import plan as P  # noqa: E402
from r1.prompt_checks import check_item  # noqa: E402


def main():
    os.chdir(API)
    cfg = P.load_cfg("FROZEN_CONFIG_R1/run_config.yaml")
    items = P.load_items(cfg)
    dev = sorted((d for d in items.values() if d["split"] == "dev"), key=lambda d: d["item_id"])
    pick = {d: [x for x in dev if x["direction"] == d][:2] for d in ("enzh", "zhen")}
    lines = ["# PROMPT_REVIEW_SAMPLES（草稿，未锁定）", "",
             "每个条件 × prompt 语言 × 方向各 2 条完整 prompt。样本条目只取 DEV 中每个方向 item_id 最小的 2 条"
             "（不展示 VALID、HOLDOUT 的文本）。prompt SHA-256 = 消息列表按 JSON（ensure_ascii=False, sort_keys, 紧凑分隔符）序列化后的 SHA-256，与运行日志中的 `prompt_sha256` 相同。", "",
             "## 1. 语言标签汇总", "", "| 条件 | prompt 语言 | EN→ZH 标签（源 / 译） | ZH→EN 标签（源 / 译） | 用于 |", "|---|---|---|---|---|"]
    use = {}
    for x, e in cfg["experiments"].items():
        for c in e["conditions"]:
            use.setdefault(c, []).append(x)
    for c, spec in REGISTRY.items():
        a = " / ".join(lang_labels(c, "enzh"))
        b = " / ".join(lang_labels(c, "zhen"))
        lines.append(f"| {c} | {spec['prompt_lang']} | {a} | {b} | {', '.join(use.get(c, []))} |")
    checks = []
    body = []
    n = 0
    for c in REGISTRY:
        dirs = ("zhen",) if c.endswith("_WRONGLABEL") else ("enzh", "zhen")
        for d in dirs:
            for it in pick[d]:
                msgs = build_messages(c, it)
                probs = check_item(c, it)
                checks.append((c, d, it["item_id"], probs))
                n += 1
                body += [f"### {c} | {d} | {it['item_id']}", "",
                         f"- 条件：`{c}`；prompt 语言：{REGISTRY[c]['prompt_lang']}；方向：{d}；item_id：{it['item_id']}",
                         f"- prompt SHA-256：`{messages_sha256(msgs)}`",
                         f"- 自动检查：{'通过' if not probs else '未通过：' + '; '.join(probs)}", ""]
                for m in msgs:
                    body += [f"**{m['role']}**", "", "```text", m["content"], "```", ""]
    lines += ["", "*_WRONGLABEL 只用于实验 G（只有 ZH→EN 条目），所以只给 ZH→EN 样本；EN→ZH 方向它的标签本来就是对的。", "",
              "## 2. 自动检查结果", "",
              f"共 {n} 条样本；未通过 {sum(1 for x in checks if x[3])} 条。检查内容：语言标签与 `item[\"direction\"]` 一致（*_WRONGLABEL 复现 7 月错误）；"
              "没有人工评分字段；system 和 user 消息与按设计独立重建的文本逐字相同（即条件之间只在设计规定的部分不同）。", "",
              "| 条件 | 方向 | item_id | 结果 |", "|---|---|---|---|"]
    lines += [f"| {c} | {d} | {i} | {'通过' if not p else '未通过'} |" for c, d, i, p in checks]
    lines += ["", "## 3. 样本全文", ""] + body
    out = os.path.join(API, "PROMPT_REVIEW_SAMPLES.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"samples={n} failed={sum(1 for x in checks if x[3])} -> {out}")


if __name__ == "__main__":
    main()
