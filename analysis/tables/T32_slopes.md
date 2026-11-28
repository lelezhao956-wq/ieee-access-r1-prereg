# N4 回归 LLM 分数 = a + b × 人工分数（OLS），及斜率差的配对 bootstrap

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| condition                                    |    n |   slope |   slope_lo |   slope_hi |   intercept |   intercept_lo |   intercept_hi |   boot_p |
|:---------------------------------------------|-----:|--------:|-----------:|-----------:|------------:|---------------:|---------------:|---------:|
| baseline_flat                                | 1184 |   0.416 |      0.386 |      0.448 |       2.152 |          2.032 |          2.265 |  nan     |
| matched_length_flat                          | 1184 |   0.423 |      0.389 |      0.455 |       2.318 |          2.183 |          2.453 |  nan     |
| four_d_full                                  | 1184 |   0.491 |      0.456 |      0.525 |       1.421 |          1.304 |          1.535 |  nan     |
| slope diff four_d_full − baseline_flat       | 1184 |   0.074 |      0.053 |      0.097 |     nan     |        nan     |        nan     |    0.000 |
| slope diff four_d_full − matched_length_flat | 1184 |   0.068 |      0.045 |      0.092 |     nan     |        nan     |        nan     |    0.000 |
