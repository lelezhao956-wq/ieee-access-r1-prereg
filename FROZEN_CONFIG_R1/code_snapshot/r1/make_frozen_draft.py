"""
FROZEN_CONFIG_R1 draft (STAGE1 step 10) / lock (MASTER stage 5, with --lock).

Writes FROZEN_CONFIG_R1/prompts/<condition>.json (messages built with
placeholder item text and the labels for each direction), copies the engine
code into FROZEN_CONFIG_R1/code_snapshot/, and writes SHA-256 sums of every
file in FROZEN_CONFIG_R1 (DRAFT_SHA256SUMS.txt, or LOCK_MANIFEST.txt with --lock).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ENGINE)
API = os.path.abspath(os.path.join(ENGINE, ".."))

from fourdpof.conditions_r1 import REGISTRY, build_messages, lang_labels  # noqa: E402
from fourdpof.llm_client_dev import REPAIR_SYSTEM_PROMPT, _repair_user_prompt  # noqa: E402


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(lock=False):
    fc = os.path.join(API, "FROZEN_CONFIG_R1")
    pdir = os.path.join(fc, "prompts")
    os.makedirs(pdir, exist_ok=True)
    for c in REGISTRY:
        out = {"condition": c, "kind": REGISTRY[c]["kind"], "prompt_lang": REGISTRY[c]["prompt_lang"],
               "label_mode": REGISTRY[c]["label_mode"], "schema": REGISTRY[c]["schema"], "by_direction": {}}
        for d in ("enzh", "zhen"):
            it = {"item_id": "TEMPLATE", "direction": d, "split": "-", "source_clean": "{SOURCE}", "candidate_mt_clean": "{TRANSLATION}"}
            out["by_direction"][d] = {"labels": list(lang_labels(c, d)), "messages": build_messages(c, it)}
        json.dump(out, open(os.path.join(pdir, f"{c}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump({"system": REPAIR_SYSTEM_PROMPT, "user_template": _repair_user_prompt("{BROKEN_RESPONSE}")},
              open(os.path.join(pdir, "_json_repair.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    snap = os.path.join(fc, "code_snapshot")
    if os.path.exists(snap):
        shutil.rmtree(snap)
    shutil.copytree(ENGINE, snap, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
    files = []
    for root, _d, names in os.walk(fc):
        for n in sorted(names):
            p = os.path.join(root, n)
            if n in ("DRAFT_SHA256SUMS.txt", "LOCK_MANIFEST.txt"):
                continue
            files.append(p)
    extra = [os.path.join(API, "..", "00_报告与审计", "FROZEN_ANALYSIS_PLAN_R1.md" if lock else "FROZEN_ANALYSIS_PLAN_R1_DRAFT.md")]
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    name = "LOCK_MANIFEST.txt" if lock else "DRAFT_SHA256SUMS.txt"
    with open(os.path.join(fc, name), "w", encoding="utf-8") as f:
        f.write(("# LOCKED " if lock else "# DRAFT, NOT LOCKED (草稿，未锁定) ") + f"generated {ts} UTC\n")
        for p in sorted(files) + extra:
            if os.path.exists(p):
                f.write(f"{sha(p)}  {os.path.relpath(p, os.path.join(API, '..'))}\n")
    print(f"{name}: {len(files) + len(extra)} entries; prompts for {len(REGISTRY)} conditions")


if __name__ == "__main__":
    main(lock="--lock" in sys.argv)
