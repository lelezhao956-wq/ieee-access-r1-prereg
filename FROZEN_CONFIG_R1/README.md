# FROZEN_CONFIG_R1 —— 已锁定（2026-11-27T21:27:08Z UTC）

- run_config.yaml：全部参数、实验定义、随机种子、价格、预算
- item_lists/：DEV/VALID/HOLDOUT 条目清单、重复抽样 100 条、试跑样本、GEMBA few-shot 重合条目；SHA-256 见 ITEM_LISTS_SUMMARY.json
- items/items_R1.jsonl：引擎输入（只含 item_id、direction、split、source_clean、candidate_mt_clean，不含任何人工评分字段）
- prompts/：每个条件、每个方向实际发送的消息模板（{SOURCE}/{TRANSLATION} 为占位符），另含 JSON 修复 prompt
- code_snapshot/：engine_R1 代码快照
- LOCK_MANIFEST.txt：以上全部文件和 `00_报告与审计/FROZEN_ANALYSIS_PLAN_R1.md` 的 SHA-256 与锁定时间（UTC）；锁定前的草稿校验和 DRAFT_SHA256SUMS.txt 保留作对照
