# Can the landscape and AI-read ground recordings predict wells better?

[Working paper · PDF](../../output/pdf/ALMA-prospectivity.pdf) · [Study plan and corrections](PLAN.md) · [All results](../../results/groundwater/landscape/)

**Terrain, geology and drainage rank well flow a little better than ALMA's earlier recipe, on wells left out of all training.** The new model put 56.0% of well pairs in the right order against 51.8% before, where guessing gives 50%. The gain makes terrain worth testing in a new region. We still need to measure whether it helps select drilling sites.

**The recordings did not help predict flow, and AI reading gave no reliable gain in depth to bedrock.**

![Flow ranking with the earlier and new methods, and how the gain holds in the main checks](../../results/groundwater/landscape/findings.png)

The flow and depth tests used New York State data. The earlier Tunisia study measured recording repeatability only.

## What was new

- **From space:** terrain shape from the Copernicus radar elevation model at scales from 300 m to 8 km, drainage worked out from it, and the 2018 AlphaEarth satellite embeddings.
- **From maps:** bedrock, surface geology, faults and mapped aquifers.
- **From the ground:** USGS vibration recordings, with the bedrock resonance chosen by two AI readers, GPT-6.3 Astra and Opus 5.6, from anonymous pictures. Where they were unsure, the estimate leaned on the landscape.

Methods were chosen on known wells and 322 known recordings. Predictions were then locked and scored around ten further surveys.

## Results

| Planned question | Earlier | New | Difference, 95% range | Planned goal |
|---|---:|---:|---:|---|
| Flow: pairs ranked correctly, 3,016 wells | 51.8% | 56.0% | +4.3 points (2.1 to 6.4) | Met |
| Depth to rock: typical error factor, 50 upstate boreholes | 1.99 | 1.53 | log error −0.26 (−0.54 to 0.05) | Missed |
| Peak agrees with the USGS expert, 366 recordings | 89.1% | 91.3% | +2.2 points (−0.5 to 5.2) | Missed |

### Flow

- The best-ranked tenth of wells (302) gave at least 20 gallons a minute 34.4% of the time (104/302), against 25.2% for the earlier model’s top tenth and 20.8% for all test wells (627/3,016). We selected the top tenth within each area, then pooled those wells. Very weak wells, under 3 gallons a minute, fell from 11.5% to 7.9%.
- On the 2,072 wells whose flows no ALMA study had ever held, the gain was 5.2 points (2.6 to 8.0), from 49.7% to 54.9%.
- The Orange survey supplies about half of all pairs. Without it the gain is 2.9 points (0.8 to 5.0). Nine of ten areas improved; Franklin got worse.
- A checker tried other learners on the earlier recipe's inputs. Against the best of them the gain was 3.0 points (0.9 to 5.1).
- Nearly all the gain comes from terrain, geology and drainage. The satellite embeddings added 0.8 points (−0.2 to 1.7), which is not proven.
- **What if nearby well flows are known?** Averaging log(1 + flow) at five nearest neighbours scored 61.3% when the other test wells’ outcomes were available. That is a separate local interpolation scenario. With only training wells available, the same method scored 50.8% (52.2% for the arithmetic mean). See the [additional checks](../../results/groundwater/landscape/checks.json).

### Depth to bedrock

- The apparent gain comes from two stations within 100 m of each other, in recordings whose published text disagrees with the instrument's own file. Without them, the tallest peak has a typical error of 1.45 and the new method 1.50.
- Half of all estimates were within a factor of about 1.4 with either method. The USGS experts' own peaks gave a typical error of 1.43 on the 47 boreholes that have one, and the tallest peak gave 1.45. There is little left for a better reader to gain.
- **The new method failed in New York City and Long Island.** At 31 boreholes its typical error was 4.78, against 1.43 for the tallest peak. Which station stands for each borehole matters there. Over random choices the errors were 4.87 (4.51 to 5.38) and 2.27 (1.43 to 3.77).
- Most of that failure came from four stations where Astra preferred a high-frequency peak. The landscape estimate was also far off, expecting about 28 ft of sediment where rock lies near 594 ft. An estimate trained in one geology must not be carried into another.

### Reading the recordings

- Upstate, the two readers together agreed with the USGS expert 94.7% of the time, against 89.0% for the tallest peak. In New York City they did worse, 85.5% against 89.1%.
- Opus alone reached 93.7% over all 366 recordings, 4.6 points above the tallest peak (2.5 to 7.1). The plan's main score was the average of both readers, so this is a lead for a later test and not a result.

### Do recordings add to flow?

At 60 upstate stations with a sealed well within 500 m, the landscape model ranked 69.6% of pairs correctly. Recorded sediment thickness ranked 53.8%, and adding it to the model lowered the score to 62.7%. This was a small exploratory check. It gives no sign that recordings predict flow.

## Corrections

- **Our file reader mixed up the axes of some recordings.** Exports with extra columns were read with the wrong column count. It affected 26 upstate recordings and all of those from New York City and Long Island. They were read again before any rock depth was opened. The same fault is in the readers of the earlier [raw](../raw/), [fusion](../fusion/) and [duration](../duration/) studies, where it touches two of the 17 Oneonta recordings (OGHVSR1 and OGHVSR2). The published Oneonta flow ranking of 38.6% becomes 41.1% without them, so its conclusion stands.
- **Two "new" stations were old ones.** The Franklin recordings are the same files as two used in development. With them included, as first planned, the depth errors are 2.22 and 1.51 and the range only just touches zero. They are left out of the table above.
- **The flows of 944 sealed wells were already on this computer** from the earlier studies. This study did not read them, but its plan said none had been downloaded. The other 2,072 are scored separately above.
- **The depth score was computed more than once from the same locked file.** The first script treated every station with no well name as the same well and kept 41 boreholes, which looked better (1.49 against 2.43). The plan's rule gives 52, and 50 without the repeats.
- Two Orange recordings, OHVSR19 and OHVSR27, are published with the text of their neighbours, OHVSR18 and OHVSR26. They were scored as published.

## Limits

- Wells are drilled where people expect water, and reported flows are drillers' estimates.
- The USGS depth relation was fitted in similar New York valleys. It would need local boreholes elsewhere.
- Experts who chose the USGS peaks may have known a nearby borehole depth.
- The wells and stations scored here are now spent. Any further change needs fresh ones.
- The plan was not registered outside this computer, so nobody else can confirm it came first.
- Flow is not water quality, and a high rank does not mean pumping would be sustainable.

## What to try next

1. Test the version that uses only inputs available worldwide (elevation, drainage and satellite embeddings, with no local maps or position). It ranked 54.2% of the same pairs correctly (52.3 to 56.3 in the 4,000-draw refit), against 51.8% for the earlier recipe and 56.0% for the full model. That score was worked out after the sealed flows were opened, and the model was still trained on New York wells. Tunisian borehole records are the real test.
2. Use recordings for what they measure, sediment thickness, and check them beside logged boreholes with the ALMA sensor.
3. If AI reading is tested again, use Opus alone on fresh recordings, with no landscape hint, and only where the tallest peak is doubtful.

## Working paper and supplementary checks

[Groundwater Prospectivity Mapping with SI and Earth Observation](../../output/pdf/ALMA-prospectivity.pdf) reports the planned flow comparison, the preselected shortlist thresholds and additional retrospective analyses. SI follows [Executive Order 14434](https://www.govinfo.gov/content/pkg/DCPD-202600656/html/DCPD-202600656.htm). Both SI and AI describe the same tree models here.

The training pool contained 107,077 records. The fitting code excluded a single training discharge above 5,000 US gal/min, leaving 107,076. Refitting reproduced both locked scores within 0.000001 per well. Among the 3,016 test records, 18 reported zero discharge. The registry alone does not establish which were dry holes.

The [supplement](../../results/groundwater/landscape/paper.json) records these additional checks on the **same** outcomes. Scores and differences are in percent and percentage points respectively. Triples contain the estimate and the lower and upper 95% spatial bootstrap bounds.

- The same ensemble on location and surface geology scored 51.2%. Removing aquifer distances while retaining all other features scored 55.3%. The model restricted to globally available inputs scored 54.2% in New York.
- `geography.bands` groups pairs by their separation in metres, below 1,000, from 1,000 to below 5,000 and at least 5,000. These comparisons are exploratory.
- Figure 3 uses relative grid columns and rows followed by the baseline, landscape and observed ranks among 27 Orange cells. Each cell has at least ten wells. Blank cells have no displayed score. No individual positions are included.

To rebuild the paper offline, run `python evals/prospectivity.py` from the repository root with ReportLab 4, FontTools, Brotli and Poppler’s pdftoppm. The script reads the public aggregate tables and generates the PDF and its web preview. To recompute the supplement from the original local cache, run `python research/landscape/paper_checks.py` first. The cache includes the hashed original prediction CSV, training and outcome tables and feature grid. Use pandas 3.0.3 for that cached feature table, which pandas 2.3 cannot read. Neither command calls a paid model.

## Run it again

[Notebook 10](../../notebooks/10_landscape.ipynb) checks the published aggregates offline. For the research scripts, install the Python dependencies in [requirements.txt](requirements.txt). The full workflow requires earlier download caches, external datasets and model readings. The Node reader makes paid API calls. With the original local cache in place, run `python verify_flow.py` to rescore locked flow predictions and compare neighbour assumptions without model calls.

The locked predictions came from working scripts. The code here is a cleaned version. It reproduces the sealed list, the flow predictions, the landscape depth estimates and the tallest peaks. Drawing the pictures and reading them again with the clean code has not been tried, and `develop` figures come from the working scripts. Positions, outcomes and locked files stay in the ignored cache, so no well location is published.

```
python sources.py               fetch elevation, maps and recordings
python wells.py seal            choose and seal the wells, download the others
python flow.py develop          compare recipes on known wells
python flow.py freeze           lock flow predictions
python flow.py score            open the sealed flows and score once
python depth.py prepare known   then "unused": pictures and landscape estimates
node --env-file=../../.env read.mjs known   paid, repeat with "unused"
python depth.py develop
python depth.py freeze
python depth.py score
python figure.py
python -m unittest test_landscape
```

Opus readings were made by blinded agents looking at the same pictures and saved as `opus.json` in each picture folder. Astra read 1,206 pictures using about 1.04 million input and 84,000 output tokens.

Locked files, SHA-256: flow `0a2c5ad6a69b2642329ea0b0c1cb6d4e77d8175277f5af1692c7404e666b3ca6`, depth `1b8acbe137cc374ded0c4af942b88c3bcd2fc71bfdec77e7f17dbf5642c9db8f`.

Sources: [New York State water well records](https://data.ny.gov/d/6gke-uhe4), [USGS](https://www.usgs.gov/) recordings, Copernicus GLO-30 elevation, AlphaEarth satellite embeddings and New York State Museum geology.
