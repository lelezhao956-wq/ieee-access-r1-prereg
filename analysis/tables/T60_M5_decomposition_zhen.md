# M5 ZH→EN 变化分解：模型版本（G − 7 月）与标签修正（A − G）

数据来源同 T59

EN→ZH 7 月标签本来正确，新旧差异 ≈ 模型版本（deepseek-chat → deepseek-flash）+ max_tokens 512 → 1024。

| split   | condition           | metric   |   total_change |   model_version |   label_fix |
|:--------|:--------------------|:---------|---------------:|----------------:|------------:|
| holdout | baseline_flat       | bias     |         -0.526 |          -0.960 |       0.434 |
| holdout | baseline_flat       | mae      |         -0.369 |          -0.211 |      -0.158 |
| holdout | four_d_full         | bias     |         -0.400 |          -0.811 |       0.411 |
| holdout | four_d_full         | mae      |         -0.175 |           0.060 |      -0.235 |
| holdout | matched_length_flat | bias     |          0.073 |          -0.304 |       0.377 |
| holdout | matched_length_flat | mae      |         -0.203 |          -0.130 |      -0.073 |
| valid   | baseline_flat       | bias     |         -0.422 |          -0.991 |       0.569 |
| valid   | baseline_flat       | mae      |         -0.191 |           0.085 |      -0.276 |
| valid   | four_d_full         | bias     |         -0.511 |          -0.959 |       0.449 |
| valid   | four_d_full         | mae      |         -0.062 |           0.195 |      -0.257 |
| valid   | matched_length_flat | bias     |         -0.041 |          -0.350 |       0.309 |
| valid   | matched_length_flat | mae      |         -0.208 |          -0.136 |      -0.072 |
