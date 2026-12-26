# Analysis design | 16 December 2026

Written while reference retrieval was in progress, before calculating group outcomes. This is an internal design note, not a public preregistration.

## Target

For each of 14 mapped fields, subtract the 2018–22 average from the 2024–25 average. Use 2023 as a transition year, given publication lag. Average field changes in the upper seven minus the lower seven by the 2023 Nature survey share reporting generative AI use within scientific search engines. Predict positive differences for both mean age in years and percentage of references outside the citing field. Compare shifts in levels within fields, never the raw difference between fields after launch.

Each eligible article has equal weight within a field-year. Each year has equal weight within a window. Each field has equal weight within its group. This targets the typical sampled field, not the typical published article worldwide. The two unmapped fields remain descriptive. A balanced panel with these weights gives the same interaction as a field and year fixed effects regression excluding 2023.

## Sampling and definitions

Use random OpenAlex samples of 100 works per field-year (16 fields × 2018–25), type article, at least one indexed reference and a primary topic in the field. Each source has at most five uniform draws without replacement from distinct linked works. Match on work ID. Age is publication year minus target publication year. Exclude missing or future years and years before 1500 from age only. A cross-field edge connects different primary-topic field IDs. Drop unclassified targets from that denominator only. Exclude sources with no usable draw for the specific outcome. Also check a 10-year cutoff, a 50-year age cap and crossing broader domains. The age distribution cannot by itself establish revival of particular papers.

## Diagnostics

- Show yearly group paths, a false break comparing 2018–19 with 2021–22, and extrapolation of each field's 2018–22 linear trend. A pandemic change could affect fields differently. Neither the placebo nor the extrapolation removes that problem.
- Repeat with a pre-pandemic baseline, with 2023 included, with only 2025 after launch, with journals only, without COVID-related titles and requiring five dated and classified references. Article filtering and the journal check reduce exposure to changes in preprint coverage, but do not eliminate preprint links or version changes.
- Compare exposure definitions, omit one field at a time, require at least 100 survey respondents, and test a continuous slope per five percentage points of reported search use.
- Give a percentile interval from 20,000 within-group field resamples and a two-sided reference probability over all 3,432 balanced field splits. These are exploratory stability summaries. Fields were neither randomly assigned nor randomly drawn. Also resample survey respondents together with articles within field-years holding the field set fixed.
- No causal claim. Search shares come from a self-selected post-launch survey. Selection, secular digitization, coverage changes, publication lags, composition and reverse causality remain possible. Outcomes and checks are related. Avoid treating an isolated low probability as confirmation.
## Revised scope | 19:49 IST

The specialty study is narrowed to specialties in economics, mathematics, computer science and physics. The preceding 14-field design now serves only as background. The four-discipline protocol below was chosen after seeing the broad results and specialty counts, before estimating specialty outcomes.

Use all linked references from the 3,200 articles in those disciplines. Select every primary subfield with at least 90 articles across eight years. This gives 15 specialties with at least seven sampled articles per year. Keep the full sample in the released network and list omitted specialties. Equal-weight years, then specialties, then disciplines in pooled summaries. Age, the fraction at least ten years old and median age use nonfuture dated links. For classified links decompose exits from the specialty into other specialties in the same discipline and other disciplines. The original field-mixing question uses the latter.

Direct search data lack specialty resolution. Use the change in the share of abstracts with marker words as a writing-related proxy. Compare the two higher-growth specialties to the two lower-growth specialties within each discipline. Economics has three so compare the extremes, keeping the middle specialty in continuous and descriptive analyses. For each contrast average the four parent differences. Also regress specialty changes on the continuous marker change with parent intercepts. Enumerate label permutations within each discipline, resample articles within specialty-year for sampling uncertainty, show pre-period changes, alternate dates, journal and coverage restrictions, and a single-word proxy. Contrast the results with the four broad survey ranks as context only. A writing proxy cannot identify the effect of AI discovery.
Correction before estimation. The independent exposure audit found no specialty-level single-word observations. Replace that check with the style8 post/pre ratio, and adjust for pre-existing marker growth separately.
