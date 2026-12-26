# Part A analysis plan: what does AI literature search surface?

Written 2026-12-25, **before** any outcome was computed. Later changes go under "Deviations", with the reason.

## Data
- Asta Interaction Dataset (`allenai/asta-user-interactions`, Hugging Face, ODC-By, commit cc6aba06). Opt-in users, Feb–Aug 2025. Two tools: Paper Finder (PF, a ranked list) and SQA (a written report with citations).
- Human comparison: reference lists of the 2025 articles in our OpenAlex base sample (16 fields, about 100 each).
- Paper metadata for **both** sides from the Semantic Scholar API (year, citation count, fields), so database differences do not create the gap.

## Lists compared
1. PF shown: top 20 results of a query. 2. PF clicked. 3. SQA cited: papers in a report. 4. Human: a 2025 article's references.
- Keep lists with at least 5 papers with a known year. Randomly take at most 20 per list, seed 20261225.
- Random sample of threads; one query (the first) per thread.

## Outcomes
- **Primary 1, age:** 2025 minus publication year (0 to 525). Mean per list.
- **Primary 2, field spread:** share of a list's papers whose main field differs from the list's most common field, on exactly 5 random papers per list so list length cannot matter.
- Secondary: share at least 10 years old; log(1 + citations) compared within field and publication year.

## Comparisons
- A: SQA cited minus human. B: PF shown minus human. C: PF clicked minus shown, within the same query (what people choose from what they are offered).
- A and B are standardised to the same field mix, where a list's field is its most common field on both sides. Unadjusted figures are reported too.
- 95% intervals from resampling lists (2,000 draws). Two primary outcomes by two main comparisons gives 4 tests: Holm correction.

## What would count as what
- AI lists **older** than human lists: the tools could help bring older papers back. **Younger**: they push the other way.
- More field spread than human lists: consistent with the field-mixing idea.
- Clicked differing from shown means user choice, not only the tool, shapes exposure.

## Limits known in advance
One provider, volunteers, no pre-AI baseline. A search result is not a citation: queries can be narrower than a whole paper. Citation counts are as of today. Semantic Scholar lacks reference lists for some publishers.

## Sampling details (added after checking file structure, before any outcome)
- Repeated identical queries are reduced to one thread, so test or template queries do not dominate.
- 2,500 PF threads, 2,500 SQA threads, and 1,500 further PF threads with at least one click for comparison C. For C all clicked papers are kept, against the top 20 shown.
- Human side: every 2025 base-sample article with a DOI and a Semantic Scholar reference list.
