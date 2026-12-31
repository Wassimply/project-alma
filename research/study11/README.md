# Study 11 · Which groundwater survey sites were drilled in Ethiopia?

31 December 2026 · [Read the study](https://wassimply.github.io/project-alma/study-11.html) · [Six-page paper](../../docs/study-11.pdf) · [Notebook 20](../../notebooks/20_study11_ethiopia.ipynb) · [Aggregate results](../../results/groundwater/study11/benchmark.json) · [Audit protocol](ETHIOPIA_PROTOCOL.md)

Ethiopia’s [GW4E archive](https://gw4e.acaciadata.com/) connects the work of geophysicists, survey teams and drillers. We asked which proposed sites crews actually drilled, and how closely a simple electrical ranking would have followed their choices. The answer helps design a fair comparison for communities with limited drilling budgets in MENA and Africa.

**What we verified.** Fourteen reports describe 14 distinct primary attempts between 2021 and 2023. Twelve document pumping, one describes no water to 408 m and one records an early stop at 45 m. Page 3 of the paper defines the evidence categories. The 14 sources are GW4E documents 163–176. These are selected archive records. They cannot establish programme-wide success, safe water, sustained flow or ALMA’s predictive accuracy.

## What reached the rig

The [main report](https://gw4e.acaciadata.com/media/cluster0/AW_077.2_AV_180856_MAIN_Report_Phase_2-01092020.pdf#page=58) and [field annex](https://gw4e.acaciadata.com/media/cluster0/AW_138.2_DB_180856_Annex_14_Drilling_site_marking_-280820_KG.pdf#page=4) yield 50 paired recommendations in 17 local lists. The annex introduction mentions 51. The tables differ on six ranks and 11 positions. Two top choices change and seven positions move beyond the stated local tolerance. Both documents predate the reported drilling. The signed instructions available to each crew remain unknown.

| Recorded position check within 50 m | Main only | Field only | Both | Either | Unlinked |
| --- | ---: | ---: | ---: | ---: | ---: |
| Completion record names WGS84 | 0 | 1 | 6 | 7 | 7 |
| Assume the same datum where omitted | 1 | 1 | 7 | 9 | 5 |

We compared two recorded positions per attempt in the same programme cluster. A position had to agree across those pages and match one option with no other attempt or option within 100 m. We used the programme’s UTM zone 37N where the zone was omitted. The two rows give the same counts at 25 and 100 m, and under the programme’s local radii. Agreement can reflect copied positions. We have no independent GPS fix for the rig or evidence of complete coverage of all attempts.

- Reports 165 and 169 align exactly with proposed points. The WGS84 table in 165 p. 9 refers to recommendations. The as-drilled datum remains unconfirmed in both reports. Under the common-grid assumption, the dry hole in 169 matches the main plan. Its field alternative is about 356 m away.
- Reports 167, 175 and 176 give inconsistent positions. Report 167 p. 8 says the first choice was drilled. Reversing the axes in 168 would match a first choice exactly. The closest option in 163 is over 2 km away. We retained the reported coordinates and held all five out. A nearest-only rule using the primary position and 100 m would keep eight per version, assuming a common grid.
- Report 167 pp. 5 and 10 also describe a productive predecessor lost after construction. A downhole log was reused for the replacement. Report 175 p. 9 lists an additional 104 m hole at a third-ranked position. Both are secondary evidence. Neither has a separate verified completion file in this set. Report 171’s other reference is already covered by 172. The replacement proposed in 170 is unverified.
- We used the measured summary depths in 163, 167 and 175 despite conflicting narrative or construction values. For 168 the narrative resolves displaced fields. Report 165 p. 22 supplies pumping evidence missing from the summary. Report 174 has a duplicated identifier in its filename. We used the internal identity and location. Report 169 has a conflicting table caption, but the well summary and dry narrative agree.
- For 166 and 170 we counted actual pumped water even though testing was compromised. We used no design rates as measurements. The 408 m hole is dry **at the attained depth**. The permitted final limit and a uniform pumping protocol, drawdown, intended use and temperature convention for conductivity are unverified. These files support no common sustained-flow or conductivity score.

## Which rankings anticipated the chosen option?

Each list below has three alternatives. A match means the first-ranked location was drilled. The crew may have followed the recommendation. A uniform choice has expected agreement of one third per list. The rows overlap.

| Common shortlists, documented datum unless marked | Lists | Main first | Field first | Lowest resistivity | Expected uniform matches |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exactly one linked option per list | 4 | 4 | 3 | — | 1.33 |
| Include the earlier of two attempts | 5 | 4 | 3 | — | 1.67 |
| Complete electrical inputs and one linked option | 3 | 3 | 2 | 1 | 1.00 |
| One link, assume common grid | 5 | 5 | 4 | — | 1.67 |
| Include earlier attempt, assume common grid | 6 | 5 | 4 | — | 2.00 |

Scoring each plan separately gives 4 of 4 for the main report and 4 of 5 for the annex on single-link lists. Assuming the same grid gives 6 of 6 and 5 of 6. Only the table compares identical options across versions. In the two-attempt list, the second choice was started on 17 November 2021 and the first on 21 January 2022. Two holes were contemplated (172 p. 5). One pumped water and the other stopped early. **No shortlist contains both a verified wet option and a verified dry alternative.**

### What the electrical measurements add

The [electrical extraction](electrical.py) uses a single tabulated layer resistivity for the deepest interval explicitly interpreted as likely aquifer, saturated or water bearing. We matched 25 of 50 candidates. Twenty-two lacked a unique qualifying table within 50 m. One station ID conflicted, one option combined soundings and one interval provided a range. Five shortlists had complete readings. The minimum matched the main first choice twice and earned 7.5 of 15 pairwise agreements including one tie at half credit. Exact coordinates alone retain four complete lists and two first-choice matches.

The electrical rule is exploratory. This is a modelled layer, distinct from the Ghana fracture-interval rule. Reading the same professional interpretation can create agreement. The ranking used only planning reports. We used no completion features, machine learning or paid model calls.

**Bounds on encounters.** Restrict known outcomes to the same candidate in both plans with a documented datum. On the three comparable lists the main first choices all had water. The electrical rule picked one of them and two unobserved alternatives. Its difference in encounters from the main plan ranges from **−2 to 0**. Across all five electrically complete lists the difference ranges from **−3 to +1**. A shared unknown cancels. Notebook 20 enumerates every possible binary assignment. These ranges express missing information at one choice per list. They are neither confidence intervals nor equal-budget results.

## Reproduce

The [original plan](PLAN.md), [design](DESIGN.md), [screening rules](SCREENING.md), [planning summary](../../results/groundwater/study11/feasibility.json) and [local audit protocol](ETHIOPIA_PROTOCOL.md) document the sequence of decisions. Git records the rules locally before report review. No external registration took place. Catalogue metadata and two rank conflicts were already known. Source-specific page choices, the local-tolerance analysis, the common-grid sensitivity, the electrical comparison and bounds are exploratory.

Run [Notebook 20](../../notebooks/20_study11_ethiopia.ipynb) from the public checkout to check published counts and bounds offline. To repeat the source analysis, obtain authorized copies from the [GW4E portal](https://gw4e.acaciadata.com/). Place planning documents 53, 131 and 139 and completion documents 163 through 176 in the ignored directory `data/cache/study11/verify/` under their numerical IDs, for example `53.pdf`. Run these commands with Python 3.12 from the repository root.

```sh
python3 -m pip install pypdf==7.4.2
python3 -m research.study11.drilling
python3 -m unittest discover -s test -p 'test_study11*.py'
```

The runner verifies [planning checksums](ethiopia.py) and [completion checksums](../../results/groundwater/study11/sources.json). It reconstructs both lists from the PDFs, checks the manually selected evidence pages against the indicated text, and compares all aggregate results with `benchmark.json`. Review all manual choices against the cited pages before adopting them. Keep source files and coordinates in the ignored cache. The code licence covers ALMA code. Check source terms before reuse of the third-party reports.

To rebuild the paper, install [rendering dependencies](../study10/requirements.txt), then run `python3 -m research.study11.paper`. Generate the preview with `pdftoppm -scale-to-x 580 -scale-to-y -1 -f 1 -l 1 -singlefile -jpeg -jpegopt quality=91 docs/study-11.pdf docs/cover-11`. Run `npm run build` to rebuild the site.

## The next independent comparison

All opened GW4E records are development evidence. We need a **separate campaign** with pre-drilling measurements and geology, signed choices, verified locations, costs and a complete register of attempts. Independent custody, depth rules, sufficient regional coverage and frozen predictions are prerequisites for the equal-budget comparison. No unobserved alternative is coded as dry. The [custodian package](HANDOFF.md) and [partner outline](PARTNERS.md) specify what a partner can contribute.

[Regional register](AFRICA.md) · [Global search](SEARCH.md) · [International leads](GLOBAL.md) · [Research review](REVIEW.md)
