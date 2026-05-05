# Performance Benchmark

Pipeline run: `manual__2026-05-05T07_10_21.146500+00_00`

| Query pattern | Execution time |
|---|---:|
| Raw-style detailed query | 274.16 ms |
| Pre-aggregated mart query | 6.52 ms |
| Query performance improvement | 97.62% |

The mart query is expected to be faster because dbt pre-aggregates corrected revenue at the reporting grain. The raw-style query repeatedly casts text fields, joins raw tables, filters invalid statuses, and aggregates detailed order rows.
