"""The competition score, written twice: once to read, once to run fast."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike


def cindex_loop(time: ArrayLike, event: ArrayLike, risk: ArrayLike) -> float:
    """Count pairs one by one. Slow, but easy to check by hand."""
    t, e, r = np.asarray(time), np.asarray(event), np.asarray(risk)
    points = usable = 0.0
    for i in range(len(t)):
        for j in range(len(t)):
            earlier = t[i] < t[j] or (t[i] == t[j] and e[j] == 0)
            if i != j and e[i] == 1 and earlier:
                usable += 1
                points += 1.0 if r[i] > r[j] else 0.5 if r[i] == r[j] else 0.0
    if usable == 0:
        raise ValueError("no usable pairs: the score is undefined")
    return points / usable


def cindex(time: ArrayLike, event: ArrayLike, risk: ArrayLike) -> float:
    """Same answer with NumPy broadcasting instead of Python loops."""
    t, e, r = np.asarray(time), np.asarray(event), np.asarray(risk)
    earlier = (t[:, None] < t) | ((t[:, None] == t) & (e == 0))
    usable = earlier & (e[:, None] == 1)
    np.fill_diagonal(usable, False)
    if not usable.any():
        raise ValueError("no usable pairs: the score is undefined")
    points = (r[:, None] > r) + 0.5 * (r[:, None] == r)
    return float(points[usable].mean())


def case_score(time: ArrayLike, event: ArrayLike, risk: ArrayLike, group: ArrayLike) -> float:
    """Average the C-index of each study type, as the competition does."""
    t, e, r, g = map(np.asarray, (time, event, risk, group))
    return float(np.mean([cindex(t[g == k], e[g == k], r[g == k]) for k in np.unique(g)]))
