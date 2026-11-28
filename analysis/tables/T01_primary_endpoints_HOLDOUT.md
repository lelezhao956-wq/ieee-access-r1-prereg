# 主要终点 P1–P4（HOLDOUT，实验 A 第 1 次运行，温度 0.7）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

负值 = four_d_full 更好。P1/P3 = Δ|bias|，p 用 bootstrap；P2/P4 = ΔMAE，p 用 Wilcoxon。4 个终点 Holm 校正。等效 = 90% CI 完全在 ±0.10 内（±0.05 为敏感性）。判定：更好 / 更差 / 等效 / 无法判断（plan 2.1）。

| scope       | scores          | endpoint   | comparison                         | stat     |    n |   estimate |   ci95_lo |   ci95_hi |   ci90_lo |   ci90_hi |   p_raw |   p_holm | equiv_0.10   | equiv_0.05   | verdict   |   cohens_dz |   bias_target |   bias_cmp |   mae_target |   mae_cmp |
|:------------|:----------------|:-----------|:-----------------------------------|:---------|-----:|-----------:|----------:|----------:|----------:|----------:|--------:|---------:|:-------------|:-------------|:----------|------------:|--------------:|-----------:|-------------:|----------:|
| HOLDOUT 两方向 | EXP_A run1 T0.7 | P1         | four_d_full vs baseline_flat       | dabsbias | 1184 |      0.014 |    -0.128 |     0.153 |    -0.102 |     0.131 |   0.855 |    1.000 | False        | False        | 无法判断      |     nan     |        -0.251 |      0.237 |        0.986 |     0.963 |
| HOLDOUT 两方向 | EXP_A run1 T0.7 | P2         | four_d_full vs baseline_flat       | dmae     | 1184 |      0.022 |    -0.018 |     0.062 |    -0.012 |     0.055 |   0.259 |    0.778 | True         | False        | 等效        |       0.032 |        -0.251 |      0.237 |        0.986 |     0.963 |
| HOLDOUT 两方向 | EXP_A run1 T0.7 | P3         | four_d_full vs matched_length_flat | dabsbias | 1184 |     -0.174 |    -0.316 |    -0.034 |    -0.291 |    -0.055 |   0.012 |    0.048 | False        | False        | 更好        |     nan     |        -0.251 |      0.424 |        0.986 |     0.993 |
| HOLDOUT 两方向 | EXP_A run1 T0.7 | P4         | four_d_full vs matched_length_flat | dmae     | 1184 |     -0.007 |    -0.056 |     0.039 |    -0.048 |     0.032 |   0.779 |    1.000 | True         | True         | 等效        |      -0.009 |        -0.251 |      0.424 |        0.986 |     0.993 |
