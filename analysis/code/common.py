"""Shared loading, statistics and output helpers for the R1 stage-8 analysis.

Implements FROZEN_ANALYSIS_PLAN_R1.md (locked 2026-11-27T21:27:23Z). Section numbers in
comments refer to that plan. Never prints item text; only aggregates are written.
"""
from __future__ import annotations

import json
import os
import warnings

import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore", category=RuntimeWarning)
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang SC", "Heiti TC", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, ".."))                     # 10_补充分析_无API/R1_ANALYSIS
R1 = os.path.abspath(os.path.join(OUT, "..", ".."))
API = os.path.join(R1, "20_补充实验_API")
ANA = os.path.join(R1, "10_补充分析_无API")
# Public repository layout (added for the GitHub release; the analysis itself is unchanged):
# runs at the repository root, July checkpoints under july_2026/, other inputs under analysis_inputs/,
# human scores from data/human_scores_R1.csv instead of the corpus workbook (which contains WMT22 text).
REPO_LAYOUT = os.path.exists(os.path.join(OUT, "..", "data", "human_scores_R1.csv"))
if REPO_LAYOUT:
    _ROOT = os.path.abspath(os.path.join(OUT, ".."))
    API, ANA, R1 = _ROOT, os.path.join(_ROOT, "analysis_inputs"), os.path.join(_ROOT, "july_2026")
TAB = os.path.join(OUT, "tables")
FIG = os.path.join(OUT, "figures")
os.makedirs(TAB, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

B, SEED = int(os.environ.get("R1_BOOT", 5000)), 42
MID = 0.10                                                          # minimal meaningful difference (M7)
MAIN3 = ["baseline_flat", "matched_length_flat", "four_d_full"]
EXP_DIRS = {"A": "EXP_A_main_ablation", "B": "EXP_B_valid_run3", "C": "EXP_C_dev_calibration", "D": "EXP_D_filler",
            "E": "EXP_E_gemba", "F": "EXP_F_temp0", "G": "EXP_G_wronglabel", "H": "EXP_H_english_prompt", "Q": "EXP_Q_qwen"}

hs_from_p = lambda p, c=10.0: 1 + 4 * (1 - np.minimum(p, c) / c)


# ---------------------------------------------------------------- loading
_items = None


def items() -> pd.DataFrame:
    """1,984 run items with human score, penalty, clusters, duplicate groups (plan section 1)."""
    global _items
    if _items is None:
        il = pd.concat([pd.read_csv(os.path.join(API, "FROZEN_CONFIG_R1", "item_lists", f"ITEMS_{s}.csv")) for s in ("DEV", "VALID", "HOLDOUT")])
        keep = ["item_id", "human_score", "mqm_penalty", "rater_disagreement_sd", "n_raters", "dominant_dim"]
        if REPO_LAYOUT:
            hum = pd.read_csv(os.path.join(API, "data", "human_scores_R1.csv"))[keep].set_index("item_id")
        else:
            c = pd.read_excel(os.path.join(R1, "A_human_score_数据与划分", "7.25eswa__clean_corpus_v2.xlsx"), sheet_name="Corpus_2000")
            h = pd.read_excel(os.path.join(R1, "A_human_score_数据与划分", "7.25eswa__holdout_clean.xlsx"), sheet_name="Holdout_Clean")
            hum = pd.concat([c[keep], h[keep]]).drop_duplicates("item_id").set_index("item_id")
        _items = il.set_index("item_id").join(hum, how="left")
        assert _items.human_score.notna().all() and len(_items) == 1984
    return _items


_res = {}


def results(x: str) -> pd.DataFrame:
    """raw_results.csv of experiment x, one row per (item, condition, run, temperature); last row wins."""
    if x not in _res:
        p = os.path.join(API, EXP_DIRS[x], "raw_results.csv")
        df = pd.read_csv(p, low_memory=False)
        df = df.drop_duplicates(["item_id", "condition", "run", "temperature"], keep="last")
        df["score"] = pd.to_numeric(df.overall_score, errors="coerce")
        if x == "E":
            g = pd.to_numeric(df.gemba_raw_score, errors="coerce")
            df["score"] = np.where(g.notna(), hs_from_p(-g), np.nan)
        df.loc[df.status != "completed", "score"] = np.nan
        _res[x] = df
    return _res[x]


def wide(x, run=1, temperature=None, split=None, direction=None, conditions=None) -> pd.DataFrame:
    """item_id x condition matrix of LLM scores."""
    d = results(x)
    d = d[d.run == run]
    if temperature is not None:
        d = d[np.isclose(d.temperature, temperature)]
    if split is not None:
        d = d[d.split.isin([split] if isinstance(split, str) else split)]
    if direction is not None:
        d = d[d.direction == direction]
    w = d.pivot(index="item_id", columns="condition", values="score")
    if conditions:
        w = w.reindex(columns=conditions)
    return w


def src(*xs, run=None, temperature=None):
    parts = [f"20_补充实验_API/{EXP_DIRS[x]}/raw_results.csv" for x in xs]
    s = "; ".join(parts)
    if run is not None:
        s += f"; run={run}"
    if temperature is not None:
        s += f"; T={temperature}"
    return "数据来源：" + s + "；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）"


# ---------------------------------------------------------------- statistics
def boot(fn, n, seed=SEED, nb=B, groups=None):
    """Percentile bootstrap draws. groups: array of cluster labels -> whole-cluster resampling."""
    rng = np.random.default_rng(seed)
    if groups is None:
        return np.array([fn(rng.integers(0, n, n)) for _ in range(nb)])
    g = pd.Series(np.arange(n)).groupby(np.asarray(groups)).indices
    keys = list(g)
    idx = [g[k] for k in keys]
    out = []
    for _ in range(nb):
        pick = rng.integers(0, len(keys), len(keys))
        out.append(fn(np.concatenate([idx[i] for i in pick])))
    return np.array(out)


def boot_p(vals):
    return float(min(1.0, 2 * min((vals <= 0).mean(), (vals >= 0).mean())))


def holm(ps):
    ps = np.asarray(ps, float)
    o = np.argsort(ps)
    adj = np.empty_like(ps)
    run = 0.0
    for k, i in enumerate(o):
        run = max(run, (len(ps) - k) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def metrics(llm, hum):
    llm, hum = np.asarray(llm, float), np.asarray(hum, float)
    m = ~(np.isnan(llm) | np.isnan(hum))
    l, h = llm[m], hum[m]
    e = l - h
    out = dict(n=int(m.sum()), bias=e.mean(), mae=np.abs(e).mean(), rmse=np.sqrt((e ** 2).mean()))
    if len(l) > 2 and np.std(l) > 0:
        out.update(spearman=stats.spearmanr(l, h)[0], pearson=stats.pearsonr(l, h)[0], kendall_tau_b=stats.kendalltau(l, h, variant="b")[0],
                   pairwise_acc=pairwise_accuracy(l, h))
    else:
        out.update(spearman=np.nan, pearson=np.nan, kendall_tau_b=np.nan, pairwise_acc=np.nan)
    return out


def pairwise_accuracy(l, h):
    """A-5: over item pairs with different human scores, share where LLM orders them the same way; LLM ties = 0.5."""
    l, h = np.asarray(l, float), np.asarray(h, float)
    dh = np.sign(h[:, None] - h[None, :])
    dl = np.sign(l[:, None] - l[None, :])
    iu = np.triu_indices(len(h), 1)
    dh, dl = dh[iu], dl[iu]
    k = dh != 0
    return float(((dh[k] == dl[k]) + 0.5 * (dl[k] == 0)).mean())


def metrics_ci(llm, hum, keys=("bias", "mae", "rmse", "spearman")):
    llm, hum = np.asarray(llm, float), np.asarray(hum, float)
    m = ~(np.isnan(llm) | np.isnan(hum))
    l, h = llm[m], hum[m]
    base = metrics(l, h)
    fns = {"bias": lambda i: (l[i] - h[i]).mean(), "mae": lambda i: np.abs(l[i] - h[i]).mean(),
           "rmse": lambda i: np.sqrt(((l[i] - h[i]) ** 2).mean()), "spearman": lambda i: stats.spearmanr(l[i], h[i])[0],
           "pearson": lambda i: stats.pearsonr(l[i], h[i])[0]}
    for k in keys:
        v = boot(fns[k], len(l))
        base[f"{k}_lo"], base[f"{k}_hi"] = np.nanpercentile(v, [2.5, 97.5])
    return base


def paired(e4, ec, groups=None, label="", mid=MID):
    """Paired comparison of errors e4 (four_d or target) vs ec (comparator). Negative = target better.
    Returns rows for dabsbias, dbias (signed), dmae with bootstrap CI, p, TOST (+-mid and +-0.05), Wilcoxon, dz."""
    e4, ec = np.asarray(e4, float), np.asarray(ec, float)
    n = len(e4)
    fns = {"dabsbias": lambda i: abs(e4[i].mean()) - abs(ec[i].mean()),
           "dbias": lambda i: (e4[i] - ec[i]).mean(),
           "dmae": lambda i: np.abs(e4[i]).mean() - np.abs(ec[i]).mean()}
    rows = []
    for k, f in fns.items():
        v = boot(f, n, groups=groups)
        r = dict(comparison=label, stat=k, n=n, estimate=f(np.arange(n)), ci95_lo=np.percentile(v, 2.5), ci95_hi=np.percentile(v, 97.5),
                 ci90_lo=np.percentile(v, 5), ci90_hi=np.percentile(v, 95), boot_p=boot_p(v))
        r["equiv_0.10"] = bool(r["ci90_lo"] > -mid and r["ci90_hi"] < mid)
        r["equiv_0.05"] = bool(r["ci90_lo"] > -0.05 and r["ci90_hi"] < 0.05)
        if k in ("dmae", "dbias") and groups is None:
            d = (np.abs(e4) - np.abs(ec)) if k == "dmae" else (e4 - ec)
            r["wilcoxon_p"] = float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
            r["cohens_dz"] = float(d.mean() / d.std(ddof=1)) if d.std(ddof=1) > 0 else np.nan
        rows.append(r)
    return rows


def verdict(row, p_col="p_holm"):
    """plan 2.1: better / worse / equivalent / undetermined."""
    if row[p_col] < 0.05 and row["ci95_hi"] < 0:
        return "更好"
    if row[p_col] < 0.05 and row["ci95_lo"] > 0:
        return "更差"
    if row["equiv_0.10"]:
        return "等效"
    return "无法判断"


# ---------------------------------------------------------------- output
def write_table(df: pd.DataFrame, name: str, title: str, source: str, note: str = "", floatfmt=".3f"):
    p = os.path.join(TAB, name)
    df.to_csv(p + ".csv", index=False)
    with open(p + ".md", "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{source}\n\n")
        if note:
            f.write(note + "\n\n")
        f.write(df.to_markdown(index=False, floatfmt=floatfmt) + "\n")
    return p


def save_fig(fig, name, source):
    import matplotlib.pyplot as plt
    fig.text(0.01, 0.005, source[:180], fontsize=5, color="#666")
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=300, bbox_inches="tight")
    fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)
    with open(os.path.join(FIG, name + ".source.txt"), "w", encoding="utf-8") as f:
        f.write(source + "\n")


def dump(obj, name):
    json.dump(obj, open(os.path.join(OUT, name), "w"), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
