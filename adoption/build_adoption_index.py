"""Field-level LLM-writing adoption index from OpenAlex aggregate counts.

Measure (candidate B, Kobak et al. 2025 style): share of works with
an abstract whose abstract contains at least one LLM "style marker" word, by OpenAlex
subfield (and field, domain) x publication year. Adoption = post-ChatGPT excess over a
pre-period baseline. Uses only group_by count queries (cheap; no per-work downloads),
and every response is cached in adoption/raw/ so reruns cost nothing.

Usage:  uv run --no-project --with pandas --with requests python adoption/build_adoption_index.py
"""
import json
import pathlib
import time
import urllib.parse

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "raw"
RAW.mkdir(exist_ok=True)
API = "https://api.openalex.org/works"
YEARS = list(range(2019, 2026))
BASELINE = [2019, 2020, 2021, 2022]  # ChatGPT released 2022-11-30; 2022 pubs essentially pre
POST = [2024, 2025]  # 2023 treated as ramp-up (publication lag)

# Style words with large post-ChatGPT excess in Kobak et al. (2025) / Liang et al. (2024).
# Content words (e.g. "potential", "findings") are deliberately excluded.
MARKERS = {
    "style8": "delve OR delves OR delving OR showcasing OR underscores OR intricate OR meticulously OR commendable",
    "delve": "delve OR delves OR delving",
}


def fetch_groups(filter_str: str, group_by: str, tag: str) -> list[dict]:
    """Groups for one group_by query (OpenAlex returns page 1 only, max 200 groups), cached."""
    cache = RAW / f"{tag}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    url = (f"{API}?filter={urllib.parse.quote(filter_str, safe=':,|')}"
           f"&group_by={group_by}&per_page=200")
    for attempt in range(4):
        r = requests.get(url, timeout=60)
        if r.status_code == 200:
            break
        time.sleep(2 ** attempt)
    r.raise_for_status()
    d = r.json()
    groups = d["group_by"]
    if len(groups) >= 200:
        raise RuntimeError(f"{tag}: 200 groups returned, result may be truncated")
    cache.write_text(json.dumps(groups), encoding="utf-8")
    time.sleep(0.3)
    return groups


DOMAINS = [1, 2, 3, 4]  # Life, Social, Physical, Health Sciences: keeps subfield groups < 200


def collect(level: str, marker_keys: list[str]) -> pd.DataFrame:
    rows = []
    gb = f"primary_topic.{level}.id"
    splits = DOMAINS if level == "subfield" else [None]
    for y in YEARS:
        for dom in splits:
            base = f"publication_year:{y},has_abstract:true,type:article|preprint|review"
            sfx = ""
            if dom is not None:
                base += f",primary_topic.domain.id:{dom}"
                sfx = f"_d{dom}"
            for mk in ["total"] + marker_keys:
                f = base if mk == "total" else f"{base},abstract.search:{MARKERS[mk]}"
                for g in fetch_groups(f, gb, f"{level}_{y}{sfx}_{mk}"):
                    rows.append(dict(level=level, year=y, id=g["key"], name=g["key_display_name"],
                                     measure=mk, n=g["count"]))
    return pd.DataFrame(rows)


def main() -> None:
    sub = collect("subfield", ["style8"])
    fdelve = collect("field", ["delve"])  # field names + delve-only robustness
    # Field-level total/style8 = sum of subfields (subfield id = field id * 100 + k).
    fnames = fdelve.drop_duplicates("id").assign(fid=lambda d: d["id"].str.rsplit("/", n=1).str[-1])
    fnames = dict(zip(fnames["fid"], fnames["name"]))
    agg = sub.assign(fid=sub["id"].str.rsplit("/", n=1).str[-1].str[:-2])
    agg = agg.groupby(["year", "fid", "measure"], as_index=False)["n"].sum()
    agg = agg.assign(level="field", id="https://openalex.org/fields/" + agg["fid"],
                     name=agg["fid"].map(fnames)).drop(columns="fid")
    fld = pd.concat([agg, fdelve[fdelve["measure"] == "delve"]], ignore_index=True)
    long = pd.concat([sub, fld], ignore_index=True)
    long = long[~long["id"].astype(str).str.contains("unknown", case=False)]
    wide = long.pivot_table(index=["level", "id", "name", "year"], columns="measure",
                            values="n", aggfunc="sum").reset_index().fillna(0)
    for mk in ["style8", "delve"]:
        if mk in wide:
            wide[f"rate_{mk}"] = wide[mk] / wide["total"]
    wide.to_csv(ROOT / "adoption_by_unit_year.csv", index=False)

    # One row per unit: baseline rate, post rate, excess (pp), and a pre-trend check.
    out = []
    for (lvl, uid, name), g in wide.groupby(["level", "id", "name"]):
        g = g.set_index("year")
        rec = dict(level=lvl, id=uid, name=name,
                   n_abstracts_2019_2025=int(g.loc[g.index >= 2019, "total"].sum()))
        for mk in ["style8", "delve"]:
            col = f"rate_{mk}"
            if col not in g or g[col].isna().all():
                continue
            pre = g.loc[BASELINE, mk].sum() / g.loc[BASELINE, "total"].sum()
            post = g.loc[POST, mk].sum() / g.loc[POST, "total"].sum()
            rec[f"{mk}_pre"] = pre
            rec[f"{mk}_post"] = post
            rec[f"{mk}_excess_pp"] = 100 * (post - pre)
            rec[f"{mk}_ratio"] = post / pre if pre > 0 else float("nan")
            # pre-trend: 2022 vs 2019 rate change (pp), should be ~0 if marker is clean
            rec[f"{mk}_pretrend_pp"] = 100 * (g.loc[2022, col] - g.loc[2019, col])
        out.append(rec)
    idx = pd.DataFrame(out)
    for lvl, g in idx.groupby("level"):
        g = g.copy()
        g["adoption_rank"] = g["style8_excess_pp"].rank(ascending=False)
        # tercile split for high/low adoption comparison, weighting units equally
        g["adoption_group"] = pd.qcut(g["style8_excess_pp"], 3, labels=["low", "mid", "high"])
        g.sort_values("style8_excess_pp", ascending=False).to_csv(
            ROOT / f"adoption_index_{lvl}.csv", index=False)
    print(idx[idx.level == "field"].sort_values("style8_excess_pp", ascending=False)
          [["name", "style8_pre", "style8_post", "style8_excess_pp", "style8_pretrend_pp",
            "delve_excess_pp"]].to_string(index=False))


if __name__ == "__main__":
    main()
