# MASTER_ADDENDUM_1 执行报告（2026-11-28）

两项都没有调用评分 API。API 部分仍停在阶段 2（两个密钥都返回 HTTP 401，见 `20_补充实验_API/HALT_REPORT.md`）。
所有自动做出的决定见 `20_补充实验_API/DECISIONS_LOG.md` 中的 D-29 至 D-36。

---

## 第 1 项：A-1 标注者间一致性、N2 标注者合并方式（取代 D-27）

### 1.1 原始数据

- 来源：`google/wmt-mqm-human-evaluation`，提交 `29acd6999aaea3586378c9dcb58d8cc4820cede3`（main 最新，2026-07-29），许可 Apache-2.0
  - https://github.com/google/wmt-mqm-human-evaluation/blob/29acd6999aaea3586378c9dcb58d8cc4820cede3/generalMT2022/enzh/mqm_generalMT2022_enzh.tsv
  - https://github.com/google/wmt-mqm-human-evaluation/blob/29acd6999aaea3586378c9dcb58d8cc4820cede3/generalMT2022/zhen/mqm_generalMT2022_zhen.tsv
- 本地副本：`20_补充实验_API/third_party/wmt22_mqm_29acd69/`（含 SHA256SUMS.txt，**DO_NOT_PUBLISH**）
- EN→ZH：26,481 个片段，每个片段 3 位标注者（共 6 人，分两组轮换：rater1/2/6、rater3/4/5）。ZH→EN：本语料用到的片段每个只有 1 位标注者。

### 1.2 匹配（ADDENDUM 1.2）

| 方向 | 语料条数 | 文本精确匹配 | 同时匹配 (document_id, segment_id, system) | 匹配率 |
|---|---|---|---|---|
| EN→ZH | 1,000 | 1,000 | 1,000 | **100%** |
| ZH→EN | 1,000 | 1,000 | 1,000 | **100%** |

文本先去掉 `<v>`/`</v>` 错误标记、合并空白。各标注者的标记位置不同，去标记后的文本有时差一个空格，所以只要与任一标注者的版本相同就算匹配（D-32）。

### 1.3 合并方式核实与复现（ADDENDUM 1.3）

- **构建代码找不到**：这台 Mac 和 R1 中都没有从 WMT22 抽出 2,000 条的脚本（清点报告 A 节第 2 条）。能找到的文字依据是语料内嵌 README 第 13 行："mqm_penalty uses full MQM weights (minor=1, punctuation-minor=0.1, major=5, non-translation=25), **averaged across available raters**"。公式在 `99_脚本/7.25eswa/scripts/01_audit_corpus.py:36-38`。
- **实证复现**：每位标注者的罚分 = 错误权重之和，按标注者取均值，再用 `1 + 4(1 − min(p,10)/10)` 换算。

| 检查 | EN→ZH | ZH→EN |
|---|---|---|
| mqm_penalty 保留 3 位小数后相等 | 1,000/1,000 | 1,000/1,000 |
| human_score 保留 2 位小数后相等 | 1,000/1,000 | 1,000/1,000 |
| human_score 最大绝对差 | 0.0033（语料对罚分取整造成） | 0 |
| `rater_disagreement_sd` = 3 位标注者罚分的样本标准差（ddof=1），差 < 0.01 | 1,000/1,000 | —（单标注者，为 0） |

细节：`source_error` 类错误也按严重度计权，才能完全复现（不计权时 EN→ZH 只有 98.5% 在 0.05 以内）。结论：**语料中的 human_score 就是"三位标注者的罚分取均值，再截断换算"**。论文 IV-A 可以据此写明合并方式。

### 1.4 A-1：EN→ZH 标注者两两之间的一致性（1–5 分）

表：`ADDENDUM1_A1_N2/A1_interrater_agreement.{csv,md}`、`A1_rater_identity_pairs.{csv,md}`。95% CI：bootstrap 5,000 次，种子 42。

| 范围 | 比较 | n | Pearson | Spearman | MAE [95% CI] |
|---|---|---|---|---|---|
| HOLDOUT EN→ZH | 三对的平均 | 586 | 0.934 | 0.949 | 0.193 |
| HOLDOUT EN→ZH | A vs B | 586 | 0.928 | 0.942 | 0.211 [0.171, 0.254] |
| HOLDOUT EN→ZH | A vs C | 586 | 0.937 | 0.955 | 0.197 [0.160, 0.237] |
| HOLDOUT EN→ZH | B vs C | 586 | 0.936 | 0.950 | 0.171 [0.135, 0.209] |
| HOLDOUT EN→ZH | 每位 vs 其余两位均值 | 1,758 | 0.955 | 0.958 | 0.160 [0.143, 0.179] |
| EN→ZH 全部 | 三对的平均 | 1,000 | 0.935 | 0.950 | 0.184 |

- 三位标注者给出完全相同分数的条目占 56.7%。6 个按身份的标注者对：Pearson 0.926–0.951，MAE 0.151–0.211。
- **怎么解读**：人与人之间的 MAE 约 0.16–0.21，相关约 0.93–0.96。作为对照，7 月 four_d_full 在 HOLDOUT EN→ZH 上的 MAE 是 0.781（7 月 deepseek-chat 数据，只作参考）。所以 LLM 与人工分数的差距远大于标注者之间的差距，不能说成"接近人类一致性"。这一点对审稿意见 R1-1、R2-1 的回复和讨论部分有用。
- 注意：一致性这么高，有一部分原因是很多条目三人都判为无错（5 分）。

### 1.5 N2：标注者合并方式的敏感性

human_score 的三种变体：`ADDENDUM1_A1_N2/N2_human_score_variants.csv`。ZH→EN 只有 1 位标注者，三种变体都相同。

| 变体（EN→ZH） | 与语料分数不同的条目（差 > 0.005） | 平均绝对变化 | 与语料分数的 Spearman |
|---|---|---|---|
| 均值罚分后换算（语料原定义） | — | — | 1 |
| 中位数罚分后换算 | 396 / 1,000 | 0.045 | 0.988 |
| 逐标注者先换算再取均值 | 56 / 1,000 | 0.019 | 0.999 |

**主要终点**要等全量运行（实验 A 第 1 次运行）的分数。在那之前，用 7 月 deepseek-chat 的 HOLDOUT 分数做了临时版本（先复现了 7 月 four_d_full：n=1,181，偏差 0.3196，MAE 1.0699，与已发表的 0.3194 / 1.0698 一致）。表：`N2_endpoints_JULY_provisional.{csv,md}`。

| 终点（HOLDOUT 两方向合并，n=1,181） | 均值（语料） | 中位数 | 先换算再均值 |
|---|---|---|---|
| P1 Δ\|偏差\| vs baseline | −0.469 [−0.518, −0.420] | −0.469 | −0.469 |
| P2 ΔMAE vs baseline | −0.179 [−0.226, −0.132] | −0.177 | −0.176 |
| P3 Δ\|偏差\| vs matched | −0.279 [−0.324, −0.235] | −0.279 | −0.279 |
| P4 ΔMAE vs matched | −0.104 [−0.143, −0.063] | −0.103 | −0.103 |

- 在 7 月数据上，**三种合并方式下 P1–P4 的结论都不变**（置信区间都在 0 的负侧，bootstrap p < 0.001）。
- P1、P3 完全不变，这在数学上是必然的：两个条件的平均偏差同号时，Δ|偏差| 等于两个条件 LLM 平均分之差，与人工分数的均值无关。
- 正式结果要等全量运行后，用 `code/a1_n2_analysis.py` 中的 `endpoints()` 对实验 A 第 1 次运行重算。

---

## 第 2 项：COMET-22 的 ZH→EN 方向（取代 D-28 中"只跑 EN→ZH"）

### 2.1 参考译文

- 来源：sacrebleu 2.6.0，`-t wmt22 -l zh-en`。数据包 https://github.com/wmt-conference/wmt22-news-systems/archive/refs/tags/v1.1.tar.gz（md5 `0840978b9b50b9ac3b2b081e37d620b9`），共 1,875 行。
- 2.6.0 里没有 `--echo src,ref` 这个字段名（字段是 `ref:A`、`ref:B`），所以直接读 sacrebleu 下载后逐行对齐的文件（缓存在 `20_补充实验_API/third_party/sacrebleu_cache/`，**DO_NOT_PUBLISH**）。
- 参考译文用 **ref:A**。候选系统本身是 `refA.en` 的 59 条改用 **ref:B**，不让候选和自己比。
- 参考译文只在内存中使用。输出文件只有 item_id 和分数，**没有写出任何 WMT22 文本**。

### 2.2 匹配率

| 匹配方式 | 条数 |
|---|---|
| `source_clean` 去掉全部空白后唯一匹配（主分析） | **993 / 1,000（99.3%）** |
| 源文在测试集中重复，而且参考译文不同（判为歧义，不用） | 3 |
| 只有忽略标点才能匹配（只放进敏感性集合） | 4 |

只做空白合并（不全部去掉）时匹配率只有 78.7%，因为 sacrebleu 的中文源文里空格的位置和语料不同。中文源文去掉空白不改变内容，所以用这个作为匹配键。

### 2.3 结果（L1 CometKiwi、L2 COMET-22）

表：`LOCAL_EVAL_COMET/L1_L2_comet_vs_human.{csv,md}`；逐条分数：`LOCAL_EVAL_COMET/comet_scores.csv`。运行环境：MPS，batch 16，用时 31 秒（CometKiwi，2,000 条）和 52 秒（COMET-22，1,997 条）。

- **复现检查**：在 7 月的同一子集上，COMET-22 EN→ZH 的结果与 7 月逐位一致（VALID ρ = 0.739，HOLDOUT ρ = 0.671）。
- 参考译文与候选完全相同的条目（EN→ZH 14 条，其中 refB 4 条；ZH→EN 5 条）从 COMET-22 的比较中剔除（D-36）。

| 指标 | 方向 | 划分 | n | Pearson | Spearman | 偏差（DEV 映射后） | MAE（DEV 映射后） |
|---|---|---|---|---|---|---|---|
| COMET-22 | ZH→EN | VALID | 197 | 0.299 | 0.383 | 0.141 | 1.297 |
| COMET-22 | ZH→EN | HOLDOUT | 592 | 0.475 | 0.524 | 0.206 | 1.198 |
| COMET-22 | EN→ZH | VALID | 196 | 0.694 | 0.731 | 0.051 | 0.803 |
| COMET-22 | EN→ZH | HOLDOUT | 581 | 0.625 | 0.668 | −0.044 | 0.889 |
| CometKiwi | ZH→EN | HOLDOUT | 598 | 0.370 | 0.416 | 0.236 | 1.275 |
| CometKiwi | EN→ZH | HOLDOUT | 586 | 0.587 | 0.639 | 0.031 | 0.950 |

- 两个 COMET 指标在 ZH→EN 上都明显比 EN→ZH 差，这与 ZH→EN 只有单标注者（标签噪声更大）的情况一致。
- 加上忽略标点才匹配的 4 条以后，结果几乎不变（例如 ZH→EN HOLDOUT ρ 0.523，n=594）。
- 和 LLM 条件的正式比较（配对 ΔMAE 等）要等全量运行之后，在阶段 8 进行。

---

## 文件清单

| 文件 | 内容 |
|---|---|
| `ADDENDUM1_A1_N2/code/a1_match_reproduce.py` | 匹配与复现 |
| `ADDENDUM1_A1_N2/code/a1_n2_analysis.py` | A-1、N2（含 `endpoints()`，全量运行后直接复用） |
| `ADDENDUM1_A1_N2/match_reproduce_report.json`、`match_table.csv`、`per_rater_penalty_matched.csv` | 匹配和复现结果（只有 id 和数值） |
| `ADDENDUM1_A1_N2/A1_*.{csv,md}`、`N2_*.{csv,md}`、`A1_N2_summary.json` | 结果表 |
| `LOCAL_EVAL_COMET/code/comet_score.py`、`comet_analysis.py` | 本地评测与分析 |
| `LOCAL_EVAL_COMET/comet_scores.csv`、`comet_scores_meta.json`、`L1_L2_comet_vs_human.{csv,md}` | 分数和结果表 |

`FROZEN_ANALYSIS_PLAN_R1_DRAFT.md` 已相应更新（第 1 节"逐个标注者的原始 MQM"一行、第 8 节 COMET-22、第 9 节 N2 和新增的 A-1）。方案仍是草稿，阶段 5 锁定时以更新后的版本为准。
