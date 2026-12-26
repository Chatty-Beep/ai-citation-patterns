# OpenAlex cache audit

**Complete** · 128/128 field-year pages and 594/594 listed reference batches present.

Structural errors (page sizes, field/year labels, nonempty lists, unique citing IDs, available manifest and metadata checks) — none detected.

## Sample integrity

- 12,800 citing records, 12,800 unique IDs, 716 missing DOIs and 0 repeated DOI occurrences beyond the first.
- 0 duplicate links within citing papers and 0 papers referencing their own work ID before subsampling.
- Independently replaying up to five draws per paper yielded 59,996 links to 59,328 distinct target IDs.
- 410 downloaded batches returned common IDs out of request order. Match by work ID. 0 requested IDs in downloaded batches lack a direct match in the available responses. 0 returned IDs fell outside their batch and 0 results repeated an ID. A missing ID alone cannot establish a merge. No redirects inferred.

The cache omits article type, so that server filter cannot be independently checked. Journal location is a separate property. DOI uniqueness cannot rule out distinct versions. Coverage here concerns OpenAlex links only. References absent from the index cannot be counted.

## Coverage diagnostics

All shares are percentages. Journal and median list size describe papers. The last four columns use all sampled links with downloaded batches as denominator. Dated includes future dates. Future is the share with publication year after the citing year. Classified requires a target primary field. Values are descriptive and link weighted.

| Group | Papers | Journal % | Median links | Draws checked | Matched % | Dated % | Future % | Classified % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 12800 | 97.5 | 28 | 59996 | 100.00 | 99.84 | 0.20 | 99.86 |
| 2018 | 1600 | 95.0 | 24 | 7420 | 100.00 | 99.78 | 0.27 | 99.91 |
| 2019 | 1600 | 96.5 | 26 | 7398 | 100.00 | 99.88 | 0.20 | 99.84 |
| 2020 | 1600 | 96.8 | 27 | 7472 | 100.00 | 99.81 | 0.17 | 99.88 |
| 2021 | 1600 | 97.9 | 28 | 7509 | 100.00 | 99.87 | 0.23 | 99.87 |
| 2022 | 1600 | 98.1 | 30 | 7526 | 100.00 | 99.85 | 0.31 | 99.83 |
| 2023 | 1600 | 98.1 | 30 | 7541 | 100.00 | 99.80 | 0.15 | 99.88 |
| 2024 | 1600 | 98.8 | 28.5 | 7541 | 100.00 | 99.91 | 0.21 | 99.84 |
| 2025 | 1600 | 98.6 | 30 | 7589 | 100.00 | 99.84 | 0.04 | 99.86 |
| Field 11 | 800 | 98.2 | 28 | 3809 | 100.00 | 99.82 | 0.08 | 99.89 |
| Field 12 | 800 | 94.9 | 7 | 3197 | 100.00 | 99.84 | 0.28 | 99.69 |
| Field 13 | 800 | 99.5 | 40 | 3920 | 100.00 | 100.00 | 0.00 | 99.97 |
| Field 14 | 800 | 95.5 | 12 | 3507 | 100.00 | 99.57 | 0.40 | 99.86 |
| Field 16 | 800 | 99.5 | 41.5 | 3962 | 100.00 | 100.00 | 0.03 | 99.97 |
| Field 17 | 800 | 96.5 | 25 | 3807 | 100.00 | 99.50 | 0.21 | 99.92 |
| Field 19 | 800 | 99.2 | 44 | 3906 | 100.00 | 99.97 | 0.03 | 99.85 |
| Field 20 | 800 | 96.1 | 18 | 3594 | 100.00 | 99.64 | 0.45 | 99.58 |
| Field 22 | 800 | 98.4 | 29.5 | 3848 | 100.00 | 99.71 | 0.00 | 99.87 |
| Field 23 | 800 | 98.4 | 41 | 3865 | 100.00 | 99.84 | 0.08 | 99.95 |
| Field 25 | 800 | 98.9 | 41 | 3956 | 100.00 | 100.00 | 0.05 | 99.92 |
| Field 26 | 800 | 97.9 | 22 | 3894 | 100.00 | 99.95 | 0.46 | 99.87 |
| Field 27 | 800 | 97.1 | 23 | 3797 | 100.00 | 100.00 | 0.21 | 99.87 |
| Field 31 | 800 | 99.0 | 39 | 3925 | 100.00 | 99.95 | 0.23 | 99.92 |
| Field 32 | 800 | 96.4 | 26 | 3679 | 100.00 | 99.84 | 0.16 | 99.86 |
| Field 33 | 800 | 94.0 | 10 | 3330 | 100.00 | 99.79 | 0.60 | 99.70 |
