"""MANUSCRIPT_PREP_VERIFY item 1: compare the 2,000-item corpus with the full WMT22 MQM candidate pool.
Read-only. Prints aggregate counts only (no source/candidate/reference text).

The non-QC pool counts by direction x quality band (pool_band_counts_nonqc) are the population used for the
post-stratification in analysis tables T66a/T66/T66b.

Usage
  local study folder:     python v1_corpus_vs_pool.py <R1 folder>
  public repository root: python analysis/verify/v1_corpus_vs_pool.py . <MQM_DIR>
      MQM_DIR holds mqm_generalMT2022_enzh.tsv and mqm_generalMT2022_zhen.tsv from
      google/wmt-mqm-human-evaluation@29acd6999aaea3586378c9dcb58d8cc4820cede3 (generalMT2022/{enzh,zhen}/);
      the corpus keys come from FROZEN_CONFIG_R1/item_lists/ITEMS_*.csv and data/human_scores_R1.csv.
"""
import csv, json, os, sys
import numpy as np, pandas as pd
from scipy import stats

R1 = sys.argv[1]
REPO_LAYOUT = os.path.exists(os.path.join(R1, "data", "human_scores_R1.csv"))
RAW = os.path.join(sys.argv[2], "") if REPO_LAYOUT else f"{R1}/20_补充实验_API/third_party/wmt22_mqm_29acd69/"

def w(cat, sev):
    if sev == "no-error" or cat == "no-error": return 0.0
    if sev == "hotw-test" or cat in ("found", "missed"): return np.nan
    if cat.startswith(("non-translation", "non_translation")): return 25.0  # EN→ZH TSV spells it with an underscore
    if sev == "major": return 5.0
    if sev == "minor": return 0.1 if cat == "fluency/punctuation" else 1.0
    return 0.0

def pool():
    e = pd.read_csv(RAW + "mqm_generalMT2022_enzh.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    e = e.rename(columns={"document_id": "doc", "doc_segment_id": "seg", "system_id": "system", "rater_id": "rater"}); e["direction"] = "enzh"
    z = pd.read_csv(RAW + "mqm_generalMT2022_zhen.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    z = z.rename(columns={"seg_id": "seg"}); z["direction"] = "zhen"
    r = pd.concat([e[["direction", "doc", "seg", "system", "rater", "category", "severity"]], z[["direction", "doc", "seg", "system", "rater", "category", "severity"]]])
    r["category"], r["severity"] = r.category.str.lower(), r.severity.str.lower()
    r["w"] = [w(c, s) for c, s in zip(r.category, r.severity)]
    k = ["direction", "doc", "seg", "system", "rater"]
    qc = r.groupby(k).w.apply(lambda x: x.isna().any()).rename("qc")
    pr = r.dropna(subset=["w"]).groupby(k).w.sum().rename("pen").to_frame().join(qc, how="outer").reset_index()
    pr["pen"] = pr.pen.fillna(0)
    g = pr.groupby(["direction", "doc", "seg", "system"]).agg(pen=("pen", "mean"), qc=("qc", "any"), n_raters=("rater", "nunique")).reset_index()
    return g

def band(p):
    return np.select([p == 0, p <= 2, p <= 6, p <= 15], ["perfect", "low", "medium", "high"], "severe")

if REPO_LAYOUT:
    il = pd.concat([pd.read_csv(os.path.join(R1, "FROZEN_CONFIG_R1", "item_lists", f"ITEMS_{s}.csv"), dtype={"document_id": str, "segment_id": str})
                    for s in ("DEV", "VALID", "HOLDOUT")])
    hs = pd.read_csv(os.path.join(R1, "data", "human_scores_R1.csv"))[["item_id", "mqm_penalty", "quality_band"]]
    c = il.merge(hs, on="item_id", how="left")
    # the R1 item lists hold 1,984 of the 2,000 corpus items, so only the pool-side fields are output (see the end)
    assert len(c) == 1984 and c.mqm_penalty.notna().all()
else:
    c = pd.read_excel(f"{R1}/A_human_score_数据与划分/7.25eswa__clean_corpus_v2.xlsx", sheet_name="Corpus_2000")
c["doc"], c["seg"] = c.document_id.astype(str), c.segment_id.astype(str)
P = pool()
P["band"] = band(np.round(P.pen, 3))
out = {}
c["band_check"] = band(np.round(c.mqm_penalty, 3))
out["corpus_band_equals_penalty_rule"] = int((c.band_check == c.quality_band).sum())
Pm = P.merge(c[["direction", "doc", "seg", "system", "item_id", "split"]], on=["direction", "doc", "seg", "system"], how="left")
Pm["in_corpus"] = Pm.item_id.notna()
for d in ("enzh", "zhen"):
    p = Pm[Pm.direction == d]; nq = p[~p.qc]
    segs_c = c[c.direction == d][["doc", "seg"]].drop_duplicates()
    out[d] = {
        "pool_candidates_all": int(len(p)), "pool_candidates_qc": int(p.qc.sum()), "pool_candidates_nonqc": int(len(nq)),
        "pool_segments": int(p[["doc", "seg"]].drop_duplicates().shape[0]), "pool_docs": int(p.doc.nunique()), "pool_systems": int(p.system.nunique()),
        "pool_n_raters_dist": p.n_raters.value_counts().to_dict(),
        "corpus_items": int((c.direction == d).sum()), "corpus_in_qc_candidates": int(p[p.in_corpus].qc.sum()),
        "corpus_segments": int(len(segs_c)), "corpus_docs": int(c[c.direction == d].doc.nunique()),
        "pool_band_counts_nonqc": nq.band.value_counts().to_dict(), "corpus_band_counts": nq[nq.in_corpus].band.value_counts().to_dict(),
        "sampling_rate_by_band": (nq[nq.in_corpus].band.value_counts() / nq.band.value_counts()).round(4).to_dict(),
        "sampling_rate_by_system": (nq[nq.in_corpus].system.value_counts() / nq.system.value_counts()).round(4).fillna(0).to_dict(),
        "chi2_band_corpus_vs_pool_p": float(stats.chisquare(nq[nq.in_corpus].band.value_counts().sort_index(), nq.band.value_counts().sort_index() / len(nq) * nq.in_corpus.sum()).pvalue),
        "chi2_system_corpus_vs_pool_p": float(stats.chisquare(nq[nq.in_corpus].system.value_counts().reindex(sorted(nq.system.unique())).fillna(0), nq.system.value_counts().reindex(sorted(nq.system.unique())) / len(nq) * nq.in_corpus.sum()).pvalue),
    }
    # split balance: band x split contingency
    cd = c[c.direction == d]
    ct = pd.crosstab(cd.quality_band, cd.split)
    out[d]["chi2_band_x_split_p"] = float(stats.chi2_contingency(ct)[1])
    ct2 = pd.crosstab(cd.system, cd.split)
    out[d]["chi2_system_x_split_p"] = float(stats.chi2_contingency(ct2)[1])
    seg_split = cd.groupby(["doc", "seg"]).split.nunique()
    out[d]["segments_crossing_splits"] = int((seg_split > 1).sum())
    doc_split = cd.groupby("doc").split.nunique()
    out[d]["docs_in_1_2_3_splits"] = doc_split.value_counts().sort_index().to_dict()
    out[d]["segments_by_split"] = cd.drop_duplicates(["doc", "seg"]).split.value_counts().to_dict()
    out[d]["candidates_per_corpus_segment"] = cd.groupby(["doc", "seg"]).size().value_counts().sort_index().to_dict()
if REPO_LAYOUT:
    out = {d: {k: v for k, v in out[d].items() if k.startswith("pool_")} for d in ("enzh", "zhen")}
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
