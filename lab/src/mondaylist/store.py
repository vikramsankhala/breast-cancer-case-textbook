"""The database layer. SQL stays in SQL, and values are never glued into text."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, create_engine, event, text

SCHEMA = """
CREATE TABLE IF NOT EXISTS patient (
    patient_id TEXT PRIMARY KEY,
    study_type INTEGER NOT NULL CHECK (study_type IN (1, 2))
);
CREATE TABLE IF NOT EXISTS ecog_visit (
    patient_id TEXT NOT NULL REFERENCES patient (patient_id),
    day INTEGER NOT NULL,
    ecog INTEGER NOT NULL CHECK (ecog BETWEEN 0 AND 5),
    PRIMARY KEY (patient_id, day)
);
CREATE TABLE IF NOT EXISTS risk_score (
    patient_id TEXT NOT NULL REFERENCES patient (patient_id),
    run_date TEXT NOT NULL,
    risk REAL NOT NULL,
    PRIMARY KEY (patient_id, run_date)
)
"""

ADD_PATIENT = text(
    """
    INSERT INTO patient (patient_id, study_type) VALUES (:patient_id, :study_type)
    ON CONFLICT (patient_id) DO NOTHING
    """
)

UPSERT_RISK = text(
    """
    INSERT INTO risk_score (patient_id, run_date, risk)
    VALUES (:patient_id, :run_date, :risk)
    ON CONFLICT (patient_id, run_date) DO UPDATE SET risk = excluded.risk
    """
)


def connect(url: str) -> Engine:
    """Open the database and create any missing tables."""
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":
        event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
    with engine.begin() as db:
        for statement in SCHEMA.split(";"):
            db.execute(text(statement))
    return engine


def save_patients(engine: Engine, main: pd.DataFrame) -> None:
    """Add new patients. Leave the ones we already know."""
    names = {"USUBJID": "patient_id", "STUDYTYPE": "study_type"}
    frame = main.rename(columns=names)[list(names.values())]
    rows = [{str(k): v for k, v in row.items()} for row in frame.to_dict("records")]
    with engine.begin() as db:
        db.execute(ADD_PATIENT, rows)


def save_risks(engine: Engine, run_date: str, risks: dict[str, float]) -> None:
    """Insert or update, so running twice gives the same table as running once."""
    rows = [{"patient_id": p, "run_date": run_date, "risk": float(r)} for p, r in risks.items()]
    with engine.begin() as db:  # one transaction: all rows or none
        db.execute(UPSERT_RISK, rows)


def latest_ecog(engine: Engine, cutoff: int, sql_dir: str | Path = "sql") -> pd.DataFrame:
    """Run a reviewed .sql file with a bound parameter."""
    query = text((Path(sql_dir) / "latest_ecog.sql").read_text())
    with engine.connect() as db:
        return pd.read_sql(query, db, params={"cutoff": cutoff})
