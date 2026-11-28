# 校准后 four_d_full 相对其他条件的配对 ΔMAE（负值 = four_d_full 更好）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; 20_补充实验_API/EXP_C_dev_calibration/raw_results.csv; 20_补充实验_API/EXP_E_gemba/raw_results.csv; run=1；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

判定：Wilcoxon p < 0.05 且 95% CI 在 0 一侧 → 更好/更差；否则 90% CI 在 ±0.10 内 → 等效；否则无法判断（次要终点，不做 Holm）。

| scheme        | test_split   | method   | comparison                         |    n |   estimate |   ci95_lo |   ci95_hi |   ci90_lo |   ci90_hi |   wilcoxon_p | equiv_0.10   | equiv_0.05   | verdict   |
|:--------------|:-------------|:---------|:-----------------------------------|-----:|-----------:|----------:|----------:|----------:|----------:|-------------:|:-------------|:-------------|:----------|
| scheme1_DEV   | valid        | none     | four_d_full vs baseline_flat       |  400 |      0.082 |     0.009 |     0.156 |     0.021 |     0.144 |        0.032 | False        | False        | 更差        |
| scheme1_DEV   | valid        | none     | four_d_full vs matched_length_flat |  400 |      0.059 |    -0.021 |     0.141 |    -0.009 |     0.126 |        0.209 | False        | False        | 无法判断      |
| scheme1_DEV   | valid        | none     | four_d_full vs GEMBA-MQM           |  400 |      0.103 |     0.011 |     0.192 |     0.026 |     0.178 |        0.056 | False        | False        | 无法判断      |
| scheme1_DEV   | valid        | shift    | four_d_full vs baseline_flat       |  400 |      0.018 |    -0.035 |     0.071 |    -0.026 |     0.063 |        0.773 | True         | False        | 等效        |
| scheme1_DEV   | valid        | shift    | four_d_full vs matched_length_flat |  400 |     -0.008 |    -0.058 |     0.044 |    -0.050 |     0.035 |        0.284 | True         | True         | 等效        |
| scheme1_DEV   | valid        | shift    | four_d_full vs GEMBA-MQM           |  400 |      0.048 |    -0.032 |     0.127 |    -0.018 |     0.114 |        0.463 | False        | False        | 无法判断      |
| scheme1_DEV   | valid        | linear   | four_d_full vs baseline_flat       |  400 |     -0.016 |    -0.054 |     0.024 |    -0.048 |     0.017 |        0.183 | True         | True         | 等效        |
| scheme1_DEV   | valid        | linear   | four_d_full vs matched_length_flat |  400 |     -0.028 |    -0.065 |     0.010 |    -0.059 |     0.003 |        0.031 | True         | False        | 等效        |
| scheme1_DEV   | valid        | linear   | four_d_full vs GEMBA-MQM           |  400 |      0.054 |     0.008 |     0.102 |     0.015 |     0.095 |        0.083 | True         | False        | 等效        |
| scheme1_DEV   | valid        | isotonic | four_d_full vs baseline_flat       |  400 |     -0.024 |    -0.065 |     0.019 |    -0.059 |     0.011 |        0.144 | True         | False        | 等效        |
| scheme1_DEV   | valid        | isotonic | four_d_full vs matched_length_flat |  400 |     -0.014 |    -0.055 |     0.028 |    -0.048 |     0.021 |        0.258 | True         | True         | 等效        |
| scheme1_DEV   | valid        | isotonic | four_d_full vs GEMBA-MQM           |  400 |      0.028 |    -0.023 |     0.079 |    -0.014 |     0.071 |        0.964 | True         | False        | 等效        |
| scheme1_DEV   | holdout      | none     | four_d_full vs baseline_flat       | 1184 |      0.022 |    -0.018 |     0.062 |    -0.012 |     0.055 |        0.259 | True         | False        | 等效        |
| scheme1_DEV   | holdout      | none     | four_d_full vs matched_length_flat | 1184 |     -0.007 |    -0.056 |     0.039 |    -0.048 |     0.032 |        0.779 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | none     | four_d_full vs GEMBA-MQM           | 1181 |      0.031 |    -0.018 |     0.083 |    -0.012 |     0.074 |        0.294 | True         | False        | 等效        |
| scheme1_DEV   | holdout      | shift    | four_d_full vs baseline_flat       | 1184 |     -0.020 |    -0.050 |     0.009 |    -0.046 |     0.004 |        0.113 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | shift    | four_d_full vs matched_length_flat | 1184 |     -0.032 |    -0.063 |    -0.001 |    -0.059 |    -0.006 |        0.038 | True         | False        | 更好        |
| scheme1_DEV   | holdout      | shift    | four_d_full vs GEMBA-MQM           | 1181 |     -0.001 |    -0.045 |     0.044 |    -0.039 |     0.037 |        0.974 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | linear   | four_d_full vs baseline_flat       | 1184 |     -0.041 |    -0.063 |    -0.020 |    -0.060 |    -0.023 |        0.000 | True         | False        | 更好        |
| scheme1_DEV   | holdout      | linear   | four_d_full vs matched_length_flat | 1184 |     -0.059 |    -0.082 |    -0.037 |    -0.078 |    -0.040 |        0.000 | True         | False        | 更好        |
| scheme1_DEV   | holdout      | linear   | four_d_full vs GEMBA-MQM           | 1181 |      0.011 |    -0.015 |     0.038 |    -0.011 |     0.033 |        0.486 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | isotonic | four_d_full vs baseline_flat       | 1184 |     -0.026 |    -0.051 |    -0.001 |    -0.047 |    -0.005 |        0.069 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | isotonic | four_d_full vs matched_length_flat | 1184 |     -0.017 |    -0.042 |     0.007 |    -0.038 |     0.003 |        0.052 | True         | True         | 等效        |
| scheme1_DEV   | holdout      | isotonic | four_d_full vs GEMBA-MQM           | 1181 |      0.017 |    -0.011 |     0.044 |    -0.007 |     0.040 |        0.574 | True         | True         | 等效        |
| scheme2_VALID | holdout      | none     | four_d_full vs baseline_flat       | 1184 |      0.022 |    -0.018 |     0.062 |    -0.012 |     0.055 |        0.259 | True         | False        | 等效        |
| scheme2_VALID | holdout      | none     | four_d_full vs matched_length_flat | 1184 |     -0.007 |    -0.056 |     0.039 |    -0.048 |     0.032 |        0.779 | True         | True         | 等效        |
| scheme2_VALID | holdout      | none     | four_d_full vs GEMBA-MQM           | 1181 |      0.031 |    -0.018 |     0.083 |    -0.012 |     0.074 |        0.294 | True         | False        | 等效        |
| scheme2_VALID | holdout      | shift    | four_d_full vs baseline_flat       | 1184 |     -0.029 |    -0.059 |    -0.000 |    -0.055 |    -0.004 |        0.092 | True         | False        | 等效        |
| scheme2_VALID | holdout      | shift    | four_d_full vs matched_length_flat | 1184 |     -0.030 |    -0.062 |     0.001 |    -0.057 |    -0.004 |        0.024 | True         | False        | 等效        |
| scheme2_VALID | holdout      | shift    | four_d_full vs GEMBA-MQM           | 1181 |      0.007 |    -0.038 |     0.053 |    -0.032 |     0.045 |        0.669 | True         | True         | 等效        |
| scheme2_VALID | holdout      | linear   | four_d_full vs baseline_flat       | 1184 |     -0.040 |    -0.064 |    -0.018 |    -0.060 |    -0.021 |        0.000 | True         | False        | 更好        |
| scheme2_VALID | holdout      | linear   | four_d_full vs matched_length_flat | 1184 |     -0.062 |    -0.086 |    -0.039 |    -0.083 |    -0.043 |        0.000 | True         | False        | 更好        |
| scheme2_VALID | holdout      | linear   | four_d_full vs GEMBA-MQM           | 1181 |      0.024 |    -0.004 |     0.052 |     0.000 |     0.047 |        0.133 | True         | True         | 等效        |
| scheme2_VALID | holdout      | isotonic | four_d_full vs baseline_flat       | 1184 |      0.013 |    -0.014 |     0.040 |    -0.009 |     0.036 |        0.168 | True         | True         | 等效        |
| scheme2_VALID | holdout      | isotonic | four_d_full vs matched_length_flat | 1184 |     -0.005 |    -0.031 |     0.020 |    -0.026 |     0.016 |        0.154 | True         | True         | 等效        |
| scheme2_VALID | holdout      | isotonic | four_d_full vs GEMBA-MQM           | 1181 |      0.012 |    -0.018 |     0.042 |    -0.013 |     0.037 |        0.929 | True         | True         | 等效        |
