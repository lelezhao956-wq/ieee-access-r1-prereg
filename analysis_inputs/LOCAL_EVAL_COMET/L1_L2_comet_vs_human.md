# L1 CometKiwi / L2 COMET-22 vs human_score

source: LOCAL_EVAL_COMET/comet_scores.csv (scripts code/comet_score.py, code/comet_analysis.py); human_score from clean_corpus_v2.xlsx; ids FROZEN_CONFIG_R1/item_lists; run: local, no API. Linear map to 1–5 fitted per direction on DEV, clipped to [1,5]. GEMBA few-shot overlap items are not removed here (they only apply to GEMBA comparisons).

| metric    | item_set                 | direction   | split   |   n |   pearson |   spearman |   spearman_ci_lo |   spearman_ci_hi |   bias_mapped |   mae_mapped |
|:----------|:-------------------------|:------------|:--------|----:|----------:|-----------:|-----------------:|-----------------:|--------------:|-------------:|
| cometkiwi | all                      | enzh        | dev     | 200 |     0.586 |      0.637 |            0.545 |            0.712 |         0.010 |        0.922 |
| cometkiwi | all                      | enzh        | valid   | 200 |     0.604 |      0.686 |            0.610 |            0.744 |         0.192 |        0.889 |
| cometkiwi | all                      | enzh        | holdout | 586 |     0.587 |      0.639 |            0.593 |            0.680 |         0.031 |        0.950 |
| cometkiwi | all                      | zhen        | dev     | 200 |     0.342 |      0.407 |            0.274 |            0.526 |         0.000 |        1.247 |
| cometkiwi | all                      | zhen        | valid   | 200 |     0.190 |      0.266 |            0.132 |            0.389 |         0.161 |        1.356 |
| cometkiwi | all                      | zhen        | holdout | 598 |     0.370 |      0.416 |            0.345 |            0.484 |         0.236 |        1.275 |
| comet22   | strict                   | enzh        | dev     | 195 |     0.626 |      0.661 |            0.577 |            0.735 |         0.004 |        0.865 |
| comet22   | strict                   | enzh        | valid   | 196 |     0.694 |      0.731 |            0.664 |            0.783 |         0.051 |        0.803 |
| comet22   | strict                   | enzh        | holdout | 581 |     0.625 |      0.668 |            0.620 |            0.709 |        -0.044 |        0.889 |
| comet22   | strict                   | zhen        | dev     | 199 |     0.449 |      0.477 |            0.361 |            0.581 |         0.001 |        1.183 |
| comet22   | strict                   | zhen        | valid   | 197 |     0.299 |      0.383 |            0.253 |            0.501 |         0.141 |        1.297 |
| comet22   | strict                   | zhen        | holdout | 592 |     0.475 |      0.524 |            0.461 |            0.582 |         0.206 |        1.198 |
| comet22   | strict+punct_insensitive | enzh        | dev     | 195 |     0.626 |      0.661 |            0.577 |            0.735 |         0.004 |        0.865 |
| comet22   | strict+punct_insensitive | enzh        | valid   | 196 |     0.694 |      0.731 |            0.664 |            0.783 |         0.051 |        0.803 |
| comet22   | strict+punct_insensitive | enzh        | holdout | 581 |     0.625 |      0.668 |            0.620 |            0.709 |        -0.044 |        0.889 |
| comet22   | strict+punct_insensitive | zhen        | dev     | 200 |     0.448 |      0.475 |            0.362 |            0.574 |         0.001 |        1.183 |
| comet22   | strict+punct_insensitive | zhen        | valid   | 198 |     0.296 |      0.378 |            0.249 |            0.498 |         0.153 |        1.297 |
| comet22   | strict+punct_insensitive | zhen        | holdout | 594 |     0.474 |      0.523 |            0.461 |            0.579 |         0.218 |        1.200 |
