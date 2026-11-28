# A-3 按分数段等权重的平均偏差

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| direction   | condition           |   band_equal_weight_bias |
|:------------|:--------------------|-------------------------:|
| both        | baseline_flat       |                    0.592 |
| both        | four_d_full         |                    0.022 |
| both        | matched_length_flat |                    0.791 |
| enzh        | baseline_flat       |                    0.285 |
| enzh        | four_d_full         |                   -0.160 |
| enzh        | matched_length_flat |                    0.624 |
| zhen        | baseline_flat       |                    0.359 |
| zhen        | four_d_full         |                   -0.218 |
| zhen        | matched_length_flat |                    0.601 |
