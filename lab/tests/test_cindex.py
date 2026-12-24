import numpy as np
import pytest
from lifelines.utils import concordance_index

from mondaylist.cindex import case_score, cindex, cindex_loop

# Chapter 4: patients A, B, C progressed; D was censored on day 90.
DAY, EVENT = [60, 120, 200, 90], [1, 1, 1, 0]


@pytest.mark.parametrize(
    ("risk", "expected"),
    [
        ([0.9, 0.7, 0.4, 0.8], 1.0),  # the order in the book
        ([0.1, 0.3, 0.6, 0.2], 0.0),  # upside down
        ([0.5, 0.5, 0.5, 0.5], 0.5),  # no opinion
    ],
)
def test_known_answers(risk, expected):
    assert cindex(DAY, EVENT, risk) == expected
    assert cindex_loop(DAY, EVENT, risk) == expected


def test_matches_the_library_the_competition_uses():
    rng = np.random.default_rng(0)
    t, e = rng.integers(100, 160, 200), rng.integers(0, 2, 200)
    r = rng.integers(0, 20, 200)  # many ties in time and in risk
    assert cindex(t, e, r) == pytest.approx(concordance_index(t, -r, e))
    assert cindex_loop(t, e, r) == pytest.approx(cindex(t, e, r))


def test_shifting_one_group_changes_nothing():
    rng = np.random.default_rng(1)
    t, e, r = rng.integers(100, 900, 80), rng.integers(0, 2, 80), rng.random(80)
    g = np.repeat([1, 2], 40)
    assert case_score(t, e, r, g) == case_score(t, e, r + 1000 * (g == 1), g)


def test_no_usable_pairs_is_an_error_not_a_score():
    with pytest.raises(ValueError, match="undefined"):
        cindex([100, 200], [0, 0], [1, 2])
