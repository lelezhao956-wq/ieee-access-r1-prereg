# S7 混合效应模型（HOLDOUT，A run1，三个主条件；参照组 four_d_full）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

e = LLM − 人工；ae = |e|。固定效应：条件 × 方向；随机效应：条目、文档、系统交叉随机截距（statsmodels MixedLM，常数分组 + 方差分量）。不收敛时依次去掉系统、文档。条件系数为相对 four_d_full 的差：系数 > 0 表示该条件的 e / |e| 比 four_d_full 大（ZH→EN 等方向的差异见交互项）。

| outcome   | random_effects   | term                                                                               |   estimate |   ci95_lo |   ci95_hi |       p |
|:----------|:-----------------|:-----------------------------------------------------------------------------------|-----------:|----------:|----------:|--------:|
| e         | item+doc+system  | Intercept                                                                          |     -0.340 |    -0.497 |    -0.183 |   0.000 |
| e         | item+doc+system  | C(condition, Treatment('four_d_full'))[T.baseline_flat]                            |      0.435 |     0.385 |     0.485 |   0.000 |
| e         | item+doc+system  | C(condition, Treatment('four_d_full'))[T.matched_length_flat]                      |      0.564 |     0.514 |     0.614 |   0.000 |
| e         | item+doc+system  | C(direction)[T.zhen]                                                               |      0.037 |    -0.183 |     0.256 |   0.745 |
| e         | item+doc+system  | C(condition, Treatment('four_d_full'))[T.baseline_flat]:C(direction)[T.zhen]       |      0.103 |     0.033 |     0.173 |   0.004 |
| e         | item+doc+system  | C(condition, Treatment('four_d_full'))[T.matched_length_flat]:C(direction)[T.zhen] |      0.219 |     0.149 |     0.289 |   0.000 |
| e         | item+doc+system  | variance component: doc                                                            |      0.501 |   nan     |   nan     | nan     |
| e         | item+doc+system  | variance component: item                                                           |      0.861 |   nan     |   nan     | nan     |
| e         | item+doc+system  | variance component: sys                                                            |      0.006 |   nan     |   nan     | nan     |
| ae        | item+doc+system  | Intercept                                                                          |      0.764 |     0.678 |     0.851 |   0.000 |
| ae        | item+doc+system  | C(condition, Treatment('four_d_full'))[T.baseline_flat]                            |     -0.050 |    -0.107 |     0.008 |   0.089 |
| ae        | item+doc+system  | C(condition, Treatment('four_d_full'))[T.matched_length_flat]                      |     -0.040 |    -0.097 |     0.017 |   0.169 |
| ae        | item+doc+system  | C(direction)[T.zhen]                                                               |      0.394 |     0.273 |     0.515 |   0.000 |
| ae        | item+doc+system  | C(condition, Treatment('four_d_full'))[T.baseline_flat]:C(direction)[T.zhen]       |      0.054 |    -0.026 |     0.134 |   0.188 |
| ae        | item+doc+system  | C(condition, Treatment('four_d_full'))[T.matched_length_flat]:C(direction)[T.zhen] |      0.094 |     0.013 |     0.174 |   0.022 |
| ae        | item+doc+system  | variance component: doc                                                            |      0.097 |   nan     |   nan     | nan     |
| ae        | item+doc+system  | variance component: item                                                           |      0.324 |   nan     |   nan     | nan     |
| ae        | item+doc+system  | variance component: sys                                                            |      0.001 |   nan     |   nan     | nan     |
