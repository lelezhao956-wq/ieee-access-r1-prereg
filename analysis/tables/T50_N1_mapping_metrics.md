# N1 映射敏感性：不同上限 / 函数形式下的偏差、MAE、RMSE

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

人工分数由语料 mqm_penalty 重新换算；LLM 分数不变。

| mapping            | condition           |    n |   bias |   mae |   rmse |   spearman |
|:-------------------|:--------------------|-----:|-------:|------:|-------:|-----------:|
| cap5               | baseline_flat       | 1184 |  0.927 | 1.353 |  1.700 |      0.613 |
| cap5               | matched_length_flat | 1184 |  1.114 | 1.413 |  1.824 |      0.613 |
| cap5               | four_d_full         | 1184 |  0.439 | 1.148 |  1.458 |      0.622 |
| cap10 (原定义)        | baseline_flat       | 1184 |  0.237 | 0.963 |  1.268 |      0.600 |
| cap10 (原定义)        | matched_length_flat | 1184 |  0.424 | 0.993 |  1.345 |      0.596 |
| cap10 (原定义)        | four_d_full         | 1184 | -0.250 | 0.986 |  1.272 |      0.617 |
| cap15              | baseline_flat       | 1184 | -0.147 | 0.882 |  1.173 |      0.604 |
| cap15              | matched_length_flat | 1184 |  0.040 | 0.868 |  1.194 |      0.602 |
| cap15              | four_d_full         | 1184 | -0.635 | 1.054 |  1.358 |      0.620 |
| cap25              | baseline_flat       | 1184 | -0.601 | 0.888 |  1.176 |      0.605 |
| cap25              | matched_length_flat | 1184 | -0.413 | 0.813 |  1.128 |      0.602 |
| cap25              | four_d_full         | 1184 | -1.088 | 1.230 |  1.548 |      0.620 |
| exp: 1+4·exp(−p/5) | baseline_flat       | 1184 |  0.408 | 0.931 |  1.217 |      0.605 |
| exp: 1+4·exp(−p/5) | matched_length_flat | 1184 |  0.595 | 0.996 |  1.320 |      0.602 |
| exp: 1+4·exp(−p/5) | four_d_full         | 1184 | -0.080 | 0.871 |  1.149 |      0.620 |
