"""Shared fixtures. pytest finds this file by its name."""

import pytest

from mondaylist.config import Settings
from mondaylist.store import connect
from mondaylist.synth import make_patients


@pytest.fixture(scope="session")
def training():
    return make_patients(300, seed=1)  # slow to make, never changed: share it


@pytest.fixture
def make_today():
    """A factory: each test asks for the patients it needs."""

    def build(n=60, seed=2):
        return make_patients(n, seed)

    return build


@pytest.fixture
def settings(tmp_path):
    url = f"sqlite:///{tmp_path / 'test.db'}"
    return Settings(min_rows=50, database_url=url, output_dir=str(tmp_path))


@pytest.fixture
def engine(settings):
    engine = connect(settings.database_url)
    yield engine  # the test runs here
    engine.dispose()  # then we tidy up


@pytest.fixture(autouse=True)
def no_real_secrets(monkeypatch):
    """Runs for every test, so no test can touch a real database."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
