# prompt 语言 2×2 中 four_d_full 相对两个对照的配对差

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_H_english_prompt/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

英文 prompt 由 Claude Code 翻译、自动检查，尚待作者审定（MASTER 第 2 节）；如作者实质修改，只重跑实验 H。

| split   | direction   | prompt_lang   | comparison                        | stat     |   n |   estimate |   ci95_lo |   ci95_hi | equiv_0.10   |
|:--------|:------------|:--------------|:----------------------------------|:---------|----:|-----------:|----------:|----------:|:-------------|
| holdout | enzh        | zh            | four_d_full − baseline_flat       | dabsbias | 586 |      0.190 |     0.030 |     0.354 | False        |
| holdout | enzh        | zh            | four_d_full − baseline_flat       | dbias    | 586 |     -0.435 |    -0.490 |    -0.381 | False        |
| holdout | enzh        | zh            | four_d_full − baseline_flat       | dmae     | 586 |      0.050 |    -0.006 |     0.104 | True         |
| holdout | enzh        | zh            | four_d_full − matched_length_flat | dabsbias | 586 |      0.061 |    -0.103 |     0.226 | False        |
| holdout | enzh        | zh            | four_d_full − matched_length_flat | dbias    | 586 |     -0.564 |    -0.618 |    -0.511 | False        |
| holdout | enzh        | zh            | four_d_full − matched_length_flat | dmae     | 586 |      0.040 |    -0.022 |     0.101 | True         |
| holdout | enzh        | en            | four_d_full − baseline_flat       | dabsbias | 586 |      0.361 |     0.296 |     0.405 | False        |
| holdout | enzh        | en            | four_d_full − baseline_flat       | dbias    | 586 |     -0.361 |    -0.408 |    -0.312 | False        |
| holdout | enzh        | en            | four_d_full − baseline_flat       | dmae     | 586 |      0.079 |     0.030 |     0.129 | False        |
| holdout | enzh        | en            | four_d_full − matched_length_flat | dabsbias | 586 |      0.124 |    -0.034 |     0.283 | False        |
| holdout | enzh        | en            | four_d_full − matched_length_flat | dbias    | 586 |     -0.694 |    -0.754 |    -0.635 | False        |
| holdout | enzh        | en            | four_d_full − matched_length_flat | dmae     | 586 |      0.048 |    -0.022 |     0.117 | False        |
| holdout | zhen        | zh            | four_d_full − baseline_flat       | dabsbias | 598 |     -0.159 |    -0.378 |     0.057 | False        |
| holdout | zhen        | zh            | four_d_full − baseline_flat       | dbias    | 598 |     -0.538 |    -0.586 |    -0.492 | False        |
| holdout | zhen        | zh            | four_d_full − baseline_flat       | dmae     | 598 |     -0.004 |    -0.063 |     0.053 | True         |
| holdout | zhen        | zh            | four_d_full − matched_length_flat | dabsbias | 598 |     -0.404 |    -0.626 |    -0.187 | False        |
| holdout | zhen        | zh            | four_d_full − matched_length_flat | dbias    | 598 |     -0.783 |    -0.829 |    -0.736 | False        |
| holdout | zhen        | zh            | four_d_full − matched_length_flat | dmae     | 598 |     -0.054 |    -0.124 |     0.014 | False        |
| holdout | zhen        | en            | four_d_full − baseline_flat       | dabsbias | 598 |     -0.111 |    -0.335 |     0.102 | False        |
| holdout | zhen        | en            | four_d_full − baseline_flat       | dbias    | 598 |     -0.499 |    -0.549 |    -0.451 | False        |
| holdout | zhen        | en            | four_d_full − baseline_flat       | dmae     | 598 |     -0.039 |    -0.096 |     0.016 | True         |
| holdout | zhen        | en            | four_d_full − matched_length_flat | dabsbias | 598 |     -0.544 |    -0.763 |    -0.336 | False        |
| holdout | zhen        | en            | four_d_full − matched_length_flat | dbias    | 598 |     -0.933 |    -0.985 |    -0.880 | False        |
| holdout | zhen        | en            | four_d_full − matched_length_flat | dmae     | 598 |     -0.082 |    -0.162 |    -0.005 | False        |
| valid   | enzh        | zh            | four_d_full − baseline_flat       | dabsbias | 200 |      0.130 |    -0.148 |     0.393 | False        |
| valid   | enzh        | zh            | four_d_full − baseline_flat       | dbias    | 200 |     -0.512 |    -0.596 |    -0.429 | False        |
| valid   | enzh        | zh            | four_d_full − baseline_flat       | dmae     | 200 |      0.135 |     0.037 |     0.229 | False        |
| valid   | enzh        | zh            | four_d_full − matched_length_flat | dabsbias | 200 |      0.013 |    -0.265 |     0.284 | False        |
| valid   | enzh        | zh            | four_d_full − matched_length_flat | dbias    | 200 |     -0.628 |    -0.716 |    -0.545 | False        |
| valid   | enzh        | zh            | four_d_full − matched_length_flat | dmae     | 200 |      0.081 |    -0.025 |     0.186 | False        |
| valid   | enzh        | en            | four_d_full − baseline_flat       | dabsbias | 200 |      0.377 |     0.138 |     0.443 | False        |
| valid   | enzh        | en            | four_d_full − baseline_flat       | dbias    | 200 |     -0.377 |    -0.460 |    -0.295 | False        |
| valid   | enzh        | en            | four_d_full − baseline_flat       | dmae     | 200 |      0.080 |    -0.002 |     0.166 | False        |
| valid   | enzh        | en            | four_d_full − matched_length_flat | dabsbias | 200 |      0.071 |    -0.210 |     0.344 | False        |
| valid   | enzh        | en            | four_d_full − matched_length_flat | dbias    | 200 |     -0.715 |    -0.819 |    -0.616 | False        |
| valid   | enzh        | en            | four_d_full − matched_length_flat | dmae     | 200 |      0.040 |    -0.078 |     0.150 | False        |
| valid   | zhen        | zh            | four_d_full − baseline_flat       | dabsbias | 200 |     -0.051 |    -0.469 |     0.360 | False        |
| valid   | zhen        | zh            | four_d_full − baseline_flat       | dbias    | 200 |     -0.577 |    -0.661 |    -0.488 | False        |
| valid   | zhen        | zh            | four_d_full − baseline_flat       | dmae     | 200 |      0.030 |    -0.077 |     0.135 | False        |
| valid   | zhen        | zh            | four_d_full − matched_length_flat | dabsbias | 200 |     -0.193 |    -0.616 |     0.221 | False        |
| valid   | zhen        | zh            | four_d_full − matched_length_flat | dbias    | 200 |     -0.719 |    -0.796 |    -0.637 | False        |
| valid   | zhen        | zh            | four_d_full − matched_length_flat | dmae     | 200 |      0.038 |    -0.081 |     0.156 | False        |
| valid   | zhen        | en            | four_d_full − baseline_flat       | dabsbias | 200 |      0.061 |    -0.360 |     0.465 | False        |
| valid   | zhen        | en            | four_d_full − baseline_flat       | dbias    | 200 |     -0.540 |    -0.635 |    -0.442 | False        |
| valid   | zhen        | en            | four_d_full − baseline_flat       | dmae     | 200 |      0.044 |    -0.071 |     0.158 | False        |
| valid   | zhen        | en            | four_d_full − matched_length_flat | dabsbias | 200 |     -0.362 |    -0.790 |     0.059 | False        |
| valid   | zhen        | en            | four_d_full − matched_length_flat | dbias    | 200 |     -0.963 |    -1.058 |    -0.866 | False        |
| valid   | zhen        | en            | four_d_full − matched_length_flat | dmae     | 200 |     -0.046 |    -0.194 |     0.096 | False        |
