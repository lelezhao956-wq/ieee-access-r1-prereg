# S1 校准所需标注量曲线（DEV 抽样拟合，HOLDOUT 检验）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_C_dev_calibration/raw_results.csv; run=1；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

每个样本量 200 次抽样，种子 2026112803。four_d_full 未校准 HOLDOUT MAE = 0.986。校准后 MAE 中位数首次 ≤ 该值所需条数：{'baseline_flat|linear': '在 400 条内未达到', 'baseline_flat|shift': 25, 'matched_length_flat|linear': '在 400 条内未达到', 'matched_length_flat|shift': 50}

| condition           | method   |   n_dev |   mae_median |   mae_p2_5 |   mae_p97_5 |   four_d_full_uncal_mae |
|:--------------------|:---------|--------:|-------------:|-----------:|------------:|------------------------:|
| baseline_flat       | shift    |      25 |        0.974 |      0.963 |       1.035 |                   0.986 |
| baseline_flat       | linear   |      25 |        1.022 |      0.964 |       1.184 |                   0.986 |
| matched_length_flat | shift    |      25 |        0.986 |      0.977 |       1.064 |                   0.986 |
| matched_length_flat | linear   |      25 |        1.040 |      0.979 |       1.208 |                   0.986 |
| baseline_flat       | shift    |      50 |        0.970 |      0.963 |       1.005 |                   0.986 |
| baseline_flat       | linear   |      50 |        1.016 |      0.970 |       1.127 |                   0.986 |
| matched_length_flat | shift    |      50 |        0.982 |      0.977 |       1.026 |                   0.986 |
| matched_length_flat | linear   |      50 |        1.039 |      0.986 |       1.132 |                   0.986 |
| baseline_flat       | shift    |     100 |        0.968 |      0.963 |       0.982 |                   0.986 |
| baseline_flat       | linear   |     100 |        1.017 |      0.983 |       1.077 |                   0.986 |
| matched_length_flat | shift    |     100 |        0.980 |      0.977 |       0.998 |                   0.986 |
| matched_length_flat | linear   |     100 |        1.036 |      0.993 |       1.100 |                   0.986 |
| baseline_flat       | shift    |     200 |        0.966 |      0.963 |       0.977 |                   0.986 |
| baseline_flat       | linear   |     200 |        1.019 |      0.992 |       1.046 |                   0.986 |
| matched_length_flat | shift    |     200 |        0.978 |      0.977 |       0.985 |                   0.986 |
| matched_length_flat | linear   |     200 |        1.038 |      1.008 |       1.069 |                   0.986 |
| baseline_flat       | shift    |     400 |        0.966 |      0.966 |       0.966 |                   0.986 |
| baseline_flat       | linear   |     400 |        1.018 |      1.018 |       1.018 |                   0.986 |
| matched_length_flat | shift    |     400 |        0.978 |      0.978 |       0.978 |                   0.986 |
| matched_length_flat | linear   |     400 |        1.036 |      1.036 |       1.036 |                   0.986 |
