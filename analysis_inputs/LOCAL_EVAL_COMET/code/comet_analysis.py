"""L1 (CometKiwi) / L2 (COMET-22) vs human_score, per FROZEN_ANALYSIS_PLAN_R1 section 8.
Correlations (Pearson, Spearman; bootstrap 95% CI, 5,000, seed 42) by direction x split; linear map to 1-5 fitted on DEV
(human ~ a + b*metric, OLS, clipped to [1,5]) then bias / MAE on VALID and HOLDOUT (holdout_clean 1,184 ids).
COMET-22: primary = strict reference match; sensitivity = + punctuation-insensitive matches; ref==candidate items excluded."""
import json, sys
import numpy as np, pandas as pd
from scipy import stats
R1 = sys.argv[1]
O = f"{R1}/10_补充分析_无API/LOCAL_EVAL_COMET/"
NOTE = ("source: LOCAL_EVAL_COMET/comet_scores.csv (scripts code/comet_score.py, code/comet_analysis.py); "
        "human_score from clean_corpus_v2.xlsx; ids FROZEN_CONFIG_R1/item_lists; run: local, no API")
B, SEED = 5000, 42
def ci(f, n):
    rng = np.random.default_rng(SEED)
    v = [f(rng.integers(0, n, n)) for _ in range(B)]
    return np.nanpercentile(v, [2.5, 97.5])
def main():
    s = pd.read_csv(O + "comet_scores.csv")
    L = f"{R1}/20_补充实验_API/FROZEN_CONFIG_R1/item_lists/"
    hold = set(pd.read_csv(L + "ITEMS_HOLDOUT.csv").item_id)
    s = s[(s.split != "holdout") | s.item_id.isin(hold)]
    gemba_x = set(pd.read_csv(L + "GEMBA_FEWSHOT_OVERLAP_EXCLUDE.csv").item_id)
    rows, cal = [], []
    for metric, sets in (("cometkiwi", {"all": s}),
                         ("comet22", {"strict": s[s.ref_match_level.isin(["corpus", "strict_whitespace"]) & ~s.ref_equals_candidate],
                                      "strict+punct_insensitive": s[s.ref_match_level.isin(["corpus", "strict_whitespace", "punct_insensitive"]) & ~s.ref_equals_candidate]})):
        for setname, d in sets.items():
            d = d[d[metric].notna()]
            for dirn in ("enzh", "zhen"):
                dd = d[d.direction == dirn]
                dev = dd[dd.split == "dev"]
                b, a = np.polyfit(dev[metric], dev.human_score, 1)
                for sp in ("dev", "valid", "holdout"):
                    x = dd[dd.split == sp]
                    if len(x) < 10: continue
                    m, h = x[metric].values, x.human_score.values
                    pred = np.clip(a + b * m, 1, 5)
                    n = len(x)
                    r = {"metric": metric, "item_set": setname, "direction": dirn, "split": sp, "n": n,
                         "pearson": stats.pearsonr(m, h)[0], "spearman": stats.spearmanr(m, h)[0]}
                    r["pearson_ci_lo"], r["pearson_ci_hi"] = ci(lambda i: stats.pearsonr(m[i], h[i])[0], n)
                    r["spearman_ci_lo"], r["spearman_ci_hi"] = ci(lambda i: stats.spearmanr(m[i], h[i])[0], n)
                    r["dev_map_a"], r["dev_map_b"] = a, b
                    r["bias_mapped"], r["mae_mapped"] = float(np.mean(pred - h)), float(np.mean(np.abs(pred - h)))
                    r["mae_ci_lo"], r["mae_ci_hi"] = ci(lambda i: np.mean(np.abs(pred[i] - h[i])), n)
                    rows.append(r)
    R = pd.DataFrame(rows)
    R.to_csv(O + "L1_L2_comet_vs_human.csv", index=False)
    with open(O + "L1_L2_comet_vs_human.md", "w", encoding="utf-8") as f:
        f.write("# L1 CometKiwi / L2 COMET-22 vs human_score\n\n" + NOTE + ". Linear map to 1–5 fitted per direction on DEV, clipped to [1,5]. "
                "GEMBA few-shot overlap items are not removed here (they only apply to GEMBA comparisons).\n\n")
        f.write(R[["metric", "item_set", "direction", "split", "n", "pearson", "spearman", "spearman_ci_lo", "spearman_ci_hi", "bias_mapped", "mae_mapped"]]
                .to_markdown(index=False, floatfmt=".3f") + "\n")
    print(R[["metric", "item_set", "direction", "split", "n", "pearson", "spearman", "bias_mapped", "mae_mapped"]].round(3).to_string())
main()
