"""
Schema/datatype/range validation layer for parsed LLM responses.

This sits ON TOP of fourdpof.parsing.parse_response and does NOT modify it
(parse_response's forgiving JSON-extraction behavior from Phase 1 is
untouched). validate_result() takes the already-parsed EvalResult and
checks it against the schema a given DEV condition is supposed to follow,
without ever raising -- every check degrades to a reported issue, never a
crash, because this code must survive arbitrary/malformed LLM output.

Two schemas exist for DEV/VALID/HOLDOUT (unchanged, frozen):
    "flat"       -- {"overall_score": <1-5>}                (baseline_flat)
    "structured" -- {semantic_attribution, prompt_routing,
                      cultural_mapping, contextual_grounding,
                      overall_score}                          (matched_length_flat, four_d_full)

Ablation-phase addition (additive only -- "flat"/"structured" behavior
above is byte-for-byte unchanged, regression-checked in
scripts/21_ablation_schema_test.py): one more schema per single-dimension
ablation, requiring only the 3 dimension fields that ablation's prompt
actually asks for (so an intentionally-omitted dimension is never flagged
as a missing field / never triggers a pointless repair attempt):
    "structured_no_D1" -- prompt_routing, cultural_mapping, contextual_grounding, overall_score
    "structured_no_D2" -- semantic_attribution, cultural_mapping, contextual_grounding, overall_score
    "structured_no_D3" -- semantic_attribution, prompt_routing, contextual_grounding, overall_score
    "structured_no_D4" -- semantic_attribution, prompt_routing, cultural_mapping, overall_score
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .parsing import EvalResult
from .prompts_ablation import ABLATE_REMAINING_DIMS, ABLATE_SCHEMA_NAMES

SCORE_MIN = 1.0
SCORE_MAX = 5.0

FLAT_REQUIRED_FIELDS = ["overall_score"]
STRUCTURED_REQUIRED_DIMS = [
    "semantic_attribution", "prompt_routing", "cultural_mapping", "contextual_grounding",
]
STRUCTURED_REQUIRED_FIELDS = STRUCTURED_REQUIRED_DIMS + ["overall_score"]

# schema name -> required dimension-field names (excludes overall_score,
# which every structured-family schema requires in addition)
SCHEMA_STRUCTURED_DIMS = {"structured": STRUCTURED_REQUIRED_DIMS}
for _cond, _schema_name in ABLATE_SCHEMA_NAMES.items():
    SCHEMA_STRUCTURED_DIMS[_schema_name] = ABLATE_REMAINING_DIMS[_cond]

SCHEMA_REQUIRED_FIELDS = {"flat": FLAT_REQUIRED_FIELDS}
SCHEMA_REQUIRED_FIELDS.update(
    {name: dims + ["overall_score"] for name, dims in SCHEMA_STRUCTURED_DIMS.items()}
)


@dataclass
class ValidationResult:
    schema: str
    json_parse_ok: bool
    missing_required_fields: list = field(default_factory=list)
    present_dim_fields: list = field(default_factory=list)
    null_or_absent_dim_fields: list = field(default_factory=list)
    datatype_errors: list = field(default_factory=list)
    range_errors: list = field(default_factory=list)
    overall_score_present: bool = False
    overall_score_value: Optional[float] = None
    is_valid: bool = False  # True iff no missing required fields, no datatype/range errors, JSON parsed

    def issues(self) -> list:
        out = []
        if not self.json_parse_ok:
            out.append("json_parse_failed")
        out.extend(f"missing_field:{f}" for f in self.missing_required_fields)
        out.extend(f"datatype_error:{e}" for e in self.datatype_errors)
        out.extend(f"range_error:{e}" for e in self.range_errors)
        return out


def _is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate_result(result: EvalResult, schema: str) -> ValidationResult:
    if schema not in SCHEMA_REQUIRED_FIELDS:
        raise ValueError(f"unknown schema {schema!r}, expected one of {list(SCHEMA_REQUIRED_FIELDS)}")

    vr = ValidationResult(schema=schema, json_parse_ok=result.parse_ok)

    # overall_score: presence + datatype + range
    vr.overall_score_present = result.overall_score is not None
    vr.overall_score_value = result.overall_score
    if not vr.overall_score_present:
        vr.missing_required_fields.append("overall_score")
    else:
        if not _is_number(result.overall_score):
            vr.datatype_errors.append(f"overall_score not numeric: {result.overall_score!r}")
        elif not (SCORE_MIN <= result.overall_score <= SCORE_MAX):
            vr.range_errors.append(f"overall_score {result.overall_score} outside [{SCORE_MIN},{SCORE_MAX}]")

    if schema in SCHEMA_STRUCTURED_DIMS:
        for dim in SCHEMA_STRUCTURED_DIMS[schema]:
            val = result.dimension_scores.get(dim)
            if val is None:
                vr.null_or_absent_dim_fields.append(dim)
                vr.missing_required_fields.append(dim)
            else:
                vr.present_dim_fields.append(dim)
                if not _is_number(val):
                    vr.datatype_errors.append(f"{dim} score not numeric: {val!r}")
                elif not (SCORE_MIN <= val <= SCORE_MAX):
                    vr.range_errors.append(f"{dim} score {val} outside [{SCORE_MIN},{SCORE_MAX}]")

    vr.is_valid = (
        vr.json_parse_ok
        and not vr.missing_required_fields
        and not vr.datatype_errors
        and not vr.range_errors
    )
    return vr


def validate_ablation_null_handling(result: EvalResult, disabled_dims: list) -> dict:
    """For ablation-style structured responses: confirm the intentionally
    disabled dimension(s) are absent/null WITHOUT that absence being
    reported as an error, and confirm no KeyError/crash occurred getting
    here (if this function runs at all, no crash occurred)."""
    return {
        "disabled_dims": disabled_dims,
        "disabled_dims_absent_as_expected": [
            d for d in disabled_dims if d not in result.dimension_scores
        ],
        "disabled_dims_unexpectedly_present": [
            d for d in disabled_dims if d in result.dimension_scores
        ],
    }
