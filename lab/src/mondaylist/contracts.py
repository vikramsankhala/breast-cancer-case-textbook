"""Say what good data looks like, then refuse anything else."""

from __future__ import annotations

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class EcogRow(BaseModel):
    """The contract for one ECOG visit."""

    model_config = ConfigDict(extra="forbid")  # a surprise column is schema drift

    USUBJID: str = Field(min_length=1)
    ECOGDAY: int = Field(le=99)
    ECOG: int = Field(ge=0, le=5)


def split_valid(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Return good rows, and bad rows with the reason attached."""
    good, bad = [], []
    for row in rows:
        try:
            good.append(EcogRow(**row).model_dump())
        except ValidationError as err:
            bad.append({"row": row, "reason": err.errors()[0]["msg"]})
    return good, bad


def profile(frame: pd.DataFrame) -> pd.DataFrame:
    """Min, max, mean, null % and unique % for every number column."""
    numbers = frame.select_dtypes("number")
    return pd.DataFrame(
        {
            "min": numbers.min(),
            "max": numbers.max(),
            "mean": numbers.mean(),
            "null_pct": 100 * numbers.isna().mean(),
            "unique_pct": 100 * numbers.nunique() / max(len(numbers), 1),
        }
    )


def check_output(scores: pd.DataFrame, expected_ids: set[str]) -> None:
    """Stop the run if the list is empty, repeated, incomplete or not a number."""
    if scores.empty:
        raise ValueError("zero rows produced")
    if scores["USUBJID"].duplicated().any():
        raise ValueError("a patient appears twice")
    if set(scores["USUBJID"]) != expected_ids:
        raise ValueError("patients are missing or unknown")
    if not scores["prediction"].between(float("-inf"), float("inf"), "neither").all():
        raise ValueError("a prediction is missing or infinite")
