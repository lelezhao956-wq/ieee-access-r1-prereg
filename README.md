# ieee-access-r1-prereg — data and code for the IEEE Access R1 revision (4D-EF)

This repository holds the frozen configuration, the analysis plan, every raw model response and checkpoint of the
R1 revision experiments, the analysis code, and all result tables and figures.

**Lock commit.** Commit `865a5ce036a30872df64bc7641384d4b40da1ca2` froze the run configuration and analysis plan.
GitHub records it as pushed on **2026-11-27 21:27:49 UTC**, which was before the full-scale run started. Every later
commit only adds files after that commit; no history was rewritten.

- `FROZEN_CONFIG_R1/LOCK_MANIFEST.txt` lists the SHA-256 of every locked file. The manifest itself has SHA-256
  `53001a3d95fdabc34c477504f1e05db849b753e6a6faae6d7e124a23f185f106`.
- Provider-generated response timestamps show that every full-run call came after the push. See
  [`PROVENANCE_TIMESTAMPS.md`](PROVENANCE_TIMESTAMPS.md).
- Post-lock deviations are listed in [`DEVIATIONS.md`](DEVIATIONS.md). Every implementation decision is listed in
  [`DECISIONS_LOG.md`](DECISIONS_LOG.md).
- Tag `ieee-access-r1-submission` marks the version cited in the revised manuscript.

## Directory layout

| Path | Contents |
|---|---|
| `FROZEN_CONFIG_R1/` | **Locked in 865a5ce.** `run_config.yaml` (models, decoding parameters, seeds, experiments, expected calls); `prompts/*.json` (every condition × direction message template, with `{SOURCE}`/`{TRANSLATION}` placeholders); `item_lists/` (item IDs, split, direction, document/segment/system keys; no text); `code_snapshot/` (engine code at lock time); `LOCK_MANIFEST.txt`. `items/items_R1.jsonl` is listed in the manifest but **not distributed**; rebuild it with `scripts/fetch_wmt22.py`. |
| `00_报告与审计/FROZEN_ANALYSIS_PLAN_R1.md` | **Locked in 865a5ce.** The pre-specified analysis plan: endpoints P1–P4, Holm families, TOST margin, calibration, and the result-scenario rules. |
| `DEVIATIONS.md`, `DECISIONS_LOG.md` | Changes made after the lock (DV-01) and the full decision log (D-01 … D-42). |
| `engine_R1/` | Run engine actually used: `run_all.py` (stages precheck/verify/pilot/full/complete), `fourdpof/` (prompt construction, client, parsing, checkpointing), `r1/` (planning, cost, stop rules, pilot evaluation, completeness), `tests/`. It equals `FROZEN_CONFIG_R1/code_snapshot/` except for `r1/completeness.py`, a post-run reporting script that does not affect scoring. |
| `EXP_A_main_ablation/` … `EXP_Q_qwen/` | One folder per experiment (A main + ablation, 2 runs; B VALID run 3; C DEV calibration; D filler; E GEMBA-MQM; F temperature 0; G wrong direction label; H English prompts; Q Qwen). Each folder holds `raw_results.csv` (one row per item × condition × run × temperature), `checkpoint.csv` (engine checkpoint, including the raw model output in `raw_json`), and `raw_response/*.json` (one file per call; see "Redaction" below). |
| `PILOT/`, `VERIFY/`, `DRY_RUN/` | The 600-call pilot run before the lock, the 2 verification calls, and dry-run prompt hashes. |
| `RUN_COMPLETENESS_REPORT.md`, `RUN_MISSING_COMBINATIONS.csv`, `cost_ledger.jsonl`, `STATUS.json`, `run_logs/` | Completeness accounting: 56,278 of 56,282 combinations completed; the 4 missing combinations are Qwen inputs blocked by the provider's content moderation. Also the per-call cost ledger, the run status, and the logs. |
| `analysis/` | `code/` (analysis scripts; `run_analysis.py` runs everything), `tables/` (T00–T64, plus T54b; CSV + Markdown, each with a data-source line), `figures/` (PNG + PDF + source note), `summary_*.json`, `ANALYSIS_RUN_LOG.json`, `N12_PROMPT_APPENDIX.md`, `N13_REFERENCE_VERIFICATION.md`. |
| `analysis_inputs/` | Local CometKiwi / COMET-22 scores (`LOCAL_EVAL_COMET/`, scores and code only) and the per-rater MQM reproduction (`ADDENDUM1_A1_N2/`, IDs and numbers only). |
| `july_2026/` | The July 2026 checkpoints (deepseek-chat) behind the original submission that the analysis re-uses: DEV/VALID/HOLDOUT main runs, the VALID ablation and the filler runs. These contain model outputs only. |
| `data/human_scores_R1.csv` | Human scores for the 1,984 run items (human_score, mqm_penalty, number of raters, rater SD, dominant dimension, quality band, error counts). They are derived from WMT22 MQM annotations (Apache-2.0). |
| `data/item_text_sha256.csv`, `data/WMT22_MQM_SOURCE.json` | Per-item SHA-256 of the source and candidate text and of the engine-input line, plus the commit, license and file hashes of the MQM release used. |
| `scripts/fetch_wmt22.py` | Downloads the WMT22 MQM TSVs and rebuilds `FROZEN_CONFIG_R1/items/items_R1.jsonl`. |

## Reproduction

Requirements: Python ≥ 3.10 with `pandas numpy scipy statsmodels scikit-learn matplotlib pyyaml tabulate openpyxl`.

1. **Rebuild the engine input (no API key needed).**
   ```
   python scripts/fetch_wmt22.py
   ```
   The script downloads `google/wmt-mqm-human-evaluation@29acd69` (generalMT2022 enzh/zhen). It recovers the text of
   every item from its (direction, document, segment, system) key, removing only the `<v>`/`</v>` span markers.
   It then writes `FROZEN_CONFIG_R1/items/items_R1.jsonl` and checks it against `LOCK_MANIFEST.txt`. On the authors'
   machine all 1,984 items were recovered and the file hash equalled the locked hash
   `8bc6a9e1…cb2e2`. The rebuilt file is ignored by git; do not redistribute it.
2. **Re-run the analysis from the published responses (no API key needed).**
   ```
   cd analysis/code && python run_analysis.py && python an_t54b.py
   ```
   - Results are written to `analysis/tables`, `analysis/figures` and `analysis/summary_*.json`. Bootstrap uses
     5,000 draws with seed 42 (`R1_BOOT` overrides the number of draws).
   - On the release check, all 45 CSV tables were byte-identical to the published ones.
   - In this repository layout, `analysis/code/common.py` reads human scores from `data/human_scores_R1.csv`
     instead of the corpus workbook. This is the only code change made for the release; see the block marked
     "Public repository layout".
3. **Re-run the model calls (needs API keys and costs money).** After step 1:
   1. Set `LLM_API_KEY` (DeepSeek) and/or `DASHSCOPE_API_KEY` (Alibaba Cloud Bailian, Beijing region).
   2. Run `python engine_R1/run_all.py`.
   3. Models: `deepseek-flash` with thinking disabled, and `qwen-plus-2025-12-01` with `enable_thinking=false`.
      Decoding parameters are in `FROZEN_CONFIG_R1/run_config.yaml`.
   4. The engine never writes keys to disk. Results will differ from the published ones because the hosted models
      are sampled at temperature 0.7 and may change over time.
   5. To check that a rebuilt prompt is identical to the one sent, compare it with `prompt_sha256`. The hash is the
      SHA-256 of the message list serialised as JSON (`ensure_ascii=False, sort_keys=True`, compact separators).

## Redaction of the raw responses

The request messages sent to the models embed WMT22 source and translation text. For that reason:

- In every `raw_response/*.json` file, each `messages[].content` (the main call and any JSON-repair call) has been
  replaced by `null`, with `content_redacted: true` and `content_sha256` added. 126,464 messages in 56,884 files
  were redacted.
- Everything else is kept unchanged: the full response envelope (`id`, `created`, `model`, `system_fingerprint`,
  `usage`, `finish_reason`), the model output (`final_response_used_for_scoring`, `original_response`), the repair
  and parse status, the cost, and the per-attempt timing.
- `raw_results.csv` and `checkpoint.csv` are byte-identical to the files used in the analysis. Their SHA-256 values
  are listed in `analysis/tables/T00_N5_provenance.csv`.

## Licensing

- **WMT22 source and translation text is not included.** The WMT22 General MT test data is provided for research
  use, and its terms do not explicitly permit redistribution. Only item IDs, document/segment/system keys and text
  hashes are distributed.
- **Human MQM annotations**: `data/human_scores_R1.csv` is derived from `google/wmt-mqm-human-evaluation`, which is
  licensed under Apache-2.0 (Freitag et al., 2021).
- **Model outputs quote WMT22 text.** The evaluators' explanations often quote short spans of the segment they
  judge. On the 56,275 full-run responses:
  - 45.7% contain at least one verbatim span from the source or candidate text: 25.7% from the source and 36.2%
    from the candidate. A span counts if it has at least 20 characters of Latin-script text or at least 8 Chinese
    characters.
  - 0.54% reproduce a whole source segment and 0.66% a whole candidate translation.
  - On the July 2026 outputs in `july_2026/`, 30.7% contain such a span.
  - These quotations are incidental to the evaluation outputs. They are distributed only as part of the research
    record, under the same research-use terms as WMT22. Users who need the texts should obtain them from WMT22.
- **GEMBA-MQM**: the GEMBA-MQM prompt (including its three few-shot examples) and `engine_R1/fourdpof/prompts_gemba.py`
  are adapted from `MicrosoftTranslator/GEMBA@a7a7eff`, licensed under **CC BY-SA 4.0**. Five WMT22 items overlap
  with these few-shot examples and are excluded from every GEMBA analysis (D-15).
- **This repository's own code and derived data**: the manuscript's data-availability statement plans MIT for code
  and CC BY 4.0 for derived data. The LICENSE files will be added by the authors.

## Use of AI tools

The experiment engine, the analysis scripts and this release were written and executed with Claude Code (Anthropic)
under the authors' direction. The authors reviewed the outputs. DeepSeek and Qwen are the systems under study.
