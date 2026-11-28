# filler 对照（实验 D）：filler_Dn − four_d_full（内容去掉、长度不变）与 filler_Dn − ablate_Dn（长度作用）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_D_filler/raw_results.csv; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

每个 (运行, 划分) 内为一族（plan 4 第 ④ 族），Holm 校正。

|   run | split   | dim   | comparison              | stat   |    n |   estimate |   ci95_lo |   ci95_hi |   wilcoxon_p |   p_holm |   cohens_dz | equiv_0.10   |
|------:|:--------|:------|:------------------------|:-------|-----:|-----------:|----------:|----------:|-------------:|---------:|------------:|:-------------|
|     1 | valid   | D1    | filler_D1 − four_d_full | dmae   |  399 |     -0.051 |    -0.108 |     0.007 |        0.085 |    0.991 |      -0.086 | True         |
|     1 | valid   | D1    | filler_D1 − four_d_full | dbias  |  399 |      0.242 |     0.186 |     0.299 |        0.000 |    0.000 |       0.416 | False        |
|     1 | valid   | D1    | filler_D1 − ablate_D1   | dmae   |  399 |     -0.041 |    -0.088 |     0.008 |        0.060 |    0.776 |      -0.084 | True         |
|     1 | valid   | D1    | filler_D1 − ablate_D1   | dbias  |  399 |      0.034 |    -0.017 |     0.086 |        0.188 |    1.000 |       0.065 | True         |
|     1 | valid   | D2    | filler_D2 − four_d_full | dmae   |  400 |     -0.015 |    -0.065 |     0.036 |        0.388 |    1.000 |      -0.028 | True         |
|     1 | valid   | D2    | filler_D2 − four_d_full | dbias  |  400 |      0.154 |     0.101 |     0.207 |        0.000 |    0.000 |       0.279 | False        |
|     1 | valid   | D2    | filler_D2 − ablate_D2   | dmae   |  400 |     -0.024 |    -0.071 |     0.024 |        0.384 |    1.000 |      -0.048 | True         |
|     1 | valid   | D2    | filler_D2 − ablate_D2   | dbias  |  400 |      0.049 |    -0.003 |     0.104 |        0.083 |    0.991 |       0.092 | True         |
|     1 | valid   | D3    | filler_D3 − four_d_full | dmae   |  400 |      0.012 |    -0.036 |     0.059 |        0.549 |    1.000 |       0.024 | True         |
|     1 | valid   | D3    | filler_D3 − four_d_full | dbias  |  400 |     -0.039 |    -0.089 |     0.014 |        0.120 |    1.000 |      -0.074 | True         |
|     1 | valid   | D3    | filler_D3 − ablate_D3   | dmae   |  400 |     -0.023 |    -0.069 |     0.023 |        0.311 |    1.000 |      -0.050 | True         |
|     1 | valid   | D3    | filler_D3 − ablate_D3   | dbias  |  400 |     -0.025 |    -0.074 |     0.023 |        0.251 |    1.000 |      -0.050 | True         |
|     1 | valid   | D4    | filler_D4 − four_d_full | dmae   |  399 |     -0.021 |    -0.070 |     0.028 |        0.394 |    1.000 |      -0.043 | True         |
|     1 | valid   | D4    | filler_D4 − four_d_full | dbias  |  399 |      0.052 |    -0.001 |     0.104 |        0.044 |    0.623 |       0.098 | True         |
|     1 | valid   | D4    | filler_D4 − ablate_D4   | dmae   |  399 |     -0.002 |    -0.047 |     0.046 |        0.943 |    1.000 |      -0.003 | True         |
|     1 | valid   | D4    | filler_D4 − ablate_D4   | dbias  |  399 |      0.021 |    -0.031 |     0.072 |        0.729 |    1.000 |       0.040 | True         |
|     1 | holdout | D1    | filler_D1 − four_d_full | dmae   | 1184 |     -0.032 |    -0.062 |    -0.002 |        0.021 |    0.208 |      -0.062 | True         |
|     1 | holdout | D1    | filler_D1 − four_d_full | dbias  | 1184 |      0.214 |     0.184 |     0.245 |        0.000 |    0.000 |       0.402 | False        |
|     1 | holdout | D1    | filler_D1 − ablate_D1   | dmae   | 1184 |      0.014 |    -0.012 |     0.041 |        0.239 |    1.000 |       0.031 | True         |
|     1 | holdout | D1    | filler_D1 − ablate_D1   | dbias  | 1184 |      0.032 |     0.004 |     0.061 |        0.017 |    0.188 |       0.063 | True         |
|     1 | holdout | D2    | filler_D2 − four_d_full | dmae   | 1184 |     -0.026 |    -0.054 |     0.002 |        0.055 |    0.495 |      -0.052 | True         |
|     1 | holdout | D2    | filler_D2 − four_d_full | dbias  | 1184 |      0.130 |     0.099 |     0.160 |        0.000 |    0.000 |       0.237 | False        |
|     1 | holdout | D2    | filler_D2 − ablate_D2   | dmae   | 1184 |     -0.015 |    -0.042 |     0.012 |        0.341 |    1.000 |      -0.032 | True         |
|     1 | holdout | D2    | filler_D2 − ablate_D2   | dbias  | 1184 |      0.030 |     0.002 |     0.060 |        0.220 |    1.000 |       0.059 | True         |
|     1 | holdout | D3    | filler_D3 − four_d_full | dmae   | 1184 |      0.025 |    -0.003 |     0.055 |        0.078 |    0.621 |       0.050 | True         |
|     1 | holdout | D3    | filler_D3 − four_d_full | dbias  | 1184 |     -0.038 |    -0.069 |    -0.006 |        0.003 |    0.044 |      -0.069 | True         |
|     1 | holdout | D3    | filler_D3 − ablate_D3   | dmae   | 1184 |      0.014 |    -0.015 |     0.043 |        0.115 |    0.806 |       0.027 | True         |
|     1 | holdout | D3    | filler_D3 − ablate_D3   | dbias  | 1184 |     -0.043 |    -0.075 |    -0.010 |        0.005 |    0.071 |      -0.076 | True         |
|     1 | holdout | D4    | filler_D4 − four_d_full | dmae   | 1184 |     -0.001 |    -0.029 |     0.028 |        0.660 |    1.000 |      -0.002 | True         |
|     1 | holdout | D4    | filler_D4 − four_d_full | dbias  | 1184 |      0.040 |     0.008 |     0.070 |        0.007 |    0.089 |       0.073 | True         |
|     1 | holdout | D4    | filler_D4 − ablate_D4   | dmae   | 1184 |      0.020 |    -0.008 |     0.047 |        0.125 |    0.806 |       0.041 | True         |
|     1 | holdout | D4    | filler_D4 − ablate_D4   | dbias  | 1184 |      0.009 |    -0.021 |     0.039 |        0.459 |    1.000 |       0.016 | True         |
|     2 | valid   | D1    | filler_D1 − four_d_full | dmae   |  400 |     -0.066 |    -0.117 |    -0.016 |        0.012 |    0.148 |      -0.125 | False        |
|     2 | valid   | D1    | filler_D1 − four_d_full | dbias  |  400 |      0.260 |     0.211 |     0.310 |        0.000 |    0.000 |       0.519 | False        |
|     2 | valid   | D1    | filler_D1 − ablate_D1   | dmae   |  400 |      0.028 |    -0.015 |     0.069 |        0.201 |    1.000 |       0.065 | True         |
|     2 | valid   | D1    | filler_D1 − ablate_D1   | dbias  |  400 |      0.052 |     0.007 |     0.099 |        0.016 |    0.174 |       0.110 | True         |
|     2 | valid   | D2    | filler_D2 − four_d_full | dmae   |  400 |     -0.051 |    -0.094 |    -0.007 |        0.010 |    0.135 |      -0.115 | True         |
|     2 | valid   | D2    | filler_D2 − four_d_full | dbias  |  400 |      0.144 |     0.098 |     0.189 |        0.000 |    0.000 |       0.316 | False        |
|     2 | valid   | D2    | filler_D2 − ablate_D2   | dmae   |  400 |     -0.025 |    -0.072 |     0.023 |        0.358 |    1.000 |      -0.051 | True         |
|     2 | valid   | D2    | filler_D2 − ablate_D2   | dbias  |  400 |      0.098 |     0.045 |     0.150 |        0.002 |    0.027 |       0.180 | False        |
|     2 | valid   | D3    | filler_D3 − four_d_full | dmae   |  400 |      0.027 |    -0.020 |     0.073 |        0.221 |    1.000 |       0.056 | True         |
|     2 | valid   | D3    | filler_D3 − four_d_full | dbias  |  400 |     -0.038 |    -0.088 |     0.013 |        0.157 |    1.000 |      -0.072 | True         |
|     2 | valid   | D3    | filler_D3 − ablate_D3   | dmae   |  400 |      0.049 |     0.001 |     0.097 |        0.027 |    0.270 |       0.098 | True         |
|     2 | valid   | D3    | filler_D3 − ablate_D3   | dbias  |  400 |     -0.022 |    -0.074 |     0.028 |        0.451 |    1.000 |      -0.042 | True         |
|     2 | valid   | D4    | filler_D4 − four_d_full | dmae   |  400 |     -0.018 |    -0.065 |     0.030 |        0.529 |    1.000 |      -0.036 | True         |
|     2 | valid   | D4    | filler_D4 − four_d_full | dbias  |  400 |      0.035 |    -0.018 |     0.085 |        0.077 |    0.692 |       0.065 | True         |
|     2 | valid   | D4    | filler_D4 − ablate_D4   | dmae   |  400 |      0.012 |    -0.035 |     0.059 |        0.637 |    1.000 |       0.024 | True         |
|     2 | valid   | D4    | filler_D4 − ablate_D4   | dbias  |  400 |      0.006 |    -0.046 |     0.057 |        0.650 |    1.000 |       0.012 | True         |
|     2 | holdout | D1    | filler_D1 − four_d_full | dmae   | 1184 |     -0.043 |    -0.075 |    -0.011 |        0.015 |    0.168 |      -0.076 | True         |
|     2 | holdout | D1    | filler_D1 − four_d_full | dbias  | 1184 |      0.247 |     0.213 |     0.279 |        0.000 |    0.000 |       0.428 | False        |
|     2 | holdout | D1    | filler_D1 − ablate_D1   | dmae   | 1184 |      0.003 |    -0.024 |     0.031 |        0.720 |    1.000 |       0.007 | True         |
|     2 | holdout | D1    | filler_D1 − ablate_D1   | dbias  | 1184 |      0.065 |     0.034 |     0.096 |        0.000 |    0.000 |       0.122 | True         |
|     2 | holdout | D2    | filler_D2 − four_d_full | dmae   | 1184 |     -0.019 |    -0.050 |     0.011 |        0.246 |    1.000 |      -0.036 | True         |
|     2 | holdout | D2    | filler_D2 − four_d_full | dbias  | 1184 |      0.147 |     0.114 |     0.179 |        0.000 |    0.000 |       0.265 | False        |
|     2 | holdout | D2    | filler_D2 − ablate_D2   | dmae   | 1184 |     -0.005 |    -0.033 |     0.023 |        0.710 |    1.000 |      -0.011 | True         |
|     2 | holdout | D2    | filler_D2 − ablate_D2   | dbias  | 1184 |      0.040 |     0.012 |     0.071 |        0.006 |    0.068 |       0.078 | True         |
|     2 | holdout | D3    | filler_D3 − four_d_full | dmae   | 1184 |      0.010 |    -0.020 |     0.039 |        0.250 |    1.000 |       0.019 | True         |
|     2 | holdout | D3    | filler_D3 − four_d_full | dbias  | 1184 |     -0.007 |    -0.039 |     0.024 |        0.451 |    1.000 |      -0.013 | True         |
|     2 | holdout | D3    | filler_D3 − ablate_D3   | dmae   | 1184 |      0.010 |    -0.020 |     0.040 |        0.514 |    1.000 |       0.019 | True         |
|     2 | holdout | D3    | filler_D3 − ablate_D3   | dbias  | 1184 |     -0.020 |    -0.051 |     0.011 |        0.182 |    1.000 |      -0.037 | True         |
|     2 | holdout | D4    | filler_D4 − four_d_full | dmae   | 1183 |     -0.021 |    -0.050 |     0.008 |        0.305 |    1.000 |      -0.041 | True         |
|     2 | holdout | D4    | filler_D4 − four_d_full | dbias  | 1183 |      0.062 |     0.030 |     0.095 |        0.000 |    0.001 |       0.111 | True         |
|     2 | holdout | D4    | filler_D4 − ablate_D4   | dmae   | 1183 |     -0.016 |    -0.043 |     0.012 |        0.368 |    1.000 |      -0.032 | True         |
|     2 | holdout | D4    | filler_D4 − ablate_D4   | dbias  | 1183 |      0.019 |    -0.011 |     0.050 |        0.143 |    1.000 |       0.036 | True         |
