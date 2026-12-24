import json

import pandas as pd
import pytest
from sqlalchemy import text

from mondaylist.contracts import check_output, split_valid
from mondaylist.features import build_features
from mondaylist.model import out_of_fold
from mondaylist.pipeline import run
from mondaylist.store import latest_ecog


def count(engine):
    with engine.connect() as db:
        return db.execute(text("SELECT COUNT(*) FROM risk_score")).scalar()


def test_running_twice_equals_running_once(settings, engine, training, make_today):
    first = run(settings, "2027-01-04", training, make_today())
    second = run(settings, "2027-01-04", training, make_today())
    pd.testing.assert_frame_equal(first, second)
    assert count(engine) == 60


def test_bad_rows_are_kept_aside_not_lost(settings, training, make_today, tmp_path):
    today = make_today()
    today["ecog"].loc[0, "ECOG"] = 9
    run(settings, "2027-01-04", training, today)
    dead = json.loads((tmp_path / "2027-01-04" / "dead_letter.json").read_text())
    assert len(dead) == 1 and "less than or equal to 5" in dead[0]["reason"]


def test_too_few_rows_stops_the_run(settings, training, make_today):
    with pytest.raises(ValueError, match="expected 50"):
        run(settings, "2027-01-04", training, make_today(n=5))


@pytest.mark.parametrize(
    "row",
    [
        {"USUBJID": "", "ECOGDAY": 0, "ECOG": 0},
        {"USUBJID": "A", "ECOGDAY": 120, "ECOG": 0},
        {"USUBJID": "A", "ECOGDAY": 0, "ECOG": 0, "NEW": 1},
    ],
)
def test_contract_refuses(row):
    good, bad = split_valid([row])
    assert not good and bad[0]["reason"]


def test_output_check_catches_nan():
    with pytest.raises(ValueError, match="missing or infinite"):
        check_output(
            pd.DataFrame({"USUBJID": ["A"], "prediction": [None]}, dtype=object).astype(
                {"prediction": float}
            ),
            {"A"},
        )


def test_sql_and_pandas_agree(engine, make_today):
    today = make_today(20)
    today["main"].rename(columns={"USUBJID": "patient_id", "STUDYTYPE": "study_type"})[
        ["patient_id", "study_type"]
    ].to_sql("patient", engine, if_exists="append", index=False)
    today["ecog"].set_axis(["patient_id", "day", "ecog"], axis=1).to_sql(
        "ecog_visit", engine, if_exists="append", index=False
    )
    by_sql = latest_ecog(engine, 99).set_index("patient_id")["ecog"]
    by_pandas = build_features(**today).set_index("USUBJID")["ecog_last"]
    assert by_sql.astype(float).to_dict() == by_pandas.astype(float).to_dict()


def test_model_beats_guessing_on_unseen_patients(training):
    assert out_of_fold(build_features(**training)) > 0.55
