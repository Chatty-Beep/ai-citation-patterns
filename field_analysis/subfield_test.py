"""Within-field test: do subfields with more AI-writing uptake shift citation habits more
than OTHER subfields of the same field in the same year?

Equivalent two-step estimator on the 12,800-paper sample (read-only cache):
  (1) residualize each paper's outcome on its field x year mean (field x year FE);
  (2) per subfield, change = mean residual post - mean residual pre (subfield FE);
  (3) WLS of change on z across subfields (weights = inverse sampling variance), HC1 SEs,
      plus a permutation p shuffling exposure among subfields within the same field.
  z_s = standardized OpenAlex style-marker excess for the paper's subfield (adoption/ index)
  post = 2024-25 (2023 dropped); pre = 2018-22.
Field x year FE absorb anything common to a whole field (incl. the field-level confounds and
the parent-discipline dominance of the exposure measure). Placebo: post = 2021-22 within
2018-22. Also a version demeaning z within field (pure within-field exposure variation).

Usage: uv run --no-project --with pandas --with numpy --with statsmodels python field_analysis/subfield_test.py
"""
import gzip
import json
import pathlib

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "field_analysis"
CACHE = ROOT / "field_study" / "cache"
FIELDS = [11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 31, 32, 33]

sub = {}
for y in range(2018, 2026):
    for f in FIELDS:
        with gzip.open(CACHE / f"p{y}_{f}.json.gz", "rt") as fh:
            for a in json.load(fh):
                sub[a["id"].rsplit("/", 1)[-1]] = int(a["primary_topic"]["subfield"]["id"].rsplit("/", 1)[-1])

p = pd.read_csv(OUT / "papers_outcomes.csv")
p["subfield"] = p["id"].map(sub)
idx = pd.read_csv(ROOT / "adoption" / "adoption_index_subfield.csv")
idx["subfield"] = idx["id"].str.rsplit("/", n=1).str[-1].astype(int)
p = p.merge(idx[["subfield", "style8_excess_pp", "n_abstracts_2019_2025"]], on="subfield", how="left")
p = p[p["n_abstracts_2019_2025"] >= 5000]  # stable exposure estimates

# Keep subfields observed both before and after
def keep_both(d, pre, post):
    ok = d.groupby("subfield")["year"].agg(lambda s: s.isin(pre).any() and s.isin(post).any())
    return d[d["subfield"].isin(ok[ok].index)].copy()

RNG = np.random.default_rng(7)
rows = []
specs = {"main: 2024-25 vs 2018-22": ([2018, 2019, 2020, 2021, 2022], [2024, 2025]),
         "placebo: 2021-22 vs 2018-20": ([2018, 2019, 2020], [2021, 2022]),
         "2025 vs 2018-22": ([2018, 2019, 2020, 2021, 2022], [2025])}
for spec, (pre, post) in specs.items():
    d = keep_both(p[p["year"].isin(pre + post)], pre, post)
    for o in ["age", "old", "cross", "domain"]:
        dd = d.dropna(subset=[o]).copy()
        # absorb field x year: residual vs field-year mean (field-year FE)
        dd["r"] = dd[o] - dd.groupby(["field_id", "year"])[o].transform("mean")
        dd["post"] = dd["year"].isin(post)
        g = dd.groupby(["subfield", "post"])["r"].agg(["mean", "size"]).unstack("post")
        g = g.dropna()
        ch = pd.DataFrame({"change": g[("mean", True)] - g[("mean", False)],
                           "n": 1 / (1 / g[("size", True)] + 1 / g[("size", False)])})  # inverse-variance weight
        ch = ch.join(d.drop_duplicates("subfield").set_index("subfield")[["field_id", "style8_excess_pp"]])
        ch["z"] = (ch["style8_excess_pp"] - ch["style8_excess_pp"].mean()) / ch["style8_excess_pp"].std()
        ch["z_within"] = ch["z"] - ch.groupby("field_id")["z"].transform("mean")
        for expo in ["z", "z_within"]:
            m = smf.wls(f"change ~ {expo}", data=ch, weights=ch["n"]).fit(cov_type="HC1")
            b = m.params[expo]
            # permutation: shuffle exposure among subfields WITHIN the same field
            perm = []
            for _ in range(2000):
                zz = ch.groupby("field_id")[expo].transform(lambda x: RNG.permutation(x.values))
                X = np.column_stack([np.ones(len(ch)), zz.values])
                W = ch["n"].values
                perm.append(np.linalg.lstsq(X * np.sqrt(W)[:, None], ch["change"].values * np.sqrt(W), rcond=None)[0][1])
            rows.append(dict(spec=spec, exposure="subfield SD" if expo == "z" else "within-field SD",
                             outcome=o, coef_per_sd=b, se=m.bse[expo], p_robust=m.pvalues[expo],
                             p_perm_within_field=float(np.mean(np.abs(perm) >= abs(b))),
                             ci_lo=m.conf_int().loc[expo, 0], ci_hi=m.conf_int().loc[expo, 1],
                             subfields=len(ch), papers=int(len(dd))))
res = pd.DataFrame(rows)
res.to_csv(OUT / "subfield_results.csv", index=False)
pd.set_option("display.width", 200)
print(res.round(3).to_string(index=False))
