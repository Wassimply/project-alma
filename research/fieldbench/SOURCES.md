# Reproducing ALMA Study 08

[Results](README.md) · [First design](PROTOCOL.md) · [Additional Kenya test](KENYA.md) · [Original acquisition URLs and SHA-256 checksums](sources.json) · [Kenyan sources](kenya_sources.json) · [Sentinel-2 scenes](scenes.json)

The [Astra extension](astra/README.md) includes four additional [USGS surveys and source links](../duration/README.md). It reuses the station checks from Study 04 and the [recorded source hashes](../../results/groundwater/duration/sources.json). The New York resonance comparison has 122 eligible stations, a different sample from the earlier 50-well test.

## Data and reuse

| Evidence | Provenance and use | Limits |
|---|---|---|
| Bagoué | [Kouadio et al., Zenodo](https://zenodo.org/records/5571534), CC BY 4.0. The archive README specifies altered coordinates. The [paper](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2021WR031623) defines the electrical features and the positive-rate classes. | Keep the repeated CSV once. Do not reconstruct positions. We dropped the unverified water index, identifiers and location columns from the models. |
| Jangany | [A. Vergnano and contributors](https://zenodo.org/records/12570786), CC BY 4.0 in the archive metadata. Compare [Paschetto et al.](https://www.sciencedirect.com/science/article/pii/S0926985125002538) with the raw file headers. | We use the three raw velocity channels, the published peak table and independent electromagnetic profile estimates. Their processed copies are not extra sites. |
| Northern Maysan | [Ghalib, Jabbar, Hashoosh and Al-Hawash, version 1](https://data.mendeley.com/datasets/rg23vtdw8s/1), CC BY 4.0. Use the CSV and README, with measured TDS as the primary outcome. | Sample times are approximate. Measured ions, conductivity, hydrochemical indices and flags are excluded from predictions. |
| California wells | USGS [Ball and Davis, 2020](https://doi.org/10.5066/P90SWJAV) and [Ball et al., 2026](https://doi.org/10.5066/P13FASR9). Compare the names and source references without pooling releases. | Earlier record type 1 is reported TDS. Type 2 is derived from conductivity. The later dataset attributes 108 of 202 observations to the earlier release. There are 97 exact name matches. Review agency and third-party terms before republishing well-level records. |
| California electrical data | USGS [Ball, 2020](https://doi.org/10.5066/F7G44PKR), October 2016 survey. Use [deterministic resistivity profiles](https://www.sciencebase.gov/catalog/item/5c12c8ece4b034bf6a85ec5e) in place of any salinity map generated with the labels. | Public USGS releases include terms in the accompanying XML. No endorsement is implied. Groundwater chemistry and geophysics are often from different years. |
| South Australia | [WaterConnect and open map sources from Study 06](../arid/README.md), Government of South Australia and contributors. The development-only analysis uses the local positions, development outcomes and precomputed input matrices. | Positions were excluded from outputs. Previously sealed and reserved outcome files remain unopened. The additional rock features use earlier readers. No new credentials are needed. |
| Northern Kenya | [Rural Focus via UNESCO IHP-WINS](https://ihp-wins.unesco.org/en/dataset/boreholes-kenya-rural-focus), classified as public with the catalogue licence “Other (Open)”. Separate [JICA study](https://openjicareport.jica.go.jp/pdf/12246922_02.pdf#page=165), tables AD6.2.1, AD6.2.2, AD6.3.1 and AD6.3.2. | Use local files only and report aggregates. The JICA survey areas do not identify individual boreholes. Possible overlap prevents pooling. VES locations have no established link to a drilling point. |
| Earth observation | Contains modified Copernicus Sentinel data (2018). [Sentinel-2 Level 2A Cloud Optimized GeoTIFFs](https://registry.opendata.aws/sentinel-2-l2a-cogs/) via Element 84 Earth Search. [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) from the Mapzen Skadi mosaic, subject to [component attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). | Australian terrain comes from Copernicus GLO-30 via the existing study. Pre-sampling image dates do not imply that every processed terrain product was available at the historic decision date. No reconstructed satellite or elevation maps are distributed. |

The [Uganda archive](https://www2.bgs.ac.uk/nationalgeosciencedatacentre/citedData/catalogue/f99ff6c7-ce82-4011-ac3e-9328d7db3502.html) describes 655 historical pumping records. Its catalogue did not confirm paired pre-drilling profiles and explicit unsuccessful attempts. It remains a lead for pumping validation. No Ugandan outcome was included. The source catalogue checks and licence review do not authorize republishing third-party material.

These analyses are ALMA adaptations. The original data licences and attribution requirements continue to apply. Source archives, the unredacted Kenya tables, model media and the exact crosswalks stay under the ignored data cache. CSV results contain derived comparisons with study-local row and area numbers. The release excludes well names, well coordinates and private local crosswalks. Jangany station codes refer to the published geophysical survey. The offline HTML embeds the project’s Geist font and its licence.

## Run locally

The lightest route is the [executed notebook](../../notebooks/12_field_benchmarks.ipynb). It audits results without credentials or downloads. From the repository root, a Python 3.12 environment matching [requirements.txt](requirements.txt) can run the following commands.

```sh
python -m unittest discover -s test -p 'test_fieldbench.py'
python research/fieldbench/report.py
python research/fieldbench/make_notebook.py
```

The report needs Matplotlib and the saved results. Jupyter uses a temporary local kernel. The notebook has no network or model calls. The offline report can be opened directly in a browser.

### Refit from public sources

```sh
python research/fieldbench/fetch.py
python research/fieldbench/earth.py
python research/fieldbench/instruments.py
python research/fieldbench/run.py
python research/fieldbench/run.py --transfer
python research/fieldbench/sensitivity.py
python research/fieldbench/challenge.py
```

The first two commands require network access. The downloads are pinned except remote image overviews which are identified by scene and verified via the final feature table. An upstream change in a reissued Mendeley ZIP is accepted only when every member still matches. A different rendered image or audio file invalidates the archived reader match. Check the source and dependency versions before starting a fresh experiment. The scoring steps do not call a model.

### Refit the optional Australian and Kenyan checks

```sh
python research/fieldbench/run.py --include-australia
python research/fieldbench/kenya.py --fetch --prepare
python research/fieldbench/kenya.py
python research/fieldbench/sensitivity.py
python research/fieldbench/challenge.py
python research/fieldbench/report.py
python research/fieldbench/make_notebook.py
```

These steps use the trusted local [Study 06 cache](../arid/README.md). They require positions.pkl, dev.pkl, feat_shape.pkl, feat_sat.pkl, feat_llm.pkl, feat_streams.pkl, feat_geo05.pkl, dem/frame.json and dem/dem30.npy. Do not load pickles from untrusted sources. The original Australian cache is large and is excluded from this study package. The saved results can still be audited independently. The Kenya preparation command downloads the additional public files and saves predictions in the ignored cache. A subsequent run checks they have not changed before scoring. The files were available locally and the audits examined aggregate outcomes, so these are retrospective checks.

### Model settings and integrity

- Use 192 Extra Trees with minimum leaf size three, 80% feature subsampling, a single worker and seed 82026. Fit probability and log-transformed continuous outcomes separately. Median imputation and empty-column filtering use training rows only. Use group cross-validation with up to six folds. Keep 2 km clear in Iraq, 500 m in California and 1.25 km in Australia. In California also exclude matching flight lines for electrical comparisons. All groups of fewer than four scoreable rows are omitted from shortlist totals. Training may include those groups.
- The February and July scenes are from four tiles per month. Use one 80 m overview grid for four bands, scene classes 4 through 6 and median values within seven by seven pixels when at least 25 are valid. Choose the clearest overlap. Compute vegetation, infrared moisture and modified water indices for each month and their differences. These are snapshots with different cloud conditions. They are not a rainfall history.
- Each California card shows seven adjacent soundings and five depth bands. Match to the nearest suitable sounding. Screen overlap weights log resistivity, with missing or unconstrained layers masked. Use tenths of a decade for the comparison and supply the numerical model with the same cell information. The image reader and the numerical model have different training regimes. No expert comparison was available.
- The [published GPT-6.3 Astra comparison](astra/README.md) uses separate request manifests, scoring folders and model records under `astra/`. Run the instructions there for API results. The original benchmark output at the parent level remains the frozen comparator.
- In that earlier comparator, Gemma 4 ran through a local Ollama service on loopback only. Model digest, prompts and replies are in [reader.json](../../results/groundwater/fieldbench/reader.json) and [pairs.json](../../results/groundwater/fieldbench/pairs.json). Optional scripts reader.py and pairs.py take the files from instruments.py. They only use a locally installed model and keep cached replies by default. A new run on another platform can differ. Only the later Astra extension used paid API inference.
- [First scoring record](../../results/groundwater/fieldbench/design.json) preserves the protocol, original script and input hashes. [Current run](../../results/groundwater/fieldbench/environment.json) identifies the replay sources. Changes since first scoring comprise code formatting, shared group construction, stricter input checks, sorting anonymous area numbers for exact bootstrap replay, and discarding the constant image feature in hybrids, and adding separate result paths for the Astra analysis. Exploratory analyses and Kenya have separate scripts. There was no external preregistration.
- Treat the saved per-area intervals as descriptive. The selection quota, 20% frequency tolerance, matching radii and model settings are research choices. The comparisons do not correct for trying several alternatives. No positive exploratory result independently meets the advancement rule.
