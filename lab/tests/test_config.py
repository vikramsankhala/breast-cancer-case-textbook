import pandas as pd

from mondaylist.config import load_settings
from mondaylist.contracts import profile


def test_environment_wins_over_the_file(tmp_path, monkeypatch):
    file = tmp_path / "config.yaml"
    file.write_text("cutoff_day: 90\ndatabase_url: sqlite:///from-file.db\n")
    assert load_settings(file).database_url == "sqlite:///from-file.db"
    monkeypatch.setenv("DATABASE_URL", "sqlite:///from-env.db")
    settings = load_settings(file)
    assert (settings.cutoff_day, settings.database_url) == (90, "sqlite:///from-env.db")


def test_profile_reports_gaps():
    table = profile(pd.DataFrame({"weight": [60.0, 80.0, None, 70.0]}))
    assert table.loc["weight", "null_pct"] == 25 and table.loc["weight", "mean"] == 70
