# Can raw ground motion help rank wells by reported discharge?

> [Recording correction](../landscape/README.md#corrections) — The original analysis misread two Oneonta recordings with extra columns. Results here preserve the original run. Study 05 uses the corrected reader.

[Study plan](PLAN.md) · [Astra and ridge scores](../../results/groundwater/raw/summary.json) · [Regional controls](../../results/groundwater/raw/local.json)

## Findings

**The planned combination scored 33.3% at Tug Hill. Audio alone scored 75.0% there, then 53.4% and 38.6% on the two independent surveys.** We have no evidence of a transferable improvement. The original 53.7% was matched or exceeded by 38.7% of shuffled rankings. For the new Tug Hill audio score the corresponding rate was 0.46%, before any adjustment for comparing many variants. This makes the local result worth investigating. It does not explain what the model learned.

![Pairwise ranking by input and by survey](../../results/groundwater/raw/ranking.png)

| Survey | Wells | Unequal pairs | Astra audio | Nearby wells | Regional forest with rain | Forest + audio ranks |
|---|---:|---:|---:|---:|---:|---:|
| Tug Hill | 20 | 54 | 75.0% | 70.4% | 64.8% | 73.2% |
| Springville | 12 | 59 | 53.4% | 55.9% | 67.8% | 69.5% |
| Oneonta | 17 | 123 | 38.6% | 49.6% | 46.7% | 42.7% |

The two independent audio tests earned 79 of 182 points combined (43.4%, weighted by pairs). The regional forest earned 97.5 of 182 and adding audio reduced that to 93.5. The two studies have different local geography and unequal pair counts. The individual scores matter more than the pooled result.

At Tug Hill, geo alone scored 35.2%, geo plus rain 32.4%, and geo plus audio 36.1%. The two audio-only presentation orders scored 68.5% and 83.3%. The 75% result averages ranks before scoring. We did not run the full Landsat combination outside Tug Hill.

**Next experiment.** Separate local calibration from geographic transfer. Use predeclared splits within another aquifer, record at the proposed drilling points, include dry outcomes and measure the same discharge protocol. Lock the method before collecting outcomes. No site-selection or MENA performance claim follows from these positive-flow records.

## What counts as success

For every two wells with different observed flow rates in the same test group, did the method put the higher-flow well first? Each correct ordering earns one point and a predicted tie earns half. Chance averages 50%. Pairs share wells. We permute whole station scores within groups 20,000 times and report the fraction reaching the observed score or better with a plus-one correction. This treats stations as exchangeable within each group. Spatial dependence can undermine that assumption. The comparisons are exploratory and unadjusted for multiple testing.

## Inputs and boundaries

- Start with the [Tug Hill pilot](../fusion/README.md), including its three geographic splits and 1 km training buffer. The original objective was absolute log error. The new prompt requests a relative score to optimize ordering. The satellite input now uses summary statistics instead of patch images. Differences across studies cannot isolate the effect of audio.
- Match [Springville](https://doi.org/10.5066/P9IJEDA2) and [Oneonta](https://doi.org/10.5066/P92NSO7T) USGS stations to the nearest [NY DEC well](https://data.ny.gov/d/6gke-uhe4) with a nonnegative recorded discharge within 250 m, retaining the closest station per well. No matching by flow magnitude. The USGS recorded vibrations for bedrock studies. Survey and discharge records are separate. These are geographically new tests in New York, with all 20 Tug Hill examples supplied to Astra. They do not establish transfer to MENA.
- Decode three 128 Hz velocity channels. Check headers, sample dimensions, live signal and duplicate clips. Check external header coordinates against survey metadata when parseable. Take the central 32,000 samples of each axis, preserve their relative amplitudes using a common peak gain per station, quantize to PCM16 and play at 16 kHz. Each 2-second excerpt represents 250 seconds of ground motion. Each request has three synchronized WAV tracks and a table of start times, with 250 ms of silence between sites. No filtering or mixing. This changes the frequency scale and removes absolute inter-site amplitude. A model can ingest the audio without resolving every frequency precisely.
- Geo uses May 1999 Landsat patch statistics and mapped surficial geology. Rain uses [PRISM](https://prism.oregonstate.edu/data/) monthly 4 km totals in 1999 and the lowest sum of three consecutive months within that year. It cannot resolve individual drilling conditions, long-term recharge or parcel-scale rainfall.
- Each Astra run sees training discharges and anonymous query features. Both training and query orders are reversed in the second run with IDs reassigned. Average ranks within each group. Agreement compares the two orders, excluding ties in the first. Model randomness and order effects are confounded.
- Ridge uses eight log H/V spectral features from full recordings, alone or alongside map and rainfall features. Regional controls use additional NY well records, excluding all records within 1,250 m of any matched station in the region. They have local information unavailable to the external Astra comparison. Dates are not controlled. Blending averages regional forest ranks and raw Astra ranks.

## Reproduce

First follow the [original setup](../fusion/README.md) through packet generation. Use the same Python environment and run from the repository root.

```sh
python research/raw/fetch.py
python research/raw/extra.py
python research/raw/build.py
python research/raw/test_raw.py
python research/raw/score.py
python research/raw/local.py
```

The local control downloads two additional NY State Museum maps on first use. All original data and anonymous API packets stay under data/cache. Source archives with published checksums are verified. Live catalogs can change. Retain the local cache for exact replication.

To make paid requests for missing results only, run `node --env-file=.env research/raw/run.mjs --live --all` after build and before tests. It checks existing request fingerprints and refuses to overwrite records. Each output stores model, SHA-256 request digest, usage and anonymous scores. No API key is needed for offline scoring.

Run `python research/raw/report.py` to regenerate the plot, verify the previous scores, record source fingerprints and execute [notebook 08](../../notebooks/08_raw_ground_motion.ipynb). It needs a working local Jupyter kernel, nbformat and nbclient.
