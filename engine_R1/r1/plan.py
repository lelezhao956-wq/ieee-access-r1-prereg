"""
Expand run_config.yaml into tasks (no API calls here).

Send order (STAGE1 3.4, R3 2.1): for each provider, all tasks that touch
the same corpus item (all experiments, conditions, runs, temperatures) are
grouped together; the order of items and the order of tasks inside each
item group are shuffled with seeds.send_order (numpy default_rng). Same
seed -> same order (tests/test_order.py).
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

import numpy as np
import pandas as pd
import yaml

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fourdpof.run_engine import Task   # noqa: E402


def load_cfg(path):
    return yaml.safe_load(open(path, encoding="utf-8"))


def load_items(cfg) -> dict:
    items = {}
    with open(cfg["data"]["items_jsonl"], encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            items[d["item_id"]] = d
    return items


def experiment_tasks(cfg, items: dict, exp_id: str) -> list:
    e = cfg["experiments"][exp_id]
    dec = cfg["decoding"]
    sel = [it for it in items.values() if it["split"] in e["splits"]
           and (not e.get("directions") or it["direction"] in e["directions"])]
    sel.sort(key=lambda d: d["item_id"])
    tasks = []
    for it in sel:
        for run in e["runs"]:
            for c in e["conditions"]:
                tasks.append(Task(exp_id, e["provider"], c, it, run, float(e["temperature"]), dec["top_p"], dec["max_tokens"]))
    if e.get("repeat_sample"):
        rep = pd.read_csv(cfg["data"]["repeat_sample_csv"]).item_id.tolist()
        for iid in sorted(rep):
            it = items[iid]
            for c in e["conditions"]:
                tasks.append(Task(exp_id, e["provider"], c, it, int(e["repeat_run"]), float(e["temperature"]), dec["top_p"], dec["max_tokens"]))
    return tasks


def all_tasks(cfg, items, experiments=None) -> list:
    out = []
    for x in (experiments or list(cfg["experiments"])):
        out += experiment_tasks(cfg, items, x)
    return out


def order_tasks(tasks: list, seed: int) -> list:
    """Group by (provider, item); shuffle item order and within-group order."""
    rng = np.random.default_rng(seed)
    by_prov = defaultdict(lambda: defaultdict(list))
    for t in tasks:
        by_prov[t.provider][t.item["item_id"]].append(t)
    ordered = []
    for prov in sorted(by_prov):
        groups = by_prov[prov]
        keys = sorted(groups)
        perm = rng.permutation(len(keys))
        for i in perm:
            g = sorted(groups[keys[i]], key=lambda t: t.key)
            gp = rng.permutation(len(g))
            ordered += [g[j] for j in gp]
    return ordered


def pilot_tasks(cfg, items) -> list:
    """One setting = experiment x condition x temperature; 20 DEV items each
    (MASTER stage 4). G uses 20 ZH->EN DEV items. run id 'pilot' = 0."""
    dec = cfg["decoding"]
    p20 = pd.read_csv(cfg["data"]["pilot_sample_csv"]).item_id.tolist()
    pz = pd.read_csv(os.path.join(cfg["data"]["item_lists_dir"], "PILOT_DEV_ZHEN_20.csv")).item_id.tolist()
    tasks = []
    for x, e in cfg["experiments"].items():
        ids = pz if e.get("directions") == ["zhen"] else p20
        for c in e["conditions"]:
            for iid in ids:
                tasks.append(Task(f"PILOT_{x}", e["provider"], c, items[iid], 0, float(e["temperature"]), dec["top_p"], dec["max_tokens"]))
    return tasks
