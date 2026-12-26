# Part B analysis plan: do authors cite differently after adopting AI?

Written 2026-12-25 **before collecting the panel or computing any before/after change**. Changes go under "Deviations".

## What the pilot settled (800 candidates, 380 usable; excluded from the main study)
- Spread between papers of one author: 3.9 years for reference age, 22.4 points for cross-field share.
- AI-writing detector: logistic score over 407 published style words (Kobak et al. list), adjusted for abstract length, trained on pilot authors only. At a cut giving 1% false alarms on 2018–21 abstracts it flags 10% (2024), 18% (2025) and 17% (2026).

## Panel
- 7,000 new candidates: first authors of random 2018–21 OpenAlex articles, so selection cannot depend on later AI use. Pilot authors excluded.
- English articles 2018–2026 with abstract and 5+ references, at most 25 authors. Keep authors with 3+ papers up to 2022, 3+ from 2023, and at most 90 in total.
- At most 2 random papers per author-year and 20 random references per paper (the detector still reads every abstract).

## Treatment
- Adopter: an author with a flagged abstract from 2023 on. Adoption year: the first such year. Control: never flagged from 2023 on.
- Authors flagged in 2018–22 are dropped (likely false alarms or a naturally similar style).
- This detects AI *writing*, not search.

## Outcomes
- **Primary:** mean reference age (years); share of references outside the paper's own field (points).
- Secondary: share of references 10+ years old; share that are books; mean citation percentile of references.

## Estimate
- Imputation difference-in-differences: author effects and research-domain-by-year effects fitted on untreated papers only (controls, and adopters before adoption). The effect is the mean gap between adopters' actual and predicted outcomes from the adoption year on, weighting authors equally.
- 95% intervals from resampling authors (1,000 draws). Holm correction over the two primaries.

## Checks
1. **Placebo:** same method on 2018–22 only, pretending adopters adopted in 2021. This must be near zero for a causal reading to be plausible.
2. Field-by-year in place of domain-by-year effects. 3. Looser cut (2% false alarms). 4. Effects of the paper's own field (topic change). 5. Only papers where the author is first or last. 6. By calendar year: an effect only from mid-2024 on would fit AI search better than AI writing.

## Expected precision
About 1,300 adopters would allow detection of roughly 0.3 years and 1.7 points. A smaller cross-field effect would be missed.

## Limits known in advance
Adoption is chosen, not assigned. Undetected users among controls bias effects towards zero. Authors with more papers are more likely to be flagged. 2026 is incomplete in OpenAlex.

## Collection note (2026-12-25, before any outcome was computed)
The daily allowance ran out after about 6,240 of 6,991 reference batches. Batches are in ID order, so the missing ones are not random. No analysis is run until collection is complete.
