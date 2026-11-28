#!/usr/bin/env python3
"""Rebuild FROZEN_CONFIG_R1/items/items_R1.jsonl (the engine input: item_id, direction, split,
source_clean, candidate_mt_clean) from the public WMT22 MQM release, without this repository ever
redistributing WMT22 source or translation text.

Source data: google/wmt-mqm-human-evaluation, commit 29acd6999aaea3586378c9dcb58d8cc4820cede3
(Apache-2.0), files generalMT2022/{enzh,zhen}/mqm_generalMT2022_{enzh,zhen}.tsv.

Procedure
  1. download the two TSVs at that commit (or read them from --mqm-dir);
  2. for every item in FROZEN_CONFIG_R1/item_lists/ITEMS_{DEV,VALID,HOLDOUT}.csv, collect the source/target
     text of its (direction, document_id, segment_id, system) key, with the <v>/</v> error-span markers removed
     (the only cleaning applied when the corpus was built);
  3. raters' copies of a segment can differ in whitespace, so the variant whose SHA-256 equals
     data/item_text_sha256.csv is chosen;
  4. write items_R1.jsonl exactly as engine_R1/r1/make_items.py did and compare its SHA-256 with
     FROZEN_CONFIG_R1/LOCK_MANIFEST.txt.

Usage:  python scripts/fetch_wmt22.py [--mqm-dir DIR] [--out FROZEN_CONFIG_R1/items/items_R1.jsonl]
The script prints counts and hashes only, never text. The rebuilt file is for local research use only;
do not commit it (it is listed in .gitignore).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
COMMIT = "29acd6999aaea3586378c9dcb58d8cc4820cede3"
URL = "https://raw.githubusercontent.com/google/wmt-mqm-human-evaluation/{c}/generalMT2022/{d}/mqm_generalMT2022_{d}.tsv"
TSV_SHA256 = None  # filled from data/WMT22_MQM_SOURCE.json when present
csv.field_size_limit(sys.maxsize)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def strip_v(s: str) -> str:
    return s.replace("<v>", "").replace("</v>", "")


def load_tsv(path, direction):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in r:
            if direction == "enzh":
                key = (row["document_id"], row["doc_segment_id"], row["system_id"])
                src, tgt = row["source"], row["candidate"]
            else:
                key = (row["doc"], row["seg_id"], row["system"])
                src, tgt = row["source"], row["target"]
            yield key, src, tgt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mqm-dir", help="directory that already holds mqm_generalMT2022_{enzh,zhen}.tsv")
    ap.add_argument("--cache", default=os.path.join(ROOT, ".wmt22_cache"))
    ap.add_argument("--out", default=os.path.join(ROOT, "FROZEN_CONFIG_R1", "items", "items_R1.jsonl"))
    a = ap.parse_args()

    meta = json.load(open(os.path.join(ROOT, "data", "WMT22_MQM_SOURCE.json")))
    paths = {}
    for d in ("enzh", "zhen"):
        if a.mqm_dir:
            p = os.path.join(a.mqm_dir, f"mqm_generalMT2022_{d}.tsv")
        else:
            os.makedirs(a.cache, exist_ok=True)
            p = os.path.join(a.cache, f"mqm_generalMT2022_{d}.tsv")
            if not os.path.exists(p):
                print(f"downloading {d} ...", flush=True)
                urllib.request.urlretrieve(URL.format(c=COMMIT, d=d), p)
        h = sha(open(p, "rb").read())
        ok = h == meta["tsv_sha256"][d]
        print(f"{d}: sha256 {h[:16]}... {'matches' if ok else 'DIFFERS FROM'} the copy used in the study")
        paths[d] = p

    items = []
    for s in ("DEV", "VALID", "HOLDOUT"):
        with open(os.path.join(ROOT, "FROZEN_CONFIG_R1", "item_lists", f"ITEMS_{s}.csv"), encoding="utf-8") as f:
            items += list(csv.DictReader(f))
    want = {}
    with open(os.path.join(ROOT, "data", "item_text_sha256.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            want[r["item_id"]] = r

    variants = {}
    for d, p in paths.items():
        for key, src, tgt in load_tsv(p, d):
            variants.setdefault((d,) + key, set()).add((strip_v(src), strip_v(tgt)))

    out, n_ok, missing = [], 0, []
    for it in items:
        k = (it["direction"], it["document_id"], it["segment_id"], it["system"])
        w = want[it["item_id"]]
        cand = variants.get(k, set())
        srcs = {s for s, _ in cand} | {re.sub(r"\s+", " ", s).strip() for s, _ in cand}
        tgts = {t for _, t in cand} | {re.sub(r"\s+", " ", t).strip() for _, t in cand}
        s = next((x for x in srcs if sha(x.encode()) == w["source_clean_sha256"]), None)
        t = next((x for x in tgts if sha(x.encode()) == w["candidate_mt_clean_sha256"]), None)
        if s is None or t is None:
            missing.append(it["item_id"])
            continue
        line = json.dumps({"item_id": it["item_id"], "direction": it["direction"], "split": it["split"].lower(),
                           "source_clean": s, "candidate_mt_clean": t}, ensure_ascii=False)
        n_ok += sha(line.encode()) == w["line_sha256"]
        out.append((it["split"].lower(), it["item_id"], line))

    print(f"items: {len(items)}; text recovered: {len(out)}; json line identical: {n_ok}; not recovered: {len(missing)}")
    if missing:
        print("not recovered (ids):", ",".join(missing[:20]), "..." if len(missing) > 20 else "")
        sys.exit(1)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for _, _, line in sorted(out):
            f.write(line + "\n")
    h = sha(open(a.out, "rb").read())
    locked = next(l.split()[0] for l in open(os.path.join(ROOT, "FROZEN_CONFIG_R1", "LOCK_MANIFEST.txt"))
                  if l.strip().endswith("FROZEN_CONFIG_R1/items/items_R1.jsonl"))
    print(f"items_R1.jsonl sha256 {h}")
    print("MATCHES LOCK_MANIFEST.txt" if h == locked else f"DIFFERS from LOCK_MANIFEST.txt ({locked})")
    sys.exit(0 if h == locked else 2)


if __name__ == "__main__":
    main()
