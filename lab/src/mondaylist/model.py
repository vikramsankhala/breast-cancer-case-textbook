"""A small Cox model, tested on patients it has never seen."""

from __future__ import annotations

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter

from .cindex import cindex
from .features import FEATURES


def fit_predict(train: pd.DataFrame, new: pd.DataFrame) -> np.ndarray:
    """Learn from ``train`` only, including the fill values, then score ``new``."""
    fill = train[FEATURES].median()
    columns = [*FEATURES, "PROGRESSDAY", "PROGRESS"]
    model = CoxPHFitter(penalizer=0.1)
    model.fit(train[columns].fillna(fill), "PROGRESSDAY", "PROGRESS")
    return model.predict_partial_hazard(new[FEATURES].fillna(fill)).to_numpy()


def out_of_fold(data: pd.DataFrame, folds: int = 5, seed: int = 0) -> float:
    """C-index from predictions made only on held-out patients."""
    rng = np.random.default_rng(seed)
    fold = np.empty(len(data), dtype=int)
    for flag in (0, 1):  # keep the share of events similar in every fold
        rows = rng.permutation(np.flatnonzero(data["PROGRESS"] == flag))
        fold[rows] = np.arange(len(rows)) % folds
    risk = np.empty(len(data))
    for k in range(folds):
        risk[fold == k] = fit_predict(data[fold != k], data[fold == k])
    return cindex(data["PROGRESSDAY"], data["PROGRESS"], risk)
