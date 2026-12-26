"""H1 strong form: did OLD papers that were being cited regain citations after ChatGPT?

Pool: references drawn (the sampling rule in field_study) by citing papers published 2018-2020, so the
pool is fixed before any post-2022 outcome. Cited works are split by age:
  old  = published 1950-2010 (>= 10 years old at citation)
  mid  = published 2011-2015 (comparison: past their citation peak, not yet "old")
For each cited work, yearly citation counts (OpenAlex counts_by_year, 2018-2025) via free
single-work lookups (cost $0), cached in field_analysis/revival_cache/.

Outcome per work: log(1 + citations). Deviation = mean(2024, 2025) minus the work's own
2018-22 linear trend extrapolated. H1 predicts old works deviate upward MORE than mid works
(difference-in-deviations), especially those that were declining, and more in high-AI fields.
Placebo: fit 2018-20, deviation in 2021-22.
OpenAlex-wide growth in indexed citing works affects both groups and differences out.

Usage:
  uv run --no-project --with pandas --with numpy --with requests --with scipy python field_analysis/revival_test.py fetch
  uv run --no-project --with pandas --with numpy --with requests --with scipy python field_analysis/revival_test.py analyse
"""
import gzip
import json
import pathlib
import random
import sys
import time

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS = ROOT / "field_study"
OUT = ROOT / "field_analysis"
CACHE = OUT / "revival_cache"
FIELDS = [11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 31, 32, 33]
N_OLD, N_MID = 1500, 1000


def short(s):
    return (s or "").rsplit("/", 1)[-1]


def pool():
    lookup = {}
    for name, _ in json.loads((CS / "batches.json").read_text()):
        with gzip.open(CS / "cache" / f"{name}.json.gz", "rt") as f:
            for b in json.load(f):
                lookup[short(b["id"])] = b
    rows = {}
    for y in (2018, 2019, 2020):
        for fld in FIELDS:
            with gzip.open(CS / "cache" / f"p{y}_{fld}.json.gz", "rt") as f:
                for a in json.load(f):
                    refs = sorted(set(a["referenced_works"]))
                    for x in random.Random(a["id"]).sample(refs, min(len(refs), 5)):
                        b = lookup.get(short(x))
                        if not b or not b.get("publication_year"):
                            continue
                        py = b["publication_year"]
                        grp = "old" if 1950 <= py <= 2010 else "mid" if 2011 <= py <= 2015 else None
                        if grp:
                            pt = b.get("primary_topic") or {}
                            rows[short(x)] = dict(work=short(x), pub_year=py, group=grp,
                                                  field_id=int(short((pt.get("field") or {}).get("id")) or 0))
    df = pd.DataFrame(rows.values())
    rng = np.random.default_rng(2026)
    pick = pd.concat([g.sample(min(len(g), n), random_state=rng.integers(1e9))
                      for grp, n in (("old", N_OLD), ("mid", N_MID)) for _, g in [(grp, df[df.group == grp])]])
    return pick


def fetch():
    CACHE.mkdir(exist_ok=True)
    pick = pool()
    pick.to_csv(OUT / "revival_pool.csv", index=False)
    s = requests.Session()
    done = 0
    for w in pick["work"]:
        path = CACHE / f"{w}.json"
        if path.exists():
            continue
        for i in range(6):
            r = s.get(f"https://api.openalex.org/works/{w}",
                      params={"select": "id,publication_year,counts_by_year,cited_by_count"}, timeout=30)
            if r.headers.get("X-RateLimit-Cost-USD", "0") not in ("0", "0.0"):
                sys.exit("non-zero cost: stopping")
            if r.status_code in (404, 410):
                path.write_text("null")
                break
            if r.status_code == 429:
                time.sleep(3 + 2 * i)
                continue
            if r.ok:
                path.write_text(r.text)
                break
            time.sleep(2 ** i)
        done += 1
        if done % 200 == 0:
            print(done, flush=True)
        time.sleep(0.33)  # ~3 requests/s, leaves headroom for other users of this IP
    print("fetched", flush=True)


def deviation(c, fit_years, test_years):
    y = np.log1p([c.get(t, 0) for t in fit_years])
    b = np.polyfit(fit_years, y, 1)
    return np.mean([np.log1p(c.get(t, 0)) - np.polyval(b, t) for t in test_years]), b[0]


def analyse():
    from scipy import stats
    pick = pd.read_csv(OUT / "revival_pool.csv")
    rows = []
    for _, r in pick.iterrows():
        p = CACHE / f"{r.work}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        if not d:
            continue
        c = {e["year"]: e["cited_by_count"] for e in d.get("counts_by_year", [])}
        if sum(c.get(t, 0) for t in range(2018, 2023)) == 0:
            continue  # never cited in-window: no trend to deviate from
        dev, slope = deviation(c, [2018, 2019, 2020, 2021, 2022], [2024, 2025])
        pdev, _ = deviation(c, [2018, 2019, 2020], [2021, 2022])
        rows.append(dict(work=r.work, group=r.group, field_id=r.field_id, pub_year=r.pub_year,
                         pre_slope=slope, declining=int(slope < 0), dev=dev, placebo_dev=pdev,
                         cites_2018_22=sum(c.get(t, 0) for t in range(2018, 2023))))
    w = pd.DataFrame(rows)
    w.to_csv(OUT / "revival_works.csv", index=False)

    nat = pd.read_csv(CS / "exposure" / "nature.csv").set_index("field_id")["search_pct"]
    idx = pd.read_csv(ROOT / "adoption" / "adoption_index_field.csv")
    idx["field_id"] = idx["id"].str.rsplit("/", n=1).str[-1].astype(int)
    wri = idx.set_index("field_id")["style8_excess_pp"]

    def did(d, col):
        o, m = d[d.group == "old"][col], d[d.group == "mid"][col]
        if len(o) < 2 or len(m) < 2:
            return dict(old=o.mean(), mid=m.mean(), n_old=len(o), n_mid=len(m))
        t =stats.ttest_ind(o, m, equal_var=False)
        return dict(old=o.mean(), mid=m.mean(), diff=o.mean() - m.mean(), p=t.pvalue,
                    ci_lo=(o.mean() - m.mean()) - 1.96 * np.sqrt(o.var() / len(o) + m.var() / len(m)),
                    ci_hi=(o.mean() - m.mean()) + 1.96 * np.sqrt(o.var() / len(o) + m.var() / len(m)),
                    n_old=len(o), n_mid=len(m))

    res = []
    for sub, d in [("all", w), ("declining 2018-22", w[w.declining == 1]), ("not declining", w[w.declining == 0])]:
        for col, lab in [("dev", "2024-25 vs own 2018-22 trend"), ("placebo_dev", "placebo: 2021-22 vs 2018-20 trend")]:
            res.append(dict(subset=sub, outcome=lab, **did(d, col)))
    # Exposure: does the old-minus-mid deviation rise with the cited work's field AI exposure?
    for name, e in [("search", nat), ("writing", wri)]:
        d = w.assign(expo=w["field_id"].map(e)).dropna(subset=["expo"])
        d["z"] = (d["expo"] - d["expo"].mean()) / d["expo"].std()
        d["old"] = (d.group == "old").astype(int)
        import statsmodels.formula.api as smf
        for col, lab in [("dev", "2024-25 vs own 2018-22 trend"), ("placebo_dev", "placebo: 2021-22 vs 2018-20 trend")]:
            m = smf.ols(f"{col} ~ old * z + C(field_id)", data=d).fit(
                cov_type="cluster", cov_kwds={"groups": d["field_id"]})
            res.append(dict(subset=f"old x {name} exposure (per SD)", outcome=lab, diff=m.params["old:z"],
                            p=m.pvalues["old:z"], ci_lo=m.conf_int().loc["old:z", 0],
                            ci_hi=m.conf_int().loc["old:z", 1], n_old=int(d.old.sum()), n_mid=int((1 - d.old).sum())))
    res = pd.DataFrame(res)
    res.to_csv(OUT / "revival_results.csv", index=False)

    # Rolling, horizon-matched gap: fit years t-4..t-2 (3 yrs), test years t-1..t (+2/+3 ahead).
    # Linear extrapolation is biased for works still near their peak (mid); a constant horizon
    # keeps that bias comparable across windows, so pre-2023 windows show the "normal" gap.
    roll = []
    hist = {}
    for _, r in pick.iterrows():
        d = json.loads((CACHE / f"{r.work}.json").read_text())
        if d:
            hist[r.work] = (r.group, {e["year"]: e["cited_by_count"] for e in d.get("counts_by_year", [])})
    for t in range(2017, 2026):
        fit, test = [t - 4, t - 3, t - 2], [t - 1, t]
        g = {"old": [], "mid": []}
        for grp, c in hist.values():
            if min(c, default=9999) > fit[0] - 1 and fit[0] < 2012:
                continue
            if sum(c.get(y, 0) for y in fit) == 0:
                continue
            g[grp].append(deviation(c, fit, test)[0])
        o, m = np.array(g["old"]), np.array(g["mid"])
        se = np.sqrt(o.var(ddof=1) / len(o) + m.var(ddof=1) / len(m))
        roll.append(dict(test_years=f"{t - 1}-{t}", fit_years=f"{fit[0]}-{fit[-1]}",
                         old_minus_mid=o.mean() - m.mean(), se=se, n_old=len(o), n_mid=len(m)))
    roll = pd.DataFrame(roll)
    roll.to_csv(OUT / "revival_rolling.csv", index=False)
    print(roll.round(3).to_string(index=False))
    pd.set_option("display.width", 200)
    print(f"works analysed: {len(w)} (old {int((w.group == 'old').sum())}, mid {int((w.group == 'mid').sum())})")
    print(res.round(4).to_string(index=False))


if __name__ == "__main__":
    {"fetch": fetch, "analyse": analyse}[sys.argv[1]]()
