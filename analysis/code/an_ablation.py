"""Plan 5 (ablation, filler, noise) and 9 (N9 repeatability, temperature 0 identity)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from common import MAIN3, holm, items, paired, results, src, wide, write_table, dump

DIMS = ["D1", "D2", "D3", "D4"]


def effects(W, H, target, ref, label):
    m = W[[target, ref]].join(H.rename("h"), how="inner").dropna()
    rr = paired(m[target] - m.h, m[ref] - m.h, label=label)
    out = {}
    for r in rr:
        if r["stat"] in ("dmae", "dbias"):
            out[r["stat"]] = r
    return out


def family(rows):
    df = pd.DataFrame(rows)
    df["p_raw"] = df.wilcoxon_p
    df["p_holm"] = holm(df.p_raw.values)
    return df


def main():
    H = items().human_score
    summary = {}
    # ---------------- ablation effect = ablate_Dn - four_d_full (positive = removing the dim hurts)
    allrows = []
    for run in (1, 2):
        for split in ("valid", "holdout"):
            W = wide("A", run=run, temperature=0.7, split=split)
            rows = []
            for dn in DIMS:
                e = effects(W, H, f"ablate_{dn}", "four_d_full", f"ablate_{dn} − four_d_full")
                for k in ("dmae", "dbias"):
                    rows.append(dict(run=run, split=split, dim=dn, **e[k]))
            F = family(rows)          # family = split x {4 dims x dmae, dbias} (plan 4 families 2, 3)
            allrows.append(F)
    AB = pd.concat(allrows)
    # replication rule (plan 5): HOLDOUT direction == VALID direction, Holm p<0.05 (run 1), and run1/run2 HOLDOUT same direction
    rep = []
    for dn in DIMS:
        for k in ("dmae", "dbias"):
            g = AB[(AB.dim == dn) & (AB.stat == k)].set_index(["run", "split"])
            v, h1, h2 = g.loc[(1, "valid")], g.loc[(1, "holdout")], g.loc[(2, "holdout")]
            same_vh = np.sign(v.estimate) == np.sign(h1.estimate)
            same_runs = np.sign(h1.estimate) == np.sign(h2.estimate)
            rep.append(dict(dim=dn, stat=k, valid_est=v.estimate, holdout_run1_est=h1.estimate, holdout_run1_p_holm=h1.p_holm,
                            holdout_run2_est=h2.estimate, holdout_run2_p_holm=h2.p_holm, valid_holdout_same_direction=bool(same_vh),
                            run1_run2_same_direction=bool(same_runs),
                            replicated=bool(same_vh and h1.p_holm < 0.05 and same_runs)))
    REP = pd.DataFrame(rep)
    write_table(AB[["run", "split", "dim", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "p_holm", "cohens_dz", "equiv_0.10"]],
                "T10_ablation_effects", "消融效应 ablate_Dn − four_d_full（正值 = 去掉该维度后变差）", src("A", temperature=0.7),
                "每个 (运行, 划分) 内 4 个维度 × {ΔMAE, Δbias} 为一族，Holm 校正（plan 4 第 ②③ 族）。")
    write_table(REP, "T11_ablation_replication", "消融复现判定（plan 5）", src("A", temperature=0.7),
                "复现 = HOLDOUT 与 VALID 方向一致 + HOLDOUT Holm p < 0.05（第 1 次运行）+ 第 1、2 次运行 HOLDOUT 方向一致。")
    summary["ablation_run_direction_inconsistent"] = REP[~REP.run1_run2_same_direction][["dim", "stat"]].to_dict("records")
    summary["ablation_replicated"] = REP[REP.replicated][["dim", "stat"]].to_dict("records")

    # ---------------- filler (EXP_D) vs four_d_full and vs ablate (plan 5, family 4)
    rows = []
    for run in (1, 2):
        for split in ("valid", "holdout"):
            WA = wide("A", run=run, temperature=0.7, split=split)
            WD = wide("D", run=run, temperature=0.7, split=split)
            W = WA.join(WD, how="inner")
            fam = []
            for dn in DIMS:
                for ref in ("four_d_full", f"ablate_{dn}"):
                    e = effects(W, H, f"filler_{dn}", ref, f"filler_{dn} − {ref}")
                    for k in ("dmae", "dbias"):
                        fam.append(dict(run=run, split=split, dim=dn, ref=ref, **e[k]))
            rows.append(family(fam))
    FD = pd.concat(rows)
    write_table(FD[["run", "split", "dim", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "p_holm", "cohens_dz", "equiv_0.10"]],
                "T12_filler_effects", "filler 对照（实验 D）：filler_Dn − four_d_full（内容去掉、长度不变）与 filler_Dn − ablate_Dn（长度作用）",
                src("A", "D", temperature=0.7), "每个 (运行, 划分) 内为一族（plan 4 第 ④ 族），Holm 校正。")

    # ---------------- N9 repeatability: runs 1, 2 (A) and 3 (B) on VALID; runs 1, 2 on HOLDOUT
    def icc21(X):
        X = X[~np.isnan(X).any(axis=1)]
        n, k = X.shape
        gm = X.mean()
        msr = k * ((X.mean(1) - gm) ** 2).sum() / (n - 1)
        msc = n * ((X.mean(0) - gm) ** 2).sum() / (k - 1)
        sse = ((X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + gm) ** 2).sum()
        mse = sse / ((n - 1) * (k - 1))
        return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)

    rows = []
    A, Bx = results("A"), results("B")
    for split in ("valid", "holdout"):
        for c in sorted(A.condition.unique()):
            r1 = A[(A.run == 1) & (A.split == split) & (A.condition == c)].set_index("item_id").score
            r2 = A[(A.run == 2) & (A.split == split) & (A.condition == c)].set_index("item_id").score
            runs = {"1": r1, "2": r2}
            if split == "valid" and c in MAIN3:
                runs["3"] = Bx[(Bx.condition == c)].set_index("item_id").score
            X = pd.DataFrame(runs).dropna()
            for a, b in [("1", "2"), ("1", "3"), ("2", "3")]:
                if a in X and b in X:
                    d = X[a] - X[b]
                    rows.append(dict(split=split, condition=c, pair=f"run{a}-run{b}", n=len(X), spearman=stats.spearmanr(X[a], X[b])[0],
                                     pearson=stats.pearsonr(X[a], X[b])[0], identical=(d == 0).mean(), diff_ge_1=(d.abs() >= 1).mean(),
                                     item_noise_sd=d.std(ddof=1) / np.sqrt(2)))
            rows.append(dict(split=split, condition=c, pair="ICC(2,1) all runs", n=len(X), icc_2_1=icc21(X.values.astype(float))))
    N9 = pd.DataFrame(rows)
    write_table(N9, "T13_repeatability_N9", "N9 重复性：运行之间的相关、完全相同比例、差 ≥ 1 分比例、ICC(2,1)",
                src("A", "B", temperature=0.7), "item_noise_sd = SD(run_a − run_b)/√2，即单次运行的条目级噪声。")
    # noise-based SE of ablation effects: SE_noise(ΔMAE) ~ sqrt(2)*noise_sd/sqrt(n) (two conditions, independent noise)
    rows = []
    for split in ("valid", "holdout"):
        for dn in DIMS:
            g = AB[(AB.run == 1) & (AB.split == split) & (AB.dim == dn) & (AB.stat == "dmae")].iloc[0]
            ns = N9[(N9.split == split) & (N9.condition.isin([f"ablate_{dn}", "four_d_full"])) & (N9.pair == "run1-run2")].item_noise_sd
            se = np.sqrt((ns ** 2).sum()) / np.sqrt(g.n)
            rows.append(dict(split=split, dim=dn, dmae_run1=g.estimate, noise_se=se, effect_over_noise_se=g.estimate / se,
                             boot_ci_halfwidth=(g.ci95_hi - g.ci95_lo) / 2))
    write_table(pd.DataFrame(rows), "T14_ablation_vs_run_noise", "消融效应相对单次运行噪声的大小（N9）", src("A", temperature=0.7),
                "noise_se = √(σ²_ablate + σ²_4D)/√n，σ = 第 1、2 次运行之间的条目级噪声 SD；这是只由采样噪声造成的 ΔMAE 标准误的近似。")

    # ---------------- temperature 0 identity (EXP_F run2 vs run1 on repeat sample; EXP_E same)
    rows = []
    import json, os
    for x, conds in (("F", MAIN3), ("E", ["GEMBA-MQM"])):
        d = results(x)
        for c in conds:
            r1 = d[(d.run == 1) & (d.condition == c)].set_index("item_id")
            r2 = d[(d.run == 2) & (d.condition == c)].set_index("item_id")
            ids = r1.index.intersection(r2.index)
            same_score = (r1.loc[ids, "score"] == r2.loc[ids, "score"]).mean()
            same_text = []
            from common import API, EXP_DIRS
            for i in ids:
                try:
                    a = json.load(open(os.path.join(API, EXP_DIRS[x], r1.loc[i, "raw_response_path"])))["final_response_used_for_scoring"]
                    b = json.load(open(os.path.join(API, EXP_DIRS[x], r2.loc[i, "raw_response_path"])))["final_response_used_for_scoring"]
                    same_text.append(a == b)
                except Exception:
                    same_text.append(np.nan)
            rows.append(dict(experiment=x, condition=c, n_repeat=len(ids), identical_score=same_score, identical_full_text=np.nanmean(same_text)))
    write_table(pd.DataFrame(rows), "T15_temp0_identity", "温度 0 重复 100 条：分数相同 / 回复全文逐字相同的比例",
                src("E", "F", temperature=0.0))
    dump(summary, "summary_ablation.json")
    return summary


if __name__ == "__main__":
    print(main())
