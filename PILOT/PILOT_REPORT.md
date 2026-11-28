# 试跑报告（MASTER 阶段 4）

只用 DEV 条目；不与人工分数比较；试跑数据不进入任何分析。

标准：解析成功率 ≥ 95%；截断率 ≤ 2%；model 全部正确；无推理内容；费用与空跑估算相差 ≤ 50%（按服务商合计）。

## 总体

```json
{
 "settings": 30,
 "calls": 600,
 "completed": 600,
 "parse_success": 1.0,
 "truncation": 0.0,
 "model_ok": true,
 "reasoning_any": false,
 "cost_cny": 0.6530811200000001,
 "est_cost_cny": 0.7077219913994311,
 "cost_dev": -0.07720668859163982,
 "cost_dev_by_provider": {
  "deepseek": -0.08338379075639812,
  "qwen": -0.005752322869955084
 },
 "settings_failing": [],
 "cost_ok": true,
 "pass": true
}
```

## 每种设置

| experiment   | condition                      |   temperature | provider   |   n |   completed |   parse_success |   truncation | model_ok   | reasoning_any   |   cost_cny |   est_cost_cny |   mean_prompt_tokens |   mean_completion_tokens |   cost_dev | pass   |
|:-------------|:-------------------------------|--------------:|:-----------|----:|------------:|----------------:|-------------:|:-----------|:----------------|-----------:|---------------:|---------------------:|-------------------------:|-----------:|:-------|
| A            | ablate_D1                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0295 |         0.0252 |               580.4  |                   225.25 |     0.1691 | True   |
| A            | ablate_D2                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.029  |         0.0252 |               569.4  |                   226.1  |     0.1482 | True   |
| A            | ablate_D3                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0287 |         0.0252 |               573.4  |                   242.15 |     0.1376 | True   |
| A            | ablate_D4                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0224 |         0.0252 |               569.4  |                   189.15 |    -0.1131 | True   |
| A            | baseline_flat                  |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0036 |         0.0252 |               147.4  |                     9.8  |    -0.8571 | True   |
| A            | four_d_full                    |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.026  |         0.0252 |               664.4  |                   257.15 |     0.0286 | True   |
| A            | matched_length_flat            |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0227 |         0.0252 |               666.4  |                   200.25 |    -0.1005 | True   |
| B            | baseline_flat                  |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0036 |         0.0212 |               147.4  |                     9.4  |    -0.8311 | True   |
| B            | four_d_full                    |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0268 |         0.0212 |               664.4  |                   236.9  |     0.2683 | True   |
| B            | matched_length_flat            |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0219 |         0.0212 |               666.4  |                   209.25 |     0.0353 | True   |
| C            | baseline_flat                  |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0037 |         0.0212 |               147.4  |                     9.8  |    -0.8237 | True   |
| C            | four_d_full                    |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0254 |         0.0212 |               664.4  |                   231.65 |     0.2011 | True   |
| C            | matched_length_flat            |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0241 |         0.0212 |               666.4  |                   207.8  |     0.1365 | True   |
| D            | filler_D1                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0315 |         0.0305 |               678.4  |                   225.8  |     0.0338 | True   |
| D            | filler_D2                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.033  |         0.0305 |               667.4  |                   252.35 |     0.0839 | True   |
| D            | filler_D3                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0309 |         0.0305 |               671.4  |                   246.1  |     0.0125 | True   |
| D            | filler_D4                      |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0288 |         0.0305 |               670.4  |                   240.9  |    -0.0553 | True   |
| E            | GEMBA-MQM                      |           0   | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0126 |         0.0277 |              1137.35 |                    51.95 |    -0.5456 | True   |
| F            | baseline_flat                  |           0   | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0036 |         0.0212 |               147.4  |                     9.9  |    -0.8297 | True   |
| F            | four_d_full                    |           0   | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0263 |         0.0212 |               664.4  |                   245.6  |     0.2389 | True   |
| F            | matched_length_flat            |           0   | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0223 |         0.0212 |               666.4  |                   199.7  |     0.05   | True   |
| G            | baseline_flat_WRONGLABEL       |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0042 |         0.0223 |               169.25 |                     9.9  |    -0.8127 | True   |
| G            | four_d_full_WRONGLABEL         |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0336 |         0.0223 |               686.25 |                   248.35 |     0.506  | True   |
| G            | matched_length_flat_WRONGLABEL |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0317 |         0.0223 |               688.25 |                   223.9  |     0.4201 | True   |
| H            | baseline_flat_EN               |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0041 |         0.0225 |               165.4  |                     9.6  |    -0.819  | True   |
| H            | four_d_full_EN                 |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0358 |         0.0225 |               749.4  |                   259.65 |     0.5881 | True   |
| H            | matched_length_flat_EN         |           0.7 | deepseek   |  20 |          20 |               1 |            0 | True       | False           |     0.0315 |         0.0225 |               753.4  |                   204.9  |     0.3972 | True   |
| Q            | baseline_flat                  |           0.7 | qwen       |  20 |          20 |               1 |            0 | True       | False           |     0.0029 |         0.0188 |               161.15 |                     9    |    -0.8435 | True   |
| Q            | four_d_full                    |           0.7 | qwen       |  20 |          20 |               1 |            0 | True       | False           |     0.0282 |         0.0188 |               731.15 |                   411.7  |     0.5005 | True   |
| Q            | matched_length_flat            |           0.7 | qwen       |  20 |          20 |               1 |            0 | True       | False           |     0.0249 |         0.0188 |               704.15 |                   340.45 |     0.3257 | True   |

数据来源：`PILOT/PILOT_*/raw_results.csv`、`DRY_RUN/dry_run_summary.json`
