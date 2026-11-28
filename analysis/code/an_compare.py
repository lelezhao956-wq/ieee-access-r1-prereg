"""Plan 8 (GEMBA/M3, CometKiwi L1, COMET-22 L2), 9 (Qwen, A-6, A-7), 4 (A-5 segment-level WMT metrics)."""
from __future__ import annotations

import os

import numpy as np
import pandas as pd
from scipy import stats

from an_primary import COLS, endpoints
from common import ANA, API, EXP_DIRS, MAIN3, items, metrics, metrics_ci, paired, results, src, wide, write_table, dump

OVERLAP = pd.read_csv(os.path.join(API, "FROZEN_CONFIG_R1", "item_lists", "GEMBA_FEWSHOT_OVERLAP_EXCLUDE.csv")).item_id.unique().tolist()


def comet():
    c = pd.read_csv(os.path.join(ANA, "LOCAL_EVAL_COMET", "comet_scores.csv")).set_index("item_id")
    c = c[c.index.isin(items().index)]                                                  # 1,984 run items only
    c.loc[c.ref_equals_candidate.astype(str).str.lower() == "true", "comet22"] = np.nan   # D-36
    return c


def main():
    it = items()
    H, PEN = it.human_score, it.mqm_penalty
    summary = {}
    # ---------------- GEMBA (M3): primary vs temperature-0 main conditions (EXP_F), supplementary vs T0.7 (EXP_A run 1)
    E = wide("E", run=1, temperature=0.0)
    E = E[~E.index.isin(OVERLAP)]
    rows, prow = [], []
    for split in ("valid", "holdout"):
        F = wide("F", run=1, temperature=0.0, split=split)
        A = wide("A", run=1, temperature=0.7, split=split)
        ids = F.index.intersection(E.index)
        for lab, Wc in (("T0 (EXP_F) — 主要对比", F), ("T0.7 (EXP_A run1) — 补充", A)):
            for c in MAIN3:
                r = metrics_ci(Wc.loc[Wc.index.intersection(ids), c].values, H.loc[Wc.index.intersection(ids)].values, keys=("bias", "mae", "spearman"))
                rows.append(dict(split=split, temperature_set=lab, condition=c, **r))
            for c in MAIN3:
                m = Wc[[c]].join(E["GEMBA-MQM"]).join(H.rename("h")).dropna()
                for r in paired(m[c] - m.h, m["GEMBA-MQM"] - m.h, label=f"{c} vs GEMBA-MQM"):
                    if r["stat"] in ("dmae", "dbias"):
                        prow.append(dict(split=split, temperature_set=lab, **r))
        g = E.loc[ids, "GEMBA-MQM"].dropna()
        r = metrics_ci(g.values, H.loc[g.index].values, keys=("bias", "mae", "spearman"))
        rows.append(dict(split=split, temperature_set="GEMBA T0 (EXP_E run1)", condition="GEMBA-MQM", **r))
    write_table(pd.DataFrame(rows), "T40_GEMBA_vs_main_metrics", "M3 GEMBA-MQM 与三个主条件（主要对比：温度 0；补充：温度 0.7）",
                src("E", "F", "A", run=1), "全部剔除 5 条 GEMBA few-shot 重合条目（D-15）。")
    write_table(pd.DataFrame(prow)[["split", "temperature_set", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "cohens_dz", "equiv_0.10"]],
                "T41_GEMBA_paired", "主条件 vs GEMBA-MQM 的配对 ΔMAE、Δbias（负值 = 主条件更好）", src("E", "F", "A", run=1))
    Er = results("E")
    Er = Er[(Er.run == 1) & ~Er.item_id.isin(OVERLAP) & Er.gemba_raw_score.notna()]
    raw = pd.to_numeric(Er.gemba_raw_score).values
    summary["GEMBA_raw_spearman"] = {"vs_human_score": float(stats.spearmanr(raw, H.loc[Er.item_id])[0]),
                                     "vs_minus_mqm_penalty": float(stats.spearmanr(raw, -PEN.loc[Er.item_id])[0]), "n": int(len(raw))}

    # ---------------- COMET (L1 CometKiwi, L2 COMET-22): correlations; DEV linear map per direction -> bias/MAE
    C = comet()
    rows = []
    for metric in ("cometkiwi", "comet22"):
        for d in ("enzh", "zhen"):
            dev = C[(C.split == "dev") & (C.direction == d)][[metric]].join(H.rename("h")).dropna()
            b, a = np.polyfit(dev[metric], dev.h, 1)
            for split in ("valid", "holdout"):
                t = C[(C.split == split) & (C.direction == d)][[metric]].join(H.rename("h")).dropna()
                mapped = np.clip(a + b * t[metric], 1, 5)
                r = metrics(mapped.values, t.h.values)
                rows.append(dict(metric=metric, direction=d, split=split, n=len(t), spearman_raw=stats.spearmanr(t[metric], t.h)[0],
                                 pearson_raw=stats.pearsonr(t[metric], t.h)[0], kendall_tau_b=stats.kendalltau(t[metric], t.h)[0],
                                 bias_mapped=r["bias"], mae_mapped=r["mae"], rmse_mapped=r["rmse"], map_intercept=a, map_slope=b, n_dev_fit=len(dev)))
    write_table(pd.DataFrame(rows), "T42_COMET_L1_L2", "L1 CometKiwi、L2 COMET-22：与人工分数的相关；DEV 线性映射到 1–5 分后的偏差、MAE",
                "数据来源：10_补充分析_无API/LOCAL_EVAL_COMET/comet_scores.csv（本地 MPS 运行，D-36）；人工分数同上",
                "COMET-22 ZH→EN 参考译文：sacrebleu WMT22 zh-en ref:A（候选为 refA 时用 ref:B），严格匹配 993/1,000（D-35）；参考译文与候选相同的条目剔除（D-36）。映射在各方向的 DEV 上拟合。")

    # ---------------- Qwen (EXP_Q): P1-P4
    rows = []
    for split in ("holdout", "valid"):
        for d in (None, "enzh", "zhen"):
            W = wide("Q", run=1, temperature=0.7, split=split, direction=d)
            Eq, _ = endpoints(W, H, scope=f"{split.upper()} {'两方向' if d is None else d}", label="EXP_Q qwen-plus-2025-12-01 T0.7")
            rows.append(Eq)
    Q = pd.concat(rows)
    write_table(Q[[c for c in COLS if c in Q]], "T43_qwen_endpoints", "跨模型：Qwen（qwen-plus-2025-12-01）上的 P1–P4", src("Q", run=1, temperature=0.7))
    summary["qwen_holdout"] = Q[Q.scope == "HOLDOUT 两方向"][["endpoint", "estimate", "ci95_lo", "ci95_hi", "verdict"]].to_dict("records")

    # ---------------- A-5: WMT segment-level metrics for every scored condition (HOLDOUT, both directions + per direction)
    sets = [("A", 1, 0.7), ("D", 1, 0.7), ("E", 1, 0.0), ("F", 1, 0.0), ("H", 1, 0.7), ("Q", 1, 0.7)]
    rows = []
    for x, run, T in sets:
        d = results(x)
        d = d[(d.run == run) & (d.split == "holdout")]
        if x == "E":
            d = d[~d.item_id.isin(OVERLAP)]
        for (c, dr), g in list(d.groupby(["condition", "direction"])) + [((c, "both"), g) for c, g in d.groupby("condition")]:
            r = metrics(g.score.values, H.loc[g.item_id].values)
            rows.append(dict(experiment=x, run=run, temperature=T, condition=c, direction=dr, **r))
    for metric in ("cometkiwi", "comet22"):
        for dr in ("enzh", "zhen", "both"):
            t = C[(C.split == "holdout") & ((C.direction == dr) | (dr == "both"))][[metric]].dropna()
            l, h = t[metric].values, H.loc[t.index].values
            rows.append(dict(experiment="local", run=1, temperature=np.nan, condition=metric, direction=dr, n=len(t), spearman=stats.spearmanr(l, h)[0],
                             pearson=stats.pearsonr(l, h)[0], kendall_tau_b=stats.kendalltau(l, h)[0], pairwise_acc=__import__("common").pairwise_accuracy(l, h)))
    write_table(pd.DataFrame(rows), "T44_A5_segment_metrics_HOLDOUT", "A-5 段落级指标：Kendall τ_b、成对比较准确率（并列计 0.5）及其他（HOLDOUT）",
                "数据来源：20_补充实验_API/EXP_{A,D,E,F,H,Q}/raw_results.csv（run 1）；LOCAL_EVAL_COMET/comet_scores.csv", "GEMBA 剔除 5 条重合条目。")

    # ---------------- A-6 system-level correlation (systems with >= 5 items, per direction)
    rows = []
    for x, run, T in sets:
        d = results(x)
        d = d[(d.run == run) & d.split.isin(["valid", "holdout"])]
        if x == "E":
            d = d[~d.item_id.isin(OVERLAP)]
        d = d.assign(h=H.loc[d.item_id].values, system=it.loc[d.item_id, "system"].values).dropna(subset=["score"])
        for (c, dr), g in d.groupby(["condition", "direction"]):
            s = g.groupby("system").agg(l=("score", "mean"), h=("h", "mean"), n=("score", "size"))
            s = s[s.n >= 5]
            if len(s) >= 3:
                rows.append(dict(experiment=x, condition=c, direction=dr, n_systems=len(s), pearson=stats.pearsonr(s.l, s.h)[0],
                                 spearman=stats.spearmanr(s.l, s.h)[0], kendall=stats.kendalltau(s.l, s.h)[0]))
    write_table(pd.DataFrame(rows), "T45_A6_system_level", "A-6 系统级相关（VALID+HOLDOUT，每个方向内按 system 平均，条目数 ≥ 5 的系统）",
                "数据来源：20_补充实验_API/EXP_*/raw_results.csv（run 1）")

    # ---------------- A-7 evaluation cost per condition
    rows = []
    for x in EXP_DIRS:
        d = results(x)
        d = d[d.status == "completed"]
        for c, g in d.groupby("condition"):
            rows.append(dict(experiment=x, provider=g.provider.iloc[0], condition=c, calls=len(g), mean_prompt_tokens=g.prompt_tokens.mean(),
                             mean_completion_tokens=g.completion_tokens.mean(), mean_latency_s=g.latency_seconds.mean(),
                             mean_cost_cny=g.cost_cny.mean(), cost_per_1000_evals_cny=1000 * g.cost_cny.mean(),
                             cache_hit_share=(g.prompt_cache_hit_tokens.fillna(0).sum() / g.prompt_tokens.sum())))
    write_table(pd.DataFrame(rows), "T46_A7_evaluation_cost", "A-7 评估成本：每次评估的平均输入/输出 token、耗时、费用（按实际 usage 和调用时段价格）",
                "数据来源：20_补充实验_API/EXP_*/raw_results.csv（cost_cny 含 JSON 修复调用与 GEMBA 截断重试）", floatfmt=".4f")
    dump(summary, "summary_compare.json")
    return summary


if __name__ == "__main__":
    print(main())
