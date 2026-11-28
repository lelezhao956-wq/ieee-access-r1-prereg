# T69：定性错误分析案例的客观选择规则与分数（HOLDOUT，实验 A 第 1 次运行；只含 ID 与分数）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv（run 1，T0.7）；人工分数同 T01

规则按顺序执行，已选条目不重复选；剔除精确重复条目；剔除原文、译文或 four_d_full 回复中含粗俗用语的条目（词表见 an_final.py:PROFANITY，ID 清单见 T69_excluded_offensive_ids.csv；FINAL_FIXES_R1b 第 4 项）；同分时取 item_id 最小者。原文、译文与模型理由只写入稿件（不进入公开仓库，WMT22 文本不再分发）。【待作者确认】案例选择与解读。

|   case | item_id   | rule                                                                                 | direction   | system           |   human_score |   baseline_flat |   matched_length_flat |   four_d_full |
|-------:|:----------|:-------------------------------------------------------------------------------------|:------------|:-----------------|--------------:|----------------:|----------------------:|--------------:|
|      1 | S0472     | enzh: baseline within 0.5 of human; largest four_d_full under-estimate (shift hurts) | enzh        | refB             |         4.990 |           5.000 |                 2.800 |         2.200 |
|      2 | S0428     | enzh: largest reduction of |error| by four_d_full relative to baseline (shift helps) | enzh        | JDExploreAcademy |         4.960 |           1.500 |                 4.800 |         4.000 |
|      3 | S1445     | zhen: baseline within 0.5 of human; largest four_d_full under-estimate (shift hurts) | zhen        | refB.en          |         4.600 |           4.500 |                 4.200 |         2.300 |
|      4 | S1125     | zhen: largest reduction of |error| by four_d_full relative to baseline (shift helps) | zhen        | Online-Y.en      |         1.000 |           4.500 |                 4.000 |         2.000 |
|      5 | S1074     | floor item (human 1.0): largest four_d_full over-estimate (compression)              | zhen        | HuaweiTSC.en     |         1.000 |           4.500 |                 4.200 |         4.200 |
|      6 | S0277     | largest disagreement between four_d_full and matched_length_flat                     | enzh        | AISP-SJTU        |         3.000 |           3.500 |                 4.800 |         2.000 |
