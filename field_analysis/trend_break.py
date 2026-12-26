"""Did the all-field averages break from their own 2018-22 trends after ChatGPT?

Per field: raw change (2024-25 mean minus 2018-22 mean) and deviation of 2024-25 from the
field's own 2018-22 linear trend. One-sample t-tests across the 16 fields.
Run after run_analysis.py:
  uv run --no-project --with pandas --with numpy --with scipy python field_analysis/trend_break.py
"""
import pathlib

import numpy as np
import pandas as pd
from scipy import stats

OUT = pathlib.Path(__file__).resolve().parent
PRE, POST = [2018, 2019, 2020, 2021, 2022], [2024, 2025]
fy = pd.read_csv(OUT / "field_year_outcomes.csv").set_index(["field_id", "year"])
w = fy.unstack("year")
rows = []
for o in ["age", "old", "cross", "domain"]:
    raw = w[o][POST].mean(axis=1) - w[o][PRE].mean(axis=1)
    fits = [np.polyfit(PRE, r[PRE].values, 1) for _, r in w[o].iterrows()]
    dev = np.array([np.mean([r[t] - np.polyval(b, t) for t in POST]) for b, (_, r) in zip(fits, w[o].iterrows())])
    rows.append(dict(outcome=o, raw_change=raw.mean(), raw_p=stats.ttest_1samp(raw, 0).pvalue,
                     fields_up=int((raw > 0).sum()), pre_trend_per_year=np.mean([b[0] for b in fits]),
                     deviation_from_trend=dev.mean(), deviation_p=stats.ttest_1samp(dev, 0).pvalue))
t = pd.DataFrame(rows)
t.round(3).to_csv(OUT / "trend_break.csv", index=False)
print(t.round(3).to_string(index=False))
