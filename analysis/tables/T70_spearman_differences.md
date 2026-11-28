# T70：Spearman 相关差的配对 bootstrap（FINAL_FIXES_R1b 第 3 项；锁定方案之外，探索性）

数据来源：20_补充实验_API/EXP_A、EXP_Q、EXP_F、EXP_E 的 raw_results.csv（run 1）；人工分数同 T01

差值 = ρ(a) − ρ(b)，按条目配对重抽样 5,000 次、种子 42；p 为 bootstrap 双侧 p，Holm 在每个 scope 内校正。GEMBA 比较剔除 5 条 few-shot 重合条目。

| scope                                        | comparison                        |    n |   rho_a |   rho_b |   estimate |   ci95_lo |   ci95_hi |   boot_p |   p_holm_within_scope |
|:---------------------------------------------|:----------------------------------|-----:|--------:|--------:|-----------:|----------:|----------:|---------:|----------------------:|
| HOLDOUT deepseek-flash T0.7 run1             | four_d_full − baseline_flat       | 1184 |   0.617 |   0.600 |      0.017 |    -0.008 |     0.042 |    0.197 |                 0.197 |
| HOLDOUT deepseek-flash T0.7 run1             | four_d_full − matched_length_flat | 1184 |   0.617 |   0.596 |      0.021 |    -0.002 |     0.045 |    0.080 |                 0.161 |
| HOLDOUT qwen-plus T0.7 run1                  | four_d_full − baseline_flat       | 1183 |   0.609 |   0.596 |      0.013 |    -0.007 |     0.033 |    0.199 |                 0.398 |
| HOLDOUT qwen-plus T0.7 run1                  | four_d_full − matched_length_flat | 1184 |   0.608 |   0.612 |     -0.005 |    -0.023 |     0.014 |    0.618 |                 0.618 |
| VALID deepseek-flash T0.7 run1               | four_d_full − baseline_flat       |  400 |   0.556 |   0.575 |     -0.019 |    -0.063 |     0.024 |    0.378 |                 0.755 |
| VALID deepseek-flash T0.7 run1               | four_d_full − matched_length_flat |  400 |   0.556 |   0.556 |      0.000 |    -0.041 |     0.042 |    0.969 |                 0.969 |
| VALID qwen-plus T0.7 run1                    | four_d_full − baseline_flat       |  399 |   0.560 |   0.564 |     -0.004 |    -0.040 |     0.033 |    0.834 |                 0.834 |
| VALID qwen-plus T0.7 run1                    | four_d_full − matched_length_flat |  399 |   0.560 |   0.547 |      0.013 |    -0.015 |     0.042 |    0.374 |                 0.747 |
| HOLDOUT deepseek-flash T0 (experiments F, E) | four_d_full − baseline_flat       | 1181 |   0.622 |   0.619 |      0.003 |    -0.020 |     0.025 |    0.810 |                 0.963 |
| HOLDOUT deepseek-flash T0 (experiments F, E) | four_d_full − matched_length_flat | 1181 |   0.622 |   0.611 |      0.010 |    -0.012 |     0.032 |    0.341 |                 0.963 |
| HOLDOUT deepseek-flash T0 (experiments F, E) | GEMBA-MQM − baseline_flat         | 1181 |   0.636 |   0.619 |      0.017 |    -0.011 |     0.043 |    0.241 |                 0.963 |
| HOLDOUT deepseek-flash T0 (experiments F, E) | GEMBA-MQM − matched_length_flat   | 1181 |   0.636 |   0.611 |      0.024 |    -0.003 |     0.053 |    0.078 |                 0.388 |
| HOLDOUT deepseek-flash T0 (experiments F, E) | GEMBA-MQM − four_d_full           | 1181 |   0.636 |   0.622 |      0.014 |    -0.012 |     0.040 |    0.302 |                 0.963 |
