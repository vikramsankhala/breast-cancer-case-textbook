"""Many diary rows in, one row per patient out."""

from __future__ import annotations

import pandas as pd

FEATURES = ["N_SITES", "YEARS_SINCE_THERAPY", "ecog_first", "ecog_change", "weight_pct"]


def summarise_ecog(ecog: pd.DataFrame, cutoff: int = 99) -> pd.DataFrame:
    """First, last, worst and change in ECOG, using days up to ``cutoff``."""
    return (
        ecog.loc[lambda d: d["ECOGDAY"] <= cutoff]
        .drop_duplicates(["USUBJID", "ECOGDAY"], keep="last")
        .sort_values(["USUBJID", "ECOGDAY"])
        .groupby("USUBJID")["ECOG"]
        .agg(ecog_first="first", ecog_last="last", ecog_worst="max", ecog_n="size")
        .assign(ecog_change=lambda d: d["ecog_last"] - d["ecog_first"])
        .reset_index()
    )


def summarise_weight(vs: pd.DataFrame, cutoff: int = 99) -> pd.DataFrame:
    """Percentage weight change between the first and last visit."""
    kept = vs.loc[vs["VSTESTDAY"] <= cutoff].sort_values(["USUBJID", "VSTESTDAY"])
    ends = kept.groupby("USUBJID")["WEIGHT"].agg(["first", "last"])
    change = 100 * (ends["last"] - ends["first"]) / ends["first"]
    return change.rename("weight_pct").reset_index()


def build_features(
    main: pd.DataFrame, ecog: pd.DataFrame, vs: pd.DataFrame, cutoff: int = 99
) -> pd.DataFrame:
    """Join the summaries to the main table, one row per patient."""
    return main.merge(
        summarise_ecog(ecog, cutoff), on="USUBJID", how="left", validate="one_to_one"
    ).merge(summarise_weight(vs, cutoff), on="USUBJID", how="left", validate="one_to_one")
