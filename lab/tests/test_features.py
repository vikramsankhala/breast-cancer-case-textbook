import pandas as pd
import pytest

from mondaylist.features import build_features, summarise_ecog


def test_many_rows_become_one():
    rows = [("A", 0, 0), ("A", 84, 2), ("A", 28, 1)]  # deliberately out of order
    out = summarise_ecog(pd.DataFrame(rows, columns=["USUBJID", "ECOGDAY", "ECOG"]))
    assert out.iloc[0].to_dict() == {
        "USUBJID": "A",
        "ecog_first": 0,
        "ecog_last": 2,
        "ecog_worst": 2,
        "ecog_n": 3,
        "ecog_change": 2,
    }


def test_a_planted_leak_changes_nothing():
    """This audit can fail: remove the cutoff line and it does."""
    clean = pd.DataFrame([("A", 0, 0)], columns=["USUBJID", "ECOGDAY", "ECOG"])
    leak = pd.concat([clean, clean.assign(ECOGDAY=120, ECOG=4)])
    pd.testing.assert_frame_equal(summarise_ecog(clean), summarise_ecog(leak))


def test_one_row_per_patient(training):
    out = build_features(training["main"], training["ecog"], training["vs"])
    assert len(out) == len(training["main"]) and out["USUBJID"].is_unique


def test_a_repeated_patient_is_refused(training):
    main = training["main"]
    with pytest.raises(pd.errors.MergeError):
        build_features(pd.concat([main, main.head(1)]), training["ecog"], training["vs"])
