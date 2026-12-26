# Have AI tools changed what scientists cite?

Two ideas, tested on open citation data from before and after ChatGPT (November 2022):

1. **Older papers come back.** AI search may surface old work as readily as new, so references should get older.
2. **Fields mix more.** AI may surface work from other fields, so more citations should cross field boundaries.

**Answer: neither is supported.** References are getting younger, not older. Cross-field citing has followed its earlier trend. Nothing here is a causal estimate.

## Results

| Test | Older papers come back? | Fields mix more? |
|---|---|---|
| **16 fields, 2018–25** (12,800 papers) | No. Mean reference age fell from 12.2 to 10.9 years, on its earlier trend | No break from trend (+0.06 points, p = 0.96) |
| **High- vs low-AI fields** | No detectable difference | No detectable difference |
| **Do old papers regain citations?** (2,500 cited papers) | No (+0.02 log points in 2024–25, SE 0.03) | n/a |
| **What AI search shows** (about 4,700 searches, 2025) | Papers 2.5–3.5 years *younger* than in 2025 reference lists | 6–9 points *fewer* from outside the main field |
| **Same authors before and after AI-style writing** (1,826 adopters, 1,186 others) | 0.63 years *younger* (95% CI 0.37 to 0.89), but the placebo fails | +0.9 points (CI −0.2 to +1.9), not significant |

**Why the author result is not credited to AI.** Pretending adoption happened in 2021, before ChatGPT, still gives −0.37 years (p = 0.03). These authors were already moving towards newer work. Allowing for that drift, a check added after seeing the placebo fail, leaves −0.33 years (CI −0.64 to −0.02).

![Reference age and cross-field share by year, by AI exposure](field_analysis/event_study.png)

## Methods
- **Field and subfield comparison:** AI exposure measured two ways, by search use (Nature survey) and by AI-style writing in abstracts.
- **AI search audit:** public Asta search logs compared with field-matched reference lists.
- **Author panel:** 7,000 candidates chosen on 2018–21 papers only. AI writing is detected by a logistic model over published style words, with a cut giving 1% false positives on pre-ChatGPT abstracts. Effects use imputation difference-in-differences with author and domain-by-year effects, and author-level bootstrap intervals.
- The plans for the search audit and author panel were written before their outcomes were computed: [part_a/PLAN.md](part_a/PLAN.md), [part_b/PLAN.md](part_b/PLAN.md).

## Limits
- Small effects could be missed: about 1.1 years and 3.7 points at field level, and about 1.5 points for cross-field citing in the author panel.
- The author panel detects AI *writing*, not AI *search*. Authors choose whether to use AI.
- The search audit has no ordinary search engine to compare with, and one query is narrower than one paper.
- Fields and links are as recorded in OpenAlex, and 2026 is incomplete.

## Contents
| Folder | What it holds |
|---|---|
| `adoption/` | AI-style writing by field and subfield |
| `field_study/` | Data collection, field comparison and a [closer study of 15 specialties](field_study/report.pdf) (uses a subset of the same papers) |
| `field_analysis/` | Trend, subfield and old-paper tests |
| `part_a/` | AI search audit: [results](part_a/RESULTS.md) |
| `part_b/` | Author panel: [results](part_b/RESULTS.md) |

## Data
This repository holds code and summary results. Raw downloads are left out for size. Author-level files are left out so that no individual is labelled as an AI user. To rebuild, run the collection script in each folder. `part_b/` needs a free [OpenAlex](https://openalex.org) key in `part_b/openalex_key.txt` (ignored by git) and `excess_words.csv` from [llm-excess-vocab](https://github.com/berenslab/llm-excess-vocab). `adoption/compare_measures.py` and `field_study/analyse.py` also need the third-party Arcila replication archive.

Sources: OpenAlex; Semantic Scholar; [Asta user interactions](https://huggingface.co/datasets/allenai/asta-user-interactions) (Allen Institute for AI, ODC-By); Nature 2023 survey of researchers on AI; style words from Kobak et al.
