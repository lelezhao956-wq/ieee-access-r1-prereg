"""
DataLoader -- reads the audited/cleaned corpus and hands out evaluation items.

Defaults to reading `clean_corpus_v2.xlsx` (produced by
scripts/07_source_leakage_clean.py + scripts/08_source_overlap_and_holdout_clean.py)
and to using `source_clean` / `candidate_mt_clean` as the text fed to the
model, since the raw `source` (51 rows) and raw `candidate_mt` (1574 rows)
columns contain <v>/</v> MQM error-span leakage (see AUDIT_REPORT.md,
Part 2). This is a data-hygiene default, not an algorithm change --
prompt content and scoring logic are untouched. Only `source_clean` and
`candidate_mt_clean` are ever passed into PromptManager.build(); every
other corpus column (human_score, mqm_penalty, quality_band, dominant_dim,
flags, rater/annotation fields, ...) is loaded onto EvalItem for post-hoc
analysis ONLY and is never passed to prompt construction -- see
scripts/09_prompt_leakage_audit.py for the check that verifies this.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd

DEFAULT_CORPUS_PATH = "clean_corpus_v2.xlsx"
DEFAULT_SHEET = "Corpus_2000"
DEFAULT_SOURCE_COLUMN = "source_clean"
DEFAULT_TRANSLATION_COLUMN = "candidate_mt_clean"


@dataclass
class EvalItem:
    item_id: str
    direction: str
    split: str
    source: str
    translation: str
    domain: Optional[str] = None
    system: Optional[str] = None
    source_overlap_group: Optional[str] = None
    # NOTE: the fields below are ground-truth / annotation metadata kept for
    # POST-HOC analysis only. ExperimentRunner / PromptManager never read
    # them -- only `.source` and `.translation` are passed into build().
    human_score: Optional[float] = None
    mqm_penalty: Optional[float] = None
    quality_band: Optional[str] = None
    dominant_dim: Optional[str] = None


LANG_NAMES = {
    "enzh": ("英语", "中文"),
    "zhen": ("中文", "英语"),
}


class DataLoader:
    def __init__(
        self,
        corpus_path: str = DEFAULT_CORPUS_PATH,
        sheet_name: str = DEFAULT_SHEET,
        source_column: str = DEFAULT_SOURCE_COLUMN,
        translation_column: str = DEFAULT_TRANSLATION_COLUMN,
    ):
        self.corpus_path = corpus_path
        self.sheet_name = sheet_name
        self.source_column = source_column
        self.translation_column = translation_column
        self._df: Optional[pd.DataFrame] = None

    def _load(self) -> pd.DataFrame:
        if self._df is None:
            df = pd.read_excel(self.corpus_path, sheet_name=self.sheet_name)
            for col in (self.source_column, self.translation_column):
                if col not in df.columns:
                    raise ValueError(
                        f"corpus at {self.corpus_path!r} has no column {col!r}; "
                        f"run scripts/07_source_leakage_clean.py and "
                        f"scripts/08_source_overlap_and_holdout_clean.py first"
                    )
            self._df = df
        return self._df

    def load_items(
        self,
        direction: Optional[str] = None,
        split: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> list[EvalItem]:
        df = self._load()
        if direction is not None:
            df = df[df["direction"] == direction]
        if split is not None:
            df = df[df["split"] == split]
        if limit is not None:
            df = df.head(limit)

        items = []
        for _, row in df.iterrows():
            items.append(
                EvalItem(
                    item_id=row["item_id"],
                    direction=row["direction"],
                    split=row["split"],
                    source=row[self.source_column],
                    translation=row[self.translation_column],
                    domain=row.get("domain"),
                    system=row.get("system"),
                    source_overlap_group=row.get("source_overlap_group"),
                    human_score=row.get("human_score"),
                    mqm_penalty=row.get("mqm_penalty"),
                    quality_band=row.get("quality_band"),
                    dominant_dim=row.get("dominant_dim"),
                )
            )
        return items

    @staticmethod
    def lang_names(direction: str) -> tuple[str, str]:
        if direction not in LANG_NAMES:
            raise ValueError(f"unknown direction {direction!r}, expected one of {list(LANG_NAMES)}")
        return LANG_NAMES[direction]
