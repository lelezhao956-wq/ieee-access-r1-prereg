"""PRE_DRAFT_FIXES A: T65 (exclude 39 ZH->EN items whose WMT22 candidate carries QC rows), T66 (post-stratification
to the WMT22 candidate population by direction x quality band), T67 (items whose 'system' is a human reference).
Experiment A run 1, T0.7 (primary data). No API calls; aggregates and item IDs only."""
from __future__ import annotations

import csv
import os

import numpy as np
import pandas as pd

from an_primary import COLS, endpoints
from common import B, MAIN3, MID, OUT, R1, SEED, boot, boot_p, holm, items, metrics_ci, src, verdict, wide, write_table

TAB = os.path.join(OUT, "tables")
SRC = src("A", run=1, temperature=0.7)
# WMT22 MQM pool, non-QC candidates per direction x quality band (analysis/verify/v1_corpus_vs_pool_output.json, key
# pool_band_counts_nonqc; google/wmt-mqm-human-evaluation@29acd69; bands by mqm_penalty: 0 / (0,2] / (2,6] / (6,15] / >15).
# EN->ZH counts corrected 2026-11-29: the EN->ZH TSV spells the category "non_translation" (underscore), which the
# first version of v1_corpus_vs_pool.py did not weight as 25.
POOL = {("enzh", "perfect"): 2777, ("enzh", "low"): 14688, ("enzh", "medium"): 6930, ("enzh", "high"): 2001, ("enzh", "severe"): 85,
        ("zhen", "perfect"): 13967, ("zhen", "low"): 5179, ("zhen", "medium"): 5782, ("zhen", "high"): 3091, ("zhen", "severe"): 1005}
REF_SYSTEMS = {"refB", "refA.en", "refB.en"}


def bands():
    p = os.path.join(OUT, "..", "data", "human_scores_R1.csv")
    if os.path.exists(p):
        return pd.read_csv(p).set_index("item_id").quality_band
    c = pd.read_excel(os.path.join(R1, "A_human_score_数据与划分", "7.25eswa__clean_corpus_v2.xlsx"), sheet_name="Corpus_2000")
    return c.set_index("item_id").quality_band


def qc_items():
    """ZH->EN corpus items whose WMT22 candidate has HOTW-test / Found / Missed rows; cached as an ID list."""
    cache = os.path.join(TAB, "T65_qc_item_ids.csv")
    raw = os.path.join(R1, "20_补充实验_API", "third_party", "wmt22_mqm_29acd69", "mqm_generalMT2022_zhen.tsv")
    if os.path.exists(raw):
        z = pd.read_csv(raw, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
        z["qc"] = z.severity.str.lower().eq("hotw-test") | z.category.str.lower().isin(["found", "missed"])
        q = z.groupby(["doc", "seg_id", "system"]).qc.any()
        q = set(q[q].index)
        it = items()
        ids = [i for i, r in it[it.direction == "zhen"].iterrows() if (str(r.document_id), str(r.segment_id), r.system) in q]
        pd.DataFrame({"item_id": sorted(ids)}).assign(split=lambda d: it.loc[d.item_id, "split"].values).to_csv(cache, index=False)
    return pd.read_csv(cache)


def main_metrics(W, H, scope):
    rows = []
    for c in MAIN3:
        s = W[c].dropna()
        r = metrics_ci(s.values, H.loc[s.index].values, keys=("bias", "mae", "spearman"))
        rows.append(dict(scope=scope, condition=c, **{k: r[k] for k in ("n", "bias", "bias_lo", "bias_hi", "mae", "mae_lo", "mae_hi", "rmse", "spearman")}))
    return rows


def weighted_endpoints(W, H, w, scope):
    """P1-P4 with fixed item weights (post-stratification); percentile bootstrap over items, bootstrap p, Holm over 4."""
    rows = []
    for cmp in ("baseline_flat", "matched_length_flat"):
        m = W[["four_d_full", cmp]].join(H.rename("h")).join(w.rename("w")).dropna()
        e4, ec, ww = (m.four_d_full - m.h).values, (m[cmp] - m.h).values, m.w.values
        wm = lambda x, i: np.sum(ww[i] * x[i]) / np.sum(ww[i])
        fns = {"dabsbias": lambda i: abs(wm(e4, i)) - abs(wm(ec, i)), "dmae": lambda i: wm(np.abs(e4), i) - wm(np.abs(ec), i)}
        for stat, f in fns.items():
            v = boot(f, len(m))
            ep = {("baseline_flat", "dabsbias"): "P1", ("baseline_flat", "dmae"): "P2",
                  ("matched_length_flat", "dabsbias"): "P3", ("matched_length_flat", "dmae"): "P4"}[(cmp, stat)]
            idx = np.arange(len(m))
            r = dict(scope=scope, scores="EXP_A run1 T0.7，事后分层加权", endpoint=ep, comparison=f"four_d_full vs {cmp}", stat=stat, n=len(m),
                     estimate=f(idx), ci95_lo=np.percentile(v, 2.5), ci95_hi=np.percentile(v, 97.5), ci90_lo=np.percentile(v, 5),
                     ci90_hi=np.percentile(v, 95), p_raw=boot_p(v), bias_target=wm(e4, idx), bias_cmp=wm(ec, idx),
                     mae_target=wm(np.abs(e4), idx), mae_cmp=wm(np.abs(ec), idx))
            r["equiv_0.10"] = bool(r["ci90_lo"] > -MID and r["ci90_hi"] < MID)
            r["equiv_0.05"] = bool(r["ci90_lo"] > -0.05 and r["ci90_hi"] < 0.05)
            rows.append(r)
    E = pd.DataFrame(rows).sort_values("endpoint")
    E["p_holm"] = holm(E.p_raw.values)
    E["verdict"] = E.apply(verdict, axis=1)
    return E


def main():
    it = items()
    H = it.human_score
    out = {}

    # ---------------- T65: drop 39 QC candidates
    q = qc_items()
    ids = set(q.item_id)
    rows, mrows = [], []
    for split in ("holdout", "valid"):
        W = wide("A", run=1, temperature=0.7, split=split)
        nq = sum(i in W.index for i in ids)
        for lab, Wx in (("全部条目", W), (f"剔除 QC 候选（{nq} 条）", W.drop(index=[i for i in ids if i in W.index]))):
            for dlab, d in (("两方向", None), ("ZH→EN", "zhen")):
                Wd = Wx if d is None else Wx[it.loc[Wx.index, "direction"] == d]
                sc = f"{split.upper()} {dlab}；{lab}"
                E, _ = endpoints(Wd, H, scope=sc, label="EXP_A run1 T0.7")
                rows.append(E)
                mrows += main_metrics(Wd, H, sc)
    T = pd.concat(rows)
    write_table(T[[c for c in COLS if c in T]], "T65_QC_candidates_excluded_endpoints",
                "T65：剔除 39 条带 WMT22 质量控制行（HOTW-test / Found / Missed）的 ZH→EN 候选后的 P1–P4", SRC,
                f"QC 条目清单（只有 ID）：T65_qc_item_ids.csv，共 {len(ids)} 条，其中 HOLDOUT {int((q.split == 'holdout').sum())}、VALID {int((q.split == 'valid').sum())}、"
                f"DEV {int((q.split == 'dev').sum())}（DEV 不参与本表）。来源：google/wmt-mqm-human-evaluation@29acd69 的 zhen TSV，按 (doc, seg_id, system) 匹配。"
                "统计方法同 T01（配对 bootstrap 5,000 次、种子 42；Holm 在每个 scope 的 P1–P4 内）。")
    write_table(pd.DataFrame(mrows), "T65b_QC_candidates_excluded_metrics", "T65b：剔除 QC 候选前后三个主条件的偏差、MAE、RMSE、Spearman", SRC)
    out["T65_n_qc"] = len(ids)

    # ---------------- T66: post-stratification to the WMT22 pool (direction x band), HOLDOUT
    b = bands()
    W = wide("A", run=1, temperature=0.7, split="holdout")
    cell = pd.Series([(it.loc[i, "direction"], b.loc[i]) for i in W.index], index=W.index)
    n_s = cell.value_counts()
    Npool = sum(POOL.values())
    wt_rows, wser = [], {}
    for scheme in ("A 方向×质量档（总体比例，方向也按总体）", "B 方向内按质量档（两方向各占样本比例）"):
        w = {}
        for (d, bd), n in n_s.items():
            if scheme.startswith("A"):
                w[(d, bd)] = (POOL[(d, bd)] / Npool) / (n / len(W))
            else:
                Nd = sum(v for (dd, _), v in POOL.items() if dd == d)
                nd = sum(v for (dd, _), v in n_s.items() if dd == d)
                w[(d, bd)] = (POOL[(d, bd)] / Nd) / (n / nd)
        for (d, bd), n in sorted(n_s.items()):
            wt_rows.append(dict(scheme=scheme, direction=d, quality_band=bd, pool_candidates=POOL[(d, bd)], holdout_items=int(n),
                                pool_share=POOL[(d, bd)] / Npool, sample_share=n / len(W), weight=w[(d, bd)]))
        wser[scheme] = pd.Series([w[c] for c in cell], index=W.index)
    write_table(pd.DataFrame(wt_rows), "T66a_poststrat_weights", "T66a：事后分层的权重表（HOLDOUT，1,184 条）",
                "总体：WMT22 MQM 全部非 QC 候选（EN→ZH 26,481，ZH→EN 29,024；analysis/verify/v1_corpus_vs_pool_output.json 中的 pool_band_counts_nonqc，由 analysis/verify/v1_corpus_vs_pool.py 生成）；样本：HOLDOUT 条目",
                "权重 = 总体中该格占比 ÷ 样本中该格占比。方案 A 同时把方向比例调到总体（EN→ZH 47.7% / ZH→EN 52.3%）；方案 B 只在每个方向内按质量档调整。", floatfmt=".4f")
    mrows, erows = [], []
    for scheme, w in [("未加权", pd.Series(1.0, index=W.index))] + list(wser.items()):
        for c in MAIN3:
            m = W[[c]].join(H.rename("h")).join(w.rename("w")).dropna()
            e, ww = (m[c] - m.h).values, m.w.values
            wm = lambda x, i: np.sum(ww[i] * x[i]) / np.sum(ww[i])
            vb, vm = boot(lambda i: wm(e, i), len(m)), boot(lambda i: wm(np.abs(e), i), len(m))
            mrows.append(dict(scheme=scheme, condition=c, n=len(m), n_eff=ww.sum() ** 2 / (ww ** 2).sum(), bias=wm(e, np.arange(len(m))),
                              bias_lo=np.percentile(vb, 2.5), bias_hi=np.percentile(vb, 97.5), mae=wm(np.abs(e), np.arange(len(m))),
                              mae_lo=np.percentile(vm, 2.5), mae_hi=np.percentile(vm, 97.5)))
        erows.append(weighted_endpoints(W, H, w, scope=f"HOLDOUT 两方向；{scheme}"))
    write_table(pd.DataFrame(mrows), "T66b_poststrat_metrics", "T66b：按总体比例加权后三个主条件的偏差、MAE（HOLDOUT）", SRC,
                "加权均值；95% CI 为按条目重抽样的百分位 bootstrap（权重固定，5,000 次、种子 42）。n_eff = (Σw)²/Σw²（Kish 有效样本量）。")
    E = pd.concat(erows)
    write_table(E[[c for c in COLS if c in E]], "T66_poststrat_endpoints", "T66：按总体比例事后分层加权后的 P1–P4（HOLDOUT）", SRC,
                "未加权一行用同一加权代码（权重全为 1）计算，p 为 bootstrap p（不用 Wilcoxon），所以 P2、P4 的 p 可能与 T01 略有不同；判定规则同 T01。")
    out["T66"] = E[["scope", "endpoint", "estimate", "verdict"]].astype(str).values.tolist()

    # ---------------- T67: human-reference "systems"
    mrows, erows = [], []
    for split in ("holdout", "valid"):
        W = wide("A", run=1, temperature=0.7, split=split)
        isref = it.loc[W.index, "system"].isin(REF_SYSTEMS)
        for sysname in sorted(REF_SYSTEMS):
            sub = W[it.loc[W.index, "system"] == sysname]
            if len(sub):
                for r in main_metrics(sub, H, f"{split.upper()} 仅 {sysname}"):
                    r["mean_human_score"] = H.loc[sub.index].mean()
                    mrows.append(r)
        for lab, sub in (("仅人工参考译文（合计）", W[isref]), ("仅 MT 系统", W[~isref])):
            for r in main_metrics(sub, H, f"{split.upper()} {lab}"):
                r["mean_human_score"] = H.loc[sub.index].mean()
                mrows.append(r)
        for lab, sub in (("全部条目", W), (f"剔除人工参考译文（{int(isref.sum())} 条）", W[~isref])):
            E, _ = endpoints(sub, H, scope=f"{split.upper()} 两方向；{lab}", label="EXP_A run1 T0.7")
            erows.append(E)
    write_table(pd.DataFrame(mrows), "T67a_reference_systems_metrics", "T67a：系统为人工参考译文（EN→ZH refB；ZH→EN refA、refB）的条目：三个主条件的偏差、MAE", SRC)
    E = pd.concat(erows)
    write_table(E[[c for c in COLS if c in E]], "T67_reference_systems_excluded_endpoints", "T67：剔除人工参考译文条目后的 P1–P4", SRC)
    return out


if __name__ == "__main__":
    print(main())
