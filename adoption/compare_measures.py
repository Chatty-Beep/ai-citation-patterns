"""Compare the OpenAlex writing-marker index with the Nature survey (search) and Arcila exposure.

Reads (read-only) field_study/exposure/nature.csv and field_study/arcila.zip.
Writes adoption/field_exposure_comparison.csv keyed on field_id.
Usage: uv run --no-project --with pandas --with scipy python adoption/compare_measures.py
"""
import io
import pathlib
import zipfile

import pandas as pd
from scipy.stats import spearmanr

ROOT = pathlib.Path(__file__).resolve().parent
CS = ROOT.parent / "field_study"

idx = pd.read_csv(ROOT / "adoption_index_field.csv")
idx["field_id"] = idx["id"].str.rsplit("/", n=1).str[-1].astype(int)
nat = pd.read_csv(CS / "exposure" / "nature.csv")
with zipfile.ZipFile(CS / "arcila.zip") as z:
    a = pd.read_csv(io.BytesIO(z.read(
        "07_replication_package/data/processed/panel_monthly_extended_timevarying_2025.csv")))
a["field_id"] = a["field_id"].astype(str).str.rsplit("/", n=1).str[-1].astype(int)
arc = (a[a["year"].isin([2023, 2024, 2025])].groupby("field_id")["llm_adoption_rate"].mean()
       .rename("arcila_adoption_2023_25").reset_index())

df = (nat[["field_id", "survey_field", "n", "search_pct", "review_pct", "either_pct", "writing_pct"]]
      .merge(idx[["field_id", "name", "style8_pre", "style8_post", "style8_excess_pp",
                  "style8_ratio", "style8_pretrend_pp", "delve_excess_pp"]], on="field_id", how="left")
      .merge(arc, on="field_id", how="left"))
df.to_csv(ROOT / "field_exposure_comparison.csv", index=False)
print(df[["field_id", "name", "search_pct", "writing_pct", "style8_excess_pp",
          "delve_excess_pp", "arcila_adoption_2023_25"]].round(2).to_string(index=False))

cols = ["search_pct", "review_pct", "either_pct", "writing_pct", "style8_excess_pp",
        "style8_ratio", "delve_excess_pp", "arcila_adoption_2023_25"]
rho = pd.DataFrame({c: [spearmanr(df[c], df[d], nan_policy="omit")[0] for d in cols] for c in cols},
                   index=cols)
rho.round(2).to_csv(ROOT / "exposure_rank_correlations.csv")
print("\nSpearman rank correlations across the 14 fields:\n", rho.round(2).to_string())

# Does the top-half split agree?
def top(x):
    return x.rank() > len(x) / 2
for c in ["writing_pct", "style8_excess_pp", "arcila_adoption_2023_25"]:
    agree = (top(df["search_pct"]) == top(df[c])).sum()
    print(f"top-half agreement search_pct vs {c}: {agree}/{len(df)}")
