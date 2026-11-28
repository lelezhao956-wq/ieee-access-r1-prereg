"""Local evaluation (no API): CometKiwi (wmt22-cometkiwi-da, reference-free, both directions) and
COMET-22 (wmt22-comet-da, reference-based) for EN->ZH (corpus `reference` column, as in July) and
ZH->EN (WMT22 zh-en references via sacrebleu 2.6.0, dataset tarball wmt22-news-systems v1.1; MASTER_ADDENDUM_1 item 2).
ZH->EN reference: ref:A, except candidate system refA.en -> ref:B (a candidate is never scored against itself).
Writes ids + scores only. References are used in memory and never written out (WMT22 redistribution not allowed)."""
import glob, json, os, re, sys, time, unicodedata
import pandas as pd
R1 = sys.argv[1]
OUT = f"{R1}/10_补充分析_无API/LOCAL_EVAL_COMET/"
SB = f"{R1}/20_补充实验_API/third_party/sacrebleu_cache/wmt22/wmt22.zh-en."
ws = lambda s: re.sub(r"\s+", " ", str(s)).strip()
nows = lambda s: re.sub(r"\s+", "", str(s))
nopunct = lambda s: re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", str(s)))

def lines(k):
    return open(SB + k, encoding="utf-8").read().split("\n")[:1875]

def zhen_refs(z):
    src, ra, rb = lines("src"), lines("ref-A"), lines("ref-B")
    strict, loose = {}, {}
    for s, a, b in zip(src, ra, rb):
        for dct, key in ((strict, nows(s)), (loose, nopunct(s))):
            dct.setdefault(key, set()).add((a, b))
    out = []
    for r in z.itertuples():
        lvl, cand = None, None
        for name, dct, key in (("strict_whitespace", strict, nows(r.source_clean)), ("punct_insensitive", loose, nopunct(r.source_clean))):
            if key in dct:
                lvl, cand = name, dct[key]
                break
        if lvl is None:
            out.append((r.item_id, "unmatched", None, None)); continue
        if len(cand) > 1:
            out.append((r.item_id, lvl + "_ambiguous", None, None)); continue
        a, b = next(iter(cand))
        use_b = r.system.startswith("refA")
        out.append((r.item_id, lvl, b if use_b else a, "ref:B" if use_b else "ref:A"))
    return pd.DataFrame(out, columns=["item_id", "ref_match_level", "_ref", "comet22_ref_used"])

def ckpt(repo):
    p = glob.glob(os.path.expanduser(f"~/.cache/huggingface/hub/models--Unbabel--{repo}/snapshots/*/checkpoints/model.ckpt"))
    return p[0]

def main():
    from comet import load_from_checkpoint
    c = pd.read_excel(f"{R1}/A_human_score_数据与划分/7.25eswa__clean_corpus_v2.xlsx", sheet_name="Corpus_2000")
    z = c[c.direction == "zhen"]
    zr = zhen_refs(z)
    c = c.merge(zr, on="item_id", how="left")
    en = c.direction == "enzh"
    c.loc[en, "_ref"] = c.loc[en, "reference"]
    c.loc[en, "comet22_ref_used"] = "corpus reference"
    c.loc[en, "ref_match_level"] = "corpus"
    c["ref_equals_candidate"] = [isinstance(r, str) and ws(r) == ws(m) for r, m in zip(c._ref, c.candidate_mt_clean)]
    meta = {"zhen_match_counts": zr.ref_match_level.value_counts().to_dict(),
            "zhen_n": int(len(z)), "ref_equals_candidate": c.groupby("direction").ref_equals_candidate.sum().astype(int).to_dict(),
            "zhen_refB_used_for_refA_candidates": int((c.comet22_ref_used == "ref:B").sum()),
            "sacrebleu": "2.6.0; dataset wmt22 zh-en from https://github.com/wmt-conference/wmt22-news-systems/archive/refs/tags/v1.1.tar.gz (md5 0840978b9b50b9ac3b2b081e37d620b9)",
            "models": {}, "device": "mps", "batch_size": 16, "num_workers": 2}
    res = c[["item_id", "direction", "split", "system", "human_score", "ref_match_level", "comet22_ref_used", "ref_equals_candidate"]].copy()
    for name, repo, use_ref in (("cometkiwi", "wmt22-cometkiwi-da", False), ("comet22", "wmt22-comet-da", True)):
        p = ckpt(repo); meta["models"][name] = p.split("/snapshots/")[1].split("/")[0]
        m = load_from_checkpoint(p)
        sub = c[c._ref.notna()] if use_ref else c
        data = [{"src": s, "mt": t, **({"ref": r} if use_ref else {})} for s, t, r in zip(sub.source_clean, sub.candidate_mt_clean, sub._ref)]
        t0 = time.time()
        pred = m.predict(data, batch_size=16, gpus=1, accelerator="mps", num_workers=2, progress_bar=False)
        meta[f"{name}_seconds"] = round(time.time() - t0, 1); meta[f"{name}_n"] = len(data)
        res.loc[sub.index, name] = pred.scores
        print(name, "done", len(data), meta[f"{name}_seconds"], "s", flush=True)
    res.to_csv(OUT + "comet_scores.csv", index=False)
    json.dump(meta, open(OUT + "comet_scores_meta.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(meta, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
