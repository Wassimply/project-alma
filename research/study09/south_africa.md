# Study 09A • South African drilling pilot

## Locked exploratory design

The source audit exposed the historical outcomes. This design was written before computing scores. It is a rehearsal of chronological comparisons, with two reports and one test campaign. No statistical advancement or economic claim follows. Previously viewed outcomes rule out independent confirmation.

Use all six Mapumulo holes (March 2001) for development. Train only on measured outcomes. Score all geolocated Bedford and Adelaide attempts (February–April 2010) with no local examples. Take the top quarter per town, rounding up. Require at least four candidate attempts. Break ties with a common seeded permutation of the original order (seed 902010). Keep linked retries together across time partitions. The unit of selection here is a drilling attempt, not an independent geological site. Also report a sensitivity test taking the first attempt per traverse or retry cluster.

Undocumented target depths prevent a planned-depth test. Evaluate two different retrospective questions.

1. Was the final airlift rate positive? A numeric zero counts as negative for this proxy only. Mapumulo's explicit dry hole has zero. Its two seepage descriptions lack numeric rates so they are missing for this outcome.
2. Was a water strike documented by the depth reached? A nonempty strike interval counts as yes, an explicit dry finding as no. Otherwise leave unresolved. Do not read backfill as a failure. A strike does not imply a sustainable yield.

Sample Mapzen Skadi elevation and five relief descriptors at each of four radii (4, 15, 50, 150 arcseconds), following Study 08. Use the same 21 predictors for standardized logistic regression (C=1) and Extra Trees (192 estimators, leaf size 3, 80% features). Compare with a fixed rule choosing sites lower than their surroundings at 15 arcseconds and a seeded random shortlist. Report all methods. The small training set may give constant model scores. Terrain products postdate the campaign, so even the chronological results are retrospective.

Repeat on April 2010 attempts only. For each town use five distinct earlier records strictly before April 1, newest first with ties broken by source order. Link shared traverses and attempts within 200 m transitively. Exclude whole groups linked to April queries, then choose the newest example per remaining group. If fewer than five known earlier outcomes remain, skip the local comparison for that endpoint. Retrain with the five added examples and compare with proximity-weighted local rates on the same April candidates. Each label is assumed available after its drilling day. No same-day leakage is permitted.

## Data and reproduction

- [DWS-hosted SRK report, Bedford and Adelaide, Table 4-3](https://www.dws.gov.za/ghreport/reports/2.2%282747%29.pdf#page=24). Use the table's original order, Bedford first (12), then Adelaide (18). Apply southern latitudes. The last Adelaide row includes a duplicated depth in the indexed text. Section 4's yield discussion confirms the strike. Exclude points over 10 km from the median of the reported town. Do not infer replacement coordinates.
- [DWS-hosted Mapumulo Rapid Delivery, Table 1 and Appendix B](https://www.dws.gov.za/ghreport/reports/2.2%281272%29.pdf#page=18). Keep the six holes in Table 1 order. Join the coordinates from the construction logs and use the last reported drilling day. Convert degrees, minutes and seconds to decimal degrees, rounded to 8 decimal places.
- [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) with [component credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Input addresses and checksums are in the program.

The DWS origin returned HTTP 403. The extraction used tables from publicly indexed report text. Recheck against original scans before using for decisions. Hash the normalized transcription and the two raw terrain files, not the inaccessible PDF bytes. Source licences for redistribution are unresolved. Keep tables, names, positions and crosswalks in the ignored cache. Neither PDF is republished.

For a full local rerun, place the transcribed table in data/cache/study09/south_africa/drilling.tsv as UTF-8 tab-separated data with LF endings. In order the headings are town, source_key, date, lat, lon, depth, strike, airlift_lps, explicit_dry, group. Use printed IDs and depth, ISO dates, signed coordinates, 1/0 for strike presence and explicit dry comments, and empty fields for missing numeric readings. Keep final airlift rate text including trailing zeros. Use lowercase Bed/Ad traverse codes and the original geological descriptor otherwise. For Mapumulo group by place name. Download the two referenced Skadi tiles to the same directory. Run the script from the repository root with Python 3.12. It rejects source hash changes. The anonymized selection table enables offline verification of all published counts without the private source rows.
