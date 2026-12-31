# Earlier wells and later drilling in South Africa

A terrain model trained on a small 2001 survey selected **six attempts with positive airlift rates in eight picks** from a 2010 campaign. The simple relief rule selected five. A uniform draw with the same town quotas would reach six or more about **51%** of the time. The evidence does not support field advancement.

[Study design and sources](south_africa.md) · [Detailed results](../../results/groundwater/study09/south_africa.json) · [Anonymous counts](../../results/groundwater/study09/south_africa_picks.csv)

## What the logs tell us

The [Mapumulo drilling report](https://www.dws.gov.za/ghreport/reports/2.2%281272%29.pdf#page=18) includes six earlier attempts. Four had numeric airlift rates or an explicit dry label. The other two reported seepage. For the separate question of encountering water, four had recorded strikes, one was dry and one was unresolved. These small training samples limit both models.

The [Bedford and Adelaide drilling table](https://www.dws.gov.za/ghreport/reports/2.2%282747%29.pdf#page=24) lists another 30 attempts. Three Bedford positions were more than ten kilometres from the town median. We excluded these from map comparisons without adjusting their coordinates.

| 2010 evaluation group | Attempts | Recorded strikes | Explicitly dry | Strike unresolved | Positive airlift |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bedford | 9 | 4 | 1 | 4 | 4 |
| Adelaide | 18 | 15 | 0 | 3 | 15 |
| Total | 27 | 19 | 1 | 7 | 19 |

The seven unresolved attempts had zero airlift and were backfilled. Other backfilled holes yielded water. The primary question of a documented strike by a predeclared depth remains open because the reports lack those limits for this comparison.

## Equal selections

Each method picked three attempts in Bedford and five in Adelaide. Outcomes below apply to these already drilled sites. Each outcome uses a separate fit. The two lists may differ.

| Method | Positive airlift | Confirmed strike | Unresolved strike |
| --- | ---: | ---: | ---: |
| Lower than surroundings | 5/8 | 5/8 | 2 |
| Logistic regression | 6/8 | 7/8 | 1 |
| Extra Trees | 7/8 | 7/8 | 1 |
| Seeded uniform selection | 7/8 | 7/8 | 1 |

The Extra Trees training sets contained fewer than twice the minimum leaf size, so the model returned identical scores. The common random tie order completely determined those selections. The logistic model's sole additional positive airlift came in Bedford. Taking only the first attempt per linked cluster, logistic regression and the relief rule tied at three positive rates in five picks.

As a **post hoc check**, a uniform sample without replacement has an expected 3 × 4/9 + 5 × 15/18 = 5.5 positive airlift rates. Combining the two exact town distributions gives a probability of 0.509804 of selecting at least six. This describes the actual candidate inventory and its high base rate.

## Adding earlier local records

Adelaide had six April attempts and enough earlier records to supply five independent examples, at least 44 days earlier and over 485 metres from the April candidates. For positive airlift, the logistic model without these examples selected two out of two. Adding the prior records gave one in two. Bedford lacked five eligible independent earlier examples. A two-pick comparison cannot establish that local calibration hurts performance.

## Limits and reproduction

The analysis uses one test campaign, modern terrain products, and indexed report tables. The team saw source rows before locking the method. The original PDF server returned HTTP 403 during acquisition. Verification against scanned originals remains necessary. For example, the Bedford final rates in the indexed table sum to 5.6 L/s while the report summary gives 5.7 L/s. The models use presence or absence of a positive rate, never this total. An airlift observation is a short measurement made during drilling and cannot establish reliable supply.

From the repository root run `python research/study09/south_africa.py --verify` for an offline check of all published comparisons. The private transcription and elevation tiles are needed for a full refit. The linked design describes the inputs and their provenance.
