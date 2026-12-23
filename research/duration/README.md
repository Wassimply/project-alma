# How long should ALMA record ground motion?

> [Recording correction](../landscape/README.md#corrections) — The original analysis misread two Oneonta recordings with extra columns. Results here preserve the original run. Study 05 uses the corrected reader.

[Study plan](PLAN.md) · [Executed notebook](../../notebooks/09_duration_and_transfer.ipynb) · [Tunisia field protocol](FIELD.md) · [All outputs](../../results/groundwater/duration/)

**Start with a 30-minute session when testing the sensor.** Longer recordings gave more repeatable measurements at three Tunisian seismic stations. They did not improve Astra's ability to rank flow at 29 previously studied New York wells. Our best evidence for vibration sensing so far concerns underground structure.

![The effect of duration on three independent questions](../../results/groundwater/duration/findings.png)

## How stable is the measurement?

We retrieved 100 Hz ground-motion records from Tamra, Tataouine and Thala through the [GEOFON archive of Tunisia's seismic network](https://geofon.gfz.de/waveform/archive/network.php?ncode=TT). We requested 00:00–06:00 UTC on January 2, May 2 and August 2, 2014. Of 108 possible half-hours, 103 passed coverage checks and 100 formed 50 complete same-hour comparisons. This deliberately excludes gaps rather than filling them.

For each half-hour we took the central 250 seconds, ten minutes and 29 minutes. We divided the signal into complete 20-second windows, so the first condition contributes 240 seconds to the spectral estimate. In each window we compared horizontal motion with vertical motion at the same frequencies. We took the median curve and measured its difference from the next half-hour using median absolute log differences across 0.6–20 Hz. The instrument is fixed within a comparison. No cross-device response correction or water labels were used.

| Window comparison | Median reduction in disagreement across nine station-days |
|---|---:|
| 250 seconds to 10 minutes | 32.6% |
| 10 minutes to 29 minutes | 38.3% |
| 250 seconds to 29 minutes | 56.8% |

The longer duration gave smaller differences in every comparison at the station-day level. On January and August alone, the median reduction from the short window to 29 minutes was 56.2%. In an exploratory check, I compared the same time of day across different months. The reduction held for all nine station and date-pair combinations, with a median of 40.4% across those combinations. This reuses 98 overlapping comparisons from the same recordings. Longer averaging can stabilize a signal even if it carries no information about water. This test covers three professional installations on three nights and mornings. It cannot establish a universal duration for a portable device.

## Does Astra rank higher-flow wells better with more time or local examples?

Each group of queries was tested four ways. All arms used six example stations and two presentation orders. Each query was held out from its examples. Nearby examples were excluded using a 1.5 km station buffer. The 29-minute gain was computed on identical held-out pairs within each region, then averaged over both regions.

| Input to Astra | Springville, 17 pairs | Oneonta, 38 pairs |
|---|---:|---:|
| Local examples, 250 seconds | 47.1% | 35.5% |
| Local examples, 29 minutes | 44.1% | 34.2% |
| Tug Hill examples, 250 seconds | 44.1% | 42.1% |
| Tug Hill examples, 29 minutes | 52.9% | 44.7% |
| Nearby well records only | 58.8% | 57.9% |

The long local condition missed the study threshold. It lost 2.1 percentage points against short local and 9.7 points against long transfer. These previously studied sites were divided into smaller spatial blocks and the example counts were matched. The resulting pairs differ from [the earlier experiment](../raw/README.md), so its scores cannot be subtracted from these. Each time-compressed input preserves three synchronized tracks with one shared peak normalization per station. Original velocity samples were replayed 125 times faster. The model received anonymous examples with flow values and anonymous queries with no target values. Training examples provide context in separate requests. No model weights changed.

## What can the signal predict?

Of 225 published station rows across four additional [USGS](https://www.usgs.gov/) surveys, 57 matched a unique [NY DEC discharge record](https://data.ny.gov/d/6gke-uhe4) within 250 m. We retained 50 after waveform and metadata checks. Fourteen of the accepted matches were within 100 m. The first download excluded flow values. An association with a nearby well is weaker evidence than a sensor directly over a borehole.

| Survey | Catalog entries | Matched | Passed |
|---|---:|---:|---:|
| [Enfield](https://doi.org/10.5066/P9ZFTDFY) | 69 | 14 | 12 |
| [Newfield](https://doi.org/10.5066/P9N6AZ4E) | 58 | 12 | 11 |
| [Lower Fall Creek](https://doi.org/10.5066/P13MDJSF) | 76 | 24 | 21 |
| [Salmon River](https://doi.org/10.5066/P946DA5G) | 22 | 7 | 6 |

The Enfield archive was fetched selectively for matched stations. The other archives were bundled. For a separate check, all downloaded stations passing the audit were eligible if their survey named a nearby borehole with an uncensored positive reported depth. We used one reading per named borehole within survey. We never treated the depth inferred by USGS from resonance as the measurement. We used the simple hypothesis that lower dominant resonance corresponds to deeper bedrock. The [USGS description of the method](https://water.usgs.gov/ogw/bgas/hvseismic/) explains the geological motivation.

| Borehole check | Reported depths | Short window | 29 minutes |
|---|---:|---:|---:|
| Newfield | 6 | 93.3% | 93.3% |
| Lower Fall Creek | 9 | 65.3% | 72.2% |
| Salmon River | 6 | 63.3% | 63.3% |
| All 66 within-survey pairs | 21 | 71.2% | 75.0% |

Only Lower Fall Creek improved with duration. Its first parser pass failed to recognize four-digit years in some instrument headers. The corrected parser accepts both year formats and still requires the exact catalog date. Files without header GPS remain excluded. All tabulated results use the corrected parser. Reported depths may come from offset boreholes. This check does not measure depth accuracy in metres or imply that deeper bedrock means more water.

## Independent flow test

The regional models used the same 1999 [PRISM precipitation grids](https://prism.oregonstate.edu/data/) and mapped surficial geology as the previous study, with coordinates. The well records come from two non-overlapping areas with 7,884 and 2,326 buffered training wells. The depth comparison uses only 4,765 and 1,404 of those wells with positive reported bedrock depths. The three southern surveys share training records. All 57 candidate IDs were excluded at the source. Every training well was more than 1,250 m from all candidate stations. We estimated bedrock depth for each query from peak frequency using only the reported borehole depths in other surveys. The model with a constant depth uses its training median at inference.

We froze the regional predictions and reversed-order Astra rankings before downloading the 50 held-out flow values. The Astra arm used six Tug Hill examples in every survey. These are geographically separate cohorts, not a prospective trial. Drilling dates and pumping practices were uncontrolled. We score unequal flow pairs within survey, with half credit for predicted ties. Shared wells make pairs dependent. The reported shuffle comparison permutes whole station scores 20,000 times within area. It assumes exchangeability and is descriptive given clustering and multiple comparisons.

### Results on the 50 previously unseen wells

| Approach | Enfield | Newfield | Lower Fall Creek | Salmon River | All 325 pairs |
|---|---:|---:|---:|---:|---:|
| Nearest 20 training wells | 39.0% | 68.9% | 63.1% | 57.1% | 59.4% |
| Maps, all training records | 42.4% | 56.6% | 67.8% | 64.3% | 61.2% |
| Maps, matched training records | 45.8% | 55.7% | 67.8% | 71.4% | 62.0% |
| Maps and constant depth | 45.8% | 51.9% | 63.1% | 71.4% | 58.5% |
| Maps and depth from 250 seconds | 49.2% | 52.8% | 72.4% | 78.6% | **65.2%** |
| Maps and depth from 29 minutes | 44.1% | 49.1% | 69.8% | 64.3% | 61.5% |
| Astra, 29-minute audio | 44.1% | 52.8% | 53.5% | 57.1% | 51.8% |

All 50 had positive reported flow. The 29-minute model missed the planned criterion. The short-window comparator improved on the matched map baseline in three areas, gaining 3.2 percentage points overall. Lower Fall Creek supplied 199 of 325 pairs. Giving the four areas equal weight produced 63.2% for the short-window model and 60.2% for the matched baseline.

**How much did the correct recording matter?** After seeing these outcomes, we kept the maps and model fixed and shuffled the inferred depths among sites in each survey 20,000 times. Short-window scores averaged 63.1% under shuffled assignment. The shuffled assignments matched or beat the correctly paired score 20.2% of the time. The 29-minute result was matched or beaten 68.0% of the time. The short-window improvement is a lead for a fresh test. These results do not demonstrate reliable added value from station-specific vibration measurements. See [the control results](../../results/groundwater/duration/shuffle.json).

**Recommendation.** Collect a full half-hour at each planned borehole and preserve the whole trace so both stable averages and shorter segments can be evaluated. Compare with a map-only model on independently chosen new locations. Include failures and measured salinity before claiming discovery or usable-water performance. Follow the [prospective protocol](FIELD.md).

## Reproduction

Use Python 3.12 and a local Jupyter kernel. Start with the [previous cached studies](../raw/README.md) through local controls. Install the requirements below in the same environment. Downloads stay under the ignored data cache. The public sources may change. Source checksums and anonymous API response records are kept beside the aggregate results.

```sh
python -m pip install -r research/duration/requirements.txt
cd research/duration
python catalog.py
python screen.py
python archives.py
python validate.py
python tunisia.py
python stability.py
python repeats.py
python build.py
python evaluate.py
python regional.py
python external.py
python transfer.py
python holdout.py
python shuffle.py
node run.mjs --verify --all
node run.mjs --verify --external --all
python test_duration.py
python report.py
```

The included forecasts are reused for offline analysis. To regenerate regional predictions in a clean analysis copy, omit regional.json and frozen.json in that copy before running transfer.py. For missing API results only, explicitly run the following **paid** commands from the repository root after building the audio packets and before scoring. They do not send raw locations or query labels. The runner skips previously saved responses with the same request digest.

```sh
node --env-file=.env research/duration/run.mjs --live --all
node --env-file=.env research/duration/run.mjs --live --external --all
```
