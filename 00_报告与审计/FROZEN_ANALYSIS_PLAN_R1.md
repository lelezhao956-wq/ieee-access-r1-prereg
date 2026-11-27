# FROZEN_ANALYSIS_PLAN_R1 —— **已锁定（2026-11-27T21:27:08Z UTC）**

- 稿件：Access-2026-54386
- 依据：`IEEE_Access_返修方案_R3_完整版.md` 第 3 部分、第 10 部分；`STAGE1_SUPPLEMENT_R3.md` 第 4 条；MASTER_RUN_PROMPT 第 2 节
- 状态：**已锁定**，2026-11-27T21:27:08Z UTC（MASTER 阶段 5，试跑通过之后、全量运行之前）。SHA-256 见 `20_补充实验_API/FROZEN_CONFIG_R1/LOCK_MANIFEST.txt`；锁定后不再修改，改动写入 `DEVIATIONS.md` 并在论文中披露。
- 写法约定：标 **[自行补充]** 的条目是 Claude Code 为了让方案可执行而补充的细节，作者没有逐条规定过，需要作者事后审定（同时记在 `DECISIONS_LOG.md`）。

---

## 1. 数据

| 项目 | 规定 |
|---|---|
| 条目清单 | `FROZEN_CONFIG_R1/item_lists/ITEMS_{DEV,VALID,HOLDOUT}.csv`；SHA-256 见 `ITEM_LISTS_SUMMARY.json`（DEV 400 = 200/200；VALID 400 = 200/200；HOLDOUT 1,184 = EN→ZH 586 / ZH→EN 598） |
| 人工分数 | `human_score = 1 + 4 × (1 − min(p, 10)/10)`，p = mqm_penalty（语料原值，保留两位小数；与公式的最大差 0.0032，见清点报告 A 节） |
| 重复条目 | 10 组完全相同的 EN→ZH 条目（语料中 20 行；运行集合中 16 行：HOLDOUT 12、DEV 4，组号见 `ITEM_LISTS_SUMMARY.json`）。**保留**；另做敏感性分析：每组只保留 item_id 最小的一条后重算全部主要终点 |
| HOLDOUT 重叠 | 与其他划分重叠的 16 条已在 `holdout_clean.xlsx` 中剔除（1,200 → 1,184） |
| GEMBA few-shot 重合（M4） | 5 条条目的源文与 GEMBA few-shot 源文完全相同（`GEMBA_FEWSHOT_OVERLAP_EXCLUDE.csv`：S0839、S0892〔DEV〕，S0247、S1060、S1210〔HOLDOUT〕）。GEMBA 保持原样；**凡涉及 GEMBA 的比较（含校准、相关）都剔除这 5 条**，其他条件之间的比较不剔除 |
| 聚类字段 | document_id（1,984/1,984，358 个文档）、system（1,984/1,984，29 个系统）齐全 → 聚类 bootstrap、混合效应模型、系统级相关都可以做 |
| 逐个标注者的原始 MQM | **已从公开数据恢复（MASTER_ADDENDUM_1，取代 D-27）**：`google/wmt-mqm-human-evaluation@29acd69`（Apache-2.0）。按 (源文, 系统译文) 去标记、空白归一化后精确匹配，并核对 (document_id, segment_id, system)：两个方向 2,000/2,000 匹配；按标注者取均值（source_error 也计权）复现语料 mqm_penalty（3 位小数）和 human_score（2 位小数）2,000/2,000 一致（DECISIONS_LOG D-30–D-32）。EN→ZH 每条 3 位标注者（6 人轮换），ZH→EN 每条 1 位。用于 A-1 和 N2（第 9 节） |

## 2. 终点分层（M6）

### 2.1 主要终点（4 个，摘要只依据它们下结论）

数据：HOLDOUT（1,184 条，两个方向合并），实验 A 第 1 次运行（温度 0.7）。

| 编号 | 终点 | 定义（配对，只用两个条件都有分数的条目） |
|---|---|---|
| P1 | Δ偏差（four_d_full vs baseline_flat） | Δ|bias| = \|mean(e₄ᴅ)\| − \|mean(e_base)\|，e = LLM 分数 − 人工分数；同时报告带符号的 Δbias = mean(e₄ᴅ − e_base) |
| P2 | ΔMAE（four_d_full vs baseline_flat） | ΔMAE = mean(\|e₄ᴅ\|) − mean(\|e_base\|) |
| P3 | Δ偏差（four_d_full vs matched_length_flat） | 同 P1 |
| P4 | ΔMAE（four_d_full vs matched_length_flat） | 同 P2 |

负值 = four_d_full 更好。

**判定规则**

- 差异检验：配对 bootstrap 95% 置信区间（5,000 次、种子 42、百分位法）；P2、P4 另做 Wilcoxon 符号秩检验（对 \|e₄ᴅ\| − \|e_cmp\|）；P1、P3 的 p 值用 bootstrap（双侧，p = 2·min(Pr(Δ*≤0), Pr(Δ*≥0))）**[自行补充：Δ|bias| 不是逐条差的均值，Wilcoxon 不适用，所以用 bootstrap p]**。4 个终点为一个族，Holm–Bonferroni 校正。"four_d_full 更好"= Holm 校正后 p < 0.05 且置信区间在 0 的负侧。
- 等效性检验（M7）：最小有意义差异 ΔMAE = **0.10**；TOST：ΔMAE 的 90% bootstrap 置信区间完全落在 (−0.10, +0.10) 内即判为等效。±0.05 作为敏感性分析一并报告。P1、P3 用同一个 ±0.10 阈值做 TOST **[自行补充：方案只对 ΔMAE 规定了阈值，偏差沿用同一阈值]**。
- 每个终点的结论只能是：更好 / 更差 / 等效 / 无法判断（差异不显著且不等效）。

### 2.2 次要终点

1. VALID 上的 P1–P4（实验 A 第 1 次运行）。
2. Spearman、Pearson、Kendall τ_b、成对比较准确率（A-5）。
3. 校准后的比较（第 6 节）。
4. 分数段与斜率（第 7 节）。
5. 消融（实验 A，第 5 节）；filler 对照（实验 D）。
6. GEMBA-MQM（实验 E，主要对比在温度 0 下，第 8 节）；CometKiwi、COMET-22（L1、L2）。
7. 跨模型 Qwen（实验 Q）。
8. 系统级相关（A-6）。

### 2.3 探索性分析

其余全部：温度 0（实验 F）、英文 prompt（实验 H）、错误标签（实验 G）、映射敏感性（N1）、方向混淆关键词（N8）、重复性（N9）、Bland–Altman（A-2）、分数分布（A-4）、评估成本（A-7）、新旧对照（M5）、混合效应模型（S7）等。

## 3. 分数定义与解析失败（M2，3.4）

- **LLM 分数**：模型输出的 `overall_score` 字段（`parsing.py:61-65`），不由维度分数计算。JSON 无法解析时，沿用 7 月的正则回退（`parsing.py:46-50`）；无效回复先发 1 次修复请求（`run_engine.py`）。这与 7 月分析代码的用法一致（7 月对所有非空 `overall_score` 计算，未按 is_valid 过滤：`scripts/17_valid_analysis.py:145`、`20_holdout_analysis.py:129`）。所有 JSON 条件统一按此处理。
- **GEMBA 分数**：GEMBA 原始分数 s ∈ [−25, 0]（只计前 5 个错误，权重 25/5/1，上限 25）；换算 p = −s，GEMBA_1-5 = 1 + 4 × (1 − min(p, 10)/10)。同时报告原始分数与人工分数（以及与 mqm_penalty）的 Spearman 相关。
- **缺失**：API 失败、修复后仍无分数 → 缺失；配对比较只用两边都有分数的条目。按条件、方向报告：失败率、修复率、修复后仍无效率、截断率（finish_reason = length）。
- **敏感性**：(a) 缺失值替换为该条件的中位数；(b) 替换为最不利的值（对 four_d_full 取使其误差最大的 1 或 5，对比较条件取使其误差最小的值，即 \|e\| 最大 / 最小）；(c) 只用 `is_valid_schema = True` 的回复（严格有效性）。看主要终点结论是否改变。

## 4. 统计方法（3.3）

- 指标：偏差（mean e）、MAE、RMSE、Spearman ρ、Pearson r、Kendall τ_b（A-5）、成对比较准确率（A-5：同一方向内人工分数不同的所有条目对，LLM 排序方向与人工一致的比例；LLM 并列计 0.5 **[自行补充]**）。
- 置信区间：非参数 bootstrap，5,000 次，种子 42，百分位法；配对比较在条目层面成对重抽样。
- MAE 和偏差的配对比较另做 Wilcoxon 符号秩检验（对 \|e\| 差和 e 差），报告 Cohen's dz = mean(d)/sd(d)。
- 聚类 bootstrap：主要终点另做按 document_id 聚类、按 system 聚类的 bootstrap（整簇重抽样，5,000 次，种子 42）。
- 多重比较族（Holm–Bonferroni，每族内校正）：① 主要终点 P1–P4；② VALID 消融（4 个 ablate × ΔMAE、Δ偏差）；③ HOLDOUT 消融（同上）；④ filler 对照（4 个 filler_Dn vs four_d_full，以及 filler_Dn vs ablate_Dn）。其他分析只报告未校正的置信区间，标为探索性。

## 5. 消融与 filler（3.5）

- 消融效应 = ablate_Dn − four_d_full 的 ΔMAE 与 Δ偏差（配对）。先在 VALID 上看（探索），再在 HOLDOUT 上确认。
- "复现成功"：HOLDOUT 上方向与 VALID 一致，并且 Holm 校正后 p < 0.05；**同时**要求实验 A 第 1、2 次运行的 HOLDOUT 效应方向一致（R1-7）。不满足则该维度的消融结论降级为探索性（3.9 第 4 种情形）。
- filler（实验 D）：filler_Dn − four_d_full（长度不变、内容去掉）与 ablate_Dn − four_d_full（长度和内容都去掉）对比，区分"内容"与"长度"作用。D1 的 filler 文本是 7 月 v2 版（`_MLF_FILLER_D1_V2`），D2–D4 是原版，与 7 月一致。长度：filler_D1 比 four_d_full 长约 2.15%，D2–D4 为 0.5–1.1%（干跑结果），论文中报告。
- 用单次运行的噪声估计消融效应的标准误（N9）：两次运行之间同一条件分数差的方差 → 单次运行条目级噪声；报告每个消融效应相对该噪声的大小。

## 6. 校准（3.6、S1）

- 方法：截距平移、线性回归（人工分数 ~ LLM 分数，即用 LLM 分数预测人工分数）、保序回归（isotonic，超出拟合范围时截断到端点）；校准后分数截断到 [1, 5] **[自行补充：截断规则]**。
- 方案一（主方案）：在 DEV（实验 C，400 条）上拟合，分别在 VALID 和 HOLDOUT 上检验。
- 方案二（审稿人建议）：在 VALID 上拟合，在 HOLDOUT 上检验。
- 对象：baseline_flat、matched_length_flat、four_d_full（温度 0.7，实验 C 拟合 / 实验 A 第 1 次运行检验）以及 GEMBA（温度 0，实验 E 拟合与检验）。报告校准后的偏差、MAE、RMSE、Spearman，以及校准后 four_d_full 相对其他条件的配对 ΔMAE（bootstrap CI、TOST ±0.10）。
- 方向：拟合时两个方向合并（主方案）；分方向拟合作为敏感性分析 **[自行补充]**。
- **校准所需标注量曲线（S1）**：从 DEV 中无放回随机抽 25、50、100、200、400 条（每个样本量 200 次，种子 `seeds.calibration_curve_S1 = 2026112803`；400 条即全部，只有 1 种组合，仍按 200 次记录），分别拟合 baseline_flat 和 matched_length_flat 的线性校准和截距平移，在 HOLDOUT 上计算校准后 MAE；报告各样本量的中位数和 2.5%/97.5% 分位数，以及"校准后 MAE 中位数首次 ≤ four_d_full 未校准 MAE"所需的最小样本量（达不到则报告"在 400 条内未达到"）。

## 7. 分数段与斜率（3.7、A-2、A-3、A-4）

- 分段：人工分数 = 1.0 / (1, 2] / (2, 3] / (3, 4] / (4, 5]。
- **合并规则（事先写明）[自行补充]**：在 HOLDOUT 每个方向内，任一分段条目数 < 30 时，与相邻且更靠近中间的分段合并（(4,5] 并入 (3,4]，(1,2] 并入 (2,3]，1.0 不与其他段合并——如果 1.0 段 < 30，单独报告但标注"样本少"）；合并结果对所有条件相同。两个方向合并后的分析不需要合并。
- 每个条件在每一段的偏差和 95% bootstrap CI。
- 回归：LLM 分数 = a + b × 人工分数（OLS），报告斜率、截距及 bootstrap CI；条件之间斜率差用配对 bootstrap（同一组重抽样条目）检验。
- 剔除人工分数 = 1.0 的地板条目后重算主要指标。
- A-3：按分数段等权重的平均偏差 = 各段偏差的简单平均（每段权重相同）。
- A-2：Bland–Altman：每个条件的平均差（LLM − 人工）和 95% 一致性界限（mean ± 1.96 SD），横轴为 (LLM + 人工)/2；附图。
- A-4：每个条件的分数直方图与人工分数分布对比（附录 E）。

## 8. 与已有方法对比（实验 E、L1、L2；M3）

- GEMBA-MQM 的**主要对比对象是温度 0 下的三个主条件（实验 F）**：HOLDOUT 上比较偏差、MAE、Spearman、Kendall τ_b，并做配对 ΔMAE（bootstrap CI）；温度 0.7 下（实验 A 第 1 次运行）的对比作为补充。均剔除 5 条 few-shot 重合条目。
- GEMBA 用的是 deepseek-flash（原文为 GPT-4），论文中说明目的是与 4D-EF 同一个评审模型公平比较。
- CometKiwi（L1，无参考，两个方向）与 COMET-22（L2，两个方向：EN→ZH 用语料 `reference` 列，与 7 月相同；ZH→EN 用 sacrebleu 的 WMT22 zh-en 参考译文 ref:A，候选为 refA.en 时用 ref:B，严格匹配 993/1,000，MASTER_ADDENDUM_1 第 2 项，D-35；参考译文与候选完全相同的条目剔除，D-36）：报告与人工分数的 Spearman、Pearson；在 DEV 上用线性映射换算到 1–5 分后（每个方向分别在该方向的 DEV 上拟合），在 VALID、HOLDOUT 上计算偏差和 MAE。

## 9. 其他分析（3.8、3.8a）

| 分析 | 方法 |
|---|---|
| N1 映射敏感性 | 人工分数上限 c 分别取 5、15、25：1 + 4 × (1 − min(p, c)/c)；另一种函数形式：1 + 4 × exp(−p/5) **[自行补充：函数形式]**。重新计算三个主条件的偏差、MAE、RMSE 和 P1–P4。注意：上限变化会改变人工分数的分布，LLM 分数不变 |
| N2 标注者合并方式 | EN→ZH 的 human_score 按三种方式重算：均值罚分后换算（语料原定义）、中位数罚分后换算、逐标注者先换算再取均值；ZH→EN 不变（单标注者）。每种方式下重算 P1–P4（HOLDOUT 两方向合并，另报 EN→ZH 单独），判定规则同第 2.1 节；结论是否改变即为敏感性结果。数据 `10_补充分析_无API/ADDENDUM1_A1_N2/N2_human_score_variants.csv`（D-34） |
| A-1 标注者间一致性 | EN→ZH 三位标注者两两之间（条目内按 rater_id 记 A/B/C）在 1–5 分上的 Pearson、Spearman、MAE，95% bootstrap CI（5,000 次、种子 42）；另报每位标注者 vs 其余两位均值、按标注者身份的 6 对。范围：EN→ZH 全部 / HOLDOUT / VALID / DEV。作为 LLM 指标的人–人参照（D-33） |
| 分方向 | 方向 × 划分 × 条件的全部指标；主要终点分方向重算 |
| N8 方向混淆关键词 | 关键词列表（`scripts/32_error_analysis_selection.py:97-102` 的 5 条正则）公开；在 `final_response_used_for_scoring` 中扫描；所有条件被标记条目的并集统一剔除后重算主要终点；与 7 月命中率（49/798、46/798）对比 |
| 方向错误的影响 | 实验 G（错误标签）vs 实验 A 第 1 次运行（正确标签），在 VALID+HOLDOUT 的 798 条 ZH→EN 上，三个主条件分别做配对 ΔMAE、Δ偏差 |
| prompt 语言 | 中文（实验 A 第 1 次运行）/ 英文（实验 H）prompt × EN→ZH / ZH→EN 的 2×2：每格报告三个主条件的指标，以及 four_d_full − baseline_flat、four_d_full − matched 的配对差 |
| N9 重复性 | 实验 A 第 1、2 次运行（VALID、HOLDOUT）与实验 B（VALID 第 3 次）：两两之间的相关、完全相同比例、差 ≥ 1 分的比例、ICC(2,1)（双向随机、绝对一致）**[自行补充：ICC 类型]** |
| 温度 0 | 实验 F 的主要指标；100 条重复（实验 F 第 2 次）输出完全相同（回复全文逐字相同 / 分数相同）的比例；GEMBA 同理（实验 E 第 2 次） |
| 跨模型 | 实验 Q 上重复 P1–P4 |
| A-6 系统级相关 | 每个方向内，按 system 汇总（条目数 ≥ 5 的系统 **[自行补充]**）平均 LLM 分数与平均人工分数，报告 Pearson、Spearman、Kendall |
| A-7 评估成本 | 每个条件每次评估的平均输入 / 输出 token、平均耗时、平均费用（按实际 usage 和调用时段价格） |
| S7 混合效应模型 | 结果变量：e（偏差）和 \|e\|（绝对误差），分别建模；固定效应：条件、方向、条件×方向；随机效应：条目、文档、系统（交叉随机截距；statsmodels MixedLM，以常数分组 + 三个方差分量实现）**[自行补充：实现方式]**。不收敛时依次去掉系统、文档随机效应并报告 |
| M5 新旧对照 | 7 月与新结果按方向分开对照（附录 F）。EN→ZH：7 月标签本来正确，新旧差异主要来自模型版本（deepseek-chat → deepseek-flash）与 max_tokens 512 → 1024；ZH→EN：差异来自标签修正 + 模型版本。用实验 G（新模型 + 错误标签）分离：ZH→EN 上 (7 月 − G) ≈ 模型版本作用，(G − A) ≈ 标签修正作用 |
| 重复条目敏感性 | 第 1 节 |
| fingerprint 协变量 | 若运行中 system_fingerprint 改变，加入"fingerprint 段"作为协变量，检查主要终点在各段内是否一致 |
| 数据污染（S6） | 只在局限性中讨论，不做分析 |

## 10. 结果的几种可能与相应写法（3.9）

判定依据（按顺序检查）**[自行补充：把 3.9 的文字情形写成可操作的判定条件]**：

| 情形 | 判定条件 | 论文写法 |
|---|---|---|
| 1. 主张成立 | P1、P3 中 four_d_full 至少相对一个比较条件"更好"，且校准后（方案一，HOLDOUT）four_d_full 的 ΔMAE 相对两个比较条件都"更好" | 主张成立，加上"不只是整体平移"的证据 |
| 2. 偏差减少、校准后 MAE 优势消失 | P1 或 P3"更好"，但校准后 ΔMAE 为"等效"或"无法判断" | 贡献改写为"不需要人工标注就能减少偏差"；报告排序方面的变化 |
| 3. 偏差减少明显变小或消失 | P1、P3 都不是"更好"，或 \|Δbias\| 的点估计 < 0.10 | 如实报告；重心改为验证方案本身，以及方向错误、模型版本对结论的影响 |
| 4. 消融不一致 | 任一维度的消融效应在第 1、2 次运行间方向不一致 | 消融部分降级为探索性结果（可与情形 1–3 同时出现） |

## 11. 输出

- 每张表：CSV + Markdown；图：PNG（300 dpi）+ PDF；每张表 / 图注明数据来源文件和运行编号（实验、run、温度）。
- 输出目录：`R1/10_补充分析_无API/`。
