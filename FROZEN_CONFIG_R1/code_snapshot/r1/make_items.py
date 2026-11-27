"""
STAGE1 step 6: item lists, SHA-256, direction counts, duplicate groups,
cluster-field coverage; repeat subsample and pilot sample.

Writes (under FROZEN_CONFIG_R1/):
  item_lists/ITEMS_{DEV,VALID,HOLDOUT}.csv   item_id, direction, split, document_id, system,
                                             domain, segment_id, source_overlap_group,
                                             exact_duplicate_group (blank if none)
  item_lists/REPEAT_SAMPLE_100.csv, PILOT_DEV_20.csv, PILOT_DEV_ZHEN_20.csv
  item_lists/ITEM_LISTS_SUMMARY.json         counts, SHA-256 of each list, coverage
  items/items_R1.jsonl                       engine input: item_id, direction, split,
                                             source_clean, candidate_mt_clean ONLY
Prints only counts/hashes -- never item text (standing rule: no content display).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
API = os.path.abspath(os.path.join(HERE, "..", ".."))           # R1/20_补充实验_API


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(cfg_path="FROZEN_CONFIG_R1/run_config.yaml"):
    os.chdir(API)
    cfg = yaml.safe_load(open(cfg_path, encoding="utf-8"))
    corpus = pd.read_excel(cfg["data"]["corpus_xlsx"], sheet_name="Corpus_2000")
    hold = pd.read_excel(cfg["data"]["holdout_xlsx"], sheet_name="Holdout_Clean")
    dv = corpus[corpus.split.isin(["dev", "valid"])].copy()
    allx = pd.concat([dv, hold], ignore_index=True)
    assert allx.item_id.is_unique
    allx["split"] = allx["split"].str.lower()

    # exact duplicate groups: identical (direction, source_clean, candidate_mt_clean) within the full 2,000 corpus
    key = corpus["direction"] + "\x1f" + corpus["source_clean"].astype(str) + "\x1f" + corpus["candidate_mt_clean"].astype(str)
    dup = corpus[key.duplicated(keep=False)].copy()
    dup["k"] = key[key.duplicated(keep=False)]
    groups = {k: f"DUP{i+1:02d}" for i, k in enumerate(sorted(dup["k"].unique()))}
    dup_map = {r.item_id: groups[r.k] for r in dup.itertuples()}
    allx["exact_duplicate_group"] = allx.item_id.map(dup_map).fillna("")

    cols = ["item_id", "direction", "split", "document_id", "system", "domain", "segment_id",
            "source_overlap_group", "exact_duplicate_group"]
    out_dir = cfg["data"]["item_lists_dir"]
    os.makedirs(out_dir, exist_ok=True)
    summary = {"lists": {}, "duplicates": {}, "cluster_field_coverage": {}}
    for sp in ["dev", "valid", "holdout"]:
        d = allx[allx.split == sp].sort_values("item_id")[cols]
        p = os.path.join(out_dir, f"ITEMS_{sp.upper()}.csv")
        d.to_csv(p, index=False, encoding="utf-8")
        summary["lists"][sp] = {"path": p, "n": len(d), "by_direction": d.direction.value_counts().to_dict(),
                                "sha256": sha(p),
                                "item_id_list_sha256": hashlib.sha256("\n".join(d.item_id).encode()).hexdigest()}
    dd = allx[allx.exact_duplicate_group != ""]
    summary["duplicates"] = {
        "rows_in_corpus_2000": int(len(dup)), "groups_in_corpus_2000": len(groups),
        "rows_in_run_sets": int(len(dd)), "by_split": dd.split.value_counts().to_dict(),
        "by_direction": dd.direction.value_counts().to_dict(),
        "groups": {g: sorted(dd[dd.exact_duplicate_group == g].item_id.tolist()) for g in sorted(dd.exact_duplicate_group.unique())},
    }
    for c in ["document_id", "system", "domain", "segment_id", "source_overlap_group"]:
        summary["cluster_field_coverage"][c] = {"nonnull": int(allx[c].notna().sum()), "n": int(len(allx)),
                                                "unique": int(allx[c].nunique())}
    # per-rater raw MQM annotations (A-1, N2): check what exists
    rater_cols = [c for c in corpus.columns if "rater" in c.lower() or "annotator" in c.lower()]
    summary["rater_fields_present"] = rater_cols
    summary["per_rater_scores_present"] = False   # only rater_design / n_raters / rater_disagreement_sd exist

    # repeat sample (E, F): 50 + 50 from VALID+HOLDOUT
    rs = cfg["repeat_sample"]
    rng = np.random.default_rng(cfg["seeds"]["repeat_sample_100"])
    pool = allx[allx.split.isin(rs["pool_splits"])].sort_values("item_id")
    pick = []
    for direc in ["enzh", "zhen"]:
        ids = pool[pool.direction == direc].item_id.to_numpy()
        pick += sorted(rng.choice(ids, size=rs["per_direction"], replace=False).tolist())
    rp = pool.set_index("item_id").loc[pick].reset_index()[["item_id", "direction", "split"]]
    rp.to_csv(cfg["data"]["repeat_sample_csv"], index=False)
    summary["repeat_sample_100"] = {"n": len(rp), "by_direction": rp.direction.value_counts().to_dict(),
                                    "by_split": rp.split.value_counts().to_dict(), "sha256": sha(cfg["data"]["repeat_sample_csv"])}

    # pilot samples (DEV only)
    rng = np.random.default_rng(cfg["seeds"]["pilot_sample"])
    dev = allx[allx.split == "dev"].sort_values("item_id")
    pz = {d: sorted(rng.choice(dev[dev.direction == d].item_id.to_numpy(), size=10, replace=False).tolist()) for d in ["enzh", "zhen"]}
    p20 = dev.set_index("item_id").loc[pz["enzh"] + pz["zhen"]].reset_index()[["item_id", "direction", "split"]]
    p20.to_csv(cfg["data"]["pilot_sample_csv"], index=False)
    extra = sorted(rng.choice(np.setdiff1d(dev[dev.direction == "zhen"].item_id.to_numpy(), pz["zhen"]), size=10, replace=False).tolist())
    pg = dev.set_index("item_id").loc[pz["zhen"] + extra].reset_index()[["item_id", "direction", "split"]]
    pg_path = os.path.join(out_dir, "PILOT_DEV_ZHEN_20.csv")
    pg.to_csv(pg_path, index=False)
    summary["pilot"] = {"PILOT_DEV_20": len(p20), "PILOT_DEV_ZHEN_20": len(pg)}

    # engine input (text only; no human/MQM fields)
    os.makedirs(os.path.dirname(cfg["data"]["items_jsonl"]), exist_ok=True)
    with open(cfg["data"]["items_jsonl"], "w", encoding="utf-8") as f:
        for r in allx.sort_values(["split", "item_id"]).itertuples():
            f.write(json.dumps({"item_id": r.item_id, "direction": r.direction, "split": r.split,
                                "source_clean": r.source_clean, "candidate_mt_clean": r.candidate_mt_clean},
                               ensure_ascii=False) + "\n")
    summary["items_jsonl"] = {"path": cfg["data"]["items_jsonl"], "n": len(allx), "sha256": sha(cfg["data"]["items_jsonl"])}
    summary["source_files_sha256"] = {"corpus_xlsx": sha(cfg["data"]["corpus_xlsx"]), "holdout_xlsx": sha(cfg["data"]["holdout_xlsx"])}
    json.dump(summary, open(os.path.join(out_dir, "ITEM_LISTS_SUMMARY.json"), "w"), ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "duplicates"}, ensure_ascii=False, indent=1))
    print("duplicates:", {k: v for k, v in summary["duplicates"].items() if k != "groups"})


if __name__ == "__main__":
    main(*sys.argv[1:])
