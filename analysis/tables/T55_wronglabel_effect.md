# 方向标签错误的影响：实验 G（错误标签）− 实验 A run1（正确标签），ZH→EN 798 条

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_G_wronglabel/raw_results.csv; run=1; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

| comparison                                | stat   |   n |   estimate |   ci95_lo |   ci95_hi |   ci90_lo |   ci90_hi |   boot_p | equiv_0.10   | equiv_0.05   |   wilcoxon_p |   cohens_dz |   mae_wrong |   mae_correct |   bias_wrong |   bias_correct |
|:------------------------------------------|:-------|----:|-----------:|----------:|----------:|----------:|----------:|---------:|:-------------|:-------------|-------------:|------------:|------------:|--------------:|-------------:|---------------:|
| baseline_flat: WRONGLABEL − correct       | dbias  | 798 |     -0.468 |    -0.537 |    -0.403 |    -0.524 |    -0.415 |    0.000 | False        | False        |        0.000 |      -0.487 |       1.394 |         1.207 |       -0.128 |          0.340 |
| baseline_flat: WRONGLABEL − correct       | dmae   | 798 |      0.187 |     0.126 |     0.253 |     0.135 |     0.242 |    0.000 | False        | False        |        0.000 |       0.200 |       1.394 |         1.207 |       -0.128 |          0.340 |
| matched_length_flat: WRONGLABEL − correct | dbias  | 798 |     -0.360 |    -0.427 |    -0.296 |    -0.416 |    -0.306 |    0.000 | False        | False        |        0.000 |      -0.383 |       1.315 |         1.242 |        0.199 |          0.559 |
| matched_length_flat: WRONGLABEL − correct | dmae   | 798 |      0.073 |     0.015 |     0.132 |     0.023 |     0.123 |    0.013 | False        | False        |        0.153 |       0.087 |       1.315 |         1.242 |        0.199 |          0.559 |
| four_d_full: WRONGLABEL − correct         | dbias  | 798 |     -0.420 |    -0.485 |    -0.357 |    -0.475 |    -0.367 |    0.000 | False        | False        |        0.000 |      -0.451 |       1.452 |         1.211 |       -0.628 |         -0.208 |
| four_d_full: WRONGLABEL − correct         | dmae   | 798 |      0.240 |     0.178 |     0.302 |     0.188 |     0.292 |    0.000 | False        | False        |        0.000 |       0.271 |       1.452 |         1.211 |       -0.628 |         -0.208 |
