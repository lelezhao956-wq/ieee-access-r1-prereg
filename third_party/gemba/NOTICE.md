# GEMBA — attribution and license notice

**Original work:** GEMBA / GEMBA-MQM, by Tom Kocmi and Christian Federmann (Microsoft).
Repository: https://github.com/MicrosoftTranslator/GEMBA, commit `a7a7eff8e46998447c6cbf09d06affc8f1b99ab4`
(2025-12-15). License: **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**; the full text
is in `LICENSE` in this folder, copied from the original repository.

Papers:
- Kocmi, T., Federmann, C. (2023). GEMBA-MQM: Detecting Translation Quality Error Spans with GPT-4. WMT 2023,
  pp. 768–775. https://doi.org/10.18653/v1/2023.wmt-1.64
- Kocmi, T., Federmann, C. (2023). Large Language Models Are State-of-the-Art Evaluators of Translation Quality.
  EAMT 2023, pp. 193–203. https://aclanthology.org/2023.eamt-1.19/

## Files in this folder (unmodified copies of the original)

`gemba_mqm_utils.py`, `gpt_api.py`, `utils.py`. SHA-256 of `gemba_mqm_utils.py`:
`09ef562c66c02c1ef0ff859a41dd1dd29acdafa6ef41416acd37fe8be5bd0b36`, identical to the file at the commit above.

## Files elsewhere in this repository that are derived from GEMBA (also CC BY-SA 4.0)

| File | What is derived | Changes |
|---|---|---|
| `engine_R1/fourdpof/prompts_gemba.py` | GEMBA-MQM system message, user template, three few-shot examples, and answer parser (`parse_mqm_answer`) | Ported into this engine. Line references to the original are in the file header. The changes are listed in `DECISIONS_LOG.md` D-11–D-13: max_tokens 1024 with a truncation retry, the parse-success definition, and no temperature-retry branch |
| `FROZEN_CONFIG_R1/code_snapshot/fourdpof/prompts_gemba.py` | Locked copy of the file above | — |
| `FROZEN_CONFIG_R1/prompts/GEMBA-MQM.json` | The GEMBA-MQM message templates as sent, with placeholders | Serialised to JSON |
| `analysis/N12_PROMPT_APPENDIX.md`, section "GEMBA-MQM" | Rendering of the same templates | — |

The files in the locked commit `865a5ce` are not modified: changing them would invalidate `LOCK_MANIFEST.txt`.
This notice therefore applies to them by reference.
