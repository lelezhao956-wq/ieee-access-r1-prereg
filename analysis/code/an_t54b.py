"""T54b (MANUSCRIPT_PREP_VERIFY item 5): July data, P1-P4 after excluding items flagged by the direction-confusion keywords.
T54 used R1 EXP_A run 1, where 0/798 ZH->EN responses were flagged, so nothing was excluded there. This repeats the
exclusion on the July (deepseek-chat, 2026-07-21) VALID/HOLDOUT checkpoints. No API calls; aggregates only."""
from __future__ import annotations

import pandas as pd

from an_misc import KW, july
from an_primary import COLS, endpoints
from common import items, write_table


def main():
    H = items().human_score
    J = pd.concat([july("valid"), july("holdout")])
    J = J[J.status == "completed"] if "status" in J else J
    J["flag"] = J.raw_json.fillna("").map(lambda s: bool(KW.search(str(s))))
    z = J[J.direction == "zhen"]
    by_cond = {c: set(g.item_id[g.flag]) for c, g in z.groupby("condition")}
    union = set().union(*by_cond.values())
    counts = {c: len(v) for c, v in by_cond.items()}
    rows = []
    for split in ("holdout", "valid"):
        S = J[J.split == split]
        for dlab, d in (("ZH→EN", "zhen"), ("两方向", None)):
            W = (S if d is None else S[S.direction == d]).pivot(index="item_id", columns="condition", values="score")
            for xlab, excl in (("全部条目", set()), (f"剔除三个条件被标记条目的并集（VALID+HOLDOUT 共 {len(union)} 条）", union),
                               (f"只剔除 four_d_full 被标记条目（{len(by_cond.get('four_d_full', set()))} 条）", by_cond.get("four_d_full", set()))):
                Wx = W.drop(index=[i for i in excl if i in W.index])
                E, _ = endpoints(Wx, H, scope=f"7 月 {split.upper()} {dlab}；{xlab}", label="July deepseek-chat T0.7")
                E.insert(2, "n_excluded_in_scope", int(sum(i in W.index for i in excl)))
                rows.append(E)
    T = pd.concat(rows)
    cols = ["scope", "scores", "n_excluded_in_scope"] + [c for c in COLS if c in T and c not in ("scope", "scores")]
    write_table(T[cols], "T54b_N8_July_endpoints_excluding_flagged",
                "T54b：7 月数据剔除方向混淆关键词标记条目后的 P1–P4（ZH→EN 与两方向；HOLDOUT 为主，VALID 为补充）",
                "数据来源：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv（overall_score、raw_json）；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）",
                "关键词：scripts/32_error_analysis_selection.py 第 101–102 行的 5 条正则（DIRECTION_CONFUSION_PATTERNS，定义在第 99–104 行），扫描 raw_json；ZH→EN VALID+HOLDOUT 被标记条目数："
                + "，".join(f"{c} {n}" for c, n in sorted(counts.items())) + f"；并集 {len(union)}。"
                "T54（新数据）被标记 0 条，所以没有剔除任何条目；本表是对 7 月数据的补做。Holm 校正在每个 scope 的 P1–P4 内进行。")
    return counts, len(union)


if __name__ == "__main__":
    print(main())
