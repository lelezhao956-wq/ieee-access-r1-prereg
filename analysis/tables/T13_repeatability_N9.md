# N9 重复性：运行之间的相关、完全相同比例、差 ≥ 1 分比例、ICC(2,1)

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_B_valid_run3/raw_results.csv; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

item_noise_sd = SD(run_a − run_b)/√2，即单次运行的条目级噪声。

| split   | condition           | pair              |    n |   spearman |   pearson |   identical |   diff_ge_1 |   item_noise_sd |   icc_2_1 |
|:--------|:--------------------|:------------------|-----:|-----------:|----------:|------------:|------------:|----------------:|----------:|
| valid   | ablate_D1           | run1-run2         |  400 |      0.916 |     0.919 |       0.400 |       0.092 |           0.343 |   nan     |
| valid   | ablate_D1           | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.919 |
| valid   | ablate_D2           | run1-run2         |  400 |      0.903 |     0.907 |       0.270 |       0.107 |           0.355 |   nan     |
| valid   | ablate_D2           | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.906 |
| valid   | ablate_D3           | run1-run2         |  400 |      0.905 |     0.914 |       0.383 |       0.090 |           0.348 |   nan     |
| valid   | ablate_D3           | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.915 |
| valid   | ablate_D4           | run1-run2         |  400 |      0.903 |     0.907 |       0.412 |       0.095 |           0.370 |   nan     |
| valid   | ablate_D4           | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.907 |
| valid   | baseline_flat       | run1-run2         |  400 |      0.922 |     0.917 |       0.645 |       0.110 |           0.310 |   nan     |
| valid   | baseline_flat       | run1-run3         |  400 |      0.916 |     0.915 |       0.615 |       0.105 |           0.314 |   nan     |
| valid   | baseline_flat       | run2-run3         |  400 |      0.908 |     0.911 |       0.620 |       0.110 |           0.320 |   nan     |
| valid   | baseline_flat       | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.915 |
| valid   | four_d_full         | run1-run2         |  400 |      0.916 |     0.922 |       0.375 |       0.077 |           0.340 |   nan     |
| valid   | four_d_full         | run1-run3         |  400 |      0.896 |     0.897 |       0.350 |       0.138 |           0.391 |   nan     |
| valid   | four_d_full         | run2-run3         |  400 |      0.914 |     0.912 |       0.390 |       0.115 |           0.364 |   nan     |
| valid   | four_d_full         | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.911 |
| valid   | matched_length_flat | run1-run2         |  400 |      0.915 |     0.923 |       0.393 |       0.080 |           0.322 |   nan     |
| valid   | matched_length_flat | run1-run3         |  400 |      0.902 |     0.908 |       0.380 |       0.085 |           0.345 |   nan     |
| valid   | matched_length_flat | run2-run3         |  400 |      0.896 |     0.898 |       0.403 |       0.092 |           0.371 |   nan     |
| valid   | matched_length_flat | ICC(2,1) all runs |  400 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.910 |
| holdout | ablate_D1           | run1-run2         | 1184 |      0.913 |     0.918 |       0.379 |       0.089 |           0.344 |   nan     |
| holdout | ablate_D1           | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.918 |
| holdout | ablate_D2           | run1-run2         | 1184 |      0.903 |     0.905 |       0.304 |       0.095 |           0.363 |   nan     |
| holdout | ablate_D2           | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.905 |
| holdout | ablate_D3           | run1-run2         | 1184 |      0.897 |     0.906 |       0.383 |       0.119 |           0.372 |   nan     |
| holdout | ablate_D3           | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.905 |
| holdout | ablate_D4           | run1-run2         | 1184 |      0.901 |     0.908 |       0.424 |       0.116 |           0.372 |   nan     |
| holdout | ablate_D4           | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.908 |
| holdout | baseline_flat       | run1-run2         | 1184 |      0.913 |     0.911 |       0.616 |       0.117 |           0.321 |   nan     |
| holdout | baseline_flat       | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.911 |
| holdout | four_d_full         | run1-run2         | 1184 |      0.907 |     0.908 |       0.432 |       0.113 |           0.375 |   nan     |
| holdout | four_d_full         | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.908 |
| holdout | matched_length_flat | run1-run2         | 1184 |      0.901 |     0.897 |       0.387 |       0.089 |           0.364 |   nan     |
| holdout | matched_length_flat | ICC(2,1) all runs | 1184 |    nan     |   nan     |     nan     |     nan     |         nan     |     0.897 |
