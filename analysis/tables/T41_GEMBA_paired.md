# 主条件 vs GEMBA-MQM 的配对 ΔMAE、Δbias（负值 = 主条件更好）

数据来源：20_补充实验_API/EXP_E_gemba/raw_results.csv; 20_补充实验_API/EXP_F_temp0/raw_results.csv; 20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| split   | temperature_set        | comparison                       | stat   |    n |   estimate |   ci95_lo |   ci95_hi |   wilcoxon_p |   cohens_dz | equiv_0.10   |
|:--------|:-----------------------|:---------------------------------|:-------|-----:|-----------:|----------:|----------:|-------------:|------------:|:-------------|
| valid   | T0 (EXP_F) — 主要对比      | baseline_flat vs GEMBA-MQM       | dbias  |  400 |      0.684 |     0.585 |     0.780 |        0.000 |       0.684 | False        |
| valid   | T0 (EXP_F) — 主要对比      | baseline_flat vs GEMBA-MQM       | dmae   |  400 |      0.012 |    -0.095 |     0.120 |        0.906 |       0.011 | False        |
| valid   | T0 (EXP_F) — 主要对比      | matched_length_flat vs GEMBA-MQM | dbias  |  400 |      0.767 |     0.671 |     0.862 |        0.000 |       0.778 | False        |
| valid   | T0 (EXP_F) — 主要对比      | matched_length_flat vs GEMBA-MQM | dmae   |  400 |      0.057 |    -0.054 |     0.168 |        0.423 |       0.050 | False        |
| valid   | T0 (EXP_F) — 主要对比      | four_d_full vs GEMBA-MQM         | dbias  |  399 |      0.084 |    -0.012 |     0.179 |        0.006 |       0.086 | False        |
| valid   | T0 (EXP_F) — 主要对比      | four_d_full vs GEMBA-MQM         | dmae   |  399 |      0.099 |     0.011 |     0.188 |        0.068 |       0.111 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | baseline_flat vs GEMBA-MQM       | dbias  |  400 |      0.617 |     0.520 |     0.716 |        0.000 |       0.613 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | baseline_flat vs GEMBA-MQM       | dmae   |  400 |      0.020 |    -0.082 |     0.121 |        0.768 |       0.020 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | matched_length_flat vs GEMBA-MQM | dbias  |  400 |      0.746 |     0.651 |     0.842 |        0.000 |       0.761 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | matched_length_flat vs GEMBA-MQM | dmae   |  400 |      0.043 |    -0.067 |     0.154 |        0.604 |       0.039 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | four_d_full vs GEMBA-MQM         | dbias  |  400 |      0.073 |    -0.026 |     0.171 |        0.031 |       0.073 | False        |
| valid   | T0.7 (EXP_A run1) — 补充 | four_d_full vs GEMBA-MQM         | dmae   |  400 |      0.103 |     0.011 |     0.192 |        0.056 |       0.112 | False        |
| holdout | T0 (EXP_F) — 主要对比      | baseline_flat vs GEMBA-MQM       | dbias  | 1181 |      0.711 |     0.653 |     0.771 |        0.000 |       0.707 | False        |
| holdout | T0 (EXP_F) — 主要对比      | baseline_flat vs GEMBA-MQM       | dmae   | 1181 |      0.001 |    -0.063 |     0.062 |        0.972 |       0.000 | True         |
| holdout | T0 (EXP_F) — 主要对比      | matched_length_flat vs GEMBA-MQM | dbias  | 1181 |      0.851 |     0.791 |     0.909 |        0.000 |       0.836 | False        |
| holdout | T0 (EXP_F) — 主要对比      | matched_length_flat vs GEMBA-MQM | dmae   | 1181 |      0.032 |    -0.034 |     0.100 |        0.353 |       0.028 | True         |
| holdout | T0 (EXP_F) — 主要对比      | four_d_full vs GEMBA-MQM         | dbias  | 1181 |      0.172 |     0.120 |     0.223 |        0.000 |       0.187 | False        |
| holdout | T0 (EXP_F) — 主要对比      | four_d_full vs GEMBA-MQM         | dmae   | 1181 |      0.021 |    -0.027 |     0.071 |        0.712 |       0.024 | True         |
| holdout | T0.7 (EXP_A run1) — 补充 | baseline_flat vs GEMBA-MQM       | dbias  | 1181 |      0.639 |     0.579 |     0.698 |        0.000 |       0.624 | False        |
| holdout | T0.7 (EXP_A run1) — 补充 | baseline_flat vs GEMBA-MQM       | dmae   | 1181 |      0.008 |    -0.053 |     0.070 |        0.696 |       0.008 | True         |
| holdout | T0.7 (EXP_A run1) — 补充 | matched_length_flat vs GEMBA-MQM | dbias  | 1181 |      0.827 |     0.767 |     0.888 |        0.000 |       0.787 | False        |
| holdout | T0.7 (EXP_A run1) — 补充 | matched_length_flat vs GEMBA-MQM | dmae   | 1181 |      0.037 |    -0.030 |     0.106 |        0.325 |       0.032 | True         |
| holdout | T0.7 (EXP_A run1) — 补充 | four_d_full vs GEMBA-MQM         | dbias  | 1181 |      0.152 |     0.097 |     0.207 |        0.000 |       0.156 | False        |
| holdout | T0.7 (EXP_A run1) — 补充 | four_d_full vs GEMBA-MQM         | dmae   | 1181 |      0.031 |    -0.018 |     0.083 |        0.294 |       0.034 | True         |
