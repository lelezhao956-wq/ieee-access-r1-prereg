# prompt 语言（中 / 英）× 方向 的指标

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_H_english_prompt/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| split   | direction   | prompt_lang   | condition           |   n |   bias |   mae |   rmse |   spearman |
|:--------|:------------|:--------------|:--------------------|----:|-------:|------:|-------:|-----------:|
| holdout | enzh        | zh            | baseline_flat       | 586 |  0.123 | 0.737 |  1.022 |      0.716 |
| holdout | enzh        | zh            | matched_length_flat | 586 |  0.252 | 0.747 |  1.080 |      0.714 |
| holdout | enzh        | zh            | four_d_full         | 586 | -0.313 | 0.787 |  1.074 |      0.728 |
| holdout | enzh        | en            | baseline_flat       | 586 | -0.048 | 0.714 |  0.993 |      0.725 |
| holdout | enzh        | en            | matched_length_flat | 586 |  0.285 | 0.745 |  1.097 |      0.702 |
| holdout | enzh        | en            | four_d_full         | 586 | -0.409 | 0.793 |  1.082 |      0.739 |
| holdout | zhen        | zh            | baseline_flat       | 598 |  0.349 | 1.185 |  1.470 |      0.436 |
| holdout | zhen        | zh            | matched_length_flat | 598 |  0.593 | 1.234 |  1.561 |      0.440 |
| holdout | zhen        | zh            | four_d_full         | 598 | -0.190 | 1.180 |  1.440 |      0.457 |
| holdout | zhen        | en            | baseline_flat       | 598 |  0.305 | 1.208 |  1.482 |      0.426 |
| holdout | zhen        | en            | matched_length_flat | 598 |  0.738 | 1.251 |  1.619 |      0.454 |
| holdout | zhen        | en            | four_d_full         | 598 | -0.194 | 1.169 |  1.412 |      0.493 |
| valid   | enzh        | zh            | baseline_flat       | 200 |  0.191 | 0.683 |  0.990 |      0.714 |
| valid   | enzh        | zh            | matched_length_flat | 200 |  0.307 | 0.737 |  1.079 |      0.649 |
| valid   | enzh        | zh            | four_d_full         | 200 | -0.321 | 0.818 |  1.120 |      0.677 |
| valid   | enzh        | en            | baseline_flat       | 200 | -0.016 | 0.739 |  0.990 |      0.704 |
| valid   | enzh        | en            | matched_length_flat | 200 |  0.322 | 0.780 |  1.132 |      0.643 |
| valid   | enzh        | en            | four_d_full         | 200 | -0.393 | 0.820 |  1.100 |      0.707 |
| valid   | zhen        | zh            | baseline_flat       | 200 |  0.314 | 1.274 |  1.551 |      0.377 |
| valid   | zhen        | zh            | matched_length_flat | 200 |  0.456 | 1.267 |  1.622 |      0.385 |
| valid   | zhen        | zh            | four_d_full         | 200 | -0.263 | 1.304 |  1.563 |      0.374 |
| valid   | zhen        | en            | baseline_flat       | 200 |  0.240 | 1.274 |  1.558 |      0.373 |
| valid   | zhen        | en            | matched_length_flat | 200 |  0.663 | 1.364 |  1.727 |      0.340 |
| valid   | zhen        | en            | four_d_full         | 200 | -0.300 | 1.318 |  1.579 |      0.337 |
