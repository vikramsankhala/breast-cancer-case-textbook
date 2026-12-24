"""Made-up patients that share column names with the case, and nothing else."""

from __future__ import annotations

import numpy as np
import pandas as pd

Tables = dict[str, pd.DataFrame]


def make_patients(n: int = 400, seed: int = 7) -> Tables:
    """Return main, ECOG and VS tables for ``n`` invented patients."""
    rng = np.random.default_rng(seed)
    ids = [f"SYN{i:05d}" for i in range(n)]
    sites = rng.integers(1, 5, n)
    years = rng.exponential(4, n).round(2)
    worse = rng.random(n) < 0.15
    log_risk = 0.35 * (sites - 1) - 0.08 * years + 0.7 * worse
    event_day = 100 + rng.exponential(900 * np.exp(-log_risk))
    stop_day = 100 + rng.uniform(100, 1800, n)
    main = pd.DataFrame(
        {
            "USUBJID": ids,
            "STUDYTYPE": rng.choice([1, 2], n, p=[0.4, 0.6]),
            "N_SITES": sites,
            "YEARS_SINCE_THERAPY": years,
            "PROGRESS": (event_day <= stop_day).astype(int),
            "PROGRESSDAY": np.minimum(event_day, stop_day).astype(int),
        }
    )
    ecog, vitals = [], []
    for i, pid in enumerate(ids):
        start = int(rng.integers(0, 2))
        weight = rng.normal(70, 12)
        for day in (0, 28, 56, 84):
            if day and rng.random() < 0.25:
                continue  # a missed visit, as in real clinics
            ecog.append((pid, day, start + int(worse[i] and day >= 56)))
            vitals.append((pid, day, round(weight * (1 - 0.0003 * day), 1)))
    return {
        "main": main,
        "ecog": pd.DataFrame(ecog, columns=["USUBJID", "ECOGDAY", "ECOG"]),
        "vs": pd.DataFrame(vitals, columns=["USUBJID", "VSTESTDAY", "WEIGHT"]),
    }
