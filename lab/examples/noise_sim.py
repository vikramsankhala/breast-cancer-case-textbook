"""How much does a C-index wobble for luck alone? Simulated patients, about half censored."""

import numpy as np

from mondaylist.cindex import cindex

rng = np.random.default_rng(0)


def draw(n):
    signal = rng.normal(size=n)
    event = rng.exponential(np.exp(-0.62 * signal))
    stop = rng.exponential(1.15, n)
    return np.minimum(event, stop), (event <= stop).astype(int), signal


for name, n, repeats in [
    ("lockbox, 15%", 170, 300),
    ("lockbox, 20%", 230, 300),
    ("all", 1146, 200),
]:
    score, gain = [], []
    for _ in range(repeats):
        t, e, good = draw(n)
        weaker = good + rng.normal(size=n) * 0.45  # a truly worse model, same patients
        score.append(cindex(t, e, good))
        gain.append(score[-1] - cindex(t, e, weaker))
    print(
        f"{name:13} n={n:5} score {np.mean(score):.3f} ± {np.std(score):.3f}   "
        f"true gain {np.mean(gain):.3f} ± {np.std(gain):.3f}"
    )
public = [np.mean([cindex(*draw(n)) for n in (201, 121)]) for _ in range(400)]
print(f"public board, 201 registry and 121 trial patients: ± {np.std(public):.3f}")
