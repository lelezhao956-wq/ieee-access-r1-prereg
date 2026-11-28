# N3 统一校准：校准后的偏差、MAE、RMSE、Spearman

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_C_dev_calibration/raw_results.csv; 20_补充实验_API/EXP_E_gemba/raw_results.csv; run=1；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）（GEMBA：实验 E 第 1 次运行，温度 0，剔除 5 条 few-shot 重合条目）

方案一：DEV（实验 C）拟合 → VALID、HOLDOUT 检验；方案二：VALID（实验 A run1）拟合 → HOLDOUT 检验。线性 = 人工 ~ LLM；校准后截断到 [1,5]；保序回归超出范围截断到端点。

| scheme        | test_split   | condition           | method   |   n_fit |    n |   bias |   mae |   rmse |   spearman |
|:--------------|:-------------|:--------------------|:---------|--------:|-----:|-------:|------:|-------:|-----------:|
| scheme1_DEV   | valid        | baseline_flat       | none     |     400 |  400 |  0.252 | 0.979 |  1.301 |      0.575 |
| scheme1_DEV   | valid        | baseline_flat       | shift    |     400 |  400 |  0.189 | 0.983 |  1.290 |      0.575 |
| scheme1_DEV   | valid        | baseline_flat       | linear   |     400 |  400 |  0.172 | 1.036 |  1.266 |      0.575 |
| scheme1_DEV   | valid        | baseline_flat       | isotonic |     400 |  400 |  0.178 | 1.027 |  1.259 |      0.577 |
| scheme1_DEV   | valid        | matched_length_flat | none     |     400 |  400 |  0.382 | 1.002 |  1.378 |      0.556 |
| scheme1_DEV   | valid        | matched_length_flat | shift    |     400 |  400 |  0.118 | 1.008 |  1.326 |      0.555 |
| scheme1_DEV   | valid        | matched_length_flat | linear   |     400 |  400 |  0.120 | 1.049 |  1.285 |      0.556 |
| scheme1_DEV   | valid        | matched_length_flat | isotonic |     400 |  400 |  0.120 | 1.018 |  1.275 |      0.554 |
| scheme1_DEV   | valid        | four_d_full         | none     |     400 |  400 | -0.292 | 1.061 |  1.360 |      0.556 |
| scheme1_DEV   | valid        | four_d_full         | shift    |     400 |  400 |  0.055 | 1.001 |  1.308 |      0.554 |
| scheme1_DEV   | valid        | four_d_full         | linear   |     400 |  400 |  0.119 | 1.021 |  1.273 |      0.556 |
| scheme1_DEV   | valid        | four_d_full         | isotonic |     400 |  400 |  0.126 | 1.004 |  1.257 |      0.570 |
| scheme1_DEV   | valid        | GEMBA-MQM           | none     |     398 |  400 | -0.365 | 0.958 |  1.452 |      0.597 |
| scheme1_DEV   | valid        | GEMBA-MQM           | shift    |     398 |  400 | -0.021 | 0.953 |  1.349 |      0.583 |
| scheme1_DEV   | valid        | GEMBA-MQM           | linear   |     398 |  400 |  0.109 | 0.966 |  1.206 |      0.597 |
| scheme1_DEV   | valid        | GEMBA-MQM           | isotonic |     398 |  400 |  0.115 | 0.976 |  1.218 |      0.591 |
| scheme1_DEV   | holdout      | baseline_flat       | none     |     400 | 1184 |  0.237 | 0.963 |  1.268 |      0.600 |
| scheme1_DEV   | holdout      | baseline_flat       | shift    |     400 | 1184 |  0.173 | 0.966 |  1.258 |      0.600 |
| scheme1_DEV   | holdout      | baseline_flat       | linear   |     400 | 1184 |  0.184 | 1.018 |  1.247 |      0.600 |
| scheme1_DEV   | holdout      | baseline_flat       | isotonic |     400 | 1184 |  0.177 | 1.003 |  1.240 |      0.601 |
| scheme1_DEV   | holdout      | matched_length_flat | none     |     400 | 1184 |  0.424 | 0.993 |  1.345 |      0.596 |
| scheme1_DEV   | holdout      | matched_length_flat | shift    |     400 | 1184 |  0.162 | 0.978 |  1.282 |      0.596 |
| scheme1_DEV   | holdout      | matched_length_flat | linear   |     400 | 1184 |  0.174 | 1.036 |  1.260 |      0.596 |
| scheme1_DEV   | holdout      | matched_length_flat | isotonic |     400 | 1184 |  0.172 | 0.994 |  1.245 |      0.593 |
| scheme1_DEV   | holdout      | four_d_full         | none     |     400 | 1184 | -0.251 | 0.986 |  1.272 |      0.617 |
| scheme1_DEV   | holdout      | four_d_full         | shift    |     400 | 1184 |  0.091 | 0.946 |  1.238 |      0.616 |
| scheme1_DEV   | holdout      | four_d_full         | linear   |     400 | 1184 |  0.174 | 0.977 |  1.223 |      0.617 |
| scheme1_DEV   | holdout      | four_d_full         | isotonic |     400 | 1184 |  0.184 | 0.976 |  1.228 |      0.609 |
| scheme1_DEV   | holdout      | GEMBA-MQM           | none     |     398 | 1181 | -0.403 | 0.957 |  1.437 |      0.636 |
| scheme1_DEV   | holdout      | GEMBA-MQM           | shift    |     398 | 1181 | -0.055 | 0.948 |  1.334 |      0.619 |
| scheme1_DEV   | holdout      | GEMBA-MQM           | linear   |     398 | 1181 |  0.128 | 0.966 |  1.191 |      0.636 |
| scheme1_DEV   | holdout      | GEMBA-MQM           | isotonic |     398 | 1181 |  0.132 | 0.961 |  1.192 |      0.632 |
| scheme2_VALID | holdout      | baseline_flat       | none     |     400 | 1184 |  0.237 | 0.963 |  1.268 |      0.600 |
| scheme2_VALID | holdout      | baseline_flat       | shift    |     400 | 1184 | -0.014 | 0.981 |  1.245 |      0.600 |
| scheme2_VALID | holdout      | baseline_flat       | linear   |     400 | 1184 |  0.006 | 1.023 |  1.229 |      0.600 |
| scheme2_VALID | holdout      | baseline_flat       | isotonic |     400 | 1184 |  0.021 | 0.975 |  1.210 |      0.605 |
| scheme2_VALID | holdout      | matched_length_flat | none     |     400 | 1184 |  0.424 | 0.993 |  1.345 |      0.596 |
| scheme2_VALID | holdout      | matched_length_flat | shift    |     400 | 1184 |  0.052 | 0.982 |  1.270 |      0.596 |
| scheme2_VALID | holdout      | matched_length_flat | linear   |     400 | 1184 |  0.053 | 1.045 |  1.248 |      0.596 |
| scheme2_VALID | holdout      | matched_length_flat | isotonic |     400 | 1184 |  0.038 | 0.993 |  1.223 |      0.601 |
| scheme2_VALID | holdout      | four_d_full         | none     |     400 | 1184 | -0.251 | 0.986 |  1.272 |      0.617 |
| scheme2_VALID | holdout      | four_d_full         | shift    |     400 | 1184 | -0.002 | 0.952 |  1.237 |      0.617 |
| scheme2_VALID | holdout      | four_d_full         | linear   |     400 | 1184 |  0.053 | 0.983 |  1.209 |      0.617 |
| scheme2_VALID | holdout      | four_d_full         | isotonic |     400 | 1184 |  0.047 | 0.988 |  1.220 |      0.614 |
| scheme2_VALID | holdout      | GEMBA-MQM           | none     |     400 | 1181 | -0.403 | 0.957 |  1.437 |      0.636 |
| scheme2_VALID | holdout      | GEMBA-MQM           | shift    |     400 | 1181 | -0.114 | 0.947 |  1.349 |      0.636 |
| scheme2_VALID | holdout      | GEMBA-MQM           | linear   |     400 | 1181 |  0.013 | 0.960 |  1.179 |      0.636 |
| scheme2_VALID | holdout      | GEMBA-MQM           | isotonic |     400 | 1181 |  0.017 | 0.977 |  1.181 |      0.638 |
