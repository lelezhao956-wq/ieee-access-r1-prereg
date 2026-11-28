"""FINAL_REVISION_PROMPT: T68 (score shift across judges / rounds, label-correct data only, R3 E7),
T69 (objective selection of qualitative error-analysis cases; IDs and numbers only) and the
publication figures used in the revised manuscript (English labels, no source footer).
No API calls."""
from __future__ import annotations

import os

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from an_misc import july
from common import FIG, MAIN3, TAB, boot, boot_p, holm, items, paired, wide, write_table
from scipy import stats

C = {"baseline_flat": "#257de0", "matched_length_flat": "#f47230", "four_d_full": "#00b894", "GEMBA-MQM": "#f2a600"}
MK = {"baseline_flat": "o", "matched_length_flat": "s", "four_d_full": "D", "GEMBA-MQM": "^"}
LAB = {"baseline_flat": "baseline_flat", "matched_length_flat": "matched_length_flat", "four_d_full": "four_d_full", "GEMBA-MQM": "GEMBA-MQM"}
matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6, "axes.edgecolor": "#666666",
                            "xtick.color": "#191919", "ytick.color": "#191919", "axes.labelcolor": "#191919",
                            "legend.frameon": False, "savefig.dpi": 600})


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=600, bbox_inches="tight")
    fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- T68
def t68():
    it = items()
    H = it.human_score
    rows = []

    def add(judge, source, split, direction, W):
        for cmp in ("baseline_flat", "matched_length_flat"):
            m = W[["four_d_full", cmp]].join(H.rename("h")).dropna()
            for r in paired(m.four_d_full - m.h, m[cmp] - m.h, label=f"four_d_full − {cmp}"):
                if r["stat"] in ("dbias", "dmae"):
                    rows.append(dict(judge=judge, source=source, split=split, direction=direction,
                                     bias_cmp=(m[cmp] - m.h).mean(), bias_four_d=(m.four_d_full - m.h).mean(), **r))

    for split in ("holdout", "valid"):
        J = july(split)
        J = J[J.status == "completed"] if "status" in J else J
        for d in ("enzh",):
            W = J[J.direction == d].pivot_table(index="item_id", columns="condition", values="score")
            add("deepseek-chat (July 2026)", "July checkpoints, EN→ZH only (language labels correct)", split, d, W)
        for d in ("enzh", "zhen", "both"):
            add("deepseek-flash", "EXP_A run 1", split, d, wide("A", run=1, temperature=0.7, split=split, direction=None if d == "both" else d))
            add("qwen-plus-2025-12-01", "EXP_Q run 1", split, d, wide("Q", run=1, temperature=0.7, split=split, direction=None if d == "both" else d))
    T = pd.DataFrame(rows)
    cols = ["judge", "source", "split", "direction", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "cohens_dz", "bias_cmp", "bias_four_d"]
    write_table(T[cols], "T68_shift_across_judges",
                "T68：four_d_full 带来的分数平移在不同评审模型和轮次间的对照（只用语言标签正确的数据，修改方案 E7）",
                "数据来源：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv（7 月 deepseek-chat，只取 EN→ZH）；20_补充实验_API/EXP_A_main_ablation、EXP_Q_qwen/raw_results.csv（run 1，T0.7）；人工分数同 T01",
                "dbias = mean(e_four_d − e_cmp)（带符号；负值 = four_d_full 分数更低）；dmae = mean(|e_four_d| − |e_cmp|)。配对 bootstrap 5,000 次、种子 42；Wilcoxon 与 dz 同 T01b。7 月 ZH→EN 有方向标签错误，不进入本表（见 T59、T60）。")
    return T


# ---------------------------------------------------------------- T69
PROFANITY = ["shit", "fuck", "bitch", "bastard", "asshole", "cunt", "dick", "piss", "crap", "damn", "whore", "slut",
             "屎", "操你", "他妈", "妈的", "傻逼", "煞笔", "尼玛", "卧槽", "草泥马", "鸡巴", "狗日", "婊", "屌", "滚蛋"]


def offensive_ids():
    """IDs whose source, candidate or four_d_full response contains a word from PROFANITY (FINAL_FIXES_R1b item 4).
    Computed where the WMT22 texts are available locally and cached as an ID list; never prints text."""
    import json, re
    from common import API
    cache = os.path.join(TAB, "T69_excluded_offensive_ids.csv")
    jl = os.path.join(API, "FROZEN_CONFIG_R1", "items", "items_R1.jsonl")
    if os.path.exists(jl):
        pat = re.compile("|".join(map(re.escape, PROFANITY)), re.I)
        from common import results
        r = results("A")
        r = r[(r.run == 1) & (r.condition == "four_d_full")].set_index("item_id")
        bad = []
        for line in open(jl, encoding="utf-8"):
            j = json.loads(line)
            txt = str(j["source_clean"]) + " " + str(j["candidate_mt_clean"])
            if j["item_id"] in r.index:
                try:
                    txt += " " + (json.load(open(os.path.join(API, "EXP_A_main_ablation", r.loc[j["item_id"], "raw_response_path"]), encoding="utf-8"))
                                  .get("final_response_used_for_scoring") or "")
                except Exception:
                    pass
            if pat.search(txt):
                bad.append(j["item_id"])
        pd.DataFrame({"item_id": sorted(bad)}).to_csv(cache, index=False)
    return set(pd.read_csv(cache).item_id)


def t69():
    it = items()
    off = offensive_ids()
    W = wide("A", run=1, temperature=0.7, split="holdout")[MAIN3].dropna()
    m = W.join(it[["direction", "human_score", "system", "exact_duplicate_group"]])
    m = m[m.exact_duplicate_group.isna() | (m.exact_duplicate_group == "")]
    m = m[~m.index.isin(off)]
    for c in MAIN3:
        m["e_" + c] = m[c] - m.human_score
    m["gain_vs_base"] = m.e_baseline_flat.abs() - m.e_four_d_full.abs()
    m["gap_4d_matched"] = (m.four_d_full - m.matched_length_flat).abs()
    picks = []

    def take(df, key, ascending, rule):
        df = df[~df.index.isin([p[0] for p in picks])].reset_index().sort_values([key, "item_id"], ascending=[ascending, True])
        r = df.iloc[0]
        picks.append((r.item_id, rule))

    for d in ("enzh", "zhen"):
        sub = m[m.direction == d]
        take(sub[sub.e_baseline_flat.abs() <= 0.5], "e_four_d_full", True,
             f"{d}: baseline within 0.5 of human; largest four_d_full under-estimate (shift hurts)")
        take(sub, "gain_vs_base", False, f"{d}: largest reduction of |error| by four_d_full relative to baseline (shift helps)")
    take(m[m.human_score == 1.0], "e_four_d_full", False, "floor item (human 1.0): largest four_d_full over-estimate (compression)")
    take(m, "gap_4d_matched", False, "largest disagreement between four_d_full and matched_length_flat")
    rows = []
    for iid, rule in picks:
        r = m.loc[iid]
        rows.append(dict(case=len(rows) + 1, item_id=iid, rule=rule, direction=r.direction, system=r.system, human_score=r.human_score,
                         baseline_flat=r.baseline_flat, matched_length_flat=r.matched_length_flat, four_d_full=r.four_d_full))
    T = pd.DataFrame(rows)
    write_table(T, "T69_error_case_selection", "T69：定性错误分析案例的客观选择规则与分数（HOLDOUT，实验 A 第 1 次运行；只含 ID 与分数）",
                "数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv（run 1，T0.7）；人工分数同 T01",
                "规则按顺序执行，已选条目不重复选；剔除精确重复条目；剔除原文、译文或 four_d_full 回复中含粗俗用语的条目（词表见 an_final.py:PROFANITY，ID 清单见 T69_excluded_offensive_ids.csv；FINAL_FIXES_R1b 第 4 项）；同分时取 item_id 最小者。原文、译文与模型理由只写入稿件（不进入公开仓库，WMT22 文本不再分发）。【待作者确认】案例选择与解读。")
    return T


# ---------------------------------------------------------------- T70
def t70():
    """Paired bootstrap of the difference in Spearman correlation with human_score (FINAL_FIXES_R1b item 3)."""
    from common import API
    H = items().human_score
    ov = pd.read_csv(os.path.join(API, "FROZEN_CONFIG_R1", "item_lists", "GEMBA_FEWSHOT_OVERLAP_EXCLUDE.csv")).item_id.unique()
    rows = []

    def comp(scope, W, a, b):
        m = W[[a, b]].join(H.rename("h")).dropna()
        x, y, h = m[a].values, m[b].values, m.h.values
        f = lambda i: stats.spearmanr(x[i], h[i])[0] - stats.spearmanr(y[i], h[i])[0]
        v = boot(f, len(m))
        est = f(np.arange(len(m)))
        rows.append(dict(scope=scope, comparison=f"{a} − {b}", n=len(m), rho_a=stats.spearmanr(x, h)[0], rho_b=stats.spearmanr(y, h)[0],
                         estimate=est, ci95_lo=np.nanpercentile(v, 2.5), ci95_hi=np.nanpercentile(v, 97.5), boot_p=boot_p(v)))

    for split in ("holdout", "valid"):
        W = wide("A", run=1, temperature=0.7, split=split)
        for c in ("baseline_flat", "matched_length_flat"):
            comp(f"{split.upper()} deepseek-flash T0.7 run1", W, "four_d_full", c)
        Wq = wide("Q", run=1, temperature=0.7, split=split)
        for c in ("baseline_flat", "matched_length_flat"):
            comp(f"{split.upper()} qwen-plus T0.7 run1", Wq, "four_d_full", c)
    F = wide("F", run=1, temperature=0.0, split="holdout")
    E = wide("E", run=1, temperature=0.0, split="holdout")
    FE = F.join(E["GEMBA-MQM"]).drop(index=[i for i in ov if i in F.index])
    for c in ("baseline_flat", "matched_length_flat"):
        comp("HOLDOUT deepseek-flash T0 (experiments F, E)", FE, "four_d_full", c)
    for c in MAIN3:
        comp("HOLDOUT deepseek-flash T0 (experiments F, E)", FE, "GEMBA-MQM", c)
    T = pd.DataFrame(rows)
    T["p_holm_within_scope"] = np.nan
    for sc, g in T.groupby("scope"):
        T.loc[g.index, "p_holm_within_scope"] = holm(g.boot_p.values)
    write_table(T, "T70_spearman_differences", "T70：Spearman 相关差的配对 bootstrap（FINAL_FIXES_R1b 第 3 项；锁定方案之外，探索性）",
                "数据来源：20_补充实验_API/EXP_A、EXP_Q、EXP_F、EXP_E 的 raw_results.csv（run 1）；人工分数同 T01",
                "差值 = ρ(a) − ρ(b)，按条目配对重抽样 5,000 次、种子 42；p 为 bootstrap 双侧 p，Holm 在每个 scope 内校正。GEMBA 比较剔除 5 条 few-shot 重合条目。")
    return T


# ---------------------------------------------------------------- publication figures
def fig_design():
    fig, ax = plt.subplots(figsize=(7.1, 3.9))
    ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")

    def box(x, y, w, h, title, lines, fc="#f4f6f8", left=False, fs=5.9):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8", fc=fc, ec="#666666", lw=0.7))
        ax.text(x + w / 2, y + h - 1.2, title, ha="center", va="top", fontsize=6.0, fontweight="bold")
        ax.text(x + (1.0 if left else w / 2), y + h - 4.6, "\n".join(lines), ha="left" if left else "center", va="top",
                fontsize=fs, linespacing=1.3)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="#444444"))

    box(0.3, 14, 13.2, 28, "WMT22 MQM", ["EN→ZH 1,000", "(3 raters)", "ZH→EN 1,000", "(1 rater)", "", "penalty → human", "score, Eq. (1)", "",
                                          "segment-disjoint", "partitions"])
    box(16.5, 39, 15.5, 16, "DEV (400)", ["calibration fitting", "(scheme 1)", "Exp. C, Exp. E"], fc="#eef5fd", fs=5.6)
    box(16.5, 20.5, 15.5, 16, "VALID (400)", ["exploratory", "analyses;", "calibration fitting", "(scheme 2)", "Exps. A, B, D–H, Q"], fc="#eef5fd", fs=5.6)
    box(16.5, 1, 15.5, 17, "HOLDOUT (1,184)", ["confirmatory", "analyses;", "primary endpoints", "P1–P4", "Exps. A, D–H, Q"], fc="#eef5fd", fs=5.6)
    for y in (47, 28.5, 9.5):
        arrow(13.8, 28, 16.5, y)
        arrow(32.2, y, 35, y)
    box(35, 1, 36, 54, "Experiments", [
        "(judge: deepseek-flash unless noted)", "",
        "A  baseline_flat, matched_length_flat,", "    four_d_full, ablate_D1–D4; 2 runs, T = 0.7",
        "B  3rd run of the 3 main conditions (VALID)", "C  3 main conditions on DEV (calibration set)",
        "D  filler_D1–D4 (block content replaced by", "    length-matched filler); 2 runs",
        "E  GEMBA-MQM, T = 0; 100-item repeat", "F  3 main conditions, T = 0; 100-item repeat",
        "G  ZH→EN items with reversed language labels", "H  English versions of the 3 main prompts",
        "Q  3 main conditions; judge:", "    qwen-plus-2025-12-01", "",
        "Plan and configuration frozen before the run", "(GitHub commit 865a5ce)",
        "56,282 scheduled / 56,278 completed evaluations"], fc="#ffffff", left=True, fs=5.9)
    box(74, 1, 25.7, 54, "Analyses (Section V)", [
        "A  main results, P1–P4,", "    robustness", "B  shift vs. better scoring",
        "    (bands, slope, floor,", "    Bland–Altman, reweighting)", "C  post-hoc calibration,", "    label budget",
        "D  matched, filler, ablation", "E  GEMBA-MQM, CometKiwi,", "    COMET-22", "F  repeatability, T = 0",
        "G  language direction,", "    labels, prompt language", "H  cross-model (qwen-plus)", "I  error analysis, cost"], fc="#ffffff", left=True, fs=5.9)
    arrow(71.2, 28, 74, 28)
    save(fig, "MS_Fig4_design")


def fig_bands_slopes():
    t30 = pd.read_csv(os.path.join(TAB, "T30_bias_by_score_band.csv"))
    t30 = t30[t30.direction == "both"]
    bands = ["1.0", "(1,2]", "(2,3]", "(3,4]", "(4,5]"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 2.7), gridspec_kw={"width_ratios": [1.15, 1]})
    for k, c in enumerate(MAIN3):
        d = t30[t30.condition == c].set_index("band").reindex(bands)
        x = np.arange(len(bands)) + (k - 1) * 0.22
        a.errorbar(x, d.bias, yerr=[d.bias - d.ci95_lo, d.ci95_hi - d.bias], fmt=MK[c], ms=4, color=C[c], lw=1, capsize=2, label=LAB[c])
    a.axhline(0, color="#999999", lw=0.6)
    n = t30[t30.condition == "four_d_full"].set_index("band").reindex(bands).n.astype(int)
    a.set_xticks(range(len(bands)), [f"{bd}\n(n = {v})" for bd, v in zip(bands, n)])
    a.set_xlabel("Human-score band"); a.set_ylabel("Bias (judge − human)")
    a.set_title("(A) Bias by human-score band, HOLDOUT", fontsize=8, loc="left")
    a.legend(fontsize=6.5, loc="upper right")
    t32 = pd.read_csv(os.path.join(TAB, "T32_slopes.csv")).set_index("condition")
    xs = np.linspace(1, 5, 50)
    b.plot(xs, xs, color="#999999", lw=0.8, ls="--", label="identity (slope 1)")
    for c in MAIN3:
        r = t32.loc[c]
        b.plot(xs, r.intercept + r.slope * xs, color=C[c], lw=1.6, label=f"{LAB[c]}: slope {r.slope:.2f} [{r.slope_lo:.2f}, {r.slope_hi:.2f}]")
    b.set_xlim(1, 5); b.set_ylim(1, 5)
    b.set_xlabel("Human score"); b.set_ylabel("Fitted judge score")
    b.set_title("(B) OLS fit of judge on human score", fontsize=8, loc="left")
    b.legend(fontsize=6.0, loc="lower right")
    fig.tight_layout()
    save(fig, "MS_Fig5_bands_slopes")


def fig_calibration_curve():
    t = pd.read_csv(os.path.join(TAB, "T22_S1_calibration_annotation_curve.csv"))
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    styles = {("baseline_flat", "shift"): ("baseline_flat, intercept shift", C["baseline_flat"], "-"),
              ("baseline_flat", "linear"): ("baseline_flat, linear", C["baseline_flat"], ":"),
              ("matched_length_flat", "shift"): ("matched_length_flat, intercept shift", C["matched_length_flat"], "-"),
              ("matched_length_flat", "linear"): ("matched_length_flat, linear", C["matched_length_flat"], ":")}
    for (c, mth), (lab, col, ls) in styles.items():
        d = t[(t.condition == c) & (t.method == mth)].sort_values("n_dev")
        ax.plot(d.n_dev, d.mae_median, ls, marker=MK[c], ms=3.5, color=col, lw=1.3, label=lab)
        ax.fill_between(d.n_dev, d.mae_p2_5, d.mae_p97_5, color=col, alpha=0.10 if mth == "shift" else 0.05, lw=0)
    ax.axhline(t.four_d_full_uncal_mae.iloc[0], color=C["four_d_full"], lw=1.2, ls="--", label=f"four_d_full, uncalibrated ({t.four_d_full_uncal_mae.iloc[0]:.3f})")
    ax.set_xscale("log"); ax.set_xticks([25, 50, 100, 200, 400]); ax.set_xticklabels(["25", "50", "100", "200", "400"])
    ax.minorticks_off()
    ax.set_xlabel("DEV items used for calibration"); ax.set_ylabel("HOLDOUT MAE after calibration")
    ax.legend(fontsize=5.8, loc="upper right")
    save(fig, "MS_Fig6_calibration_budget")


def fig_ablation_filler():
    t10 = pd.read_csv(os.path.join(TAB, "T10_ablation_effects.csv"))
    t12 = pd.read_csv(os.path.join(TAB, "T12_filler_effects.csv"))
    t12 = t12[t12.comparison.str.contains("four_d_full")]
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.6), sharey=True)
    dims = ["D1", "D2", "D3", "D4"]
    for ax, stat, title in ((axs[0], "dbias", "(A) Δ bias vs. four_d_full"), (axs[1], "dmae", "(B) Δ MAE vs. four_d_full")):
        for k, (lab, df, col, mk) in enumerate((("ablate_Dn (block removed)", t10, "#6a4ce2", "o"), ("filler_Dn (content removed, length kept)", t12, "#ee7fac", "s"))):
            for run, off, fill in ((1, -0.12, True), (2, 0.12, False)):
                d = df[(df.split == "holdout") & (df.run == run) & (df.stat == stat)].set_index("dim").reindex(dims)
                y = np.arange(4) + (k - 0.5) * 0.36 + off * 0.6
                ax.errorbar(d.estimate, y, xerr=[d.estimate - d.ci95_lo, d.ci95_hi - d.estimate], fmt=mk, ms=4, color=col, lw=1, capsize=1.5,
                            mfc=col if fill else "white", label=f"{lab}, run {run}")
        ax.axvline(0, color="#999999", lw=0.6)
        if stat == "dmae":
            ax.axvspan(-0.10, 0.10, color="#efefef", zorder=0, lw=0)
        ax.set_title(title + ", HOLDOUT", fontsize=8, loc="left")
        ax.set_yticks(range(4), ["D1 Semantic Attribution", "D2 Prompt Routing", "D3 Cultural Mapping", "D4 Contextual Grounding"])
        ax.invert_yaxis()
    axs[0].set_xlabel("Paired difference (condition − four_d_full)")
    axs[1].set_xlabel("Paired difference (shaded: equivalence margin ±0.10)")
    h, l = axs[1].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h, l, fontsize=6.2, loc="lower center", ncol=2)
    save(fig, "MS_Fig7_ablation_filler")


if __name__ == "__main__":
    t68(); t69()
    fig_design(); fig_bands_slopes(); fig_calibration_curve(); fig_ablation_filler()
    print("ok")
