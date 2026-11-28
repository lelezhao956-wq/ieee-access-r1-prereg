"""MASTER stage 4: evaluate the pilot against the pass criteria.

Per setting (experiment x condition x temperature) and overall:
parse success >= 95%, truncation (finish_reason=length) <= 2%, response model
all as expected, no reasoning content, actual cost within +-50% of the dry-run
estimate (per-call estimate of the matching experiment x number of pilot calls).
Does NOT read or compare human scores. Writes PILOT/PILOT_REPORT.md and .json.
"""
from __future__ import annotations

import glob
import json
import os
import sys

import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
API = os.path.abspath(os.path.join(HERE, "..", ".."))


def main():
    cfg = yaml.safe_load(open(os.path.join(API, "FROZEN_CONFIG_R1", "run_config.yaml"), encoding="utf-8"))
    crit = cfg["pilot"]["pass_criteria"]
    dry = json.load(open(os.path.join(API, "DRY_RUN", "dry_run_summary.json")))["experiments"]
    frames = []
    for p in glob.glob(os.path.join(API, "PILOT", "PILOT_*", "raw_results.csv")):
        frames.append(pd.read_csv(p))
    df = pd.concat(frames, ignore_index=True)
    df["exp"] = df["experiment"].str.replace("PILOT_", "", regex=False)
    df["expected_model"] = df["provider"].map({k: v["expected_model"] for k, v in cfg["providers"].items()})
    rows = []
    for (x, c, t), g in df.groupby(["exp", "condition", "temperature"]):
        n = len(g)
        done = g[g.status == "completed"]
        est_per_call = (dry[x]["cost_cny"].get("offpeak_cache0") or dry[x]["cost_cny"].get("qwen_no_cache_discount")) / dry[x]["calls"]
        rows.append(dict(
            experiment=x, condition=c, temperature=t, provider=g.provider.iloc[0], n=n,
            completed=len(done),
            parse_success=float(g.parse_ok.fillna(False).astype(bool).mean()),
            truncation=float((g.finish_reason == "length").mean()),
            model_ok=bool((done.response_model == done.expected_model).all()),
            reasoning_any=bool(g.reasoning_present.fillna(False).astype(bool).any()),
            cost_cny=float(g.cost_cny.fillna(0).sum()),
            est_cost_cny=est_per_call * n,
            mean_prompt_tokens=float(g.prompt_tokens.mean()),
            mean_completion_tokens=float(g.completion_tokens.mean()),
        ))
    r = pd.DataFrame(rows)
    r["cost_dev"] = r.cost_cny / r.est_cost_cny - 1
    r["pass"] = ((r.parse_success >= crit["parse_success_min"]) & (r.truncation <= crit["truncation_max"])
                 & r.model_ok & ~r.reasoning_any & (r.completed == r.n))
    tot_cost, tot_est = r.cost_cny.sum(), r.est_cost_cny.sum()
    by_prov = r.groupby("provider")[["cost_cny", "est_cost_cny"]].sum()
    by_prov["dev"] = by_prov.cost_cny / by_prov.est_cost_cny - 1
    overall = dict(
        settings=len(r), calls=int(r.n.sum()), completed=int(r.completed.sum()),
        parse_success=float(df.parse_ok.fillna(False).astype(bool).mean()),
        truncation=float((df.finish_reason == "length").mean()),
        model_ok=bool(r.model_ok.all()), reasoning_any=bool(r.reasoning_any.any()),
        cost_cny=float(tot_cost), est_cost_cny=float(tot_est), cost_dev=float(tot_cost / tot_est - 1),
        cost_dev_by_provider={k: float(v) for k, v in by_prov.dev.items()},
        settings_failing=r.loc[~r["pass"], ["experiment", "condition", "temperature"]].to_dict("records"),
    )
    overall["cost_ok"] = all(abs(v) <= crit["cost_deviation_max"] for v in overall["cost_dev_by_provider"].values())
    overall["pass"] = bool(r["pass"].all() and overall["cost_ok"])
    out = os.path.join(API, "PILOT")
    r.to_csv(os.path.join(out, "PILOT_BY_SETTING.csv"), index=False)
    json.dump(overall, open(os.path.join(out, "PILOT_REPORT.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(out, "PILOT_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("# 试跑报告（MASTER 阶段 4）\n\n只用 DEV 条目；不与人工分数比较；试跑数据不进入任何分析。\n\n")
        f.write(f"标准：解析成功率 ≥ {crit['parse_success_min']:.0%}；截断率 ≤ {crit['truncation_max']:.0%}；model 全部正确；"
                f"无推理内容；费用与空跑估算相差 ≤ {crit['cost_deviation_max']:.0%}（按服务商合计）。\n\n")
        f.write("## 总体\n\n```json\n" + json.dumps(overall, ensure_ascii=False, indent=1) + "\n```\n\n## 每种设置\n\n")
        f.write(r.round(4).to_markdown(index=False) + "\n\n数据来源：`PILOT/PILOT_*/raw_results.csv`、`DRY_RUN/dry_run_summary.json`\n")
    print(json.dumps(overall, ensure_ascii=False, indent=1))
    return 0 if overall["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
