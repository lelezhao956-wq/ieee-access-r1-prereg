# 消融复现判定（plan 5）

数据来源：20_补充实验_API/EXP_A_main_ablation/raw_results.csv; T=0.7；人工分数：7.25eswa__clean_corpus_v2.xlsx / 7.25eswa__holdout_clean.xlsx（human_score）

复现 = HOLDOUT 与 VALID 方向一致 + HOLDOUT Holm p < 0.05（第 1 次运行）+ 第 1、2 次运行 HOLDOUT 方向一致。

| dim   | stat   |   valid_est |   holdout_run1_est |   holdout_run1_p_holm |   holdout_run2_est |   holdout_run2_p_holm | valid_holdout_same_direction   | run1_run2_same_direction   | replicated   |
|:------|:-------|------------:|-------------------:|----------------------:|-------------------:|----------------------:|:-------------------------------|:---------------------------|:-------------|
| D1    | dmae   |      -0.010 |             -0.047 |                 0.012 |             -0.047 |                 0.016 | True                           | True                       | True         |
| D1    | dbias  |       0.207 |              0.182 |                 0.000 |              0.182 |                 0.000 | True                           | True                       | True         |
| D2    | dmae   |       0.009 |             -0.011 |                 1.000 |             -0.014 |                 1.000 | False                          | True                       | False        |
| D2    | dbias  |       0.105 |              0.100 |                 0.000 |              0.107 |                 0.000 | True                           | True                       | True         |
| D3    | dmae   |       0.035 |              0.012 |                 1.000 |              0.000 |                 1.000 | True                           | True                       | False        |
| D3    | dbias  |      -0.014 |              0.005 |                 1.000 |              0.013 |                 1.000 | False                          | True                       | False        |
| D4    | dmae   |      -0.019 |             -0.021 |                 0.254 |             -0.005 |                 1.000 | True                           | True                       | False        |
| D4    | dbias  |       0.030 |              0.031 |                 0.213 |              0.043 |                 0.030 | True                           | True                       | False        |
