"""Plan 2.1-2.2, 3, 4, 9 (分方向, 重复条目, fingerprint): primary endpoints P1-P4 and their robustness."""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import (MAIN3, EXP_DIRS, holm, items, metrics, metrics_ci, paired, results, src, verdict, wide, write_table, dump)

EP = [("P1", "baseline_flat", "dabsbias"), ("P2", "baseline_flat", "dmae"),
      ("P3", "matched_length_flat", "dabsbias"), ("P4", "matched_length_flat", "dmae")]


def endpoints(W: pd.DataFrame, H: pd.Series, groups_col=None, target="four_d_full", scope="", label=""):
    """P1-P4 with Holm over the family of 4. W: item x condition; H: human scores."""
    it = items()
    rows = []
    for cmp in ("baseline_flat", "matched_length_flat"):
        m = W[[target, cmp]].join(H.rename("h"), how="inner").dropna()
        g = it.loc[m.index, groups_col].values if groups_col else None
        rr = paired(m[target] - m.h, m[cmp] - m.h, groups=g, label=f"{target} vs {cmp}")
        for r in rr:
            r.update(bias_target=(m[target] - m.h).mean(), bias_cmp=(m[cmp] - m.h).mean(),
                     mae_target=(m[target] - m.h).abs().mean(), mae_cmp=(m[cmp] - m.h).abs().mean())
        rows += rr
    df = pd.DataFrame(rows)
    out = []
    for ep, cmp, stat in EP:
        r = df[(df.comparison == f"{target} vs {cmp}") & (df.stat == stat)].iloc[0].to_dict()
        r["endpoint"] = ep
        r["p_raw"] = r["boot_p"] if stat == "dabsbias" or groups_col else r.get("wilcoxon_p", r["boot_p"])
        out.append(r)
    E = pd.DataFrame(out)
    E["p_holm"] = holm(E.p_raw.values)
    E["verdict"] = E.apply(verdict, axis=1)
    signed = df[df.stat == "dbias"][["comparison", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "cohens_dz"]] if not groups_col else None
    E.insert(0, "scope", scope)
    E.insert(1, "scores", label)
    return E, signed


COLS = ["scope", "scores", "endpoint", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "ci90_lo", "ci90_hi",
        "p_raw", "p_holm", "equiv_0.10", "equiv_0.05", "verdict", "cohens_dz", "bias_target", "bias_cmp", "mae_target", "mae_cmp"]


def main():
    it = items()
    H = it.human_score
    summary = {}
    # ---- primary: HOLDOUT, EXP_A run 1, T0.7
    W1 = wide("A", run=1, temperature=0.7, split="holdout")
    P, signed = endpoints(W1, H, scope="HOLDOUT 两方向", label="EXP_A run1 T0.7")
    write_table(P[[c for c in COLS if c in P]], "T01_primary_endpoints_HOLDOUT",
                "主要终点 P1–P4（HOLDOUT，实验 A 第 1 次运行，温度 0.7）", src("A", run=1, temperature=0.7),
                "负值 = four_d_full 更好。P1/P3 = Δ|bias|，p 用 bootstrap；P2/P4 = ΔMAE，p 用 Wilcoxon。4 个终点 Holm 校正。"
                "等效 = 90% CI 完全在 ±0.10 内（±0.05 为敏感性）。判定：更好 / 更差 / 等效 / 无法判断（plan 2.1）。")
    write_table(signed, "T01b_primary_signed_dbias_HOLDOUT", "带符号的 Δbias = mean(e₄ᴅ − e_cmp)（HOLDOUT，A run1）", src("A", run=1, temperature=0.7))
    summary["primary"] = P[["endpoint", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "p_holm", "equiv_0.10", "verdict"]].to_dict("records")

    # ---- cluster bootstrap (document, system)
    rows = []
    for gc in ("document_id", "system"):
        E, _ = endpoints(W1, H, groups_col=gc, scope=f"HOLDOUT 聚类 bootstrap: {gc}", label="EXP_A run1 T0.7")
        rows.append(E)
    write_table(pd.concat(rows)[[c for c in COLS if c in rows[0]]], "T02_primary_cluster_bootstrap",
                "主要终点的聚类 bootstrap（按 document_id、按 system 整簇重抽样，5,000 次，种子 42）", src("A", run=1, temperature=0.7),
                "聚类 bootstrap 下 4 个终点的 p 都用 bootstrap p，再做 Holm。")

    # ---- secondary: VALID; per direction (N7)
    rows = []
    for split in ("valid", "holdout"):
        for d in (None, "enzh", "zhen"):
            W = wide("A", run=1, temperature=0.7, split=split, direction=d)
            E, _ = endpoints(W, H, scope=f"{split.upper()} {'两方向' if d is None else d}", label="EXP_A run1 T0.7")
            rows.append(E)
    T = pd.concat(rows)
    write_table(T[[c for c in COLS if c in T]], "T03_endpoints_by_split_direction",
                "P1–P4 按划分 × 方向（次要终点：VALID；N7：分方向）", src("A", run=1, temperature=0.7),
                "每一行组内单独做 Holm（4 个终点）。主要终点只看 HOLDOUT 两方向（T01）。")

    # ---- N7: full metric table, direction x split x condition (all EXP_A conditions, run 1)
    rows = []
    A = results("A")
    for (run, split, d, c), g in A[A.run.isin([1, 2])].groupby(["run", "split", "direction", "condition"]):
        r = metrics_ci(g.score.values, H.loc[g.item_id].values)
        rows.append(dict(run=run, split=split, direction=d, condition=c, **r))
    for (run, split, c), g in A[A.run.isin([1, 2])].groupby(["run", "split", "condition"]):
        r = metrics_ci(g.score.values, H.loc[g.item_id].values)
        rows.append(dict(run=run, split=split, direction="both", condition=c, **r))
    M = pd.DataFrame(rows).sort_values(["run", "split", "direction", "condition"])
    write_table(M, "T04_metrics_by_direction_split_condition_EXP_A", "实验 A 全部条件的指标（方向 × 划分 × 条件 × 运行）",
                src("A", temperature=0.7), "95% CI：bootstrap 5,000 次、种子 42。")

    # ---- run 2 replication, mean of runs (plan 3.2)
    rows = []
    W2 = wide("A", run=2, temperature=0.7, split="holdout")
    E2, _ = endpoints(W2, H, scope="HOLDOUT 两方向", label="EXP_A run2 T0.7")
    rows.append(E2)
    Wm = (W1 + W2.reindex_like(W1)) / 2
    Em, _ = endpoints(Wm, H, scope="HOLDOUT 两方向", label="EXP_A mean(run1, run2)")
    rows.append(Em)
    # ---- duplicates sensitivity (plan 1)
    dup = it[it.exact_duplicate_group.notna()]
    drop = dup.reset_index().sort_values("item_id").groupby("exact_duplicate_group").item_id.apply(lambda s: list(s)[1:]).sum() if len(dup) else []
    Ed, _ = endpoints(W1.drop(index=[i for i in drop if i in W1.index]), H, scope=f"HOLDOUT 两方向，重复条目每组只留 1 条（剔除 {sum(i in W1.index for i in drop)} 条）", label="EXP_A run1")
    rows.append(Ed)
    # ---- missing-data sensitivity (plan 3)
    Wa = W1.copy()
    for c in Wa:
        Wa[c] = Wa[c].fillna(Wa[c].median())
    Ea, _ = endpoints(Wa, H, scope="HOLDOUT 两方向，缺失 → 条件中位数", label="EXP_A run1")
    rows.append(Ea)
    Wb = W1.copy()
    h = H.reindex(Wb.index)
    for c in Wb:
        miss = Wb[c].isna()
        if c == "four_d_full":   # worst for four_d_full: value with largest |e|
            Wb.loc[miss, c] = np.where((h[miss] - 1).abs() > (5 - h[miss]).abs(), 1.0, 5.0)
        else:                    # best for comparator: value with smallest |e| (clip human into [1,5] grid = human itself)
            Wb.loc[miss, c] = h[miss]
    Eb, _ = endpoints(Wb, H, scope="HOLDOUT 两方向，缺失 → 最不利值", label="EXP_A run1")
    rows.append(Eb)
    Ar = A[(A.run == 1) & (A.split == "holdout")]
    Wc = Ar[Ar.is_valid_schema.astype(str).str.lower() == "true"].pivot(index="item_id", columns="condition", values="score")
    Ec, _ = endpoints(Wc, H, scope="HOLDOUT 两方向，只用 is_valid_schema=True", label="EXP_A run1")
    rows.append(Ec)
    # ---- fingerprint segments (plan 9)
    fp = Ar.system_fingerprint.fillna("NA")
    fps = fp.value_counts()
    summary["fingerprints_EXP_A_run1_holdout"] = fps.to_dict()
    if len(fps) > 1:
        for f in fps.index[fps >= 200]:
            ids = Ar[fp == f].item_id.unique()
            Ef, _ = endpoints(W1.loc[W1.index.isin(ids)], H, scope=f"HOLDOUT，fingerprint={f}", label="EXP_A run1")
            rows.append(Ef)
    S = pd.concat(rows)
    write_table(S[[c for c in COLS if c in S]], "T05_primary_sensitivity",
                "主要终点的敏感性分析：第 2 次运行、两次平均、重复条目、缺失值替换、严格有效性、fingerprint 分段", src("A", temperature=0.7),
                "最不利值：four_d_full 缺失取使 |e| 最大的 1 或 5；比较条件缺失取人工分数本身（|e| = 0）。")
    summary["sensitivity_verdicts"] = S.groupby("scope").apply(lambda g: dict(zip(g.endpoint, g.verdict))).to_dict()

    # ---- failure / repair / truncation rates for every experiment (plan 3)
    rows = []
    for x in EXP_DIRS:
        try:
            d = results(x)
        except FileNotFoundError:
            continue
        for (c, dr), g in d.groupby(["condition", "direction"]):
            rows.append(dict(experiment=x, condition=c, direction=dr, calls=len(g),
                             api_fail_rate=(g.status != "completed").mean(), score_missing_rate=g.score.isna().mean(),
                             repair_rate=g.repair_used.astype(str).str.lower().eq("true").mean(),
                             repair_attempt_rate=g.repair_attempted.astype(str).str.lower().eq("true").mean(),
                             invalid_schema_rate=(~g.is_valid_schema.astype(str).str.lower().eq("true")).mean(),
                             truncation_rate=(g.finish_reason == "length").mean(),
                             reasoning_present_any=bool(g.reasoning_present.astype(str).str.lower().eq("true").any())))
    write_table(pd.DataFrame(rows), "T06_failure_repair_truncation", "失败率、修复率、无效率、截断率（按实验 × 条件 × 方向）",
                "数据来源：20_补充实验_API/EXP_*/raw_results.csv（全部运行）", floatfmt=".4f")
    dump(summary, "summary_primary.json")
    return summary


if __name__ == "__main__":
    import json
    print(json.dumps(main(), ensure_ascii=False, indent=1, default=str)[:3000])
