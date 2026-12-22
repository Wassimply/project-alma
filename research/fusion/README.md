# Do ground vibrations add useful information about well discharge?

**Project ALMA · Exploratory field-data analysis · Tug Hill, New York · 22 December 2026**

[Read the brief](https://wassimply.github.io/project-alma/tug-hill.html) · [Executed notebook](../../notebooks/07_groundwater_fusion.ipynb) · [Scores](../../results/groundwater/fusion/summary.json) · [Study plan and amendments](PLAN.md) · [Source fingerprints](inputs.json)

Adding local ground vibrations to satellite imagery and geology improved GPT-6.3 Astra’s discharge estimates **in all three geographic test groups**. The pooled average log error fell by **12.0%**. It helped at 13 sites, hurt at five and made no difference at two. The full random forest had the lowest pooled error. Both models struggled to rank the wells. **These results support further testing of the signal. They do not establish a way to find water.**

All 20 wells produced water. We measured association with a nearby well's reported test discharge, which depends in part on construction and testing practices. None of the evidence estimates the probability of hitting water at an undrilled site.

![Held-out model errors for the same 20 wells](../../results/groundwater/fusion/comparison.png)

## What was tested

We held out northern stations first, then repeated the experiment for middle and southern groups in separate runs. Each site received one out-of-sample prediction per method. The northern comparison uses seven test sites and 13 training sites. The other blocks contain six and seven test sites. The closest separation between any training and test station or associated well was 1.23 km. Group membership was determined by northing before revealing flow to the models. Only the first full-input run counts toward the main score.

The primary measure is mean absolute error in ln(1 + discharge in US gallons per minute). It reduces the influence of very large flows. Lower is better. A 12% reduction on this scale does not translate to 12% more water, a 12% change in drilling success or 88% accuracy.

| Predictor | North | Middle | South | Pooled | Median absolute error, gpm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training median | 0.8462 | 1.0750 | 0.7595 | 0.8845 | 9.50 |
| Forest · position | 0.8237 | 1.0908 | 0.7811 | 0.8889 | 8.18 |
| Forest · satellite | 0.6559 | 1.1659 | 0.7496 | 0.8417 | 8.63 |
| Forest · vibration | 0.7952 | 1.0668 | 0.8126 | 0.8827 | 7.99 |
| Forest · geology | 0.8461 | 1.0058 | 0.8659 | 0.9010 | 10.01 |
| Forest · satellite + geology | 0.6941 | 1.1499 | 0.7527 | 0.8514 | 9.74 |
| Forest · all three | 0.7420 | 1.0448 | 0.7098 | 0.8216 | 6.82 |
| Astra · satellite | 0.8181 | 1.1850 | 0.7122 | 0.8911 | 7.00 |
| Astra · satellite + geology | 0.9143 | 1.1770 | 0.7971 | 0.9521 | 8.50 |
| Astra · vibration | 0.8148 | 1.1449 | 0.6717 | 0.8637 | 9.00 |
| Astra · all three | 0.7890 | 1.0886 | 0.6718 | 0.8379 | 7.50 |

## How much can we trust the result?

- **Primary northern test.** The satellite-only forest performed best (0.6559). Adding vibration to imagery and geology improved Astra in each block but hurt the forest in the north. The pooled model ordering is sensitive to the geographic split.
- **Wrong-site control.** We kept the training data and query imagery and geology fixed. We rotated just the query spectra and their numerical features by one, two and three positions per test block. Astra's log errors rose from 0.8379 to 0.9751, 0.9346 and 0.9061. Three rotations selected as a follow-up cannot establish statistical significance. They could also reflect variation between calls.
- **Repeated calls.** Three full-input northern runs had errors of 0.7890, 0.7886 and 0.7878. The typical range of predictions per well was 1 gpm. These repeats do not add wells.
- **Practical ranking.** Among 54 unequal-flow pairs in the same test block, with half credit for tied forecasts, Astra with all inputs ordered 53.7% correctly. The corresponding forest scored 51.9%. Astra with vibration alone reached 63.9%. The same wells recur across pairs. These are descriptive diagnostics with substantial uncertainty. The strongest well reported 240 gpm. Astra predicted 7 and the forest 11.83 with all inputs. Do not use either model to select drilling locations.
- **Distance and validation.** In a separate buffered leave-one-site-out evaluation, the full forest scored 0.4899 at 100 m (5 pairs), 0.9864 at 250 m (20) and 0.9861 at 500 m (30). The corresponding satellite-plus-geology scores were 0.5067, 0.9667 and 0.8797. The benefit disappeared at 250 and 500 m. These cohorts overlap, and loosening the radius changes which wells are studied.
- **Small effective sample.** Three geographic blocks with overlapping training sets cannot support reliable regional confidence intervals. No superiority claim follows from these differences. The 20 observations are selected by data availability. No matching failed boreholes, direct pre-drilling seismic measurements, salinity assessment, extraction sustainability data, low-cost hardware test or MENA replication are available in this pilot.

## Evidence and quality control

1. [Fisher and Keto, USGS, 2022](https://doi.org/10.5066/P9WBXE5F) supplied 139 three-axis ground velocity files from Tug Hill. We verified both the station list and archive against the provider's checksums. After removing the first and last 20 seconds we processed 12,147 nonoverlapping 20-second windows across the original files. For each window we demeaned channels, applied a Hann taper, smoothed the power spectrum over log frequency and divided RMS horizontal amplitude by vertical amplitude. We took the median ratio per frequency across windows. Of the 108 header-screened records with a published resonance in the 0.6–40 Hz analysis band, the automatic maximum was within 20% of the published frequency for 87 (Spearman 0.889). This checks processing against interpretations of the same signals.
2. **Correction.** The first 25-site run used archive folder names and catalog coordinates. Checking recorder headers exposed three duplicate waveform pairs, mismatched identifiers, dates and GPS discrepancies. We excluded both copies of every duplicate, required matching IDs and survey dates, and required recorder GPS within 50 m of the catalog. Of 139 files, 110 passed. A separate comparison of catalog coordinates to encoded site numbers left 109 eligible. Five of the original 25 matches failed the extra checks. We rebuilt all folds and reran every model. The [superseded results](../../results/groundwater/fusion/superseded/summary.json) remain for audit. The initial forest result changed direction after filtering. This correction is post hoc, not independent replication.
3. We queried [NY DEC Water Wells, beginning April 2000](https://data.ny.gov/d/6gke-uhe4) for 3,693 regional well records, including 3,489 with reported discharge. We matched the nearest measured well within 250 m in UTM zone 18N, retaining the closest match per well. We kept measured zeros and excluded missing discharges. The matched wells ranged from 3 to 240 gpm. Median separation was 132 m (range 32–227 m). Even at these distances, geology can change. The seismic measurements date from 2011–13 and may postdate some wells.
4. Each site received a 25 × 25 pixel patch from [Landsat 5 Collection 2 Level 2](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/LT05_L2SP_015030_19990517_02_T1), acquired 17 May 1999, before the NY well reporting series. Surface reflectance is scaled with the catalog factors. QA flags screen cloud, shadow, snow, saturation and missing data. We required at least 80% valid pixels. The [NY State Museum](https://nysm.nysed.gov/research-collections/geology/gis) Adirondack and Finger Lakes sheets give surficial material at each station. Coarse regional boundaries carry uncertainty.
5. The forest used 160 trees, minimum leaf size two, fixed seed 417, and log-transformed targets. Inputs were band medians and standard deviations, one-hot surface units and eight log-frequency H/V summaries plus peak frequency and amplitude. Astra saw the same summaries in rounded form, plus false-colour chips and full H/V curves where applicable. The model comparison therefore includes representation differences. Astra received processed measurements, not uploaded raw audio. The [prompt and chart code](packet.py) remove withheld labels and identifiers. Training values are visible. Each model request was independent, with storage disabled and no external tools.
6. The corrected study used 23 API requests, including controls and repeat runs. Including the superseded run, 46 calls consumed 144,322 input and 3,241 output tokens as reported by the API. No credentials or raw private data are included. Local observations and site coordinates are excluded from version control.

## Reproduction

Use Python 3.12 in a virtual environment and run from the project root. The first step downloads several hundred MB. Network access is needed only for uncached public inputs. NY DEC is a live database. Changed records, export ordering, raster bytes or chart rendering may invalidate the frozen hashes. Keep the original cache and use a separate folder or checkout when trying a new dataset.

```sh
python -m pip install -r research/fusion/requirements.txt
python research/fusion/sources.py
python research/fusion/inventory.py
python research/fusion/audit.py
python research/fusion/packet.py
python research/fusion/test_fusion.py
python research/fusion/evaluate.py
python research/fusion/plot.py
python research/fusion/report.py
```

The commands above reuse the saved model outputs without API charges. The notebook also works in summary mode without the raw cache. An optional live rerun requires Node 22+, an API key in the ignored .env file, and a separate checkout with the previous JSON responses archived elsewhere. The command below makes paid calls for missing responses only. It skips existing results when the packet hashes match. After a live run recompute the summary and plots. Output can vary.

```sh
node --env-file=.env research/fusion/astra.mjs --live north middle south north2 north3 north_satellite north_satellite_geology north_vibration middle_satellite middle_satellite_geology middle_vibration south_satellite south_satellite_geology south_vibration north_shift1 middle_shift1 south_shift1 north_shift2 middle_shift2 south_shift2 north_shift3 middle_shift3 south_shift3
```

## Next decision for ALMA

Before building a field device, seek independent sites with co-located three-axis measurements, drill dates and records of both dry and productive attempts. Acquire the measurements before drilling and seal forecasts in advance. Reserve entire basins for evaluation. Compare the cheap recorder beside a professional instrument at the same time and place, then test whether it retains any advantage over satellite imagery and local geology alone. This pilot does not satisfy ALMA’s proposed bedrock-depth gate or its confirmatory groundwater tests.
