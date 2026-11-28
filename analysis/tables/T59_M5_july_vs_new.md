# M5 7 月与新结果按方向对照（附录 F）

数据来源：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv（7 月）；数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_G_wronglabel/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| split   | direction   | condition           | source                                    |   n |   bias |   mae |   rmse |   spearman |
|:--------|:------------|:--------------------|:------------------------------------------|----:|-------:|------:|-------:|-----------:|
| valid   | enzh        | baseline_flat       | July (deepseek-chat, max_tokens 512，标签正确) | 200 |  0.886 | 0.970 |  1.433 |      0.611 |
| valid   | enzh        | baseline_flat       | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 |  0.191 | 0.683 |  0.990 |      0.714 |
| valid   | enzh        | matched_length_flat | July (deepseek-chat, max_tokens 512，标签正确) | 200 |  0.812 | 0.916 |  1.356 |      0.631 |
| valid   | enzh        | matched_length_flat | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 |  0.307 | 0.737 |  1.079 |      0.649 |
| valid   | enzh        | four_d_full         | July (deepseek-chat, max_tokens 512，标签正确) | 199 |  0.556 | 0.812 |  1.216 |      0.623 |
| valid   | enzh        | four_d_full         | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 | -0.321 | 0.818 |  1.120 |      0.677 |
| valid   | zhen        | baseline_flat       | July (deepseek-chat, max_tokens 512，标签错误) | 199 |  0.736 | 1.466 |  1.948 |      0.309 |
| valid   | zhen        | baseline_flat       | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 |  0.314 | 1.274 |  1.551 |      0.377 |
| valid   | zhen        | baseline_flat       | R1 EXP_G (deepseek-flash, 标签错误)           | 200 | -0.255 | 1.550 |  1.898 |      0.064 |
| valid   | zhen        | matched_length_flat | July (deepseek-chat, max_tokens 512，标签错误) | 199 |  0.497 | 1.475 |  1.894 |      0.262 |
| valid   | zhen        | matched_length_flat | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 |  0.456 | 1.267 |  1.622 |      0.385 |
| valid   | zhen        | matched_length_flat | R1 EXP_G (deepseek-flash, 标签错误)           | 200 |  0.147 | 1.339 |  1.724 |      0.300 |
| valid   | zhen        | four_d_full         | July (deepseek-chat, max_tokens 512，标签错误) | 199 |  0.248 | 1.366 |  1.761 |      0.307 |
| valid   | zhen        | four_d_full         | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 200 | -0.263 | 1.304 |  1.563 |      0.374 |
| valid   | zhen        | four_d_full         | R1 EXP_G (deepseek-flash, 标签错误)           | 200 | -0.711 | 1.561 |  1.879 |      0.178 |
| holdout | enzh        | baseline_flat       | July (deepseek-chat, max_tokens 512，标签正确) | 586 |  0.705 | 0.939 |  1.396 |      0.636 |
| holdout | enzh        | baseline_flat       | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 586 |  0.123 | 0.737 |  1.022 |      0.716 |
| holdout | enzh        | matched_length_flat | July (deepseek-chat, max_tokens 512，标签正确) | 586 |  0.679 | 0.903 |  1.330 |      0.649 |
| holdout | enzh        | matched_length_flat | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 586 |  0.252 | 0.747 |  1.080 |      0.714 |
| holdout | enzh        | four_d_full         | July (deepseek-chat, max_tokens 512，标签正确) | 586 |  0.430 | 0.780 |  1.149 |      0.693 |
| holdout | enzh        | four_d_full         | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 586 | -0.313 | 0.787 |  1.074 |      0.728 |
| holdout | zhen        | baseline_flat       | July (deepseek-chat, max_tokens 512，标签错误) | 598 |  0.874 | 1.553 |  1.998 |      0.294 |
| holdout | zhen        | baseline_flat       | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 598 |  0.349 | 1.185 |  1.470 |      0.436 |
| holdout | zhen        | baseline_flat       | R1 EXP_G (deepseek-flash, 标签错误)           | 598 | -0.085 | 1.342 |  1.652 |      0.261 |
| holdout | zhen        | matched_length_flat | July (deepseek-chat, max_tokens 512，标签错误) | 598 |  0.520 | 1.437 |  1.858 |      0.291 |
| holdout | zhen        | matched_length_flat | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 598 |  0.593 | 1.234 |  1.561 |      0.440 |
| holdout | zhen        | matched_length_flat | R1 EXP_G (deepseek-flash, 标签错误)           | 598 |  0.216 | 1.307 |  1.655 |      0.312 |
| holdout | zhen        | four_d_full         | July (deepseek-chat, max_tokens 512，标签错误) | 595 |  0.210 | 1.355 |  1.724 |      0.312 |
| holdout | zhen        | four_d_full         | R1 EXP_A run1 (deepseek-flash, 标签正确)      | 598 | -0.190 | 1.180 |  1.440 |      0.457 |
| holdout | zhen        | four_d_full         | R1 EXP_G (deepseek-flash, 标签错误)           | 598 | -0.601 | 1.415 |  1.747 |      0.237 |
