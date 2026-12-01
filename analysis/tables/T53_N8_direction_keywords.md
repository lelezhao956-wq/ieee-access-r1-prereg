# N8 方向混淆关键词命中率（ZH→EN，VALID+HOLDOUT）

数据来源：EXP_{A,G,H,Q}/raw_response/*.json 的 final_response_used_for_scoring；7 月：B_逐条分数与校准/7.25eswa__{valid,holdout}_run.csv 的 raw_json

关键词：scripts/32_error_analysis_selection.py 第 101–102 行的 5 条正则（DIRECTION_CONFUSION_PATTERNS，定义在第 99–104 行）：未翻译成中文 | 译文是英文.{0,20}(错误 | 丢失 | 未) | 应.{0,10}翻译.{0,10}中文 | 源文是中文.{0,15}译文.{0,10}英文 | 翻译方向.{0,10}反

| source                                | condition                      |   n_zhen |   hits |   rate |
|:--------------------------------------|:-------------------------------|---------:|-------:|-------:|
| R1 EXP_A run1                         | ablate_D1                      |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | ablate_D2                      |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | ablate_D3                      |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | ablate_D4                      |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | baseline_flat                  |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | four_d_full                    |      798 |      0 |  0.000 |
| R1 EXP_A run1                         | matched_length_flat            |      798 |      0 |  0.000 |
| R1 EXP_G run1                         | baseline_flat_WRONGLABEL       |      798 |      0 |  0.000 |
| R1 EXP_G run1                         | four_d_full_WRONGLABEL         |      798 |     17 |  0.021 |
| R1 EXP_G run1                         | matched_length_flat_WRONGLABEL |      798 |     26 |  0.033 |
| R1 EXP_H run1                         | baseline_flat_EN               |      798 |      0 |  0.000 |
| R1 EXP_H run1                         | four_d_full_EN                 |      798 |      0 |  0.000 |
| R1 EXP_H run1                         | matched_length_flat_EN         |      798 |      0 |  0.000 |
| R1 EXP_Q run1                         | baseline_flat                  |      798 |      0 |  0.000 |
| R1 EXP_Q run1                         | four_d_full                    |      798 |      0 |  0.000 |
| R1 EXP_Q run1                         | matched_length_flat            |      798 |      0 |  0.000 |
| July valid                            | baseline_flat                  |      200 |      0 |  0.000 |
| July valid                            | four_d_full                    |      200 |      9 |  0.045 |
| July valid                            | matched_length_flat            |      200 |     12 |  0.060 |
| July holdout                          | baseline_flat                  |      598 |      0 |  0.000 |
| July holdout                          | four_d_full                    |      598 |     40 |  0.067 |
| July holdout                          | matched_length_flat            |      598 |     34 |  0.057 |
| July VALID+HOLDOUT (对照 49/798、46/798) | baseline_flat                  |      798 |      0 |  0.000 |
| July VALID+HOLDOUT (对照 49/798、46/798) | four_d_full                    |      798 |     49 |  0.061 |
| July VALID+HOLDOUT (对照 49/798、46/798) | matched_length_flat            |      798 |     46 |  0.058 |
