"""Independent analysis of the citation sample: did citation habits shift more in high-AI fields?

Reads the field_study cache READ-ONLY (field_study/cache, field_study/batches.json) and the
exposures (field_study/exposure/nature.csv, adoption/adoption_index_field.csv).
Writes only to field_analysis/.

Citing sample (field_study/collect.py): 100 random OpenAlex articles per field x year, 16 fields,
2018-2025; up to 5 references per article drawn uniformly (seeded by work id).

Outcomes per citing paper (mean over its usable sampled references):
  age     citing year - cited year (cited year <= citing year, >= 1500)
  old     % of references >= 10 years old
  cross   % of classified references whose primary field differs from the citing field
  domain  % crossing OpenAlex domain (broader)
Field-year value = mean over papers (equal paper weight). Median age reported descriptively.

Design: change_f = mean(2024,2025) - mean(2018..2022) per field (2023 = transition).
  * group contrast: mean change in top half minus bottom half by exposure
  * continuous slope: OLS of change on exposure (per 1 SD), permutation p (exposure shuffled)
  * placebo: same contrast on mean(2021,2022) - mean(2018,2019)
  * trend-adjusted: change relative to each field's 2018-22 linear trend extrapolated
  * uncertainty: paper-level bootstrap within field-year (sampling noise), 2,000 reps
Exposures: search = Nature 2023 survey share using AI in science search engines (14 fields);
           writing = OpenAlex style-marker excess, pp (16 fields; and on the same 14).

Usage: uv run --no-project --with pandas --with numpy --with matplotlib python field_analysis/run_analysis.py
"""
import gzip
import json
import pathlib
import random

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS = ROOT / "field_study"
OUT = ROOT / "field_analysis"
FIELDS = [11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 31, 32, 33]
YEARS = list(range(2018, 2026))
PRE, POST = [2018, 2019, 2020, 2021, 2022], [2024, 2025]
OUTCOMES = ["age", "old", "cross", "domain"]
LABEL = {"age": "Mean reference age (years)", "old": "Share of references 10+ years old (%)",
         "cross": "Share of references outside own field (%)",
         "domain": "Share of references outside own domain (%)"}
RNG = np.random.default_rng(20261216)


def short(s):
    return (s or "").rsplit("/", 1)[-1]


def read(name):
    with gzip.open(CS / "cache" / f"{name}.json.gz", "rt") as f:
        return json.load(f)


def sample_refs(a):  # identical to collect.sample, so the draws match the fetched batches
    refs = sorted(set(a["referenced_works"]))
    return random.Random(a["id"]).sample(refs, min(len(refs), 5))


def build_papers():
    batches = json.loads((CS / "batches.json").read_text())
    lookup, have = {}, 0
    for name, _ in batches:
        p = CS / "cache" / f"{name}.json.gz"
        if p.exists():
            have += 1
            for b in read(name):
                lookup[short(b["id"])] = b
    rows = []
    for y in YEARS:
        for f in FIELDS:
            for a in read(f"p{y}_{f}"):
                dom = short(((a.get("primary_topic") or {}).get("domain") or {}).get("id"))
                ages, cross, cdom, matched = [], [], [], 0
                for x in sample_refs(a):
                    b = lookup.get(short(x))
                    if not b:
                        continue
                    matched += 1
                    yr = b.get("publication_year")
                    if yr and 1500 <= yr <= y:
                        ages.append(y - yr)
                    pt = b.get("primary_topic") or {}
                    bf, bd = short((pt.get("field") or {}).get("id")), short((pt.get("domain") or {}).get("id"))
                    if bf:
                        cross.append(100.0 * (bf != str(f)))
                    if bd:
                        cdom.append(100.0 * (bd != dom))
                src = ((a.get("primary_location") or {}).get("source") or {})
                rows.append(dict(id=short(a["id"]), year=y, field_id=f,
                                 field=a["primary_topic"]["field"]["display_name"],
                                 journal=int(src.get("type") == "journal"),
                                 n_refs=len(set(a["referenced_works"])), matched=matched,
                                 age=np.mean(ages) if ages else np.nan,
                                 med_age_input=json.dumps(ages),
                                 old=np.mean([100.0 * (g >= 10) for g in ages]) if ages else np.nan,
                                 cross=np.mean(cross) if cross else np.nan,
                                 domain=np.mean(cdom) if cdom else np.nan))
    papers = pd.DataFrame(rows)
    return papers, have, len(batches)


def field_year(papers):
    fy = papers.groupby(["field_id", "year"])[OUTCOMES].mean()
    return fy


def changes(fy, pre=PRE, post=POST):
    w = fy.unstack("year")
    return pd.DataFrame({o: w[o][post].mean(axis=1) - w[o][pre].mean(axis=1) for o in OUTCOMES})


def trend_adjusted(fy):
    w = fy.unstack("year")
    out = {}
    for o in OUTCOMES:
        res = []
        for f, row in w[o].iterrows():
            b = np.polyfit(PRE, row[PRE].values, 1)
            res.append(np.mean([row[t] - np.polyval(b, t) for t in POST]))
        out[o] = pd.Series(res, index=w.index)
    return pd.DataFrame(out)


def contrast(ch, expo):
    e = expo.reindex(ch.index).dropna()
    c = ch.loc[e.index]
    hi = e.rank(method="first") > len(e) / 2
    z = (e - e.mean()) / e.std(ddof=0)
    res = {}
    for o in OUTCOMES:
        y = c[o]
        diff = y[hi].mean() - y[~hi].mean()
        slope = np.polyfit(z, y, 1)[0]
        perm = np.array([np.polyfit(RNG.permutation(z.values), y.values, 1)[0] for _ in range(5000)])
        res[o] = dict(n_fields=len(e), mean_change_all=y.mean(), high=y[hi].mean(), low=y[~hi].mean(),
                      diff_high_low=diff, slope_per_sd=slope,
                      perm_p_slope=float(np.mean(np.abs(perm) >= abs(slope) - 1e-12)))
    return res


def bootstrap(papers, expo_map, reps=2000):
    """Resample papers within each field-year; recompute contrasts (sampling uncertainty)."""
    groups = {k: g[OUTCOMES].to_numpy() for k, g in papers.groupby(["field_id", "year"])}
    keys = list(groups)
    draws = {(name, o, s): [] for name in expo_map for o in OUTCOMES for s in ("diff", "slope", "all")}
    es_draws = []
    for _ in range(reps):
        vals = {k: np.nanmean(v[RNG.integers(0, len(v), len(v))], axis=0) for k, v in groups.items()}
        fy = pd.DataFrame([dict(field_id=k[0], year=k[1], **dict(zip(OUTCOMES, vals[k]))) for k in keys]
                          ).set_index(["field_id", "year"])
        ch = changes(fy)
        for name, expo in expo_map.items():
            e = expo.reindex(ch.index).dropna()
            c = ch.loc[e.index]
            hi = e.rank(method="first") > len(e) / 2
            z = (e - e.mean()) / e.std(ddof=0)
            for o in OUTCOMES:
                draws[(name, o, "diff")].append(c[o][hi].mean() - c[o][~hi].mean())
                draws[(name, o, "slope")].append(np.polyfit(z, c[o], 1)[0])
                draws[(name, o, "all")].append(c[o].mean())
        for name in list(expo_map)[:2]:
            es_draws.append(event_study(fy, expo_map[name]).assign(exposure=name))
    esd = pd.concat(es_draws).groupby(["exposure", "outcome", "year"])["slope"]
    es_ci = pd.DataFrame({"lo": esd.quantile(0.025), "hi": esd.quantile(0.975)}).reset_index()
    return {k: np.percentile(v, [2.5, 97.5]) for k, v in draws.items()}, es_ci


def event_study(fy, expo):
    """Per year: slope (per SD of exposure) of outcome minus field's 2018-22 mean."""
    w = fy.unstack("year")
    e = expo.reindex(w.index).dropna()
    z = (e - e.mean()) / e.std(ddof=0)
    out = []
    for o in OUTCOMES:
        base = w[o].loc[e.index, PRE].mean(axis=1)
        for y in YEARS:
            out.append(dict(outcome=o, year=y, slope=np.polyfit(z, w[o].loc[e.index, y] - base, 1)[0]))
    return pd.DataFrame(out)


def main():
    OUT.mkdir(exist_ok=True)
    papers, have, total = build_papers()
    complete = have == total
    papers.drop(columns="med_age_input").to_csv(OUT / "papers_outcomes.csv", index=False)
    fy = field_year(papers)
    fy.to_csv(OUT / "field_year_outcomes.csv")

    nat = pd.read_csv(CS / "exposure" / "nature.csv").set_index("field_id")
    idx = pd.read_csv(ROOT / "adoption" / "adoption_index_field.csv")
    idx["field_id"] = idx["id"].str.rsplit("/", n=1).str[-1].astype(int)
    writing = idx.set_index("field_id")["style8_excess_pp"]
    expo = {"search (Nature 2023, 14 fields)": nat["search_pct"],
            "writing (OpenAlex markers, same 14)": writing.reindex(nat.index),
            "writing (OpenAlex markers, all 16)": writing.reindex(FIELDS)}

    # Descriptives: all-field paths
    w = fy.unstack("year")
    path = pd.DataFrame({o: w[o].mean() for o in OUTCOMES})
    ages_by_year = papers.groupby("year")["med_age_input"].apply(
        lambda s: float(np.median(sum((json.loads(x) for x in s), []))))
    path["median_age_all_refs"] = ages_by_year
    path["papers"] = papers.groupby("year").size()
    path["usable_age_refs"] = papers.groupby("year")["matched"].sum()
    path.round(3).to_csv(OUT / "yearly_paths.csv")

    ch, ch_placebo, ch_trend = changes(fy), changes(fy, [2018, 2019], [2021, 2022]), trend_adjusted(fy)
    ch_2025 = changes(fy, PRE, [2025])
    rows = []
    for spec, c in [("main 2024-25 vs 2018-22", ch), ("trend-adjusted", ch_trend),
                    ("placebo 2021-22 vs 2018-19", ch_placebo), ("2025 only", ch_2025)]:
        for name, e in expo.items():
            for o, r in contrast(c, e).items():
                rows.append(dict(spec=spec, exposure=name, outcome=o, **r))
    res = pd.DataFrame(rows)

    ci, es_ci = bootstrap(papers, expo)
    for k in ("diff", "slope", "all"):
        col = {"diff": "diff", "slope": "slope", "all": "all"}[k]
        res[f"{col}_ci_lo"] = np.nan
        res[f"{col}_ci_hi"] = np.nan
    m = res["spec"] == "main 2024-25 vs 2018-22"
    for i in res[m].index:
        for k in ("diff", "slope", "all"):
            lo, hi = ci[(res.at[i, "exposure"], res.at[i, "outcome"], k)]
            res.at[i, f"{k}_ci_lo"], res.at[i, f"{k}_ci_hi"] = lo, hi
    res.to_csv(OUT / "results.csv", index=False)

    es = pd.concat([event_study(fy, e).assign(exposure=n) for n, e in list(expo.items())[:2]])
    es = es.merge(es_ci, on=["exposure", "outcome", "year"], how="left")
    es.to_csv(OUT / "event_study.csv", index=False)

    # Power: smallest high-low difference detectable (80% power, 5% two-sided) ~ 2.8 * SE
    mde = {o: 2.8 * (ci[(list(expo)[0], o, "diff")][1] - ci[(list(expo)[0], o, "diff")][0]) / 3.92
           for o in OUTCOMES}
    json.dump(dict(complete=complete, batches_have=have, batches_total=total,
                   papers=len(papers), matched_refs=int(papers["matched"].sum()),
                   mde_high_low=mde), open(OUT / "meta.json", "w"), indent=2)
    plot(es, path)
    pd.set_option("display.width", 200)
    print(f"batches {have}/{total}; papers {len(papers)}; matched refs {papers['matched'].sum()}")
    print(path.round(2).to_string())
    print(res[m].round(3).to_string(index=False))
    print(res[~m][["spec", "exposure", "outcome", "diff_high_low", "slope_per_sd", "perm_p_slope"]]
          .round(3).to_string(index=False))
    print("MDE", {k: round(v, 3) for k, v in mde.items()})


def plot(es, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"search (Nature 2023, 14 fields)": "#257de0", "writing (OpenAlex markers, same 14)": "#f47230"}
    short_name = {"search (Nature 2023, 14 fields)": "Search exposure",
                  "writing (OpenAlex markers, same 14)": "Writing exposure"}
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    for ax, o in zip(axes[0], ["age", "cross"]):
        ax.plot(path.index, path[o], color="#191919", lw=2, marker="o", ms=5)
        ax.axvspan(2022.5, 2023.5, color="#efefef", zorder=0)
        ax.set_title(f"All 16 fields: {LABEL[o]}", fontsize=10, loc="left", color="#191919")
    for ax, o in zip(axes[1], ["age", "cross"]):
        for n, g in es[es.outcome == o].groupby("exposure"):
            off = -0.08 if n.startswith("search") else 0.08
            ax.fill_between(g.year + off, g.lo, g.hi, color=colors[n], alpha=0.12, lw=0)
            ax.plot(g.year + off, g.slope, color=colors[n], lw=2, marker="o", ms=5)
            other = es[(es.outcome == o) & (es.exposure != n) & (es.year == g.year.iloc[-1])].slope.iloc[0]
            dy = 0 if abs(other - g.slope.iloc[-1]) > 0.15 * (es[es.outcome == o].slope.abs().max() or 1) else (
                8 if g.slope.iloc[-1] >= other else -8)
            ax.annotate(short_name[n], (g.year.iloc[-1] + off, g.slope.iloc[-1]), xytext=(6, dy),
                        textcoords="offset points", fontsize=9, color="#191919", va="center")
        ax.axhline(0, color="#999999", lw=1)
        ax.axvspan(2022.5, 2023.5, color="#efefef", zorder=0)
        ax.set_title(f"Change vs 2018–22 per 1 SD more AI exposure\n{LABEL[o]}", fontsize=10, loc="left",
                     color="#191919")
        ax.set_xlim(2017.6, 2026.6)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        ax.tick_params(colors="#666666", labelsize=9)
    fig.text(0.01, 0.005, "Grey band: 2023 transition year. Shaded: 95% bootstrap interval (papers resampled within field-year).\n"
             "Sample: 100 OpenAlex articles per field-year, up to 5 references each. Exposure slopes use 14 survey-mapped fields.", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "event_study.png", dpi=150)


if __name__ == "__main__":
    main()
