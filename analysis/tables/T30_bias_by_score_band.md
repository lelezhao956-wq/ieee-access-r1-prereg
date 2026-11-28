# N4 每个分数段的偏差（HOLDOUT，A run1）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

合并规则（plan 7，事先写明）：分方向时任一段 < 30 条向中间合并，1.0 段不合并。合并后的分段条目数：{'both': {'(4,5]': 528, '(2,3]': 368, '1.0': 248, '(1,2]': 29, '(3,4]': 11}, 'enzh': {'(4,5]': 297, '(2,3]': 221, '1.0': 67, '(3,4]': 1}, 'zhen': {'(4,5]': 231, '1.0': 181, '(2,3]': 176, '(3,4]': 10}}

| direction   | condition           | band   |   n |   bias |   ci95_lo |   ci95_hi |   mae | small_sample   |
|:------------|:--------------------|:-------|----:|-------:|----------:|----------:|------:|:---------------|
| both        | baseline_flat       | 1.0    | 248 |  1.727 |     1.621 |     1.829 | 1.727 | False          |
| both        | baseline_flat       | (1,2]  |  29 |  1.512 |     1.236 |     1.802 | 1.514 | True           |
| both        | baseline_flat       | (2,3]  | 368 |  0.275 |     0.173 |     0.379 | 0.864 | False          |
| both        | baseline_flat       | (3,4]  |  11 |  0.000 |    -0.295 |     0.296 | 0.425 | True           |
| both        | baseline_flat       | (4,5]  | 528 | -0.555 |    -0.622 |    -0.485 | 0.655 | False          |
| both        | matched_length_flat | 1.0    | 248 |  1.919 |     1.795 |     2.040 | 1.919 | False          |
| both        | matched_length_flat | (1,2]  |  29 |  1.643 |     1.304 |     1.972 | 1.680 | True           |
| both        | matched_length_flat | (2,3]  | 368 |  0.431 |     0.320 |     0.547 | 0.997 | False          |
| both        | matched_length_flat | (3,4]  |  11 |  0.309 |     0.029 |     0.576 | 0.465 | True           |
| both        | matched_length_flat | (4,5]  | 528 | -0.347 |    -0.407 |    -0.283 | 0.528 | False          |
| both        | four_d_full         | 1.0    | 248 |  1.138 |     1.044 |     1.233 | 1.138 | False          |
| both        | four_d_full         | (1,2]  |  29 |  0.840 |     0.563 |     1.138 | 0.898 | True           |
| both        | four_d_full         | (2,3]  | 368 | -0.308 |    -0.408 |    -0.205 | 0.873 | False          |
| both        | four_d_full         | (3,4]  |  11 | -0.645 |    -1.011 |    -0.309 | 0.645 | True           |
| both        | four_d_full         | (4,5]  | 528 | -0.914 |    -0.999 |    -0.828 | 1.004 | False          |
| enzh        | baseline_flat       | 1.0    |  67 |  1.346 |     1.164 |     1.533 | 1.346 | False          |
| enzh        | baseline_flat       | (2,3]  | 221 |  0.295 |     0.149 |     0.441 | 0.996 | False          |
| enzh        | baseline_flat       | (3,4]  |   1 | -0.220 |   nan     |   nan     | 0.220 | True           |
| enzh        | baseline_flat       | (4,5]  | 297 | -0.281 |    -0.358 |    -0.207 | 0.409 | False          |
| enzh        | matched_length_flat | 1.0    |  67 |  1.448 |     1.215 |     1.691 | 1.448 | False          |
| enzh        | matched_length_flat | (2,3]  | 221 |  0.390 |     0.234 |     0.551 | 1.083 | False          |
| enzh        | matched_length_flat | (3,4]  |   1 |  0.780 |   nan     |   nan     | 0.780 | True           |
| enzh        | matched_length_flat | (4,5]  | 297 | -0.123 |    -0.191 |    -0.058 | 0.338 | False          |
| enzh        | four_d_full         | 1.0    |  67 |  0.740 |     0.579 |     0.903 | 0.740 | False          |
| enzh        | four_d_full         | (2,3]  | 221 | -0.301 |    -0.441 |    -0.156 | 0.950 | False          |
| enzh        | four_d_full         | (3,4]  |   1 | -0.520 |   nan     |   nan     | 0.520 | True           |
| enzh        | four_d_full         | (4,5]  | 297 | -0.558 |    -0.661 |    -0.460 | 0.677 | False          |
| zhen        | baseline_flat       | 1.0    | 181 |  1.867 |     1.746 |     1.992 | 1.867 | False          |
| zhen        | baseline_flat       | (2,3]  | 176 |  0.454 |     0.322 |     0.587 | 0.806 | False          |
| zhen        | baseline_flat       | (3,4]  |  10 |  0.022 |    -0.304 |     0.354 | 0.446 | True           |
| zhen        | baseline_flat       | (4,5]  | 231 | -0.908 |    -1.021 |    -0.801 | 0.970 | False          |
| zhen        | matched_length_flat | 1.0    | 181 |  2.093 |     1.956 |     2.231 | 2.093 | False          |
| zhen        | matched_length_flat | (2,3]  | 176 |  0.682 |     0.534 |     0.827 | 1.001 | False          |
| zhen        | matched_length_flat | (3,4]  |  10 |  0.262 |    -0.024 |     0.552 | 0.434 | True           |
| zhen        | matched_length_flat | (4,5]  | 231 | -0.635 |    -0.741 |    -0.533 | 0.773 | False          |
| zhen        | four_d_full         | 1.0    | 181 |  1.286 |     1.171 |     1.401 | 1.286 | False          |
| zhen        | four_d_full         | (2,3]  | 176 | -0.128 |    -0.265 |     0.010 | 0.781 | False          |
| zhen        | four_d_full         | (3,4]  |  10 | -0.658 |    -1.076 |    -0.274 | 0.658 | True           |
| zhen        | four_d_full         | (4,5]  | 231 | -1.372 |    -1.505 |    -1.246 | 1.424 | False          |
