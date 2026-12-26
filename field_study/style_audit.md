# Independent audit of the style8 exposure measure

**Arithmetic verified. Parent disciplines explain 83.7% of the variation in the exposure measure across the 15 specialties.** This is the unweighted R² from regressing the percentage-point change on four discipline indicators. Every computer science specialty falls in the global upper third. All mathematics and physics specialties fall in the lower third. The economics group contains two middle and one upper specialty. The categorical contrast therefore cannot distinguish discipline effects from exposure.

## Coverage and arithmetic

- Reading the 32 cached article pages used by expand.sources() yields 3,200 citing papers across 32 specialties, all matched by OpenAlex subfield ID. The ≥90-paper rule retains 2,570 papers (80.3%) in 15 specialties. All 120 retained specialty-year cells have at least seven papers. Small cells still give imprecise estimates.
- The local exposure CSV is byte-identical to the subfield index in the adoption directory at audit time. I independently summed the 56 cached subfield group responses in adoption/raw. Every retained specialty has explicit positive marker counts and larger denominators in every year, covering 3,008,599 abstract-bearing works across 105 cells. Across all 32 specialties the four parent totals reconcile exactly to separate field totals in each of seven years. These are indexed work counts, potentially including multiple versions.
- For each window I divided the sum of marker hits by the sum of eligible works. The baseline covers 2019–22 and the later window covers 2024–25. The index omits 2023 from the contrast but includes it in total volume. Baseline and later shares, difference in percentage points, ratio, 2022 minus 2019 drift and total counts match the supplied data within 1e-10. Replacing pooled shares with equal-year averages gives Pearson r = 0.9997 with the original change.
- Cached group counts cannot verify search tokenization, the completeness of abstracts, or individual authors’ tool use. The collection script includes articles, reviews and preprints with abstracts. Citing papers use a different population of articles with indexed references and include 2018. Subfield delve columns contain placeholders because that separate query ran only at field level.

## Interpretation

The marker change correlates with the baseline marker share (r = 0.80), pre-launch drift (r = 0.59) and growth in mean annual abstract volume across windows (r = 0.63). These are descriptive Pearson correlations across the 15 equally weighted specialties. Vocabulary, language mix, indexing, growth and publication type could all change the ranking. The measure uses post-launch writing patterns and cannot identify literature-search adoption. A continuous analysis with discipline-by-year effects can assess sensitivity to parent-level changes, with limited within-discipline variation. The global thirds below come from the full subfield index.

| ID | Specialty | Papers | Smallest annual cell | Abstracts 2019–25 | Baseline % | Later % | Change (pp) | 2019–22 drift (pp) | Global third |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1702 | Artificial Intelligence | 166 | 17 | 375,571 | 0.753 | 7.685 | 6.933 | 0.305 | high |
| 1705 | Computer Networks and Communications | 94 | 7 | 154,208 | 0.664 | 6.696 | 6.032 | 0.501 | high |
| 1707 | Computer Vision and Pattern Recognition | 177 | 17 | 292,926 | 0.534 | 7.318 | 6.784 | 0.192 | high |
| 1710 | Information Systems | 139 | 15 | 327,817 | 0.712 | 6.028 | 5.316 | 0.476 | high |
| 2000 | General Economics, Econometrics and Finance | 107 | 7 | 118,076 | 0.407 | 5.228 | 4.821 | 0.163 | mid |
| 2002 | Economics and Econometrics | 515 | 56 | 537,652 | 0.397 | 5.193 | 4.796 | 0.169 | mid |
| 2003 | Finance | 178 | 19 | 192,768 | 0.430 | 6.330 | 5.900 | 0.285 | high |
| 2604 | Applied Mathematics | 241 | 29 | 127,315 | 0.199 | 2.741 | 2.542 | 0.159 | low |
| 2608 | Geometry and Topology | 96 | 8 | 79,251 | 0.117 | 1.399 | 1.283 | 0.061 | low |
| 2610 | Mathematical Physics | 107 | 11 | 60,549 | 0.162 | 1.280 | 1.118 | 0.108 | low |
| 2613 | Statistics and Probability | 137 | 9 | 95,793 | 0.465 | 3.920 | 3.456 | 0.218 | low |
| 3103 | Astronomy and Astrophysics | 131 | 13 | 158,550 | 0.403 | 2.476 | 2.073 | 0.213 | low |
| 3104 | Condensed Matter Physics | 119 | 12 | 114,521 | 0.579 | 4.089 | 3.510 | 0.401 | low |
| 3106 | Nuclear and High Energy Physics | 143 | 14 | 140,426 | 0.220 | 1.818 | 1.597 | 0.034 | low |
| 3107 | Atomic and Molecular Physics, and Optics | 220 | 25 | 233,176 | 0.530 | 3.997 | 3.467 | 0.290 | low |
