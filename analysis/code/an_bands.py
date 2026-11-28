"""Plan 7: N4 score bands and slopes, floor removal, A-2 Bland-Altman, A-3 band-weighted bias, A-4 distributions."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import MAIN3, boot, items, metrics_ci, src, wide, write_table, dump, save_fig

BANDS = ["1.0", "(1,2]", "(2,3]", "(3,4]", "(4,5]"]


def band(h):
    return pd.Series(np.select([h <= 1.0 + 1e-9, h <= 2, h <= 3, h <= 4], BANDS[:4], BANDS[4]), index=h.index)


def merged_bands(h, b):
    """Plan 7 merge rule: within a direction, any band <30 merges toward the middle; 1.0 never merges."""
    b = b.copy()
    cnt = b.value_counts()
    if cnt.get("(4,5]", 0) < 30:
        b[b == "(4,5]"] = "(3,4]"
    if cnt.get("(1,2]", 0) < 30:
        b[b == "(1,2]"] = "(2,3]"
    return b


def main():
    it = items()
    H = it.human_score
    W = wide("A", run=1, temperature=0.7, split="holdout")
    S = src("A", run=1, temperature=0.7)
    summary = {}
    rows, merges = [], {}
    for d in ("both", "enzh", "zhen"):
        ids = W.index if d == "both" else W.index[it.loc[W.index, "direction"] == d]
        h = H.loc[ids]
        b = band(h) if d == "both" else merged_bands(h, band(h))
        merges[d] = b.value_counts().to_dict()
        for c in MAIN3:
            for bb in sorted(b.unique(), key=lambda x: BANDS.index(x) if x in BANDS else 9):
                ii = b.index[b == bb]
                l = W.loc[ii, c].values
                m = ~np.isnan(l)
                e = l[m] - h.loc[ii].values[m]
                ci = np.percentile(boot(lambda i: e[i].mean(), len(e)), [2.5, 97.5]) if len(e) > 1 else [np.nan, np.nan]
                rows.append(dict(direction=d, condition=c, band=bb, n=len(e), bias=e.mean(), ci95_lo=ci[0], ci95_hi=ci[1],
                                 mae=np.abs(e).mean(), small_sample=len(e) < 30))
    BT = pd.DataFrame(rows)
    write_table(BT, "T30_bias_by_score_band", "N4 每个分数段的偏差（HOLDOUT，A run1）", S,
                f"合并规则（plan 7，事先写明）：分方向时任一段 < 30 条向中间合并，1.0 段不合并。合并后的分段条目数：{merges}")
    # A-3 band-equal-weight bias
    a3 = BT.groupby(["direction", "condition"]).bias.mean().reset_index().rename(columns={"bias": "band_equal_weight_bias"})
    write_table(a3, "T31_A3_band_equal_weight_bias", "A-3 按分数段等权重的平均偏差", S)
    summary["A3"] = a3.to_dict("records")
    # slopes: LLM = a + b * human, paired bootstrap of slope differences
    m = W[MAIN3].join(H.rename("h")).dropna()
    h = m.h.values
    def slope(y, i):
        return np.polyfit(h[i], y[i], 1)
    rows = []
    for c in MAIN3:
        y = m[c].values
        b0, a0 = slope(y, np.arange(len(h)))
        v = boot(lambda i: slope(y, i)[0], len(h))
        vi = boot(lambda i: slope(y, i)[1], len(h))
        rows.append(dict(condition=c, n=len(h), slope=b0, slope_lo=np.percentile(v, 2.5), slope_hi=np.percentile(v, 97.5),
                         intercept=a0, intercept_lo=np.percentile(vi, 2.5), intercept_hi=np.percentile(vi, 97.5)))
    for cmp in ("baseline_flat", "matched_length_flat"):
        y4, yc = m.four_d_full.values, m[cmp].values
        v = boot(lambda i: slope(y4, i)[0] - slope(yc, i)[0], len(h))
        rows.append(dict(condition=f"slope diff four_d_full − {cmp}", n=len(h), slope=slope(y4, np.arange(len(h)))[0] - slope(yc, np.arange(len(h)))[0],
                         slope_lo=np.percentile(v, 2.5), slope_hi=np.percentile(v, 97.5), boot_p=float(min(1, 2 * min((v <= 0).mean(), (v >= 0).mean())))))
    write_table(pd.DataFrame(rows), "T32_slopes", "N4 回归 LLM 分数 = a + b × 人工分数（OLS），及斜率差的配对 bootstrap", S)
    # floor removal
    rows = []
    for split in ("valid", "holdout"):
        Wx = wide("A", run=1, temperature=0.7, split=split)
        for floor in (False, True):
            ids = Wx.index if not floor else Wx.index[H.loc[Wx.index] > 1.0 + 1e-9]
            for c in MAIN3:
                r = metrics_ci(Wx.loc[ids, c].values, H.loc[ids].values, keys=("bias", "mae"))
                rows.append(dict(split=split, floor_removed=floor, condition=c, **{k: r[k] for k in ("n", "bias", "bias_lo", "bias_hi", "mae", "mae_lo", "mae_hi", "rmse", "spearman")}))
    write_table(pd.DataFrame(rows), "T33_floor_removed", "剔除人工分数 = 1.0 的地板条目后重算", src("A", run=1, temperature=0.7))
    summary["floor_share_holdout"] = float((H.loc[W.index] <= 1.0 + 1e-9).mean())
    # A-2 Bland-Altman
    rows = []
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for ax, c in zip(axes, MAIN3):
        mm = W[[c]].join(H.rename("h")).dropna()
        dd, av = mm[c] - mm.h, (mm[c] + mm.h) / 2
        md, sd = dd.mean(), dd.std(ddof=1)
        rows.append(dict(condition=c, n=len(dd), mean_diff=md, sd_diff=sd, loa_lo=md - 1.96 * sd, loa_hi=md + 1.96 * sd))
        ax.scatter(av + np.random.default_rng(42).uniform(-.04, .04, len(av)), dd, s=3, alpha=.25)
        for y, ls in ((md, "-"), (md - 1.96 * sd, "--"), (md + 1.96 * sd, "--")):
            ax.axhline(y, color="k", ls=ls, lw=.8)
        ax.axhline(0, color="#999", lw=.5)
        ax.set_title(c, fontsize=9); ax.set_xlabel("(LLM + human) / 2")
    axes[0].set_ylabel("LLM − human")
    save_fig(fig, "F02_A2_bland_altman_holdout", S)
    write_table(pd.DataFrame(rows), "T34_A2_bland_altman", "A-2 Bland–Altman：平均差与 95% 一致性界限（HOLDOUT，A run1）", S)
    # A-4 histograms
    fig, axes = plt.subplots(1, 4, figsize=(12, 2.8), sharey=True)
    bins = np.arange(0.75, 5.5, 0.25)
    axes[0].hist(H.loc[W.index], bins=bins, color="#555"); axes[0].set_title("human", fontsize=9)
    for ax, c in zip(axes[1:], MAIN3):
        ax.hist(W[c].dropna(), bins=bins); ax.hist(H.loc[W.index], bins=bins, histtype="step", color="k", lw=.7)
        ax.set_title(c, fontsize=9)
    save_fig(fig, "F03_A4_score_distributions_holdout", S)
    # band-bias figure (N4)
    fig, ax = plt.subplots(figsize=(5, 3.2))
    bb = BT[BT.direction == "both"]
    for k, c in enumerate(MAIN3):
        g = bb[bb.condition == c].set_index("band").reindex(BANDS)
        x = np.arange(len(BANDS)) + (k - 1) * 0.22
        ax.errorbar(x, g.bias, yerr=[g.bias - g.ci95_lo, g.ci95_hi - g.bias], fmt="o", ms=3, capsize=2, label=c)
    ax.axhline(0, color="k", lw=.6); ax.set_xticks(range(len(BANDS))); ax.set_xticklabels(BANDS)
    ax.set_xlabel("human score band"); ax.set_ylabel("bias (LLM − human)"); ax.legend(fontsize=6)
    save_fig(fig, "F01_N4_bias_by_band_holdout", S)
    dump(summary, "summary_bands.json")
    return summary


if __name__ == "__main__":
    print(main())
