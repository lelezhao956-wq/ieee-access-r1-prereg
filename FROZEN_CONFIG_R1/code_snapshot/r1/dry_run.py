"""
STAGE1 step 7: dry run -- build every prompt of experiments A-H, Q and the
pilot WITHOUT sending. Checks call counts against R3 2.5, estimates tokens
and cost, scans for leakage of human-score fields, checks language labels
and length matching.

Prompt tokens: DeepSeek-V3.2 tokenizer (third_party/deepseek_tokenizer);
calibrated on all 1,197 July VALID calls: API prompt_tokens = tokenizer
count(system) + count(user) + 4, SD 0 (see STAGE1_REPORT). For multi-turn
GEMBA messages, +4 per message is used as the chat-template overhead
estimate (assumption; checked in the pilot).
Completion tokens: July means per condition x direction (DeepSeek: VALID+HOLDOUT
checkpoints; ablation/filler raw_results; Qwen: second_model_exploratory).
GEMBA has no July data: assumed 60 completion tokens (checked in pilot).

Outputs: ../DRY_RUN/dry_run_summary.json, ../DRY_RUN/prompt_hashes.csv.gz,
         ../DRY_RUN/DRY_RUN_REPORT.md
"""
from __future__ import annotations

import csv
import gzip
import json
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
API = os.path.abspath(os.path.join(HERE, "..", ".."))
R1 = os.path.abspath(os.path.join(API, ".."))

from fourdpof.conditions_r1 import REGISTRY, build_messages, lang_labels  # noqa: E402
from fourdpof.llm_client_dev import messages_sha256  # noqa: E402
from r1 import plan as P  # noqa: E402

FORBIDDEN_PATTERNS = [  # verbatim list from July scripts/09_prompt_leakage_audit.py:44-68
    r"human_score", r"\bmqm\b", r"mqm_penalty", r"quality_band", r"dominant_dim", r"\bflag_\w*",
    r"\bn_err\b", r"\bn_minor\b", r"\bn_major\b", r"\bn_critical\b", r"severity_sum", r"rater_\w*",
    r"\bn_raters\b", r"annotation_reliability", r"label_noise", r"use_bootstrap_ci", r"duplicate_check",
    r"analysis_group", r"anti_saturation", r"d1_semantic_attribution_err", r"d3_cultural_mapping_err",
    r"d4_contextual_grounding_err", r"seg_key",
]
LEAK_RE = [re.compile(p, re.I) for p in FORBIDDEN_PATTERNS]


def july_completion_means():
    def rd(p):
        d = pd.read_csv(p, encoding="utf-8-sig")
        d["completion_tokens"] = pd.to_numeric(d["completion_tokens"], errors="coerce")
        d["prompt_tokens"] = pd.to_numeric(d["prompt_tokens"], errors="coerce")
        return d
    ds = pd.concat([rd(f"{R1}/B_逐条分数与校准/7.25eswa__valid_run.csv"), rd(f"{R1}/B_逐条分数与校准/7.25eswa__holdout_run.csv"),
                    rd(f"{R1}/C_运行记录与filler/7.25eswa__experiment__ablation_valid/raw_results.csv"),
                    rd(f"{R1}/C_运行记录与filler/7.25eswa__experiment__filler_ablation_valid/raw_results.csv")])
    qw = rd(f"{R1}/C_运行记录与filler/630语料__second_model_exploratory/raw_results.csv")
    m = {"deepseek": ds.groupby(["condition", "direction"]).completion_tokens.mean().to_dict(),
         "qwen": qw.groupby(["condition", "direction"]).completion_tokens.mean().to_dict()}
    return m


def est_completion(means, prov, cond, direction):
    base = REGISTRY[cond]["base"]
    if base == "GEMBA-MQM":
        return 60.0
    if prov == "qwen":
        b = "four_d_full" if base == "matched_length_flat" else base   # no July Qwen matched data
        return means["qwen"][(b, direction)]
    return means["deepseek"][(base, direction)]


def main():
    os.chdir(API)
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file("third_party/deepseek_tokenizer/tokenizer.json")
    cache = {}

    def ntok(s):
        if s not in cache:
            cache[s] = len(tok.encode(s, add_special_tokens=False).ids)
        return cache[s]

    cfg = P.load_cfg("FROZEN_CONFIG_R1/run_config.yaml")
    items = P.load_items(cfg)
    means = july_completion_means()
    out_dir = os.path.join(API, "DRY_RUN")
    os.makedirs(out_dir, exist_ok=True)
    summary = {"experiments": {}, "leakage": {}, "labels": {}, "length_matching": {}}
    leaks = Counter()
    label_errors = []
    plen = defaultdict(list)      # (cond, direction) -> prompt tokens
    hashes = gzip.open(os.path.join(out_dir, "prompt_hashes.csv.gz"), "wt", encoding="utf-8", newline="")
    hw = csv.writer(hashes)
    hw.writerow(["experiment", "item_id", "condition", "run", "temperature", "prompt_sha256", "prompt_tokens_est"])
    total = Counter()
    for x, e in list(cfg["experiments"].items()) + [("PILOT", None)]:
        tasks = P.pilot_tasks(cfg, items) if x == "PILOT" else P.experiment_tasks(cfg, items, x)
        n = len(tasks)
        pin = cout = 0.0
        for t in tasks:
            msgs = build_messages(t.condition, t.item)
            text = "\n".join(m["content"] for m in msgs)
            # leakage: only the item-dependent part matters, but scan the whole prompt
            for p, rx in zip(FORBIDDEN_PATTERNS, LEAK_RE):
                if rx.search(text):
                    leaks[(t.condition, p)] += 1
            # label check
            sl, tl = lang_labels(t.condition, t.item["direction"])
            spec = REGISTRY[t.condition]
            if spec["label_mode"] == "wrong_july":
                exp_l = ("英语", "中文")
            elif spec["kind"] == "gemba":
                exp_l = {"enzh": ("English", "Chinese"), "zhen": ("Chinese", "English")}[t.item["direction"]]
            elif spec["prompt_lang"] == "en":
                exp_l = {"enzh": ("English", "Chinese"), "zhen": ("Chinese", "English")}[t.item["direction"]]
            else:
                exp_l = {"enzh": ("英语", "中文"), "zhen": ("中文", "英语")}[t.item["direction"]]
            u = msgs[-1]["content"]
            ok = (sl, tl) == exp_l and (
                u.startswith(f"源文（{sl}）：") if spec["prompt_lang"] == "zh" and spec["kind"] == "json" else
                u.startswith(f"Source text ({sl}): ") if spec["kind"] == "json" else
                u.startswith(f"{sl} source:\n"))
            if not ok:
                label_errors.append((x, t.item["item_id"], t.condition))
            pt = sum(ntok(m["content"]) for m in msgs) + 4 * (len(msgs) - 1 if len(msgs) > 2 else 1)
            if x not in ("PILOT",) and t.run in (1, 0):
                plen[(t.condition, t.item["direction"])].append(pt)
            pin += pt
            cout += est_completion(means, t.provider, t.condition, t.item["direction"])
            if x != "PILOT":
                hw.writerow([x, t.item["item_id"], t.condition, t.run, t.temperature, messages_sha256(msgs), pt])
        prov = "pilot" if x == "PILOT" else e["provider"]
        summary["experiments"][x] = {"provider": prov, "calls": n,
                                     "expected_calls_R3_2_5": None if x == "PILOT" else e["expected_calls"],
                                     "match": None if x == "PILOT" else n == e["expected_calls"],
                                     "prompt_tokens_est": int(pin), "completion_tokens_est": int(cout)}
        total["calls"] += n
    hashes.close()

    # cost scenarios
    pr = cfg["prices_cny_per_million"]
    def ds_cost(pin, cout, hit, band):
        b = pr["deepseek"][band]
        return (pin * hit * b["input_cache_hit"] + pin * (1 - hit) * b["input_cache_miss"] + cout * b["output"]) / 1e6
    scen = {}
    for x, s in summary["experiments"].items():
        if x == "PILOT":
            continue
        if s["provider"] == "deepseek":
            s["cost_cny"] = {f"{band}_cache{int(h*100)}": round(ds_cost(s["prompt_tokens_est"], s["completion_tokens_est"], h, band), 2)
                             for band in ("offpeak", "peak") for h in (0.0, 0.7)}
        else:
            s["cost_cny"] = {"qwen_no_cache_discount": round((s["prompt_tokens_est"] * pr["qwen"]["input"] + s["completion_tokens_est"] * pr["qwen"]["output"]) / 1e6, 2)}
    for k in ["offpeak_cache0", "offpeak_cache70", "peak_cache0", "peak_cache70"]:
        scen[k] = round(sum(s["cost_cny"].get(k, 0) for s in summary["experiments"].values() if s.get("provider") == "deepseek"), 2)
    scen["qwen"] = round(sum(s["cost_cny"]["qwen_no_cache_discount"] for s in summary["experiments"].values() if s.get("provider") == "qwen"), 2)
    # pilot cost (mixed providers)
    pil = summary["experiments"]["PILOT"]
    summary["cost_totals_cny"] = scen
    summary["total_calls_excl_pilot"] = sum(s["calls"] for k, s in summary["experiments"].items() if k != "PILOT")
    summary["leakage"] = {"patterns_checked": len(FORBIDDEN_PATTERNS), "hits": {f"{c}|{p}": n for (c, p), n in leaks.items()}}
    summary["labels"] = {"errors": len(label_errors), "examples": label_errors[:5]}
    m = {k: float(np.mean(v)) for k, v in plen.items()}

    def rel(a, b, d):
        return round((m[(a, d)] / m[(b, d)] - 1) * 100, 3)
    lm = {}
    for d in ("enzh", "zhen"):
        lm[d] = {"mean_prompt_tokens": {c: round(m[(c, d)], 1) for c in sorted({k[0] for k in m}) if (c, d) in m},
                 "matched_vs_four_d_pct": rel("matched_length_flat", "four_d_full", d),
                 "matched_EN_vs_four_d_EN_pct": rel("matched_length_flat_EN", "four_d_full_EN", d),
                 **{f"filler_D{i}_vs_four_d_pct": rel(f"filler_D{i}", "four_d_full", d) for i in range(1, 5)},
                 "four_d_EN_vs_four_d_ZH_pct": rel("four_d_full_EN", "four_d_full", d)}
    summary["length_matching"] = lm
    json.dump(summary, open(os.path.join(out_dir, "dry_run_summary.json"), "w"), ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: summary[k] for k in ["total_calls_excl_pilot", "cost_totals_cny", "leakage", "labels"]}, ensure_ascii=False, indent=1))
    for x, s in summary["experiments"].items():
        print(x, s["provider"], s["calls"], s["expected_calls_R3_2_5"], s["match"], s["prompt_tokens_est"], s["completion_tokens_est"], s.get("cost_cny"))
    print(json.dumps(lm, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
