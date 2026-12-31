# Study 09 · Which sites should a water survey team prioritize?

[Six-page working paper](../../output/pdf/ALMA-Study-09.pdf) · [Report notebook](../../notebooks/18_study09_report.ipynb) · [Results](../../results/groundwater/study09/) · [Studies 01–08 and source review](EVIDENCE.md)

**The strongest practical lead came from existing wells in Tunisia.** In the Oussja plain, the 16 deepest wells included 12 that met a conductivity screen, two that exceeded it and two without a reading. A trained model could at best equal that inexpensive rule. This is a reason to test how well depth and elevation prioritize sampling in other coastal basins.

**For new groundwater sources, the central question remains open.** We found some surveys with electrical profiles and drilling records, and another with vibration and electrical readings. None joined all three inputs, including maps, to verified preplanned drilling outcomes across enough independent surveys. The seven-country study established useful comparisons and the limits of the current evidence. No method qualified for field validation.

## Results by decision

| Decision and evidence | What happened | What could change the conclusion |
| --- | --- | --- |
| [Prioritize samples in Tunisia and Iraq](quality.md) | In 63 Oussja wells, the deepest 16 and highest 16 each gave 12 confirmed passes at ≤3,000 µS/cm. Random selection averaged 5.33–7.37 passes depending on the eight missing readings. Across three other Tunisian inventories, a depth percentile model selected 4 of 22 at ≤2,000 mg/L reported total dissolved solids. Shallowest first selected 5. | Independent chemistry and prior depth records from new basins. Temperature correction and direct measurement of dissolved solids were uncertain. Conductivity alone cannot establish drinking safety. |
| [Encounter water in Tanzania](tanzania.md) | We linked 16 of 30 attempts to earlier soundings. Nine had confirmed water, three were explicitly dry and four were unresolved. In the three eligible groups, adding electrical measurements to terrain gained **zero** expected encounters under every assignment of the unknowns. | All dry attempts came from one region. More regions with both outcomes, planned drilling limits and dated measurements would permit a stronger test. |
| [Observe flow during drilling in South Africa](south_africa_results.md) | On 27 located attempts, logistic regression selected 6 positive airlift results in 8 picks, versus 5 for terrain relief. A random draw with the same town quotas would reach at least 6 about 51% of the time. | The original server denied PDF access. The indexed tables need verification against scans. A brief airlift rate cannot establish sustained supply. |
| [Prioritize further development in Malawi](#malawi) | Logistic regression selected 6 favorable judgments in 8 picks. Astra selected 2 without examples and 4 with five local examples. A uniform draw averaged 3.94. | Filled strike, yield and chemistry fields. The available outcome records staff judgment about further use. |
| [Rank reported flow in Côte d’Ivoire](#bagoué) | The product of electrical anomaly width and magnitude, logistic regression, trees and the hybrid each selected 21 of 21 above 1 m³/h. Astra alone selected 20. | Fresh, independently dated profiles with unmasked locations. This previously examined archive cannot establish geographic transfer. |
| [Predict one instrument from another in Madagascar](jangany_results.md) | At 35 stations on five lines, mean absolute error on log resistivity fell **7.58%** with a hybrid, **7.36%** with Astra’s plot peak, **1.74%** with the prespecified 600 s curve and **0.74%** with the audio peak, all relative to the training median. | Removing one survey line reversed the hybrid gain. The electrical estimate could reflect shared geology. Test another campaign with independent water outcomes. |

The three Tunisian dissolved-solids surveys, Oussja conductivity survey and Iraqi comparisons use separate outcomes. All 16 Erbil records passed the conductivity threshold. Four rounds at Mosul cover the same eight wells. Pooling the two measurements, counting repeat samples as new wells or pooling all seven countries into a single accuracy figure would obscure what each test measured.

## How the study was run

[Approved design](DESIGN.md) · [Analysis specification](PROTOCOL.md) · [Decision calculations](evaluation.py) · [Blank field forms](field/README.md)

**09A** evaluated regional predictors. **09B** sought a matched comparison of maps, electricity and three-axis ground vibration. Each separates discovery from quality and compares transfer without local outcomes with calibration on five earlier examples where available. The feasibility review in [notebook 13](../../notebooks/13_sources_and_cohorts.ipynb) explains why **0 of 8** primary comparisons qualified for confirmation. The smaller tests above are exploratory. The team saw published outcomes during source review. No external registration or independent prospective validation took place.

For a group of four or more candidates, take the highest-scoring quarter rounded up. Compare methods with identical quotas. Use the same outcome for a shared unknown in both lists. The exported Malawi and Bagoué ranks preserve the original tie order within tied sets. The quality and Tanzania analyses average over tied choices. Ranges over missing outcomes or ties describe possible counts. They do not quantify sampling uncertainty.

Independent surveys are the units for the planned reliability test. Even a consistent gain must justify its cost. The [power calculations](../../results/groundwater/study09/power.json) assume independent strict wins and a one-sided exact test. If eight comparisons are registered, eight unanimous wins are the mathematical minimum. At a true 80% win probability, the first design reaching 80% power uses 31 independent surveys. Linked sites cannot replace independent surveys. [Notebook 17](../../notebooks/17_validation_and_cost.ipynb) examines break-even costs in units of a follow-up visit. Actual field prices were unavailable.

**Other sources.** The [Benin dry](https://doi.pangaea.de/10.1594/PANGAEA.816556) and [rainy season catalogues](https://doi.pangaea.de/10.1594/PANGAEA.816559) did not establish a depth and independently measured dissolved-solids cohort. Sfax reported formation depth. Mali’s underlying village records require separate authorization. We kept these leads outside the comparisons and left the reserved Australian outcomes untouched.

## Malawi

The [openwashdata drilling archive](https://doi.org/10.5281/zenodo.17543305) ([CSV source](https://github.com/openwashdata/drillingdata), CC BY 4.0) lists 152 attempts. The inspected water-strike, discharge, conductivity and TDS fields were empty. Suitability for further development or pump installation had 87 yes, 61 no and four missing. We excluded one missing date, 25 earlier than 2020 and two outside the latitude boundary. Keeping the earliest attempt in each connected group within 100 m reduced 124 records to 103 groups.

We trained numerical models on 27 central and eastern records through 2021. The calibrated run added five earlier southern examples at least 1 km from every target. The evaluation used 30 later southern sites, 15 judged suitable. We selected 3 of 11 in 2022, 2 of 7 in 2023 and 3 of 12 in 2024. Other records remained outside that comparison. Test outcomes never became local examples.

| Method | No southern examples, out of 8 | Five southern examples, out of 8 |
| --- | ---: | ---: |
| Relative relief rule | 3 | 3 |
| Trees with terrain | 4 | 2 |
| Trees with terrain and rainfall | 4 | 3 |
| Trees with terrain and imagery | 2 | 2 |
| Trees with all features | 2 | 2 |
| Logistic regression with all features | 6 | 5 |
| GPT-6.3 Astra | 2 | 4 |
| Equal average of trees and Astra | 2 | 3 |

The preselected all-feature tree model trailed the relief rule. Astra’s two additional favorable selections came entirely from 2024. Its possible counts under different tie orders were 2–4 without examples and 3–5 with examples. Unlike the trained models, Astra received only the zero or five example labels. The [post hoc diagnostics](../../results/groundwater/study09/diagnostics.json) give a 9.5% chance of six or more favorable judgments from a uniform draw with the same annual quotas, before considering multiple models. In the reverse regional check logistic regression selected 5 of 6 against 5.22 expected at random.

We used [Mapzen terrain tiles](https://registry.opendata.aws/terrain-tiles/) ([attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)), elevation and relief at roughly 450 and 1,500 m, and modified Copernicus [Sentinel-2 L2A data](https://registry.opendata.aws/sentinel-2-l2a-cogs/) from February and August 2019. We retained the clearest eligible window for each season and calculated vegetation and moisture indices where at least 25 of 49 pixels passed. Both seasons were available at 29 of 30 targets. The [12 scenes](scenes09.json) are fixed. These are retrospective products. We could not verify the historical availability of all processed imagery, terrain or a local geology layer. We omitted geology.

The [input manifest](malawi_sources.json) includes 120 monthly [CHIRPS v2](https://www.chc.ucsb.edu/data/chirps) rainfall grids for 2014–23. We used the preceding December, October–December, previous calendar year and annual departure from the prior five years at each January cutoff. These approximate the requested seasonal windows. No rainfall from the target year was used.

## Bagoué

We reused the [Kouadio et al. archive](https://zenodo.org/records/5571534) (CC BY 4.0) from Study 08. Of 431 records, 82 belonged to the held-out volcano-sedimentary schist group. Of those, 61 reported flow above 1 m³/h. We trained on 272 records from other rock classes after excluding shared coordinate tokens and identical predictor pairs across the split. Astra received only interpreted anomaly width and magnitude, with no labeled examples. The 21-pick uniform expectation was 15.62. Depending on ties, Astra alone could select 19–21. Historic discharges, masked geography and uncertain interpretation dates restrict this to an instrument-reading diagnostic.

## Astra inputs and cost

We made **139 new GPT-6.3 Astra requests**. All returned usable scores. The [Malawi receipt](../../results/groundwater/study09/astra_malawi.json) covers 60 anonymized numerical cards with satellite index plots. The [Bagoué receipt](../../results/groundwater/study09/astra_electrical.json) covers 79 distinct numerical inputs for 82 predictions. Three identical inputs reused scores. No coordinates, original rows or target labels were sent. Madagascar reused verified Study 08 readings of frequency plots and accelerated waveforms. No new audio was submitted.

The run used 53,440 input and 4,944 output tokens. At the [pricing used for this run](https://developers.openai.com/api/docs/pricing) of US$8 and US$40 per million respectively, estimated usage was **US$0.62528**. This is a token estimate. Field costs and actual billing adjustments are separate.

## Reproduce the results

| Notebook | Purpose |
| --- | --- |
| [13 · Sources](../../notebooks/13_sources_and_cohorts.ipynb) | Follow inclusions, matches and exclusions |
| [14 · Design](../../notebooks/14_study09_design.ipynb) | Audit splits, outcomes and power |
| [15 · Regional results](../../notebooks/15_regional_benchmark.ipynb) | Compare shortlists on the same candidates |
| [16 · Sensors and Astra](../../notebooks/16_multimodal_astra.ipynb) | Verify input types, archived calls and measurement agreement |
| [17 · Validation and cost](../../notebooks/17_validation_and_cost.ipynb) | Vary assumptions about missing results, ties and prices |
| [18 · Report](../../notebooks/18_study09_report.ipynb) | Rebuild the findings and review the decision |

Run from the project or extracted package root. Use Python 3.12 and Node.js (tested with 26.7.0). Install [the pinned dependencies](requirements.txt) once in a fresh environment. The following checks then work offline without credentials, original records or API charges. Notebook regeneration launches local Jupyter kernels.

```sh
python -m unittest discover -s test -p 'test_study09*.py'
node research/study09/astra.mjs electrical --verify
node research/study09/astra.mjs malawi --verify
python research/study09/notebooks.py
python research/study09/paper.py
```

**Full refitting** requires the original inputs. Keep raw files, site identifiers and credentials outside the release. Use a separate working copy. The [quality](quality.md), [Tanzania](tanzania.md), [South Africa](south_africa_results.md) and [Madagascar](jangany.md) notes describe their source restrictions and commands. South Africa requires the local transcription. Madagascar requires the original Study 08 media cache. The smaller review package supports aggregate verification for both.

For Malawi and Bagoué, place the verified [Bagoué archive](https://zenodo.org/records/5571534) at `data/cache/round8/bagoue.zip`. The first command below downloads public sources. The remaining commands rebuild model inputs, check their hashes against the saved requests and rescore the original run. They make no paid calls. Do not bypass a checksum mismatch.

```sh
python research/study09/malawi_earth.py --fetch --prepare
python research/study09/reader.py electrical
python research/study09/reader.py malawi
node research/study09/astra.mjs electrical --verify --audit
node research/study09/astra.mjs malawi --verify --audit
python research/study09/pilots.py --predict
python research/study09/pilots.py --score
python research/study09/diagnostics.py
```

For a separately authorized **new paid replication**, use an isolated run directory with a new results destination, the rebuilt input plan and a private `OPENAI_API_KEY`. The explicit command is `node research/study09/astra.mjs malawi --live --smoke` for two requests. Omit `--smoke` to complete that arm or substitute `electrical` for the other arm. A saved receipt takes precedence. Keep the original results unchanged. A new run will have its own request receipts and require a new prediction lock before comparison.

**Next independent test.** First seek additional coastal inventories with prior well depths and independently dated chemistry. For discovery, obtain complete attempt registers including planned limits, dry holes, stops and water strikes, with measurements taken before drilling. A reliable and cost-effective strike gain could justify a limited blind comparison even without verified productivity. The [field forms](field/README.md) are blank and no fieldwork has begun.
