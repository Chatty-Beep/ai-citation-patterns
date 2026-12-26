# Part A results: what AI literature search surfaces

2026-12-25. Plan: `PLAN.md` (written before outcomes). Numbers: `results.csv`. Later checks: `robustness.txt`.

**Finding:** in this tool, AI search surfaces *younger* papers from a *narrower* range of fields than the reference lists of 2025 articles. Both run against the project's two ideas.

| Compared with 2025 reference lists, same field mix | Written reports (SQA, 2,376 lists) | Ranked results (PF, 2,346 lists) |
|---|---|---|
| Mean age of papers, years | −2.5 [−3.0, −2.0] | −3.5 [−4.1, −2.9] |
| Papers outside the list's main field, points | −6.3 [−8.5, −4.1] | −8.8 [−11.3, −6.3] |
| Papers 10+ years old, points | −10.2 [−12.7, −8.0] | −16.0 [−18.8, −13.4] |

The first two rows were the primary outcomes: all four p < 0.001 after Holm correction. The field-matched comparison covers 82–86% of AI lists. There are 651 human lists.

**What people click (1,497 searches):** within the same results, clicked papers were 0.6 years younger than those shown (−0.83 to −0.33) and more cited for their field and year (+0.27 log points, 0.20 to 0.33, 1,351 searches).

## Checks added after seeing the results (exploratory)
- **Publication delay:** dating human lists a year earlier shrinks the age gaps to −1.5 and −2.5 years; both intervals still exclude zero.
- **Only papers from 2022 or before:** −2.6 and −3.4 years.
- **Dropping queries that ask for dates or recent work:** −2.4 and −3.5 years.
- **Missing reference lists:** Semantic Scholar had usable lists for only 651 of 1,509 human articles. In OpenAlex data, those 651 have about the same reference age as the rest within fields (−0.04 vs +0.03).
- The field-spread gap stays between −4.2 and −8.2 points in all of these.

## Not usable
The planned popularity comparison (−0.92 and −0.81 log citations) is biased by construction: every paper in a human reference list has at least one citation, while 7–9% of AI-surfaced papers have none. We draw no conclusion from it.

## What this does not show
- **Not a comparison with ordinary search.** Google Scholar might surface equally young papers. We compare search results with finished reference lists.
- **A query is narrower than a paper.** That alone could explain much of the field-spread gap.
- **Exposure, not citing.** We do not know whether anyone cited these papers.
- One provider, users who opted in, February–August 2025.
