# Measuring generative AI use in scientific search

Van Noorden & Perkel’s [2023 Nature survey](https://doi.org/10.1038/d41586-023-02980-0) separates use within scientific search engines from literature reviews and manuscript writing. The [questionnaire](https://www.nature.com/magazine-assets/d41586-023-02980-0/26089526), [methodology](https://www.nature.com/magazine-assets/d41586-023-02980-0/26089530) and [data](https://www.nature.com/magazine-assets/d41586-023-02980-0/26089528) are public supplements. This survey is independent of our citation records. Its date places it after the ChatGPT launch and before the 2024–25 outcomes. It cannot establish which articles were found through AI.

## Construction

Run `python build_exposure.py` with NumPy and openpyxl. The script reads the local supplement or retrieves it if absent, verifies SHA-256 and rebuilds three CSV files. The local survey workbook is for verification. Leave it out of public distributions unless reuse rights have been confirmed.

In nature.csv, each denominator n includes all active researchers selecting that field, including people who never used generative AI. The numerator counts respondents ticking the corresponding task. Unchecked items, including skips, do not contribute to the numerator. Ten people omitted the frequency item. Percentages range from 0 to 100. The following columns are numbered from one in the original workbook.

| Variable | Survey item | Column | Overall count out of 1,659 |
|---|---|---:|---:|
| search_pct | Use within scientific search engines | 59 | 233 |
| review_pct | Conduct literature reviews | 58 | 241 |
| either_pct | At least one of the preceding two | 58 or 59 | Each person counted once |
| writing_pct | Help writing research manuscripts | 50 | 280 |

Use search_pct as the primary exposure. This item can miss direct chatbot queries. Conversely a literature review can involve synthesis of already known work, so either_pct broadens the definition. Writing is a separate comparison measure that can correlate with search. The single subset includes researchers selecting only one field including the other option. The nondeveloper subset excludes those studying or developing AI directly. Both sensitivity estimates have small denominators.

## Field assignments

Join on numeric field_id. The survey wording appears in survey_field. These approximate assignments relate a researcher’s self-description to an article’s primary topic.

| OpenAlex ID | Citing field | Survey proxy |
|---:|---|---|
|11|Agricultural and Biological Sciences|Agriculture, veterinary or food science|
|12|Arts and Humanities|Humanities|
|13|Biochemistry, Genetics and Molecular Biology|Biological sciences|
|16|Chemistry|Chemical sciences|
|17|Computer Science|Computing or information sciences|
|19|Earth and Planetary Sciences|Earth sciences|
|20|Economics, Econometrics and Finance|Economics|
|22|Engineering|Engineering|
|23|Environmental Science|Environmental sciences and ecology|
|26|Mathematics|Mathematics|
|27|Medicine|Biomedical, clinical or health sciences|
|31|Physics and Astronomy|Physical sciences|
|32|Psychology|Psychology|
|33|Social Sciences|Social sciences|

Fields 14 (Business, Management and Accounting) and 25 (Materials Science) have no distinct counterparts. Keep them in descriptive analyses only. Biology overlaps 11 and 13. The survey’s health and physical sciences categories can extend beyond 27 and 31. The mapping of economics may underrepresent finance. These decisions are independent of the citation results.

## Reliability

The authors invited over 40,000 recent authors and also recruited newsletter readers. About 5% of invited authors responded and researchers interested in AI were disproportionately likely to participate. The 1,659 people retained are a self-selected group. The estimates describe relative use among respondents. They do not measure population prevalence, changes in adoption over time or causal effects. Even the lower group reports use.

The 14 categories overlap. Of the 1,659 people, 604 selected multiple fields including the other option and 17 selected none. The script resamples all 1,659 respondents with replacement 2,000 times, retaining each person’s fields together. Each row of bootstrap.csv contains one set of search percentages, with numeric field IDs as headers. search_uncertainty.csv reports percentile bounds and the fraction of draws in the top seven, breaking ties by smaller ID. Humanities ranks in the upper half in only 50.75% of draws, compared with 98.45% for Environmental Science. Sampling variability alone can move fields across the cutoff. This resampling omits survey selection, field assignment errors and uncertainty in citation outcomes.

## Alternative source considered

[Muscio & Shibayama](https://doi.org/10.1016/j.techsoc.2026.103536) survey Italian academics in autumn 2024 and combine ideation and execution in their discipline comparison. This measure includes computational uses beyond search. No rates from their chart enter the analysis.
