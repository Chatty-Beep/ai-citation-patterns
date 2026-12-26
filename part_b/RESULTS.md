# Part B results: do authors cite differently after they start using AI to write?

2026-12-26. Plan: `PLAN.md` (written before any outcome was computed). Numbers: `results.csv`, `trend_check.txt`.

## Short answer
- **Older papers do not come back.** After their first AI-flagged paper, authors cite *younger* work than comparison authors do: −0.63 years. But they were already moving that way before ChatGPT, so this **cannot be credited to AI**.
- **No detectable extra field mixing:** +0.9 points, not significant, and about the same "effect" appears in the fake 2021 test.

## Data
7,000 candidate authors gave 3,338 with enough papers. 326 were dropped because they were flagged before 2023. That leaves 1,826 adopters and 1,186 authors never flagged. References: 694,022 of 699,110 cited works found (99.3%).

## Planned estimates (95% intervals from resampling authors)
| Outcome | Effect after adoption | Placebo: fake adoption in 2021 |
|---|---:|---:|
| **Mean reference age (years)** | **−0.63 [−0.89, −0.37]**, Holm p < 0.001 | **−0.37 [−0.71, −0.05]**, p = 0.03: fails |
| **Outside own field (points)** | **+0.91 [−0.16, +1.91]**, Holm p = 0.09 | +1.11 [−0.24, +2.49] |
| 10+ years old (points) | −2.53 [−3.44, −1.55] | −0.86 [−2.03, +0.29] |
| Books (points) | +0.02 [−0.29, +0.31] | +0.08 [−0.33, +0.50] |
| Citation percentile of references | +0.59 [+0.20, +0.97] | +0.72 [+0.19, +1.30]: fails |

**Other planned checks.** Age stays between −0.56 and −0.88 years with field-by-year effects, the 2% cut, own-field effects, or first/last authors only. Cross-field stays between +0.1 and +0.9 points, never significant. The age gap is about the same size in 2023, 2024, 2025 and 2026 (−0.54, −0.66, −0.54, −0.66), so there is no step up from mid-2024, when AI search spread.

## Unplanned check: how much is earlier drift?
Added after seeing the placebo fail. Adopters get their own straight-line trend, fitted on untreated papers only.
| Outcome | Planned estimate | Allowing for adopters' own trend |
|---|---:|---:|
| Mean reference age (years) | −0.63 | −0.33 [−0.64, −0.02] |
| 10+ years old (points) | −2.53 | −1.27 [−2.48, 0.00] |
| Outside own field (points) | +0.91 | +0.13 [−1.29, +1.48] |

About half the age change is explained by earlier drift. The rest is borderline and depends on that drift having continued in a straight line. A small AI effect towards younger references is possible, not shown.

## Compared with the *Science* study
Kusumegi et al. (2025) report −0.38 years. Our planned estimate is larger and the trend-adjusted one similar. The failed placebo is a reason for caution about before/after estimates of this kind.

## Limits
- The detector sees AI *writing*, not AI *search*. It misses edited or light use, and some early "adopters" will be false alarms (about 1% per abstract, against 3.4% flagged in 2023).
- Authors with more papers are more likely to be flagged, and adoption is a choice.
- Cross-field changes below about 1.5 points would be missed.
- 2026 is incomplete in OpenAlex.

## Reproduce
`collect.py` (needs a key; cached), then `analyse.py prep`, `analyse.py run I 8` for I = 0–7, `analyse.py merge`, and `trend_check.py age|old|cross`. The split into stages was made on 26 December only for speed; method, seeds and draws are as planned.
