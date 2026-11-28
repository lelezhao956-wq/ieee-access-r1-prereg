# 消融效应相对单次运行噪声的大小（N9）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

noise_se = √(σ²_ablate + σ²_4D)/√n，σ = 第 1、2 次运行之间的条目级噪声 SD；这是只由采样噪声造成的 ΔMAE 标准误的近似。

| split   | dim   |   dmae_run1 |   noise_se |   effect_over_noise_se |   boot_ci_halfwidth |
|:--------|:------|------------:|-----------:|-----------------------:|--------------------:|
| valid   | D1    |      -0.010 |      0.024 |                 -0.414 |               0.053 |
| valid   | D2    |       0.009 |      0.025 |                  0.362 |               0.050 |
| valid   | D3    |       0.035 |      0.024 |                  1.431 |               0.050 |
| valid   | D4    |      -0.019 |      0.025 |                 -0.757 |               0.050 |
| holdout | D1    |      -0.047 |      0.015 |                 -3.153 |               0.028 |
| holdout | D2    |      -0.011 |      0.015 |                 -0.737 |               0.030 |
| holdout | D3    |       0.012 |      0.015 |                  0.756 |               0.028 |
| holdout | D4    |      -0.021 |      0.015 |                 -1.378 |               0.028 |
