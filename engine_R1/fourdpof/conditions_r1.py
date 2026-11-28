"""
R1 condition registry (STAGE1 step 3.2).

Every condition maps to a builder that takes the corpus item and returns
the chat `messages` list actually sent. Language labels:
  - all conditions except *_WRONGLABEL: from item["direction"]
      Chinese prompts -> data_loader.LANG_NAMES   (英语/中文)
      English prompts -> prompts_en.LANG_NAMES_EN (English/Chinese)
      GEMBA           -> prompts_gemba.GEMBA_LANG_NAMES
  - *_WRONGLABEL: July bug reproduced exactly -- the July 2-argument call,
    i.e. src_lang="英语", tgt_lang="中文" for every item (Experiment G only).

Fields per condition:
  kind         "json" (4D-family JSON output, repair allowed) | "gemba"
  schema       response_validator schema name (json kind only)
  prompt_lang  "zh" | "en"
  label_mode   "direction" | "wrong_july"
  base         the main condition a variant derives from
"""
from __future__ import annotations

from .data_loader import LANG_NAMES
from .prompts_dev import DEV_CONDITIONS, DEV_CONDITION_SCHEMA
from .prompts_filler_ablation import FILLER_CONDITIONS, FILLER_SCHEMA_NAMES
from .prompts_en import EN_CONDITIONS, EN_SCHEMA, LANG_NAMES_EN
from .prompts_gemba import build_gemba_messages, GEMBA_LANG_NAMES

MAIN3 = ["baseline_flat", "matched_length_flat", "four_d_full"]
ABLATE4 = ["ablate_D1", "ablate_D2", "ablate_D3", "ablate_D4"]
FILLER4 = ["filler_D1", "filler_D2", "filler_D3", "filler_D4"]


def _msgs(system: str, user: str) -> list:
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


REGISTRY: dict = {}

for _c in MAIN3 + ABLATE4:
    REGISTRY[_c] = dict(kind="json", schema=DEV_CONDITION_SCHEMA[_c], prompt_lang="zh",
                        label_mode="direction", base=_c, builder=DEV_CONDITIONS[_c])
for _c in FILLER4:
    REGISTRY[_c] = dict(kind="json", schema=FILLER_SCHEMA_NAMES[_c], prompt_lang="zh",
                        label_mode="direction", base=_c, builder=FILLER_CONDITIONS[_c])
for _c in MAIN3:
    REGISTRY[f"{_c}_EN"] = dict(kind="json", schema=EN_SCHEMA[f"{_c}_EN"], prompt_lang="en",
                                label_mode="direction", base=_c, builder=EN_CONDITIONS[f"{_c}_EN"])
    REGISTRY[f"{_c}_WRONGLABEL"] = dict(kind="json", schema=DEV_CONDITION_SCHEMA[_c], prompt_lang="zh",
                                        label_mode="wrong_july", base=_c, builder=DEV_CONDITIONS[_c])
REGISTRY["GEMBA-MQM"] = dict(kind="gemba", schema=None, prompt_lang="en", label_mode="direction",
                             base="GEMBA-MQM", builder=None)

ALL_CONDITIONS = list(REGISTRY)


def lang_labels(condition: str, direction: str):
    """(src_lang, tgt_lang) actually written into the prompt."""
    spec = REGISTRY[condition]
    if spec["label_mode"] == "wrong_july":
        return ("英语", "中文")
    if spec["kind"] == "gemba":
        return GEMBA_LANG_NAMES[direction]
    if spec["prompt_lang"] == "en":
        return LANG_NAMES_EN[direction]
    return LANG_NAMES[direction]


def build_messages(condition: str, item: dict) -> list:
    spec = REGISTRY[condition]
    src, mt = item["source_clean"], item["candidate_mt_clean"]
    if spec["kind"] == "gemba":
        sl, tl = GEMBA_LANG_NAMES[item["direction"]]
        return build_gemba_messages(src, mt, sl, tl)
    if spec["label_mode"] == "wrong_july":
        system, user = spec["builder"](src, mt)          # exact July call: 2 args, defaults 英语/中文
        return _msgs(system, user)
    sl, tl = lang_labels(condition, item["direction"])
    system, user = spec["builder"](src, mt, sl, tl)
    return _msgs(system, user)
