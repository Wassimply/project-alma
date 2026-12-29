# Study 08 · How multimodal AI reads ground vibrations

[Paper](../../../docs/study-08.pdf) · [Interactive comparison](https://wassimply.github.io/project-alma/study-08.html) · [Executed notebook](../../../notebooks/12_field_benchmarks.ipynb) · [Anonymized results](../../../results/groundwater/fieldbench/astra/) · [Six-country benchmarks](../README.md)

**How we present ground motion matters.** On the same ten-minute windows, GPT-6.3 Astra matched 137 of 160 published resonance frequencies from a graph and 17 from audio. A conventional peak prominence calculation matched 133. The five surveys used professional seismometers. These are checks against expert interpretations of the same recordings. Successful groundwater discovery would require independent drilling outcomes.

## What reached the API

Every one of the 492 completed Responses API calls reported `gpt-6.3-astra`. We used medium reasoning effort, structured output, no tools, no prior responses and `store: false`. A request contained a short task description and either WAV samples or a graph or section image. We omitted identifiers, coordinates, example labels, author picks and chemistry. The same public data could have been available during model training. The research team knew earlier site results.

- **Audio** used all the measured velocity samples in the chosen window. We subtracted each channel mean, used one shared gain and quantized to signed 16-bit PCM. A 16 kHz playback rate accelerates 200 Hz data by 80× and 128 Hz data by 125×. Vertical, north and east played in turn with 0.25 s gaps. We did not send the original SAF or DAT container.
- **Separate axes** used three WAV inputs per request. Their starts were aligned. Each ten-minute channel matched its counterpart in the single file byte for byte. The twenty-minute condition kept every measured sample in each complete Madagascar record. We cannot infer how the model synchronizes files internally.
- **Plots** used the same 600 seconds as the sequential audio, transformed into an H/V curve. See [signal processing](../sensors.py) and [chart generation](prepare.py). The curve compares horizontal with vertical motion at each frequency. It contained no highlighted answer. This changed both preprocessing and presentation.
- **Electrical sections** showed quantized resistivity around a California well screen. We sent 48 individual images and asked about 24 disjoint pairs in both orders. The original prompts, media hashes, outputs and usage are in the [request plan](../../../results/groundwater/fieldbench/astra/plan.json) and [records](../../../results/groundwater/fieldbench/astra/responses.json). No API credentials are needed to inspect them.

## Matched resonance tests

Each cell counts estimates within 20% of the published peak. The totals weight each station equally. They are descriptive, with the US results reported separately because Jangany motivated the additional controls.

| Area | Stations | Astra audio | Astra plot | Maximum | Highest interior peak | Prominence |
|---|---:|---:|---:|---:|---:|---:|
| [Jangany, Madagascar](https://doi.org/10.5281/zenodo.12570786) | 38 | 3 | 33 | 30 | 32 | 34 |
| [Enfield](https://doi.org/10.5066/P9ZFTDFY) | 9 | 1 | 8 | 5 | 5 | 7 |
| [Lower Fall Creek](https://doi.org/10.5066/P13MDJSF) | 51 | 2 | 46 | 43 | 45 | 39 |
| [Newfield](https://doi.org/10.5066/P9N6AZ4E) | 42 | 10 | 36 | 36 | 35 | 36 |
| [Salmon River](https://doi.org/10.5066/P946DA5G) | 20 | 1 | 14 | 9 | 10 | 17 |
| **New York subtotal** | **122** | **14** | **104** | **93** | **95** | **99** |
| **All stations** | **160** | **17** | **137** | **123** | **127** | **133** |

**Separating and lengthening the audio.** Three separate tracks at Jangany gave 1/38 matches at ten minutes and 3/38 at twenty. The numerical maximum gave 30/38 and 33/38, respectively. Each duration was scored on the same stations. Longer input did little to close the audio gap in this format. [Track results](../../../results/groundwater/fieldbench/astra/tracks.json)

**Testing the numerical comparison.** The maximum can land on a band edge. We added two rules after seeing Madagascar and before scoring New York. One uses the highest interior local maximum. The other ranks peaks by their prominence relative to surrounding minima on the log H/V curve. Both fall back to the maximum when no interior candidate exists. In New York the plot result exceeded prominence by five sites, or 4.1 percentage points. A paired bootstrap with 10,000 draws of the four whole surveys gave a descriptive 95% interval of −8.8 to +13.3 points. Removing Lower Fall Creek reversed the advantage to −2.8 points. The plot improvement over audio persisted across every survey. [Regional results and exclusions](../../../results/groundwater/fieldbench/astra/transfer.json)

**Quality checks.** The [previous USGS archive audit](../../duration/validate.py) accepted 142 station files. Three lacked a reference and eight reported a frequency outside 1–40 Hz. Duplicate media exposed nine Lower Fall Creek records where at least one axis was entirely flat in the central ten minutes. We excluded them before making New York calls and kept the same window for every remaining site. None of the nine belonged to the 50-well flow test. Seven Salmon River values were marked approximate. Removing them left 99/115 matches for plots and 94/115 for prominence. The New York surveys had already been used in ALMA studies of other endpoints. This is a retrospective transfer check.

**Reviewing disagreements.** After scoring, we flagged cases where the larger of the plot and prominence estimates exceeded the smaller by more than 20%. In New York this would have sent 16/122 stations for review, catching 7/18 plot misses. In Madagascar it flagged 4/38 and caught 2/5 misses. The rule still missed many errors. Test it on another survey before using it to route work. [Exploratory check](../../../results/groundwater/fieldbench/astra/review.json)

## Salinity and site selection

Astra transcribed all 96 marked cells correctly, then picked the lower-TDS well in 16/24 pairs and chose the same site in all reversals. The earlier archived reader scored 10/24 in each order, consistent on 8/24. The higher-resistivity rule scored 15.5/24 with half credit for ties. The paired difference versus the rule was +2.1 points, with a 95% paired bootstrap interval of −4.2 to +8.3 points. Of the 16 pairs held out together from model fitting, Astra scored 10/16 and the numerical learner 9/16. No reversed view counted as a second pair.

Only 3 of 43 eligible observations met the 2,000 mg/L TDS screen. Astra alone picked 0 in 14 inspections. The electrical learner picked 1 and adding Astra gave 2. Terrain and screen depth already picked 2. Adding electricity and Astra to those inputs still selected 2. The reduction in absolute TDS error from 5,945 to 5,897 mg/L on adding Astra to the full numerical model did not improve this decision. [All scores](../../../results/groundwater/fieldbench/astra/summary.json) · [Inputs, dating and limits](../SOURCES.md)

## Reproduce the work

These three local specifications document the order of analyses. The first followed the offline run. The other two followed inspection of the first API results. No public preregistration is claimed.

1. [Original API comparison](DESIGN.md) · 172 requests
2. [New York comparison](TRANSFER.md) · 244 requests
3. [Separate audio tracks](TRACKS.md) · 76 requests

Start with the [offline audit and source register](../SOURCES.md). Python 3.12 and Node 24 or later are sufficient with the pinned scientific dependencies. Run from the repository root. The score files and the notebook work without an API key. To regenerate the input hashes and rescore from the raw data, prepare the main study through `instruments.py` and the [USGS archive](../../duration/README.md) through `validate.py` using the recorded source versions. The existing archive supplies the list of checked stations. All locations stay in the ignored cache.

```sh
python research/fieldbench/astra/prepare.py
python research/fieldbench/astra/transfer.py prepare
python research/fieldbench/astra/tracks.py prepare
python research/fieldbench/astra/score.py
python research/fieldbench/astra/transfer.py score
python research/fieldbench/astra/tracks.py score
python research/fieldbench/astra/review.py
python research/fieldbench/astra/example.py
python research/fieldbench/report.py
python research/fieldbench/make_notebook.py
python research/fieldbench/astra/paper.py
```

The scoring scripts call `run.mjs --verify` to reconstruct requests without a network connection. The default reader cannot make a paid request. Explicit `--live` mode needs the project key and reuses saved responses. For an independent replication use a separate copy with empty response and cache destinations and the same plans. Changes to the plans stop the runner. Never check credentials or waveforms into Git.

For the paper use ReportLab 5.2.0, FontTools 4.69.1 and Brotli 1.2.1. Figure 2 adapts the [Jangany dataset by Andrea Vergnano](https://doi.org/10.5281/zenodo.12570786) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The curve is an ALMA transformation of measured samples. New York and California measurements are from USGS. No endorsement is implied.

**Approximate inference cost.** The API reported 317,972 input tokens including 40,318 short cache writes and 29,544 output tokens. At [OpenAI standard rates](https://developers.openai.com/api/docs/pricing), applying $8 per million ordinary inputs, $10 per million writes and $40 per million outputs gives $3.81 before tax and account-specific pricing. This excludes field acquisition and staff. No new model calls are necessary to verify the results.
