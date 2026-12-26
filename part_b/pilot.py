"""Part B pilot: are OpenAlex author histories good enough for an adoption event study?

Reports feasibility only: adopter share, false-positive rate, paper spread within
authors, and real API cost. It deliberately does NOT compute before/after changes,
so the full study's analysis plan can still be fixed blind to the effect.

Uses the key in part_b/openalex_key.txt if present (never printed or cached),
otherwise the free keyless allowance (about 1,000 calls a day).
Queries are kept to one page each. Finished calls are cached, so a rerun resumes.
Run: uv run --no-project --with requests --with numpy --with pandas python part_b/pilot.py
"""
import gzip, hashlib, json, random, re, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).parent
CACHE = HERE / "cache"
CACHE.mkdir(exist_ok=True)
keyfile = HERE / "openalex_key.txt"
KEY = keyfile.read_text(encoding="utf-8-sig").strip() if keyfile.exists() else ""
N_CANDIDATES = int(sys.argv[1]) if len(sys.argv) > 1 else 800
SEED = 20261225
session = requests.Session()
spent = 0.0
calls = 0

# Words whose use in abstracts jumped after ChatGPT (Kobak et al. style markers).
MARKERS = re.compile(
    r"\b(delv(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|underscor(?:e|es|ed|ing)|intricate|intricacies|"
    r"meticulous(?:ly)?|commendable|pivotal|realm|multifaceted|notably|crucially|leveraging|"
    r"garnered|seamless(?:ly)?|groundbreaking|nuanced|bolster(?:s|ed|ing)?|unveil(?:s|ed|ing)?)\b", re.I)


def get(**params):
    """One /works call, cached."""
    global spent, calls
    f = CACHE / (hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest() + ".json.gz")
    if f.exists():
        return json.loads(gzip.decompress(f.read_bytes()))
    for k in range(7):
        try:
            r = session.get("https://api.openalex.org/works", params={**params, **({"api_key": KEY} if KEY else {})}, timeout=60)
        except requests.RequestException as e:
            print("network error:", type(e).__name__)
            time.sleep(2 ** k)
            continue
        if r.status_code == 200:
            spent += float(r.headers.get("X-RateLimit-Cost-USD", 0))
            calls += 1
            f.write_bytes(gzip.compress(r.content))
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            if float(r.headers.get("X-RateLimit-Remaining-USD", 1)) < 0.0001:
                sys.exit("Daily allowance used up. Rerun tomorrow; finished calls are cached.")
            time.sleep(min(2 ** k * 3, 60))
            continue
        sys.exit(f"OpenAlex returned {r.status_code}")
    sys.exit("OpenAlex kept failing; rerun later, finished calls are cached.")


def chunks(x, n):
    return [x[i:i + n] for i in range(0, len(x), n)]


def short(u):
    return u.rsplit("/", 1)[-1]


def text(w):
    return " ".join((w.get("abstract_inverted_index") or {}).keys())


# 1. Candidate authors: first authors of random 2018-21 articles, so selection does not depend on later AI use.
authors = set()
k = 0
while len(authors) < N_CANDIDATES:
    d = get(filter="publication_year:2018-2021,type:article,has_abstract:true,has_references:true,language:en",
            sample=100, seed=SEED + k, **{"per-page": 100}, select="id,authorships")
    k += 1
    for w in d["results"]:
        for a in w["authorships"]:
            if a["author_position"] == "first" and a["author"].get("id"):
                authors.add(short(a["author"]["id"]))
authors = sorted(authors)
random.Random(SEED).shuffle(authors)
authors = authors[:N_CANDIDATES]

# 2. Their articles, 2018-2026.
papers = defaultdict(dict)
wanted = set(authors)
stack = [(g, y) for g in chunks(authors, 25) for y in range(2018, 2027)]
truncated = 0
FIELDS = "id,publication_date,publication_year,primary_topic,referenced_works,abstract_inverted_index,authorships"


def history(job):
    group, y = job
    return get(filter=f"authorships.author.id:{'|'.join(group)},publication_year:{y},type:article,"
                   "has_abstract:true,has_references:true,language:en", **{"per-page": 100},
               select=FIELDS)


pool = ThreadPoolExecutor(8)
while stack:
    jobs, stack = stack, []
    for (group, y), d in zip(jobs, pool.map(history, jobs)):
        if d["meta"]["count"] > 100:
            if len(group) > 1:
                h = len(group) // 2
                stack += [(group[:h], y), (group[h:], y)]
                continue
            truncated += 1  # one author with 100+ papers in a year: a merged identity, removed by the 90 cap below
        for w in d["results"]:
            if len(w["authorships"]) > 25:
                continue
            for a in w["authorships"]:
                i = short(a["author"].get("id") or "")
                if i in wanted:
                    papers[i][w["id"]] = w
print("authors", len(authors), "calls so far", calls, "truncated author-years", truncated, flush=True)

# 3. Usable histories: 3+ papers on each side of 2023, and not implausibly prolific (merged identities).
usable = {}
for i, ws in papers.items():
    ws = [w for w in ws.values() if len(w["referenced_works"]) >= 5]
    pre = [w for w in ws if w["publication_year"] <= 2022]
    post = [w for w in ws if w["publication_year"] >= 2023]
    if len(pre) >= 3 and len(post) >= 3 and len(ws) <= 90:
        usable[i] = (pre, post)

# 4. Marker rates: 2018-21 papers give the false-positive rate for each threshold.
rows = []
for i, (pre, post) in usable.items():
    for w in pre + post:
        rows.append((i, w["id"], w["publication_year"], len(set(m.lower() for m in MARKERS.findall(text(w))))))
M = pd.DataFrame(rows, columns=["author", "work", "year", "markers"])
print("\nShare of abstracts (%) with at least k marker words")
print(pd.DataFrame({f"k={k}": M.groupby("year").markers.apply(lambda x: 100 * (x >= k).mean()) for k in (1, 2, 3)}).round(1))
for k in (1, 2, 3):
    post = M[M.year >= 2023].groupby("author").markers.apply(lambda x: (x >= k).any())
    pre = M[M.year <= 2021].groupby("author").markers.apply(lambda x: (x >= k).any())
    print(f"k={k}: authors flagged after 2022 {100 * post.mean():.0f}%, same rule on 2018-21 {100 * pre.mean():.0f}%")

# 5. Spread of outcomes within and between authors, PRE-2022 PAPERS ONLY.
some = random.Random(SEED).sample(sorted(usable), min(250, len(usable)))
use = []
for i in some:
    old = sorted((w for w in usable[i][0] if w["publication_year"] <= 2021), key=lambda w: w["id"])
    use += [(i, w) for w in random.Random(i).sample(old, min(3, len(old)))]
refs = sorted({short(r) for _, w in use for r in w["referenced_works"]})
meta = {}
for d in pool.map(lambda g: get(filter="ids.openalex:" + "|".join(g), **{"per-page": 100},
                               select="id,publication_year,primary_topic"), chunks(refs, 100)):
    for w in d["results"]:
        meta[short(w["id"])] = (w["publication_year"], ((w.get("primary_topic") or {}).get("field") or {}).get("id"))
out = []
for i, w in use:
    f = ((w.get("primary_topic") or {}).get("field") or {}).get("id")
    y = w["publication_year"]
    got = [meta[short(r)] for r in w["referenced_works"] if short(r) in meta]
    ages = [y - a for a, _ in got if a and 1500 <= a <= y]
    known = [b for _, b in got if b]
    if len(ages) >= 5 and len(known) >= 5 and f:
        out.append((i, np.mean(ages), 100 * np.mean([b != f for b in known])))
O = pd.DataFrame(out, columns=["author", "age", "cross"])
O = O[O.groupby("author").age.transform("size") >= 2]
summary = {"candidates": len(authors), "usable_authors": len(usable), "authors_in_spread_check": O.author.nunique(),
           "references": len(refs), "api_calls_this_run": calls, "usd_this_run": round(spent, 4)}
for m in ("age", "cross"):
    g = O.groupby("author")[m]
    within = np.sqrt(((O[m] - g.transform("mean")) ** 2).sum() / (len(O) - O.author.nunique()))
    summary[m + "_within_author_sd"] = round(float(within), 2)
    summary[m + "_total_sd"] = round(float(O[m].std()), 2)
    target = {"age": .379, "cross": 1.0}[m]
    # 3 papers before and after, 3 controls per adopter, 80% power, 5% two-sided
    summary[m + "_adopters_needed"] = int(np.ceil(2.8 ** 2 * within ** 2 * (2 / 3) * (4 / 3) / target ** 2))
(HERE / "pilot_summary.json").write_text(json.dumps(summary, indent=1))
print("\n" + json.dumps(summary, indent=1))
