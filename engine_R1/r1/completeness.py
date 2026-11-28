"""MASTER stage 7: compare planned (item, condition, run, temperature) combinations with results; write RUN_COMPLETENESS_REPORT.md."""
from __future__ import annotations

import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, ".."))
API = os.path.abspath(os.path.join(ENGINE, ".."))
sys.path.insert(0, ENGINE)
sys.path.insert(0, HERE)
os.chdir(API)

import plan as P  # noqa: E402


def main():
    cfg = P.load_cfg("FROZEN_CONFIG_R1/run_config.yaml")
    items = P.load_items(cfg)
    tasks = P.all_tasks(cfg, items, list(cfg["experiments"]))
    plan = pd.DataFrame([dict(experiment=t.experiment, item_id=t.item["item_id"], condition=t.condition, run=t.run,
                              temperature=float(t.temperature), split=t.item["split"], direction=t.item["direction"]) for t in tasks])
    rows, miss_all = [], []
    for x, e in cfg["experiments"].items():
        p = plan[plan.experiment.str.endswith(x) | (plan.experiment == x)]
        f = os.path.join(e["dir"], "raw_results.csv")
        r = pd.read_csv(f, low_memory=False) if os.path.exists(f) else pd.DataFrame(columns=["item_id", "condition", "run", "temperature", "status", "overall_score", "gemba_raw_score"])
        r = r.drop_duplicates(["item_id", "condition", "run", "temperature"], keep="last")
        r["temperature"] = r.temperature.astype(float)
        m = p.merge(r[["item_id", "condition", "run", "temperature", "status", "overall_score", "gemba_raw_score"]], how="left",
                    on=["item_id", "condition", "run", "temperature"])
        sc = m.gemba_raw_score if x == "E" else m.overall_score
        for (c, run, T), g in m.groupby(["condition", "run", "temperature"]):
            gs = sc.loc[g.index]
            rows.append(dict(experiment=x, condition=c, run=run, temperature=T, planned=len(g), completed=int((g.status == "completed").sum()),
                             failed=int((g.status == "failed").sum()), absent=int(g.status.isna().sum()), scored=int(gs.notna().sum()),
                             missing_rate=1 - (g.status == "completed").mean(), score_missing_rate=1 - gs.notna().mean()))
        miss_all.append(m[m.status != "completed"][["experiment", "item_id", "condition", "run", "temperature"]].assign(experiment=x))
    T = pd.DataFrame(rows)
    tot = dict(planned=int(T.planned.sum()), expected_R3=sum(e["expected_calls"] for e in cfg["experiments"].values()),
               completed=int(T.completed.sum()), not_completed=int(T.planned.sum() - T.completed.sum()), scored=int(T.scored.sum()))
    tot["missing_rate"] = tot["not_completed"] / tot["planned"]
    M = pd.concat(miss_all)
    M.to_csv("RUN_MISSING_COMBINATIONS.csv", index=False)
    st = json.load(open("STATUS.json"))
    with open("RUN_COMPLETENESS_REPORT.md", "w", encoding="utf-8") as f:
        f.write("# RUN_COMPLETENESS_REPORT（MASTER 阶段 7）\n\n")
        f.write(f"- 计划组合（条目 × 条件 × 运行 × 温度）：{tot['planned']:,}（R3 2.5 合计 {tot['expected_R3']:,}）\n")
        f.write(f"- 完成：{tot['completed']:,}；未完成（失败或缺失）：{tot['not_completed']:,}；缺失率 {tot['missing_rate']:.4%}\n")
        f.write(f"- 有分数：{tot['scored']:,}（完成但无分数 = 修复后仍无法解析，计为分数缺失）\n")
        f.write(f"- 补跑轮数：见 STATUS.json（stage_complete_finished_utc = {st.get('stage_complete_finished_utc')}）；仍缺失的组合清单：`RUN_MISSING_COMBINATIONS.csv`\n\n")
        f.write("## 按实验 × 条件 × 运行 × 温度\n\n" + T.to_markdown(index=False, floatfmt=".4f") + "\n\n数据来源：`EXP_*/raw_results.csv` 与 `FROZEN_CONFIG_R1/run_config.yaml` 生成的计划。\n")
    print(json.dumps(tot, indent=1))


if __name__ == "__main__":
    main()
