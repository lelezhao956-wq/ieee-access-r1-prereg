"""ADDENDUM_1 item 1, step 4: A-1 (EN->ZH inter-rater agreement, 1-5 scale) and N2 (rater-aggregation sensitivity).
Inputs: per_rater_penalty_matched.csv + match_table.csv (from a1_match_reproduce.py), corpus xlsx, July holdout_run.csv.
N2 endpoints here use the JULY deepseek-chat HOLDOUT scores (provisional, labelled as such); the same function
`endpoints(df_scores, human_col)` is applied to R1 EXP_A run 1 once the full run exists.
Bootstrap: paired percentile, 5,000 draws, seed 42 (FROZEN_ANALYSIS_PLAN 2.1)."""
import itertools, json, sys
import numpy as np, pandas as pd
from scipy import stats

R1 = sys.argv[1]
O = f"{R1}/10_补充分析_无API/ADDENDUM1_A1_N2/"
B, SEED = 5000, 42
SRC_NOTE = "source: WMT22 MQM google/wmt-mqm-human-evaluation@29acd69 (per-rater) matched to clean_corpus_v2.xlsx; script code/a1_n2_analysis.py"

hs = lambda p: 1 + 4 * (1 - np.minimum(p, 10) / 10)

def boot_ci(fn, n, alpha=0.05, seed=SEED):
    rng = np.random.default_rng(seed)
    vals = np.array([fn(rng.integers(0, n, n)) for _ in range(B)])
    return np.nanpercentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)]), vals

def agree(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    pe = stats.pearsonr(x, y)[0]; sp = stats.spearmanr(x, y)[0]; mae = np.mean(np.abs(x - y))
    return pe, sp, mae

def agree_row(label, x, y, scope):
    n = len(x)
    pe, sp, mae = agree(x, y)
    out = {"scope": scope, "comparison": label, "n": n, "pearson": pe, "spearman": sp, "mae": mae}
    for k, f in (("pearson", lambda i: stats.pearsonr(x[i], y[i])[0]), ("spearman", lambda i: stats.spearmanr(x[i], y[i])[0]),
                 ("mae", lambda i: np.mean(np.abs(x[i] - y[i])))):
        ci, _ = boot_ci(f, n)
        out[f"{k}_ci_lo"], out[f"{k}_ci_hi"] = ci
    return out

def a1(pr, mt):
    e = pr[pr.direction == "enzh"].copy()
    e["h"] = hs(e.pen)
    e = e.sort_values(["item_id", "rater"])
    e["slot"] = e.groupby("item_id").cumcount().map({0: "A", 1: "B", 2: "C"})
    W = e.pivot(index="item_id", columns="slot", values="h")
    P = e.pivot(index="item_id", columns="slot", values="pen")
    ids = e.pivot(index="item_id", columns="slot", values="rater")
    split = mt.set_index("item_id").split
    hold_clean = set(pd.read_csv(f"{R1}/20_补充实验_API/FROZEN_CONFIG_R1/item_lists/ITEMS_HOLDOUT.csv").item_id)
    scopes = {"EN->ZH all 1000": W.index,
              "EN->ZH HOLDOUT (586)": W.index[W.index.isin(hold_clean)],
              "EN->ZH VALID (200)": W.index[split.reindex(W.index).values == "valid"],
              "EN->ZH DEV (200)": W.index[split.reindex(W.index).values == "dev"]}
    rows, ident = [], []
    for sc, ix in scopes.items():
        w, p = W.loc[ix], P.loc[ix]
        for a, b in itertools.combinations("ABC", 2):
            rows.append(agree_row(f"rater slot {a} vs {b}", w[a].values, w[b].values, sc))
        # leave-one-out: each rater vs consensus of the other two (penalty mean, then 1-5) -- the human analogue of LLM vs corpus score
        xs, ys = [], []
        for a in "ABC":
            o = [s for s in "ABC" if s != a]
            xs.append(w[a].values); ys.append(hs(p[o].mean(axis=1)).values)
        rows.append(agree_row("each rater vs mean of other two (stacked 3x)", np.concatenate(xs), np.concatenate(ys), sc))
        # descriptive: mean of the 3 slot pairs
        sub = [r for r in rows if r["scope"] == sc and r["comparison"].startswith("rater slot")]
        rows.append({"scope": sc, "comparison": "average of the 3 slot pairs", "n": len(ix),
                     **{k: float(np.mean([r[k] for r in sub])) for k in ("pearson", "spearman", "mae")}})
    # identity pairs (6 raters rotate; pairs with >= 30 shared items)
    L = e[["item_id", "rater", "h"]]
    for r1, r2 in itertools.combinations(sorted(e.rater.unique()), 2):
        m = L[L.rater == r1].merge(L[L.rater == r2], on="item_id")
        if len(m) >= 30:
            pe, sp, mae = agree(m.h_x, m.h_y)
            ident.append({"rater_pair": f"{r1}-{r2}", "n_shared_items": len(m), "pearson": pe, "spearman": sp, "mae": mae})
    meta = {"n_items": int(W.shape[0]), "n_distinct_raters": int(e.rater.nunique()),
            "slot_definition": "within each item the 3 raters are ordered by rater_id and labelled A/B/C; identities rotate across items",
            "exact_agreement_all3_same_score": float((W.nunique(axis=1) == 1).mean()),
            "share_items_any_rater_at_floor_1.0": float((W == 1.0).any(axis=1).mean())}
    return pd.DataFrame(rows), pd.DataFrame(ident), meta, P

def variants(P, mt):
    """Human-score variants per item. ZH->EN has one rater: all variants equal the corpus score."""
    v = mt[["item_id", "direction", "split", "human_score", "mqm_penalty"]].set_index("item_id").copy()
    v["hs_mean_penalty__corpus"] = hs(v.mqm_penalty)          # corpus definition (mean penalty, then cap + map)
    v["hs_recomputed_mean_penalty"] = v["hs_mean_penalty__corpus"]
    v["hs_median_penalty"] = v["hs_mean_penalty__corpus"]
    v["hs_mean_of_rater_scores"] = v["hs_mean_penalty__corpus"]
    v["hs_median_of_rater_scores"] = v["hs_mean_penalty__corpus"]
    ix = P.index
    v.loc[ix, "hs_recomputed_mean_penalty"] = hs(P.mean(axis=1))
    v.loc[ix, "hs_median_penalty"] = hs(P.median(axis=1))
    v.loc[ix, "hs_mean_of_rater_scores"] = hs(P).mean(axis=1)            # cap each rater at 10 before averaging
    v.loc[ix, "hs_median_of_rater_scores"] = hs(P).median(axis=1)        # = hs_median_penalty (monotone map); kept as check
    return v

VARS = ["hs_mean_penalty__corpus", "hs_median_penalty", "hs_mean_of_rater_scores"]

def endpoints(scores, human, label, scope):
    """P1-P4 on paired items. scores: item_id x condition (overall_score). human: Series item_id -> human score."""
    rows = []
    d = scores.join(human.rename("h"), how="inner")
    for cmp, tag in (("baseline_flat", "P1/P2"), ("matched_length_flat", "P3/P4")):
        m = d[["four_d_full", cmp, "h"]].dropna()
        e4, ec = (m.four_d_full - m.h).values, (m[cmp] - m.h).values
        n = len(m)
        stat = {"dabsbias": lambda i: abs(e4[i].mean()) - abs(ec[i].mean()),
                "dmae": lambda i: np.abs(e4[i]).mean() - np.abs(ec[i]).mean()}
        for k, f in stat.items():
            ci95, vals = boot_ci(f, n)
            ci90 = np.percentile(vals, [5, 95])
            p = 2 * min((vals <= 0).mean(), (vals >= 0).mean())
            ep = ("P1" if cmp == "baseline_flat" else "P3") if k == "dabsbias" else ("P2" if cmp == "baseline_flat" else "P4")
            rows.append({"scores": label, "scope": scope, "endpoint": ep, "comparison": f"four_d_full vs {cmp}", "stat": k,
                         "n": n, "estimate": f(np.arange(n)), "ci95_lo": ci95[0], "ci95_hi": ci95[1], "ci90_lo": ci90[0], "ci90_hi": ci90[1],
                         "boot_p": min(1.0, p), "equiv_0.10": bool(ci90[0] > -0.10 and ci90[1] < 0.10),
                         "bias_4d": e4.mean(), "bias_cmp": ec.mean(), "mae_4d": np.abs(e4).mean(), "mae_cmp": np.abs(ec).mean()})
    return rows

def to_md(df, path, title, note):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{note}\n\n")
        f.write(df.to_markdown(index=False, floatfmt=".3f"))
        f.write("\n")

def main():
    pr = pd.read_csv(O + "per_rater_penalty_matched.csv")
    mt = pd.read_csv(O + "match_table.csv")
    A, I, meta, P = a1(pr, mt)
    A.to_csv(O + "A1_interrater_agreement.csv", index=False); I.to_csv(O + "A1_rater_identity_pairs.csv", index=False)
    to_md(A, O + "A1_interrater_agreement.md", "A-1 EN→ZH inter-rater agreement (1–5 scale)",
          SRC_NOTE + ". 95% CI: percentile bootstrap over items, 5,000 draws, seed 42. " + json.dumps(meta, ensure_ascii=False))
    to_md(I, O + "A1_rater_identity_pairs.md", "A-1 by rater identity pair (pairs sharing ≥30 items)", SRC_NOTE)
    V = variants(P, mt)
    V.reset_index().to_csv(O + "N2_human_score_variants.csv", index=False)
    en = V[V.direction == "enzh"]
    vdiff = {c: {"n_items_changed_vs_corpus(>0.005)": int((np.abs(en[c] - en.hs_mean_penalty__corpus) > 0.005).sum()),
                 "mean_abs_change": float(np.abs(en[c] - en.hs_mean_penalty__corpus).mean()),
                 "spearman_with_corpus": float(stats.spearmanr(en[c], en.hs_mean_penalty__corpus)[0])} for c in VARS[1:]}
    vdiff["recomputed_mean_penalty_max_abs_diff_vs_corpus_human_score"] = float(np.abs(en.hs_recomputed_mean_penalty - en.human_score).max())
    vdiff["median_of_rater_scores_equals_median_penalty"] = bool(np.allclose(en.hs_median_of_rater_scores, en.hs_median_penalty))
    # provisional endpoints on July deepseek-chat HOLDOUT scores
    h = pd.read_csv(f"{R1}/B_逐条分数与校准/7.25eswa__holdout_run.csv")
    S = h.pivot(index="item_id", columns="condition", values="overall_score")
    hold = V[V.index.isin(S.index)]
    rows = []
    for var in VARS:
        for scope, ix in (("HOLDOUT both directions", hold.index), ("HOLDOUT EN->ZH", hold.index[hold.direction == "enzh"])):
            rows += endpoints(S.loc[S.index.isin(ix)], hold.loc[ix, var], f"JULY deepseek-chat (provisional) | human={var}", scope)
    E = pd.DataFrame(rows)
    E.to_csv(O + "N2_endpoints_JULY_provisional.csv", index=False)
    to_md(E[["scores", "scope", "endpoint", "n", "estimate", "ci95_lo", "ci95_hi", "boot_p", "equiv_0.10", "mae_4d", "mae_cmp", "bias_4d", "bias_cmp"]],
          O + "N2_endpoints_JULY_provisional.md", "N2 rater-aggregation sensitivity of P1–P4 — PROVISIONAL (July deepseek-chat HOLDOUT scores)",
          SRC_NOTE + "; LLM scores: B_逐条分数与校准/7.25eswa__holdout_run.csv (July run, deepseek-chat, retired model). "
          "Re-run on R1 EXP_A run 1 after the full run. ZH→EN is single-rater, so only EN→ZH human scores change.")
    # July reproduction check (corpus variant must reproduce known July HOLDOUT four_d_full bias 0.3194 / MAE 1.0698, n=1181)
    chk = S.join(V.hs_mean_penalty__corpus.rename("h"), how="inner")[["four_d_full", "h"]].dropna()
    meta2 = {"A1_meta": meta, "N2_variant_change": vdiff,
             "july_repro_check": {"n": len(chk), "bias": float((chk.four_d_full - chk.h).mean()), "mae": float((chk.four_d_full - chk.h).abs().mean()),
                                  "expected": {"n": 1181, "bias": 0.3194, "mae": 1.0698}}}
    json.dump(meta2, open(O + "A1_N2_summary.json", "w"), indent=1, ensure_ascii=False, default=float)
    print(json.dumps(meta2, indent=1, default=float))

main()
