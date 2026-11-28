"""Plan 6: N3 unified calibration (scheme 1 DEV->VALID/HOLDOUT, scheme 2 VALID->HOLDOUT), GEMBA, S1 annotation curve."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.isotonic import IsotonicRegression

from common import MAIN3, API, items, metrics, paired, src, wide, write_table, dump, save_fig
import os

OVERLAP = pd.read_csv(os.path.join(API, "FROZEN_CONFIG_R1", "item_lists", "GEMBA_FEWSHOT_OVERLAP_EXCLUDE.csv")).item_id.unique().tolist()


def fit(method, l, h):
    l, h = np.asarray(l, float), np.asarray(h, float)
    if method == "none":
        return lambda x: np.asarray(x, float)
    if method == "shift":
        s = (h - l).mean()
        return lambda x: np.clip(np.asarray(x, float) + s, 1, 5)
    if method == "linear":
        b, a = np.polyfit(l, h, 1)
        return lambda x: np.clip(a + b * np.asarray(x, float), 1, 5)
    if method == "isotonic":
        ir = IsotonicRegression(out_of_bounds="clip", y_min=1, y_max=5).fit(l, h)
        return lambda x: ir.predict(np.asarray(x, float))
    raise ValueError(method)


METHODS = ["none", "shift", "linear", "isotonic"]


def main():
    H = items().human_score
    summary = {}
    # score sources: main 3 from C (fit, DEV) and A run1 (test); GEMBA from E run1 T0 (fit DEV, test VALID/HOLDOUT)
    fitsets = {"scheme1_DEV": {c: wide("C", run=1, temperature=0.7, split="dev")[c] for c in MAIN3},
               "scheme2_VALID": {c: wide("A", run=1, temperature=0.7, split="valid")[c] for c in MAIN3}}
    E = wide("E", run=1, temperature=0.0)
    E = E[~E.index.isin(OVERLAP)]
    ids_split = items().split
    fitsets["scheme1_DEV"]["GEMBA-MQM"] = E.loc[E.index.isin(ids_split[ids_split == "dev"].index), "GEMBA-MQM"]
    fitsets["scheme2_VALID"]["GEMBA-MQM"] = E.loc[E.index.isin(ids_split[ids_split == "valid"].index), "GEMBA-MQM"]
    tests = {"scheme1_DEV": ["valid", "holdout"], "scheme2_VALID": ["holdout"]}
    rows, cal_scores = [], {}
    for sch, fs in fitsets.items():
        for split in tests[sch]:
            WA = wide("A", run=1, temperature=0.7, split=split)
            for c, fser in fs.items():
                fd = fser.dropna().to_frame("l").join(H.rename("h"), how="inner")
                test = (E.loc[E.index.isin(ids_split[ids_split == split].index), c] if c == "GEMBA-MQM" else WA[c]).dropna()
                for m in METHODS:
                    f = fit(m, fd.l, fd.h)
                    cs = pd.Series(f(test.values), index=test.index)
                    cal_scores[(sch, split, c, m)] = cs
                    r = metrics(cs.values, H.loc[cs.index].values)
                    rows.append(dict(scheme=sch, test_split=split, condition=c, method=m, n_fit=len(fd), **{k: r[k] for k in ("n", "bias", "mae", "rmse", "spearman")}))
    T = pd.DataFrame(rows)
    write_table(T, "T20_calibration_metrics", "N3 统一校准：校准后的偏差、MAE、RMSE、Spearman",
                src("A", "C", "E", run=1) + "（GEMBA：实验 E 第 1 次运行，温度 0，剔除 5 条 few-shot 重合条目）",
                "方案一：DEV（实验 C）拟合 → VALID、HOLDOUT 检验；方案二：VALID（实验 A run1）拟合 → HOLDOUT 检验。线性 = 人工 ~ LLM；校准后截断到 [1,5]；保序回归超出范围截断到端点。")
    # paired calibrated dMAE four_d_full vs others
    rows = []
    for (sch, split, c, m), cs in cal_scores.items():
        if c != "four_d_full":
            continue
        for cmp in ("baseline_flat", "matched_length_flat", "GEMBA-MQM"):
            other = cal_scores[(sch, split, cmp, m)]
            ids = cs.index.intersection(other.index)
            if cmp == "GEMBA-MQM":
                ids = ids[~ids.isin(OVERLAP)]
            h = H.loc[ids].values
            for r in paired(cs.loc[ids].values - h, other.loc[ids].values - h, label=f"four_d_full vs {cmp}"):
                if r["stat"] == "dmae":
                    r.update(scheme=sch, test_split=split, method=m)
                    r["verdict"] = ("更好" if r["wilcoxon_p"] < 0.05 and r["ci95_hi"] < 0 else "更差" if r["wilcoxon_p"] < 0.05 and r["ci95_lo"] > 0
                                    else "等效" if r["equiv_0.10"] else "无法判断")
                    rows.append(r)
    P = pd.DataFrame(rows)
    write_table(P[["scheme", "test_split", "method", "comparison", "n", "estimate", "ci95_lo", "ci95_hi", "ci90_lo", "ci90_hi", "wilcoxon_p", "equiv_0.10", "equiv_0.05", "verdict"]],
                "T21_calibrated_paired_dMAE", "校准后 four_d_full 相对其他条件的配对 ΔMAE（负值 = four_d_full 更好）",
                src("A", "C", "E", run=1), "判定：Wilcoxon p < 0.05 且 95% CI 在 0 一侧 → 更好/更差；否则 90% CI 在 ±0.10 内 → 等效；否则无法判断（次要终点，不做 Holm）。")
    key = P[(P.scheme == "scheme1_DEV") & (P.test_split == "holdout") & (P.comparison != "four_d_full vs GEMBA-MQM")]
    summary["calibrated_scheme1_holdout_verdicts"] = {f"{r.method}|{r.comparison}": r.verdict for r in key.itertuples()}

    # ---------------- S1 annotation-size curve
    rng = np.random.default_rng(2026112803)
    C = wide("C", run=1, temperature=0.7, split="dev")
    WH = wide("A", run=1, temperature=0.7, split="holdout")
    ref_mae = (WH.four_d_full - H.loc[WH.index]).abs().mean()
    dev_ids = C.index.values
    rows = []
    for nsz in (25, 50, 100, 200, 400):
        draws = [rng.choice(dev_ids, nsz, replace=False) for _ in range(200)]
        for c in ("baseline_flat", "matched_length_flat"):
            test = WH[c].dropna()
            for m in ("shift", "linear"):
                maes = []
                for ids in draws:
                    fd = C.loc[ids, c].dropna().to_frame("l").join(H.rename("h"))
                    f = fit(m, fd.l, fd.h)
                    maes.append(np.abs(f(test.values) - H.loc[test.index].values).mean())
                q = np.percentile(maes, [2.5, 50, 97.5])
                rows.append(dict(condition=c, method=m, n_dev=nsz, mae_median=q[1], mae_p2_5=q[0], mae_p97_5=q[2], four_d_full_uncal_mae=ref_mae))
    S1 = pd.DataFrame(rows)
    reach = {}
    for (c, m), g in S1.groupby(["condition", "method"]):
        ok = g[g.mae_median <= ref_mae].n_dev
        reach[f"{c}|{m}"] = int(ok.min()) if len(ok) else "在 400 条内未达到"
    write_table(S1, "T22_S1_calibration_annotation_curve", "S1 校准所需标注量曲线（DEV 抽样拟合，HOLDOUT 检验）",
                src("A", "C", run=1), f"每个样本量 200 次抽样，种子 2026112803。four_d_full 未校准 HOLDOUT MAE = {ref_mae:.3f}。"
                f"校准后 MAE 中位数首次 ≤ 该值所需条数：{reach}")
    summary["S1_reach"] = reach
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5, 3.4))
    for (c, m), g in S1.groupby(["condition", "method"]):
        ax.plot(g.n_dev, g.mae_median, marker="o", label=f"{c} ({m})")
        ax.fill_between(g.n_dev, g.mae_p2_5, g.mae_p97_5, alpha=0.12)
    ax.axhline(ref_mae, color="k", ls="--", lw=1, label="four_d_full uncalibrated")
    ax.set_xscale("log"); ax.set_xticks([25, 50, 100, 200, 400]); ax.set_xticklabels([25, 50, 100, 200, 400])
    ax.set_xlabel("DEV items used for calibration"); ax.set_ylabel("HOLDOUT MAE after calibration"); ax.legend(fontsize=6)
    save_fig(fig, "F05_S1_calibration_curve", src("A", "C", run=1))
    dump(summary, "summary_calib.json")
    return summary


if __name__ == "__main__":
    print(main())
