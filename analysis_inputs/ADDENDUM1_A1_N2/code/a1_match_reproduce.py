"""ADDENDUM_1 item 1, steps 1-3: match corpus items to WMT22 per-rater MQM and reproduce mqm_penalty / human_score.
Raw MQM: google/wmt-mqm-human-evaluation @ 29acd6999aaea3586378c9dcb58d8cc4820cede3 (Apache-2.0).
Outputs only ids, numbers and counts (no source/candidate/reference text)."""
import csv, json, re, sys, itertools
import numpy as np, pandas as pd

R1 = sys.argv[1]
RAW = f"{R1}/20_补充实验_API/third_party/wmt22_mqm_29acd69/"
OUT = f"{R1}/10_补充分析_无API/ADDENDUM1_A1_N2/"

def norm(s):
    s = re.sub(r"</?v>", "", str(s))
    return re.sub(r"\s+", " ", s).strip()

def load_corpus():
    c = pd.read_excel(f"{R1}/A_human_score_数据与划分/7.25eswa__clean_corpus_v2.xlsx", sheet_name="Corpus_2000")
    h = pd.read_excel(f"{R1}/A_human_score_数据与划分/7.25eswa__holdout_clean.xlsx", sheet_name="Holdout_Clean")
    c["in_holdout_clean"] = c.item_id.isin(h.item_id)
    return c

def load_raw():
    e = pd.read_csv(RAW + "mqm_generalMT2022_enzh.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    e = e.rename(columns={"document_id": "doc", "doc_segment_id": "seg", "system_id": "system", "rater_id": "rater", "candidate": "target"})
    e["direction"] = "enzh"
    z = pd.read_csv(RAW + "mqm_generalMT2022_zhen.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    z = z.rename(columns={"seg_id": "seg"})
    z["direction"] = "zhen"
    cols = ["direction", "doc", "seg", "system", "rater", "source", "target", "category", "severity"]
    r = pd.concat([e[cols], z[cols]], ignore_index=True)
    r["category"] = r.category.str.lower()
    r["severity"] = r.severity.str.lower()
    return r

def weight(cat, sev, variant):
    if sev in ("no-error",) or cat in ("no-error",):
        return 0.0
    if sev in ("hotw-test",) or cat in ("found", "missed"):
        return np.nan                          # QC rows, removed
    if cat.startswith("non-translation") or cat.startswith("non_translation"):
        return 25.0
    if cat.startswith("source") and variant.get("source_error_zero", True):
        return 0.0
    if sev == "major":
        return 5.0
    if sev == "minor":
        return 0.1 if cat == "fluency/punctuation" else 1.0
    if sev == "critical":
        return variant.get("critical", 10.0)
    return 0.0

def per_rater(r, variant):
    r = r.copy()
    r["w"] = [weight(c, s, variant) for c, s in zip(r.category, r.severity)]
    qc = r.groupby(["direction", "doc", "seg", "system", "rater"])["w"].apply(lambda x: x.isna().any())
    r = r[r.w.notna()]
    g = r.groupby(["direction", "doc", "seg", "system", "rater"]).agg(pen=("w", "sum"), src=("source", "first"), tgt=("target", "first")).reset_index()
    g["qc_row"] = g.set_index(["direction", "doc", "seg", "system", "rater"]).index.map(qc).fillna(False).values
    return g

def hs(p):
    return 1 + 4 * (1 - np.minimum(p, 10) / 10)

def main():
    c = load_corpus()
    raw = load_raw()
    report = {"raw_commit": "29acd6999aaea3586378c9dcb58d8cc4820cede3",
              "raw_urls": [f"https://github.com/google/wmt-mqm-human-evaluation/blob/29acd6999aaea3586378c9dcb58d8cc4820cede3/generalMT2022/{d}/mqm_generalMT2022_{d}.tsv" for d in ("enzh", "zhen")]}
    variants = {"V1_sourceerr0": {"source_error_zero": True}, "V2_sourceerr_counted": {"source_error_zero": False}}
    best = None
    for vname, v in variants.items():
        pr = per_rater(raw, v)
        # text of a segment: take normalized text (markers removed); markers differ per rater -> normalize then take first
        pr["src_n"] = pr.src.map(norm); pr["tgt_n"] = pr.tgt.map(norm)
        seg = pr.groupby(["direction", "doc", "seg", "system"]).agg(src_n=("src_n", "first"), tgt_n=("tgt_n", "first"),
                                                                    n_raters=("rater", "nunique"), pen_mean=("pen", "mean"),
                                                                    pen_median=("pen", "median")).reset_index()
        cc = c.copy()
        cc["src_n"] = cc.source.map(norm); cc["tgt_n"] = cc.candidate_mt.map(norm)
        # text match (addendum: exact (source, candidate) after whitespace normalization)
        # each rater's span markers leave slightly different whitespace -> keep every per-rater text variant
        key_counts = pr.groupby(["direction", "src_n", "tgt_n"]).size().rename("n_raw_segments_same_text").reset_index()
        m = cc.merge(key_counts, on=["direction", "src_n", "tgt_n"], how="left")
        text_matched = m.n_raw_segments_same_text.fillna(0) > 0
        # disambiguate with (doc, seg, system) where text matches several raw segments
        cc["doc"] = cc.document_id.astype(str); cc["seg"] = cc.segment_id.astype(str)
        mk = cc.merge(seg, on=["direction", "doc", "seg", "system"], how="left", suffixes=("", "_raw"))
        key_ok = mk.pen_mean.notna()
        var = pr.groupby(["direction", "doc", "seg", "system"]).apply(lambda g: set(zip(g.src_n, g.tgt_n)))
        text_eq_key = pd.Series([(s_, t_) in var.get((d_, o_, g_, y_), set()) for d_, o_, g_, y_, s_, t_ in
                                 zip(mk.direction, mk.doc, mk.seg, mk.system, mk.src_n, mk.tgt_n)], index=mk.index)
        final = text_matched.values & key_ok.values & text_eq_key.values
        mk["matched"] = final
        mk["pen_mean_cap"] = mk.pen_mean
        res = {}
        for d in ("enzh", "zhen"):
            s = mk[(mk.direction == d)]
            sm = s[s.matched]
            res[d] = {"n_corpus": int(len(s)), "text_match": int(text_matched[c.direction == d].sum()),
                      "key_match": int(key_ok[(mk.direction == d)].sum()),
                      "text_and_key_match": int(len(sm)), "match_rate": round(len(sm) / len(s), 4),
                      "raw_n_raters_dist": sm.n_raters_raw.value_counts().to_dict() if "n_raters_raw" in sm else sm.n_raters.value_counts().to_dict(),
                      "penalty_equal_at_3dp": round(float((np.round(sm.pen_mean, 3) == np.round(sm.mqm_penalty, 3)).mean()), 4),
                      "human_score_equal_at_2dp": round(float((np.round(hs(sm.pen_mean), 2) == np.round(sm.human_score, 2)).mean()), 4),
                      "max_abs_diff_human_score": round(float(np.abs(hs(sm.pen_mean) - sm.human_score).max()), 6),
                      "penalty_exact_1e-6": round(float((np.abs(sm.pen_mean - sm.mqm_penalty) < 1e-6).mean()), 4),
                      "penalty_within_0.05": round(float((np.abs(sm.pen_mean - sm.mqm_penalty) < 0.05).mean()), 4),
                      "human_score_exact_1e-6": round(float((np.abs(hs(sm.pen_mean) - sm.human_score) < 1e-6).mean()), 4),
                      "human_score_within_0.05": round(float((np.abs(hs(sm.pen_mean) - sm.human_score) < 0.05).mean()), 4),
                      "mean_abs_diff_penalty": round(float(np.abs(sm.pen_mean - sm.mqm_penalty).mean()), 4)}
        report[vname] = res
        score = sum(res[d]["human_score_exact_1e-6"] for d in res)
        if best is None or score > best[0]:
            best = (score, vname, mk, pr)
    report["best_variant"] = best[1]
    mk, pr = best[2], best[3]
    # rater sd check against corpus rater_disagreement_sd (enzh)
    pr_m = pr.merge(mk[mk.matched][["item_id", "direction", "doc", "seg", "system"]], on=["direction", "doc", "seg", "system"])
    sd = pr_m.groupby("item_id").pen.agg(["std", lambda x: x.std(ddof=0)])
    sd.columns = ["sd_ddof1", "sd_ddof0"]
    chk = mk.set_index("item_id").join(sd, how="inner")
    chk = chk[chk.direction == "enzh"]
    for col in ("sd_ddof1", "sd_ddof0"):
        report[f"enzh_rater_sd_matches_corpus_{col}_within_0.01"] = round(float((np.abs(chk[col] - chk.rater_disagreement_sd) < 0.01).mean()), 4)
    # per-rater file (ids + numbers only)
    pr_m[["item_id", "direction", "rater", "pen"]].to_csv(OUT + "per_rater_penalty_matched.csv", index=False)
    mk[["item_id", "direction", "split", "matched", "mqm_penalty", "human_score", "pen_mean", "pen_median", "rater_disagreement_sd"]].to_csv(OUT + "match_table.csv", index=False)
    json.dump(report, open(OUT + "match_reproduce_report.json", "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(report, indent=1, ensure_ascii=False, default=str))

main()
