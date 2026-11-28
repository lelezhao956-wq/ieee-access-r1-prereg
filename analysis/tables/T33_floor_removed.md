# 剔除人工分数 = 1.0 的地板条目后重算

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| split   | floor_removed   | condition           |    n |   bias |   bias_lo |   bias_hi |   mae |   mae_lo |   mae_hi |   rmse |   spearman |
|:--------|:----------------|:--------------------|-----:|-------:|----------:|----------:|------:|---------:|---------:|-------:|-----------:|
| valid   | False           | baseline_flat       |  400 |  0.252 |     0.128 |     0.378 | 0.979 |    0.892 |    1.062 |  1.301 |      0.575 |
| valid   | False           | matched_length_flat |  400 |  0.382 |     0.253 |     0.514 | 1.002 |    0.907 |    1.096 |  1.378 |      0.556 |
| valid   | False           | four_d_full         |  400 | -0.292 |    -0.422 |    -0.161 | 1.061 |    0.975 |    1.144 |  1.360 |      0.556 |
| valid   | True            | baseline_flat       |  321 | -0.120 |    -0.234 |    -0.002 | 0.785 |    0.706 |    0.866 |  1.075 |      0.494 |
| valid   | True            | matched_length_flat |  321 | -0.012 |    -0.130 |     0.106 | 0.761 |    0.679 |    0.845 |  1.073 |      0.514 |
| valid   | True            | four_d_full         |  321 | -0.684 |    -0.809 |    -0.562 | 1.002 |    0.912 |    1.089 |  1.300 |      0.525 |
| holdout | False           | baseline_flat       | 1184 |  0.237 |     0.164 |     0.309 | 0.963 |    0.917 |    1.009 |  1.268 |      0.600 |
| holdout | False           | matched_length_flat | 1184 |  0.424 |     0.352 |     0.497 | 0.993 |    0.942 |    1.044 |  1.345 |      0.596 |
| holdout | False           | four_d_full         | 1184 | -0.251 |    -0.322 |    -0.178 | 0.986 |    0.941 |    1.032 |  1.272 |      0.617 |
| holdout | True            | baseline_flat       |  936 | -0.158 |    -0.224 |    -0.090 | 0.761 |    0.718 |    0.804 |  1.028 |      0.558 |
| holdout | True            | matched_length_flat |  936 |  0.028 |    -0.039 |     0.094 | 0.748 |    0.704 |    0.791 |  1.022 |      0.566 |
| holdout | True            | four_d_full         |  936 | -0.619 |    -0.689 |    -0.545 | 0.945 |    0.895 |    0.996 |  1.243 |      0.569 |
