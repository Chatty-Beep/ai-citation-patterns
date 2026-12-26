"""Check local OpenAlex caches without importing collector or contacting the API."""
import collections as c
import gzip
import hashlib
import json
from pathlib import Path
import random
import re
import statistics as st

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
FIELDS = (11,12,13,14,16,17,19,20,22,23,25,26,27,31,32,33)
YEARS = range(2018,2026)

def read(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        return json.load(f)

def code(record):
    field = ((record.get("primary_topic") or {}).get("field") or {}).get("id")
    return int(field.rsplit("/",1)[1]) if field else None

def work(url):
    assert re.fullmatch(r"https://openalex.org/W[0-9]+", url), url
    return url.rsplit("/",1)[1]

def audit():
    cells = {}
    dois, identifiers, selected = c.Counter(), c.Counter(), c.Counter()
    failures = c.Counter()
    repeated = loops = 0
    for y in YEARS:
        for f in FIELDS:
            src = CACHE / f"p{y}_{f}.json.gz"
            if not src.exists():
                continue
            data = read(src)
            if len(data) != 100:
                failures["wrong page size"] += 1
            cells[y,f] = []
            for a in data:
                aid = work(a["id"])
                identifiers[aid] += 1
                if a["doi"]:
                    dois[a["doi"].lower()] += 1
                if code(a) != f or a["publication_year"] != y:
                    failures["wrong year or field"] += 1
                refs = a["referenced_works"]
                if not refs:
                    failures["empty list"] += 1
                choices = sorted(set(refs))
                loops += a["id"] in choices
                repeated += len(refs)-len(choices)
                draws = [work(i) for i in random.Random(a["id"]).sample(choices,min(5,len(choices)))]
                selected.update(draws)
                journal = (((a.get("primary_location") or {}).get("source") or {}).get("type") == "journal")
                cells[y,f].append((len(choices), journal, draws))
    if len(identifiers) < identifiers.total():
        failures["duplicate citing IDs"] = identifiers.total()-len(identifiers)
    manifest = ROOT / "batches.json"
    batches = json.loads(manifest.read_text()) if manifest.exists() else []
    requested, matched, committed = c.Counter(), {}, set()
    order = done = unmatched_extras = duplicate_results = 0
    for key, args in batches:
        raw = args["filter"].split(":",1)[1]
        assert key == "r"+hashlib.sha256(raw.encode()).hexdigest()[:16]
        ask = raw.split("|")
        requested.update(ask)
        src = CACHE / (key+".json.gz")
        if not src.exists():
            continue
        done += 1
        committed.update(ask)
        rows = read(src)
        returned = [work(a["id"]) for a in rows]
        overlap = set(ask) & set(returned)
        order += [i for i in ask if i in overlap] != [i for i in returned if i in overlap]
        unmatched_extras += len(set(returned)-set(ask))
        for wid, row in zip(returned,rows):
            value = row["publication_year"], code(row)
            if wid in matched:
                duplicate_results += 1
                if matched[wid] != value:
                    failures["conflicting metadata"] += 1
            matched[wid] = value
    if batches and (set(requested) != set(selected) or requested.total()!=len(requested)):
        failures["reference manifest inconsistent with independent draws"] += 1
    complete = len(cells)==len(YEARS)*len(FIELDS) and done==len(batches)>0
    status = "FAILED" if failures else ("Complete" if complete else "Partial")
    lines = [
        "# OpenAlex cache audit", "",
        f"**{status}** · {len(cells)}/128 field-year pages and {done}/{len(batches)} listed reference batches present.",
        "", f"Structural errors (page sizes, field/year labels, nonempty lists, unique citing IDs, available manifest and metadata checks) — {dict(failures) or 'none detected'}.",
        "", "## Sample integrity", "",
        f"- {identifiers.total():,} citing records, {len(identifiers):,} unique IDs, {identifiers.total()-dois.total():,} missing DOIs and {dois.total()-len(dois):,} repeated DOI occurrences beyond the first.",
        f"- {repeated:,} duplicate links within citing papers and {loops:,} papers referencing their own work ID before subsampling.",
        f"- Independently replaying up to five draws per paper yielded {selected.total():,} links to {len(selected):,} distinct target IDs.",
        f"- {order:,} downloaded batches returned common IDs out of request order. Match by work ID. {len(committed-set(matched)):,} requested IDs in downloaded batches lack a direct match in the available responses. {unmatched_extras:,} returned IDs fell outside their batch and {duplicate_results:,} results repeated an ID. A missing ID alone cannot establish a merge. No redirects inferred.",
        "", "The cache omits article type, so that server filter cannot be independently checked. Journal location is a separate property. DOI uniqueness cannot rule out distinct versions. Coverage here concerns OpenAlex links only. References absent from the index cannot be counted.",
        "", "## Coverage diagnostics", "",
        "All shares are percentages. Journal and median list size describe papers. The last four columns use all sampled links with downloaded batches as denominator. Dated includes future dates. Future is the share with publication year after the citing year. Classified requires a target primary field. Values are descriptive and link weighted.", "",
        "| Group | Papers | Journal % | Median links | Draws checked | Matched % | Dated % | Future % | Classified % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"
    ]
    for label, yy, ff in [("All", YEARS,FIELDS)]+[(str(y),[y],FIELDS) for y in YEARS]+[(f"Field {f}",YEARS,[f]) for f in FIELDS]:
        samples = [(y,n,j,s) for y in yy for f in ff for n,j,s in cells.get((y,f),[])]
        if not samples:
            continue
        edges = [(y,w) for y,n,j,s in samples for w in s if w in committed]
        years = [(y,matched[w][0]) for y,w in edges if w in matched and matched[w][0] is not None]
        counts = [sum(w in matched for y,w in edges),len(years),sum(t>y for y,t in years),sum(w in matched and matched[w][1] is not None for y,w in edges)]
        pct = " | ".join(f"{100*k/len(edges):.2f}" if edges else "—" for k in counts)
        lines.append(f"| {label} | {len(samples)} | {100*st.mean(a[2] for a in samples):.1f} | {st.median(a[1] for a in samples):g} | {len(edges)} | {pct} |")
    if not complete:
        lines += ["", "Incomplete batches can be highly selective because requests are sorted by work ID. Rerun after downloads finish."]
    (ROOT/"audit.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print(status, len(cells), "pages", done, "batches", dict(failures))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    audit()

