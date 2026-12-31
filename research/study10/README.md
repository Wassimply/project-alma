# Study 10 · Can electrical surveys help rank borehole flow?

[Interactive charts](https://wassimply.github.io/project-alma/study-10.html) · [Six-page paper](../../output/pdf/ALMA-Study-10.pdf) · [Executed notebook](../../notebooks/19_study10_benchmark.ipynb) · [Results](../../results/groundwater/study10/) · [Plan](PROTOCOL.md) · [Changes](CHANGES.md) · [Next test](FIELD.md)

**An electrical measurement is worth replicating.** In northern Ghana, ranking lower apparent resistivity in a locally identified fractured layer first gave 84.9% correct pair ordering across two districts. The fitted electrical model reached 84.4%. Astra saw the interpreted measurements as plots and reached 48.9%. No method here has demonstrated an ability to find water at previously untested sites.

## What we learned from three other projects

| Public work | What ALMA tested or carried into the design |
| --- | --- |
| [Analytics for a Better World and Amref](https://analyticsbetterworld.org/impact/using-spatial-data-to-improve-borehole-drilling-in-kenyas-drylands) · [project update](https://www.linkedin.com/posts/analytics-for-a-better-world_analyticsforabetterworld-impactacceleratorprogram-activity-7457428287556939776-2zhI) | Give each geographic area a fixed number of picks. Report unknown outcomes and ask for an independent expert ranking on the same candidates. Their proposed target is not an observed benchmark. |
| [envAIros AquaSight](https://www.envairos.com/aquasight) · [methodology post](https://www.linkedin.com/posts/envairos_as-we-near-the-launch-of-aquasight-were-activity-7426606296428253184-vdlW) | Keep the technical rule visible, measure the value of an AI reader separately, and record uncertainty, costs and field constraints in a [decision record](FIELD.md). |
| [RTI SPACEWATER](https://www.rtiexploration.com/spacewater-xyz-borehole-planning-w1.html) · [Ethiopia report, section 4.1](https://water.usgs.gov/international/final_approved_version-090414.pdf#page=21) | Evaluate upstream drainage, relief, faults and rock type. Declare a flow target before comparing picks. Neither an isolated case nor an entire regional inventory gives a product success rate. See the [Turkana review](https://water.igad.int/resources/IGRAC%20review%20of%20the%20RTI%20Turkana%20Report-kenya.pdf). |

We did not run any vendor's software or receive their private data. This work follows [Study 09](../study09/README.md). Protocol [4faf014](https://github.com/Wassimply/project-alma/commit/4faf0142a3c9767d51272d4bb48a355ec98f2e4e) precedes the new scores in the repository history. The sources and some outcomes were already known to the analyst. The protocol and results went public together.

## 1 · Flow among existing producers

[Acheampong’s 2017 KNUST thesis](https://ir.knust.edu.gh/server/api/core/bitstreams/2cfbf71f-e0fe-43bb-8899-65123fc22b14/content) had already studied this relationship and compared districts. The new comparison puts its physical rule, maps, fixed regressions and an outcome-blinded model reader on one shortlist task. We used reported airlift rates, which measure initial flow.

| Method | Garu Tempane · 30 | Bawku West · 16 | Equal district mean | At least 60 L/min in 12 picks |
| --- | ---: | ---: | ---: | ---: |
| Lower layer-3 apparent resistivity | 84.5% | 85.3% | 84.9% | 12 |
| Electrical regression | 83.4% | 85.3% | 84.4% | 12 |
| Map and electrical regression | 76.5% | 80.7% | 78.6% | 12 |
| Electrical regression and Astra ranks | 67.9% | 74.4% | 71.1% | 10 |
| Astra on electrical plots | 44.4% | 53.4% | 48.9% | 7 |
| Astra on plots with terrain context | 46.0% | 50.4% | 48.2% | 6 |
| Terrain and drainage | 44.3% | 40.3% | 42.3% | 4 |
| Map with shuffled electrical inputs | 34.1% | 28.6% | 31.3% | 3 |

* **Choice and sample.** Each learned model was fitted on the other district. We gave tied prediction scores half credit and omitted pairs with equal flow. The 422 and 119 eligible comparisons share wells. Each district receives equal weight. Shortlists use the top eight and four places respectively, resolving ties by source order. The physical rule's 12 hits are invariant to boundary ties. Out of 46 candidates, 25 met 60 L/min. Random selection would average 6.52 hits. The electrical rule selected 9 at 120 L/min. The lower 1 m³/h requirement was met by 43 of 46 candidates.
* **Two primary comparisons.** Adding electrical measurements to the map raised pair ordering by 36.3 percentage points (site interval +24.0 to +48.8). Adding the AI reader's ranks to electrical regression reduced it by 13.2 points (−22.8 to −4.8). The difference between numerical electrical regression and the simple electrical rule was −0.5 points (−5.3 to +4.9). Local five-kilometre holdouts gave 79.8% for electrical regression and 72.4% for the combined model.
* **Source integrity.** We compared appendices E and F with A and B. One community was unmatched, one had conflicting rates and one had a location well outside the district cluster. Using all 49 electrical rows gave the simple rule 83.8%. Removing two primary rows sharing one peg ID gave 84.6%. All 33 layer-3 resistivities in Garu’s E table also occur in D, which uses drill logs to interpret layers. This could reflect shared measurements. It prevents a claim of independent pre-drilling interpretation. The Bawku table describes electrical plots alone. Both districts come from the same thesis.
* **Reader.** GPT-6.3 Astra received anonymous, newly drawn two-layer summaries of minimum apparent resistivity and thickness. We added four landscape descriptors in a second condition. No coordinates, raw audio, raw resistivity curves, examples or outcome labels entered the requests. The two conditions produced 92 scores from 91 unique calls because two sites had identical plot-only inputs. All were readable. Recorded usage totals 46,662 input and 4,225 output tokens. Public receipts include model, digest, response, usage and timing. Identical request bytes are verified locally. Neither these receipts nor withholding labels can exclude model exposure to published material. These runs test this specific prompt and representation.
* **Uncertainty.** The 95% resampling range for the physical rule is 79.3–89.5%, conditional on these two districts and fixed predictions. In 5,000 within-district permutations, none equalled the observed ordering (one-sided add-one p ≈ 0.0002). The rule was already identified on this source. Treat this as a descriptive check. No interval accounts for choosing the source, geological transfer, interpretation bias or repeated fitting. The scrambled row uses one fixed shuffle as a diagnostic.

**Economic interpretation.** In these selected records the rule added eight qualifying picks versus the map across 46 candidates. Under equal follow-up cost, the implied maximum survey price per candidate would be 8/46 of the net value of one extra qualifying well. This illustration lacks real costs, failed attempts and an expert comparator. The AI hybrid added no hits over numerical electrical regression.

## 2 · Selection in Turkana

The [Rural Focus inventory](https://ihp-wins.unesco.org/en/dataset/boreholes-kenya-rural-focus) repeats Study 08 source material. Of 1,414 records, 465 had unique locations and positive recorded depth. The strict set was entirely in Turkana. We found 260 with positive reported yield, 40 dry-status records without positive water indicators and 165 unresolved. Only four explicitly say dry hole. An operational code cannot establish an initial drilling outcome.

* The 22 qualifying grid cells contained 246 positives in 285 resolved records. Terrain selected 72 of 81, expanded maps 68, and position alone 69. The change was −4.9 hits per 100 slots (whole-cell interval −12.5 to 0). The expanded model included general lithology, distance to mapped active faults, long-term rainfall and upstream drainage. Removing each in turn produced 67, 66, 68 and 69 hits respectively. This inventory provides no basis for paying extra for these layers.
* We held out whole cells, enforced a two-kilometre minimum gap and kept unknowns in a second selection. Across 123 slots, shared unknowns cancel. Other unknown outcomes could give the expanded map anything from 25 fewer hits to 22 more. With only explicit dry holes as negatives, both models selected 67 of 67.
* The planned county split was unavailable. Marsabit had zero records with positive depth. In the [separate sensitivity analysis](CHANGES.md), removing that condition in both counties left the expanded model behind terrain in both transfer directions. See [the full result](../../results/groundwater/study10/kenya.json).

## 3 · Returning to an existing water source

| Next campaign | Distinct sites | Follow-ups | Median of other sites, MAE | Same site last time, MAE | Mean error saved, 95% site interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lodwar, Kenya | 55 | 55 | 844 | 209 | 634 (285 to 1,047) |
| Lodwar excluding depth conflicts | 51 | 51 | 888 | 209 | 679 (310 to 1,115) |
| Mosul, Iraq | 8 | 24 | 590 | 351 | 239 (−47 to 597) |

All figures are conductivity in µS/cm, rounded after subtraction. Both methods use only the preceding campaign. Resampling keeps the three Mosul transitions together for each well. The Lodwar check removes four disagreements in reported depth. Only 3 of 26 Lodwar soundings were within 100 m of a recorded water sample. We cannot confirm that any pair sampled the same subsurface interval. See the [audit](../../results/groundwater/study10/monitoring.json). These are repeat-monitoring results. Conductivity alone cannot establish drinking-water safety.

## Reproduce the results

Use Python 3.12 and Node 24 from the repository root. The [notebook](../../notebooks/19_study10_benchmark.ipynb) recomputes headline statistics from aggregates. To check the release offline, run the following.

```sh
python3 -m unittest discover -s test -p 'test_study10.py'
node research/study10/astra.mjs profile --verify
node research/study10/astra.mjs landscape --verify
```

For the full data rebuild, install the pinned packages in an isolated environment. The fetch downloads public files into ignored storage. The checks reject changed sources. The chart digests require matching rendering libraries and fonts. The included responses mean there is no need for a key or another paid call.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r research/study10/requirements.txt
.venv/bin/python -m research.study10.common --fetch
.venv/bin/python -m research.study10.ghana --prepare
node research/study10/astra.mjs profile --verify --audit
node research/study10/astra.mjs landscape --verify --audit
.venv/bin/python -m research.study10.score
.venv/bin/python -m research.study10.kenya
.venv/bin/python -m research.study10.monitoring
.venv/bin/python -m research.study10.audit
.venv/bin/python research/study10/notebook.py
.venv/bin/python research/study10/paper.py
.venv/bin/python -m unittest discover -s test -p 'test_study10.py'
npm run build
npm test
```

### Data credits and versioning

* Albert Acheampong, KNUST (2017), [Borehole yield estimation from electrical resistivity measurements](https://ir.knust.edu.gh/server/api/core/bitstreams/2cfbf71f-e0fe-43bb-8899-65123fc22b14/content), especially pp. 53–54 and 66–68. [Extraction and crosswalk](ghana.py) · [Source checksums](sources.json).
* Rural Focus Limited, [Kenya boreholes](https://ihp-wins.unesco.org/en/dataset/boreholes-kenya-rural-focus) and [Study 08 source manifest](../fieldbench/kenya_sources.json). UNESCO IHP-WINS [Horn of Africa map](https://ihp-wins.unesco.org/en/dataset/harmonized-hydrogeological-map-of-the-hoa-1-5-000-000), general Kenyan geology field only. Fifteen unmatched map cells use an explicit unknown class. Rasterization does not increase geological resolution.
* [Mapzen elevation tiles](https://registry.opendata.aws/terrain-tiles/) and HydroSHEDS v1, African upstream cell counts at 15 arcseconds. [Lehner, Verdin and Jarvis (2008)](https://www.hydrosheds.org/products/hydrosheds). [CHIRPS v2](https://www.chc.ucsb.edu/data/chirps), monthly African grids 2014–23, [file manifest](../study09/malawi_sources.json). [GEM Global Active Faults](https://github.com/GEMScienceTools/gem-global-active-faults), CC BY-SA 4.0, used to calculate distances. Active fault proximity cannot identify whether a local fracture transmits water.
* Tanui, Olago, Ouma and Kuria, Oxford, CC BY-SA 4.0. [Lodwar water chemistry](https://doi.org/10.5287/ora-dpbmr2yyr) and [electrical soundings](https://doi.org/10.5287/ora-zbpp6env0). Our transformations link repeated visits and summarize spatial distances. [Mosul](https://doi.org/10.3390/su18020603), tables 2–5, seasonal means for 2022–23.
* [Turkana County Batch 2 specifications](https://tenders.go.ke/storage/Documents/1794918447922-drilling-development-and-test-pumping-of-production-boreholes-batch-2-sites-in-turkana.pdf#page=176). The schedule has 25 proposed holes, including two using the same map reference. No outcomes were scored.

Source data retain their respective terms. No raw maps, copied source tables, private site records or original documents are distributed here. Any adaptations covered by [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) retain that license.
