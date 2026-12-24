"""pandas and NumPy on invented patients."""

from timeit import timeit

import numpy as np
import pandas as pd

from mondaylist.cindex import cindex, cindex_loop
from mondaylist.synth import make_patients

pd.set_option("display.width", 90)
t = make_patients(300, seed=1)
main, ecog, vs = t["main"], t["ecog"], t["vs"]

print("1. groupby: several answers per group")
print(
    main.groupby("N_SITES")
    .agg(patients=("USUBJID", "size"), progressed=("PROGRESS", "mean"))
    .round(2)
)

print("\n2. pivot: long diary to wide table, gaps become NaN")
wide = ecog.pivot(index="USUBJID", columns="ECOGDAY", values="ECOG")
print(wide.head(3))
print("missing per day:", wide.isna().sum().to_dict())

print("\n3. multi-index: select by patient, then by day")
diary = ecog.set_index(["USUBJID", "ECOGDAY"]).sort_index()
print(diary.loc[("SYN00000", 28), "ECOG"], "|", diary.xs(84, level="ECOGDAY").shape)

print("\n4. resample and rolling: weekly averages, then a two-week mean")
one = vs[vs["USUBJID"] == "SYN00000"].copy()
one["date"] = pd.Timestamp("2027-01-04") + pd.to_timedelta(one["VSTESTDAY"], unit="D")
weekly = one.set_index("date")["WEIGHT"].resample("7D").mean().interpolate()
print(weekly.rolling(2).mean().round(2).head(4).to_string())

print("\n5. broadcasting: the same C-index, much faster")
args = main["PROGRESSDAY"], main["PROGRESS"], main["N_SITES"]
slow, fast = (timeit(lambda f=f: f(*args), number=3) / 3 for f in (cindex_loop, cindex))
same = np.isclose(cindex_loop(*args), cindex(*args))
print(f"same answer: {same}, about {slow / fast:.0f}x faster")
args = main["PROGRESSDAY"], main["PROGRESS"], main["N_SITES"]
print("\n6. percentiles and correlation")
print(np.percentile(main["YEARS_SINCE_THERAPY"], [25, 50, 75]).round(2))
print(round(np.corrcoef(main["N_SITES"], main["PROGRESS"])[0, 1], 2))
