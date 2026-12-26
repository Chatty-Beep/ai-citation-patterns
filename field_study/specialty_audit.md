# Independent audit of the specialty analysis

**All 270 point estimates, 60 bootstrap intervals and 20 permutation probabilities in specialty_results.csv reproduced within 0.000000001.** The offline check used the edge, paper and exposure CSVs independently of the production analysis code. It checks arithmetic and internal consistency. It cannot verify original bibliography completeness or accuracy of OpenAlex topic assignments.

## Coverage

| Sample, 2018–25 | Articles | Indexed links | Valid ages | Classified links |
|---|---:|---:|---:|---:|
| Four disciplines | 3,200 | 101,070 | 100,504 | 100,954 |
| 15 specialties with ≥90 articles | 2,570 | 82,674 | 82,201 | 82,578 |
| 14 in the higher–lower contrast | 2,463 | 80,227 | 79,776 | 80,136 |

All citing IDs and directed pairs are unique and all indexed links are marked matched. Rebuilding ages and same-specialty, within-discipline and cross-discipline categories from endpoint metadata reproduced every paper outcome. The age denominator accepts target publication years from 1500 through the citing year. Mixing uses links with both target classifications, independently of age eligibility.

The main higher–lower contrast omits the middle-ranked economics specialty and 2023. Of 2,144 eligible articles, 2,142 contribute age and 2,140 contribute mixing. The overall and continuous analyses retain the middle specialty, giving 2,239 and 2,236 contributing articles respectively after removing 2023.

## Estimation checks

- Paper means receive equal weight within specialty-year, years receive equal weight within windows, and each discipline contributes one quarter of the higher–lower gap. Independent regressions with discipline indicators reproduce both continuous slopes. Their weighting depends on within-discipline exposure variation.
- Resampling papers with replacement within each eligible specialty-year at fixed cell size reproduced the 5,000-draw percentile intervals using seed 314159. These intervals condition on fixed specialties, exposure ranks and indexed lists. They omit uncertainty from adoption measurement, field selection and dependence across articles.
- Permuting specialty changes within disciplines over all 82,944 assignments reproduces the two-sided probabilities, including ties. Each of the 1,296 distinct higher–lower assignments appears 64 times. Exchangeability is an assumption. Exposure was observational.
- The earlier placebo gap is +1.53 years for age and −1.73 percentage points for cross-discipline mixing, compared with −1.15 years and +5.07 points in the main contrast. Earlier group differences, small specialty samples and a writing-based proxy limit causal interpretation.
