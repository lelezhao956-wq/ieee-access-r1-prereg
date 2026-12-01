"""Plan 9: N1 mapping, N2 rater aggregation, N8 direction-confusion keywords, wrong-label effect (G), prompt language 2x2 (H),
M5 July vs new, S7 mixed model, N5 provenance, N6 July filler, N11 error-case selection, N12 prompt appendix."""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re

import numpy as np
import pandas as pd

from an_primary import COLS, endpoints
from common import (ANA, API, EXP_DIRS, MAIN3, OUT, R1, TAB, hs_from_p, items, metrics, paired, results, src, wide, write_table, dump)

KW = re.compile("|".join([r"未翻译成中文", r"译文是英文.{0,20}(错误|丢失|未)", r"应.{0,10}翻译.{0,10}中文",
                          r"源文是中文.{0,15}译文.{0,10}英文", r"翻译方向.{0,10}反"]))   # scripts/32_error_analysis_selection.py lines 101-102 (DIRECTION_CONFUSION_PATTERNS, defined on lines 99-104)
JULY = os.path.join(R1, "B_逐条分数与校准")


def july(split):
    d = pd.read_csv(os.path.join(JULY, f"7.25eswa__{split}_run.csv"), encoding="utf-8-sig")
    d["score"] = pd.to_numeric(d.overall_score, errors="coerce")
    return d


def response_text(x, row):
    try:
        return json.load(open(os.path.join(API, EXP_DIRS[x], row.raw_response_path)))["final_response_used_for_scoring"] or ""
    except Exception:
        return ""


def main():
    it = items()
    H = it.human_score
    summary = {}
    W1 = wide("A", run=1, temperature=0.7, split="holdout")

    # ---------------- N1 mapping sensitivity
    rows, erows = [], []
    maps = {"cap5": lambda p: hs_from_p(p, 5), "cap10 (原定义)": lambda p: hs_from_p(p, 10), "cap15": lambda p: hs_from_p(p, 15),
            "cap25": lambda p: hs_from_p(p, 25), "exp: 1+4·exp(−p/5)": lambda p: 1 + 4 * np.exp(-p / 5)}
    for name, f in maps.items():
        Hm = pd.Series(f(it.mqm_penalty.values), index=it.index)
        for c in MAIN3:
            r = metrics(W1[c].values, Hm.loc[W1.index].values)
            rows.append(dict(mapping=name, condition=c, **{k: r[k] for k in ("n", "bias", "mae", "rmse", "spearman")}))
        E, _ = endpoints(W1, Hm, scope="HOLDOUT 两方向", label=f"human={name}")
        erows.append(E)
    write_table(pd.DataFrame(rows), "T50_N1_mapping_metrics", "N1 映射敏感性：不同上限 / 函数形式下的偏差、MAE、RMSE", src("A", run=1, temperature=0.7),
                "人工分数由语料 mqm_penalty 重新换算；LLM 分数不变。")
    N1 = pd.concat(erows)
    write_table(N1[[c for c in COLS if c in N1]], "T51_N1_mapping_endpoints", "N1 映射敏感性下的 P1–P4", src("A", run=1, temperature=0.7))
    summary["N1_verdicts"] = N1.groupby("scores").apply(lambda g: dict(zip(g.endpoint, g.verdict))).to_dict()

    # ---------------- N2 rater aggregation (ADDENDUM_1 variants) on EXP_A run 1
    V = pd.read_csv(os.path.join(ANA, "ADDENDUM1_A1_N2", "N2_human_score_variants.csv")).set_index("item_id")
    rows = []
    for var in ["hs_mean_penalty__corpus", "hs_median_penalty", "hs_mean_of_rater_scores"]:
        for scope, d in (("HOLDOUT 两方向", None), ("HOLDOUT EN→ZH", "enzh")):
            W = wide("A", run=1, temperature=0.7, split="holdout", direction=d)
            E, _ = endpoints(W, V[var], scope=scope, label=f"human={var}")
            rows.append(E)
    N2 = pd.concat(rows)
    write_table(N2[[c for c in COLS if c in N2]], "T52_N2_rater_aggregation_endpoints",
                "N2 标注者合并方式的敏感性（取代 7 月临时版本；实验 A 第 1 次运行）",
                src("A", run=1, temperature=0.7) + "；合并方式变体：ADDENDUM1_A1_N2/N2_human_score_variants.csv（D-34）",
                "ZH→EN 只有 1 位标注者，三种方式相同；只有 EN→ZH 的人工分数变化。")
    summary["N2_verdicts"] = N2.groupby(["scores", "scope"]).apply(lambda g: dict(zip(g.endpoint, g.verdict))).reset_index().astype(str).values.tolist()

    # ---------------- N8 direction-confusion keywords
    rows, flagged = [], {}
    for x in ("A", "G", "H", "Q"):
        d = results(x)
        d = d[(d.run == 1) & d.split.isin(["valid", "holdout"]) & (d.direction == "zhen")]
        for c, g in d.groupby("condition"):
            hits = [i for i, r in zip(g.item_id, g.itertuples()) if KW.search(response_text(x, r))]
            rows.append(dict(source=f"R1 EXP_{x} run1", condition=c, n_zhen=len(g), hits=len(hits), rate=len(hits) / max(len(g), 1)))
            if x == "A":
                flagged[c] = set(hits)
    for split in ("valid", "holdout"):
        J = july(split)
        J = J[J.direction == "zhen"]
        for c, g in J.groupby("condition"):
            hits = g.raw_json.fillna("").map(lambda s: bool(KW.search(str(s)))).sum()
            rows.append(dict(source=f"July {split}", condition=c, n_zhen=len(g), hits=int(hits), rate=hits / len(g)))
    J = pd.concat([july("valid"), july("holdout")])
    J = J[J.direction == "zhen"]
    for c, g in J.groupby("condition"):
        hits = g.raw_json.fillna("").map(lambda s: bool(KW.search(str(s)))).sum()
        rows.append(dict(source="July VALID+HOLDOUT (对照 49/798、46/798)", condition=c, n_zhen=len(g), hits=int(hits), rate=hits / len(g)))
    write_table(pd.DataFrame(rows), "T53_N8_direction_keywords", "N8 方向混淆关键词命中率（ZH→EN，VALID+HOLDOUT）",
                "数据来源：EXP_{A,G,H,Q}/raw_response/*.json 的 final_response_used_for_scoring；7 月：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv 的 raw_json",
                "关键词：scripts/32_error_analysis_selection.py 第 101–102 行的 5 条正则（DIRECTION_CONFUSION_PATTERNS，定义在第 99–104 行）：" + " | ".join(p for p in KW.pattern.split("|")))
    union = set().union(*flagged.values()) if flagged else set()
    E8, _ = endpoints(W1.drop(index=[i for i in union if i in W1.index]), H, scope=f"HOLDOUT，剔除 A run1 所有条件被标记条目的并集（{len(union)} 条，VALID+HOLDOUT）", label="EXP_A run1")
    write_table(E8[[c for c in COLS if c in E8]], "T54_N8_endpoints_excluding_flagged", "N8 剔除被标记条目后的 P1–P4", src("A", run=1, temperature=0.7))
    summary["N8_union_flagged"] = len(union)

    # ---------------- wrong direction label (EXP_G vs EXP_A run 1, ZH->EN VALID+HOLDOUT)
    rows = []
    WA = wide("A", run=1, temperature=0.7, split=["valid", "holdout"], direction="zhen")
    WG = wide("G", run=1, temperature=0.7)
    for c in MAIN3:
        m = WG[[f"{c}_WRONGLABEL"]].join(WA[[c]]).join(H.rename("h")).dropna()
        for r in paired(m[f"{c}_WRONGLABEL"] - m.h, m[c] - m.h, label=f"{c}: WRONGLABEL − correct"):
            if r["stat"] in ("dmae", "dbias"):
                r.update(mae_wrong=(m[f"{c}_WRONGLABEL"] - m.h).abs().mean(), mae_correct=(m[c] - m.h).abs().mean(),
                         bias_wrong=(m[f"{c}_WRONGLABEL"] - m.h).mean(), bias_correct=(m[c] - m.h).mean())
                rows.append(r)
    G = pd.DataFrame(rows)
    write_table(G, "T55_wronglabel_effect", "方向标签错误的影响：实验 G（错误标签）− 实验 A run1（正确标签），ZH→EN 798 条", src("A", "G", run=1, temperature=0.7))
    # endpoints under wrong labels (ZH->EN only)
    EG, _ = endpoints(WG.rename(columns=lambda c: c.replace("_WRONGLABEL", "")), H, scope="VALID+HOLDOUT ZH→EN，错误标签", label="EXP_G")
    EA, _ = endpoints(WA, H, scope="VALID+HOLDOUT ZH→EN，正确标签", label="EXP_A run1")
    T = pd.concat([EA, EG])
    write_table(T[[c for c in COLS if c in T]], "T56_wronglabel_endpoints", "错误 / 正确方向标签下的 P1–P4（ZH→EN）", src("A", "G", run=1, temperature=0.7))

    # ---------------- prompt language 2x2 (EXP_A run1 Chinese vs EXP_H English)
    rows, prow = [], []
    for split in ("holdout", "valid"):
        for d in ("enzh", "zhen"):
            WZ = wide("A", run=1, temperature=0.7, split=split, direction=d)
            WE = wide("H", run=1, temperature=0.7, split=split, direction=d).rename(columns=lambda c: c.replace("_EN", ""))
            for lang, W in (("zh", WZ), ("en", WE)):
                for c in MAIN3:
                    r = metrics(W[c].values, H.loc[W.index].values)
                    rows.append(dict(split=split, direction=d, prompt_lang=lang, condition=c, **{k: r[k] for k in ("n", "bias", "mae", "rmse", "spearman")}))
                for cmp in ("baseline_flat", "matched_length_flat"):
                    m = W[["four_d_full", cmp]].join(H.rename("h")).dropna()
                    for r in paired(m.four_d_full - m.h, m[cmp] - m.h, label=f"four_d_full − {cmp}"):
                        if r["stat"] in ("dmae", "dbias", "dabsbias"):
                            prow.append(dict(split=split, direction=d, prompt_lang=lang, **r))
    write_table(pd.DataFrame(rows), "T57_prompt_language_2x2_metrics", "prompt 语言（中 / 英）× 方向 的指标", src("A", "H", run=1, temperature=0.7))
    write_table(pd.DataFrame(prow)[["split", "direction", "prompt_lang", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "equiv_0.10"]],
                "T58_prompt_language_2x2_paired", "prompt 语言 2×2 中 four_d_full 相对两个对照的配对差", src("A", "H", run=1, temperature=0.7),
                "英文 prompt 由 Claude Code 翻译、自动检查，尚待作者审定（MASTER 第 2 节）；如作者实质修改，只重跑实验 H。")

    # ---------------- M5 July vs new, by direction
    rows = []
    for split in ("valid", "holdout"):
        J = july(split)
        J = J[J.status == "completed"]
        WA = wide("A", run=1, temperature=0.7, split=split)
        WG = wide("G", run=1, temperature=0.7, split=split).rename(columns=lambda c: c.replace("_WRONGLABEL", ""))
        for d in ("enzh", "zhen"):
            for c in MAIN3:
                j = J[(J.direction == d) & (J.condition == c)].set_index("item_id").score.dropna()
                srcs = [("July (deepseek-chat, max_tokens 512" + ("，标签正确)" if d == "enzh" else "，标签错误)"), j),
                        ("R1 EXP_A run1 (deepseek-flash, 标签正确)", WA.loc[it.loc[WA.index, "direction"] == d, c].dropna())]
                if d == "zhen":
                    srcs.append(("R1 EXP_G (deepseek-flash, 标签错误)", WG[c].dropna()))
                for lab, s in srcs:
                    r = metrics(s.values, H.loc[s.index].values)
                    rows.append(dict(split=split, direction=d, condition=c, source=lab, **{k: r[k] for k in ("n", "bias", "mae", "rmse", "spearman")}))
    M5 = pd.DataFrame(rows)
    dec = []
    for (split, c), g in M5[M5.direction == "zhen"].groupby(["split", "condition"]):
        g = g.set_index("source")
        jl, gg, aa = g.iloc[0], g.loc["R1 EXP_G (deepseek-flash, 标签错误)"], g.loc["R1 EXP_A run1 (deepseek-flash, 标签正确)"]
        dec.append(dict(split=split, condition=c, metric="bias", total_change=aa.bias - jl.bias, model_version=gg.bias - jl.bias, label_fix=aa.bias - gg.bias))
        dec.append(dict(split=split, condition=c, metric="mae", total_change=aa.mae - jl.mae, model_version=gg.mae - jl.mae, label_fix=aa.mae - gg.mae))
    write_table(M5, "T59_M5_july_vs_new", "M5 7 月与新结果按方向对照（附录 F）",
                "数据来源：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv（7 月）；" + src("A", "G", run=1, temperature=0.7))
    write_table(pd.DataFrame(dec), "T60_M5_decomposition_zhen", "M5 ZH→EN 变化分解：模型版本（G − 7 月）与标签修正（A − G）",
                "数据来源同 T59", "EN→ZH 7 月标签本来正确，新旧差异 ≈ 模型版本（deepseek-chat → deepseek-flash）+ max_tokens 512 → 1024。")

    # ---------------- S7 mixed-effects model
    import statsmodels.formula.api as smf
    d = results("A")
    d = d[(d.run == 1) & (d.split == "holdout") & d.condition.isin(MAIN3)].dropna(subset=["score"]).copy()
    d["e"] = d.score.values - H.loc[d.item_id].values
    d["ae"] = d.e.abs()
    d["doc"] = it.loc[d.item_id, "document_id"].astype(str).values
    d["sys"] = it.loc[d.item_id, "system"].astype(str).values
    d["condition"] = pd.Categorical(d.condition, categories=MAIN3[::-1] if False else ["baseline_flat", "matched_length_flat", "four_d_full"])
    d["one"] = 1
    rows = []
    for y in ("e", "ae"):
        for spec, vc in (("item+doc+system", {"item": "0 + C(item_id)", "doc": "0 + C(doc)", "sys": "0 + C(sys)"}),
                         ("item+doc", {"item": "0 + C(item_id)", "doc": "0 + C(doc)"}), ("item", {"item": "0 + C(item_id)"})):
            try:
                md = smf.mixedlm(f"{y} ~ C(condition, Treatment('four_d_full')) * C(direction)", d, groups="one", vc_formula=vc, re_formula="0")
                fr = md.fit(reml=True, method="lbfgs")
                if not fr.converged:
                    raise RuntimeError("not converged")
                for name, est in fr.fe_params.items():
                    ci = fr.conf_int().loc[name]
                    rows.append(dict(outcome=y, random_effects=spec, term=name, estimate=est, ci95_lo=ci[0], ci95_hi=ci[1], p=fr.pvalues[name]))
                for k, v in zip(md.exog_vc.names if hasattr(md, "exog_vc") else vc.keys(), fr.vcomp):
                    rows.append(dict(outcome=y, random_effects=spec, term=f"variance component: {k}", estimate=v))
                break
            except Exception as ex:
                rows.append(dict(outcome=y, random_effects=spec, term=f"FAILED: {type(ex).__name__}: {str(ex)[:80]}"))
    write_table(pd.DataFrame(rows), "T61_S7_mixed_model", "S7 混合效应模型（HOLDOUT，A run1，三个主条件；参照组 four_d_full）",
                src("A", run=1, temperature=0.7),
                "e = LLM − 人工；ae = |e|。固定效应：条件 × 方向；随机效应：条目、文档、系统交叉随机截距（statsmodels MixedLM，常数分组 + 方差分量）。不收敛时依次去掉系统、文档。"
                "条件系数为相对 four_d_full 的差：系数 > 0 表示该条件的 e / |e| 比 four_d_full 大（ZH→EN 等方向的差异见交互项）。")

    # ---------------- N6 July filler (EN->ZH focus) vs new EXP_D
    C = os.path.join(R1, "C_运行记录与filler")
    jf = pd.concat([pd.read_csv(os.path.join(C, "7.25eswa__experiment__filler_ablation_valid", "checkpoint", "filler_ablation_valid_run.csv"), encoding="utf-8-sig"),
                    pd.read_csv(os.path.join(C, "7.25eswa__experiment__filler_ablation_valid_d1v2", "checkpoint", "filler_D1_v2_run.csv"), encoding="utf-8-sig")
                    .assign(condition="filler_D1_v2")])
    ja = pd.read_csv(os.path.join(C, "7.25eswa__experiment__ablation_valid", "checkpoint", "ablation_valid_run.csv"), encoding="utf-8-sig")
    jv = july("valid")
    for t in (jf, ja):
        t["score"] = pd.to_numeric(t.overall_score, errors="coerce")
    rows = []
    ref = {"July four_d_full (ablation 同期对照)": ja[ja.condition == "four_d_full"].set_index("item_id").score,
           "July four_d_full (VALID 主运行)": jv[jv.condition == "four_d_full"].set_index("item_id").score}
    for d in ("enzh", "zhen", "both"):
        for fc in sorted(jf.condition.unique()):
            f = jf[jf.condition == fc].set_index("item_id").score
            for lab, r4 in ref.items():
                m = pd.DataFrame({"f": f, "r": r4}).join(H.rename("h")).join(it.direction).dropna()
                if d != "both":
                    m = m[m.direction == d]
                for rr in paired(m.f - m.h, m.r - m.h, label=f"July {fc} − {lab}"):
                    if rr["stat"] in ("dmae", "dbias"):
                        rows.append(dict(source="July", direction=d, **rr))
        WA, WD = wide("A", run=1, temperature=0.7, split="valid"), wide("D", run=1, temperature=0.7, split="valid")
        for dn in ("D1", "D2", "D3", "D4"):
            m = WD[[f"filler_{dn}"]].join(WA.four_d_full).join(H.rename("h")).join(it.direction).dropna()
            if d != "both":
                m = m[m.direction == d]
            for rr in paired(m[f"filler_{dn}"] - m.h, m.four_d_full - m.h, label=f"R1 filler_{dn} − four_d_full (VALID run1)"):
                if rr["stat"] in ("dmae", "dbias"):
                    rows.append(dict(source="R1 EXP_D", direction=d, **rr))
    write_table(pd.DataFrame(rows)[["source", "direction", "comparison", "stat", "n", "estimate", "ci95_lo", "ci95_hi", "wilcoxon_p", "equiv_0.10"]],
                "T62_N6_july_filler_vs_new", "N6 用 7 月日志重新分析 filler 对照（重点 EN→ZH），与新实验 D 对比（VALID）",
                "数据来源：C_运行记录与filler/7.25eswa__experiment__filler_ablation_valid{,_d1v2}/checkpoint/*.csv、ablation_valid/checkpoint/ablation_valid_run.csv、"
                "B_逐条分数与校准/7.25eswa__valid_run.csv；" + src("A", "D", run=1, temperature=0.7),
                "7 月 ZH→EN 条目的方向标签错误（F-1），所以 7 月结论以 EN→ZH 为准。")

    # ---------------- N11 error-case selection (IDs and numbers only; qualitative reading left to the author)
    m = W1[MAIN3].join(it[["direction", "human_score", "dominant_dim", "system"]]).dropna(subset=["four_d_full"])
    m["e_4d"] = m.four_d_full - m.human_score
    sel = pd.concat([m.nlargest(25, "e_4d").assign(kind="largest over-estimate"), m.nsmallest(25, "e_4d").assign(kind="largest under-estimate")])
    sel.reset_index().to_csv(os.path.join(TAB, "T63_N11_error_cases_selection.csv"), index=False)
    byd = m.groupby(["direction", "dominant_dim"]).agg(n=("e_4d", "size"), bias_4d=("e_4d", "mean"), mae_4d=("e_4d", lambda s: s.abs().mean())).reset_index()
    write_table(byd, "T64_N11_error_by_dominant_dim", "N11 four_d_full 误差按方向 × 主导错误维度（dominant_dim）", src("A", run=1, temperature=0.7),
                "逐条定性分析的候选条目（只含 ID 与分数）：T63_N11_error_cases_selection.csv；阅读原文和回复由作者完成。")

    # ---------------- N12 prompt appendix (from the locked config)
    pd_ = os.path.join(API, "FROZEN_CONFIG_R1", "prompts")
    with open(os.path.join(OUT, "N12_PROMPT_APPENDIX.md"), "w", encoding="utf-8") as f:
        f.write("# N12 prompt 附录（取自锁定的 FROZEN_CONFIG_R1/prompts，{SOURCE}/{TRANSLATION} 为占位符）\n\n")
        f.write("每个条件、每个方向实际发送的消息模板。英文版（*_EN）由 Claude Code 翻译，尚待作者审定。GEMBA-MQM 取自 GEMBA a7a7eff（CC BY-SA 4.0）。\n\n")
        for p in sorted(glob.glob(os.path.join(pd_, "*.json"))):
            j = json.load(open(p, encoding="utf-8"))
            f.write(f"## {os.path.basename(p)[:-5]}\n\n")
            if "by_direction" in j:
                f.write(f"- kind: {j['kind']}；prompt_lang: {j['prompt_lang']}；label_mode: {j['label_mode']}\n\n")
                for d, v in j["by_direction"].items():
                    f.write(f"### {d}（标签：{' → '.join(v['labels'])}）\n\n")
                    for msg in v["messages"]:
                        f.write(f"**{msg['role']}**\n\n````text\n{msg['content']}\n````\n\n")
            else:
                f.write("````json\n" + json.dumps(j, ensure_ascii=False, indent=2) + "\n````\n\n")

    # ---------------- N5 provenance audit: every table -> source -> runs -> n; raw file hashes
    rows = []
    for x, dname in EXP_DIRS.items():
        p = os.path.join(API, dname, "raw_results.csv")
        d = results(x)
        rows.append(dict(item=f"EXP_{x}", file=f"20_补充实验_API/{dname}/raw_results.csv", sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(),
                         rows=len(d), completed=int((d.status == "completed").sum()), scored=int(d.score.notna().sum()),
                         runs=",".join(map(str, sorted(d.run.unique()))), temperatures=",".join(map(str, sorted(d.temperature.unique())))))
    for md in sorted(glob.glob(os.path.join(TAB, "*.md"))):
        lines = open(md, encoding="utf-8").read().split("\n")
        rows.append(dict(item=os.path.basename(md)[:-3], file="R1_ANALYSIS/tables/" + os.path.basename(md), sha256="", rows=np.nan,
                         completed=np.nan, scored=np.nan, runs="", temperatures="", title=lines[0].lstrip("# "), source=lines[2] if len(lines) > 2 else ""))
    write_table(pd.DataFrame(rows), "T00_N5_provenance", "N5 数据来源审计：原始结果文件（SHA-256、行数、运行编号）与每张表的来源",
                "数据来源：本目录全部表格的表头；7 月数据情况见 IEEE_RESUBMIT_DATA_INVENTORY.md 第 C 节（含 F-6：原始 HOLDOUT checkpoint 仍存在）")
    dump(summary, "summary_misc.json")
    return summary


if __name__ == "__main__":
    print(main())
