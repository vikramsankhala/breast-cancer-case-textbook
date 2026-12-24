"""The Monday run: extract, check, transform, score, load."""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from pathlib import Path

import pandas as pd

from .config import Settings
from .contracts import check_output, split_valid
from .features import build_features
from .model import fit_predict
from .store import connect, save_patients, save_risks
from .synth import Tables, make_patients

log = logging.getLogger("mondaylist")


def record(stage: str, **facts: object) -> None:
    """Write one JSON line, so a machine can search the log."""
    log.info(json.dumps({"stage": stage, **facts}))


def checkpoint(path: Path, make: Callable[[], pd.DataFrame]) -> pd.DataFrame:
    """Reuse a finished stage. Write to a temporary name first, then rename."""
    if path.exists():
        return pd.read_parquet(path)
    frame = make()
    part = path.with_suffix(".part")
    frame.to_parquet(part, index=False)
    part.rename(path)  # a crash never leaves a half-written file
    return frame


def run(settings: Settings, run_date: str, training: Tables, today: Tables) -> pd.DataFrame:
    """Produce the ranked list for ``run_date``. Safe to run again."""
    started = time.perf_counter()
    out = Path(settings.output_dir) / run_date
    out.mkdir(parents=True, exist_ok=True)

    good, bad = split_valid(today["ecog"].to_dict("records"))
    (out / "dead_letter.json").write_text(json.dumps(bad, default=str))
    record("check", rows_in=len(today["ecog"]), rows_ok=len(good), dead_letter=len(bad))
    if len(good) < settings.min_rows:
        raise ValueError(f"only {len(good)} valid rows, expected {settings.min_rows}")

    cutoff = settings.cutoff_day
    new = checkpoint(
        out / "features.parquet",
        lambda: build_features(today["main"], pd.DataFrame(good), today["vs"], cutoff),
    )
    old = build_features(training["main"], training["ecog"], training["vs"], cutoff)
    scores = new[["USUBJID"]].assign(prediction=fit_predict(old, new))
    check_output(scores, set(today["main"]["USUBJID"]))

    engine = connect(settings.database_url)
    save_patients(engine, today["main"])
    save_risks(
        engine, run_date, dict(zip(scores["USUBJID"], scores["prediction"], strict=True))
    )
    engine.dispose()
    ranked = scores.sort_values("prediction", ascending=False, ignore_index=True)
    ranked.to_csv(out / "submission.csv", index=False)
    record("load", rows_out=len(ranked), seconds=round(time.perf_counter() - started, 2))
    return ranked


if __name__ == "__main__":
    from datetime import date

    from .config import load_settings

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run(load_settings(), date.today().isoformat(), make_patients(400, 1), make_patients(60, 2))
