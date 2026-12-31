# Project ALMA

**Open research for water security in MENA and across Africa.**

[Website](https://wassimply.github.io/project-alma/) · [Latest study](https://wassimply.github.io/project-alma/study-11.html) · [Experiments](https://wassimply.github.io/project-alma/#research) · [Featured paper](output/pdf/ALMA-prospectivity.pdf) · [Position baseline](output/pdf/ALMA-groundwater.pdf) · [Research plan](research/README.md) · [Notebooks](https://wassimply.github.io/project-alma/#notebooks) · [Manifesto](https://wassimply.github.io/project-alma/#manifesto) · [Contribute](CONTRIBUTING.md)

Project ALMA is an independent open-source initiative working to make groundwater exploration more reliable, affordable and accessible worldwide, especially in water-scarce regions across MENA and Africa. We compare expert practice, geophysics, Earth observation and AI using the same sites and budgets.

[Research review](research/study11/REVIEW.md) · [Partner outline](research/study11/PARTNERS.md) · [Reproduce the evidence](research/study11/README.md#reproduce)

## Study 11 · Which groundwater survey sites were drilled in Ethiopia?

We traced **14 primary drilling attempts** in Ethiopia’s GW4E reports. Twelve had evidence of pumping, one was dry at 408 m and one stopped at 45 m with the outcome unresolved.

Seven attempts matched a proposed or marked site within 50 m on a documented map datum. Two more matched assuming the same grid. On three comparable shortlists, the main recommendations matched the drilled option three times, the field order twice and the electrical rule once. Measuring whether ALMA improves groundwater discovery requires a fresh, independent comparison.

[Read the study](https://wassimply.github.io/project-alma/study-11.html) · [Paper](docs/study-11.pdf) · [Methods and results](research/study11/README.md) · [Notebook](notebooks/20_study11_ethiopia.ipynb) · [Global search](research/study11/SEARCH.md)

## Study 10 · Can electrical surveys help rank borehole flow?

In northern Ghana, a rule from a local thesis ranked the higher-flow well first **84.9%** of the time, averaged across two districts. All 12 shortlisted wells reached 60 L/min. The test covered 46 producing wells. The next step is to repeat it with independent electrical interpretations recorded before drilling and include dry holes.

[Study and charts](https://wassimply.github.io/project-alma/study-10.html) · [Paper](output/pdf/ALMA-Study-10.pdf) · [Methods and limitations](research/study10/README.md) · [Notebook](notebooks/19_study10_benchmark.ipynb)

## Study 09 · Which sites should a water survey team prioritize?

We tested methods for choosing sites across seven countries. In northeast Tunisia, **12 of the 16 deepest wells** met a conductivity screen, two exceeded it and two lacked a measurement. A model trained in Iraq could at best match that simple rule. This gives us a practical benchmark for deciding which existing wells to sample first. The separate question of finding water before drilling remains open.

[Working paper](output/pdf/ALMA-Study-09.pdf) · [Results and methods](research/study09/README.md) · [Report notebook](notebooks/18_study09_report.ipynb)

## How multimodal AI reads ground vibrations

**[Study 08](https://wassimply.github.io/project-alma/study-08.html)** compares the same ten minutes of ground motion as audio and as a frequency plot. Across 160 stations in Madagascar and New York, GPT-6.3 Astra matched the reported resonance within 20% at **137 stations from plots** and **17 from audio**. A numerical peak rule matched 133. This helps us design a recorder and check its readings. Finding usable water still needs independent drilling evidence.

[Working paper](docs/study-08.pdf) · [Notebook](notebooks/12_field_benchmarks.ipynb) · [Matched comparisons](research/fieldbench/astra/README.md)

## Groundwater Prospectivity Mapping with SI and Earth Observation

[Read the working paper](https://wassimply.github.io/project-alma/ALMA-prospectivity.pdf) · [Download the analysis tables](results/groundwater/landscape/paper.json)

In a test on **3,016 New York wells** held out of training, the landscape model ranked **56.0%** of well pairs correctly, up from **51.8%** using location and surface geology. Rankings improved in nine of ten areas. Among the 302 wells in the top tenth of their area, **34.4%** reached 20 US gallons per minute, versus **25.2%** for the earlier model’s top tenth and **20.8%** across all test wells.

The strongest lead came from terrain, drainage and geology. Ground recordings showed no added benefit for flow in a separate 60-site check. The next step for MENA is an independent test against Tunisian drilling records, including dry holes and salinity measurements.

[Explore Study 05](https://wassimply.github.io/project-alma/study-05.html) · [Methods and corrections](research/landscape/README.md) · [Results](results/groundwater/landscape/)

A follow-up in South Australian drylands retrained the method and scored it once on **15,871 wells in 49 eligible areas** from a pool of 15,953. It ranked **56.3%** of pairs correctly inside an area, against **55.3%** for the Study 05 recipe (gain 1.0 point, 95% range +0.1 to +2.1). The gain is fragile, the New York model did not transfer (50.0%), and in arid country no method beat chance. [Explore Study 06](https://wassimply.github.io/project-alma/study-06.html) · [Methods and independent check](research/arid/README.md)

## What longer ground recordings revealed

At three professional seismic stations in **Tunisia**, extending the recording from 4 minutes 10 seconds to 29 minutes reduced disagreement between repeated vibration measurements by **56.8%**. The improvement held at Tamra, Tataouine and Thala on each of three dates. The archive contains no matching drilling outcomes.

In New York, vibration measurements correctly ranked bedrock depth in **75%** of comparisons across 21 borehole records. Predicting water flow proved harder. Across 50 previously unseen wells, maps alone scored **62.0%**, maps with a short vibration-based depth estimate **65.2%**, and maps with the 29-minute estimate **61.5%**. Shuffled short-window depth estimates matched or beat the observed result about one time in five. The extra value of the sensor remains uncertain.

### Research series

| Study | Reproduce | Brief |
|---|---|---|
| [01 · Satellite imagery, geology and motion](https://wassimply.github.io/project-alma/study-01.html) | [Notebook 07](notebooks/07_groundwater_fusion.ipynb) | [PDF](docs/study-01.pdf) |
| [02 · Transfer across aquifers](https://wassimply.github.io/project-alma/study-02.html) | [Notebook 08](notebooks/08_raw_ground_motion.ipynb) | [PDF](docs/study-02.pdf) |
| [03 · How long should we record?](https://wassimply.github.io/project-alma/study-03.html) | [Notebook 09](notebooks/09_duration_and_transfer.ipynb) | [PDF](docs/study-03.pdf) |
| [04 · Independent test on 50 wells](https://wassimply.github.io/project-alma/study-04.html) | [Predictions and scores](results/groundwater/duration/) | [PDF](docs/study-04.pdf) |
| [05 · Landscape and well flow](https://wassimply.github.io/project-alma/study-05.html) | [Notebook 10](notebooks/10_landscape.ipynb) | [PDF](docs/study-05.pdf) |
| [06 · Dryland test in South Australia](https://wassimply.github.io/project-alma/study-06.html) | [Methods and scores](research/arid/README.md) | [PDF](docs/study-06.pdf) |
| [08 · Reading ground vibration and electrical surveys](https://wassimply.github.io/project-alma/study-08.html) | [Notebook 12](notebooks/12_field_benchmarks.ipynb) | [PDF](docs/study-08.pdf) |
| [09 · Groundwater surveys in MENA and Africa](https://wassimply.github.io/project-alma/study-09.html) | [Notebooks 13–18](research/study09/README.md#reproduce-the-results) | [Draft PDF](output/pdf/ALMA-Study-09.pdf) |
| [10 · Electrical surveys and borehole flow](https://wassimply.github.io/project-alma/study-10.html) | [Notebook 19](notebooks/19_study10_benchmark.ipynb) | [PDF](docs/study-10.pdf) |
| [11 · Ethiopian survey choices and drilling records](https://wassimply.github.io/project-alma/study-11.html) | [Notebook 20](notebooks/20_study11_ethiopia.ipynb) | [PDF](docs/study-11.pdf) |
| [Proposed Tunisia field programme](https://wassimply.github.io/project-alma/tunisia-field.html) | [Protocol](research/duration/FIELD.md) | [PDF](docs/tunisia-field.pdf) |

All 99 matched New York wells in Studies 01–04 produced water. Testing whether ALMA can identify usable water in MENA requires independent drilling outcomes, including dry holes and salinity measurements. [Contribute to the field study](CONTRIBUTING.md).

## The first Tug Hill pilot

In Tug Hill, New York, we paired real seismic recordings with Landsat imagery, geological maps and discharge measurements from 20 nearby wells. Adding ground vibrations reduced GPT-6.3 Astra’s average log error by **12%** compared with imagery and geology alone. The improvement held in all three geographic groups. When we deliberately swapped the recordings between sites, error rose in all three follow-up tests.

A conventional random forest achieved the lowest overall error. Both models struggled to rank sites, and all 20 wells produced water. Our next test needs dry holes and measurements taken at the drilling sites before work begins. Regional validation in MENA remains ahead.

[Read the study](https://wassimply.github.io/project-alma/tug-hill.html) · [Notebook 07](notebooks/07_groundwater_fusion.ipynb) · [Methods and code](research/fusion/README.md) · [Scores](results/groundwater/fusion/summary.json)

[![Cutaway of an invented valley with three boreholes. One is dry, one reaches fresh water and one reaches salty water](docs/valley.jpg)](https://wassimply.github.io/project-alma/)

*Illustrative valley showing three possible drilling outcomes. The geology and well locations are fictional.*

## Supporting studies

**What can well locations alone tell us?** We tested a simple model using only the coordinates of 6,539 wells in arid South Australia. It ranked the stronger well first in 79% of comparisons on a random split. Its performance fell when we tested it in unfamiliar areas.

| Where the model was tested | Score |
| --- | ---: |
| Among its neighbours | 0.79 |
| Unseen squares of 50 km | 0.71 |
| Unseen squares of 100 km | 0.69 |
| Unseen squares of 300 km | 0.65 |
| Wells drilled later | 0.63 |

The later wells form a smaller, different sample, so their score is not directly comparable. These results give us a baseline for measuring what satellite imagery, geology and ground sensors add to predictions based on location alone. [Notebook](notebooks/05_position_baseline.ipynb) · [Stored results](results/groundwater/position.json)

**How much evidence will we need?** We simulated the planned comparisons to estimate how often each could detect an improvement and when the results would remain inconclusive. [Notebook](notebooks/06_test_strength.ipynb) · [Stored results](results/groundwater/strength.json)

## The five original research questions

| | What we ask | Compared with |
| --- | --- | --- |
| **A** | Do satellite, terrain and climate layers predict yield better than simple rules? | The best simple rule, such as position, rainfall or elevation alone |
| **B** | Does adding rock types and faults improve the satellite baseline? This was the original map comparison. | The layers from A |
| **C** | Do airborne electromagnetic surveys add more? | Everything in B |
| **D** | Can an affordable sensor pick the fresher of two wells? | Luck, and the crew's own guesses |
| **E** | Does multimodal AI beat a good simple model? | Gradient boosting with the same information |

These questions motivated the original programme. Use [the current study register](research/README.md) for completed work and [Study 11](research/study11/README.md) for the next comparisons. [Proposal](research/PROPOSAL.md) · [Evaluation rules](research/EVALUATION.md) · [Datasets](research/DATASETS.md) · [Literature](research/LITERATURE.md) · [Roadmap](research/ROADMAP.md)

## Help find groundwater records in MENA and Africa

The [Gafsa drilling records](https://catalog.agridata.tn/dataset/les-puits-profonds-realises-en-2018-dans-la-region-de-gafsa) include three boreholes marked as failed. The files we checked lack coordinates, which we need to compare drilling outcomes with satellite imagery and geological maps.

One way to help is to search for a companion dataset. [Tunisia Open Data MCP](https://github.com/aymenbelarbi/tunisia-open-data-mcp) is an optional tool that lets an AI assistant search Tunisian public data portals, including AgriData. After following the project's setup guide, try this prompt with `tn-opendata-mcp` enabled.

> Search AgriData for “puits profonds” and “forages” in Gafsa. Look for records that share borehole identifiers with the 2018 drilling files. Report which files include coordinates, yield and failed drilling outcomes. Include the original source links and licence terms. Flag any fields you could not verify.

Check matches against the original files. If you find a promising source, [open a research issue](https://github.com/Wassimply/project-alma/issues/new?template=research.md) with the dataset link and matching field names. Keep precise well locations out of public issues.

## Four parts

| Part | What it does | Status |
| --- | --- | --- |
| [ALMA Earth](https://wassimply.github.io/project-alma/#earth) | Will study the surface and the geology | Proposed |
| [ALMA Sense](https://wassimply.github.io/project-alma/#sense) | Will study affordable ground instruments beside professional ones | Proposed |
| [ALMA Intelligence](https://wassimply.github.io/project-alma/#research/intelligence) | Will test how to combine them | Proposed |
| [ALMA Flow](docs/FLOW.md) | Keeps our earlier work on irrigation, pipe leaks and pump sounds | Laboratory, simulation and synthetic results |

## Proposed field kit

[![Proposed field kit with a hub, a battery, a three-direction listening sensor, a resistivity receiver with cable reels and electrodes, and a phone](docs/field-kit.jpg)](https://wassimply.github.io/project-alma/#sense/kit)

[See it in 3D](https://wassimply.github.io/project-alma/#sense/kit) · [Design notes](hardware/FIELD-KIT.md) · [Download GLB](docs/field-kit.glb) · [Ground methods compared](research/SENSING.md)

The field kit is a design concept for comparing ground measurements with records from known wells. Each sensing module has to pass a test beside a professional instrument before anyone relies on it.

### A printable case for the listening sensors

[![Animation of the proposed sensor case: three sensors drop into a round base, clamps hold them, a lid closes, three bolts level it, and each sensor lights up for the direction it would feel](docs/sensor-case.gif)](https://wassimply.github.io/project-alma/#sense/case)

[See it in 3D](https://wassimply.github.io/project-alma/#sense/case) · [Print files and build notes](hardware/sensor-case/README.md) · [Download GLB](docs/sensor-case.glb)

The proposed case holds three vibration sensors at right angles. The first milestone is a printed prototype tested against a reference instrument. The design estimate is about 17 m of shallow structure in firm soil. Reaching the 100 m research target would require a different sensor and field calibration. The shaking in the animation is exaggerated.

## Papers and technical reports

The [complete library](docs/publications.html) includes ten numbered studies, three foundational documents, a Tunisia protocol and four ALMA Flow publications. The [searchable edition](https://wassimply.github.io/project-alma/#papers) includes citations. Study 07 remains an unpublished development pilot. The [evidence review](research/study11/REVIEW.md) covers the studies that informed the Ethiopia comparison.

## What we will not do

- Publish a drilling point. Maps show broad areas with their uncertainty.
- Release a map of a place in the region without its water authority and a hydrogeologist.
- Publish well positions, owners' names or community locations.
- Claim that a promising area means safe water, a lasting well or a site to drill.

## Maintainers and contributors

[Wassim Zoghlami](https://www.linkedin.com/in/wassimzoghlami/) is ALMA’s founding researcher and maintainer. ALMA is independent, with no registered legal entity, institutional affiliation or confirmed funding. See [all contributors](https://github.com/Wassimply/project-alma/graphs/contributors) or [join the research](CONTRIBUTING.md). We welcome field observations, reproducibility checks and improvements to the open-source tools.

## Start the app

Use Node.js 22.13+ or 24 LTS. The app has no npm dependencies.

```sh
npm start
```

Open [localhost](http://127.0.0.1:4173). The site is in English, French and Arabic. It holds the groundwater experiments, the 3D valley and field kit, the papers and notebooks, and the ALMA Flow pages. To present without a server or Wi-Fi, download [the standalone HTML](https://raw.githubusercontent.com/Wassimply/project-alma/main/docs/index.html) and open it in a browser. GitHub Pages serves the same file. Run `npm run build` to regenerate it from tracked inputs.

### Use your own API key

This is only for the ALMA AI assistant in ALMA Flow. The groundwater work needs no key.

The [public demo](https://wassimply.github.io/project-alma/#assistant), downloaded HTML, `npm start` and `npm run dev` let you read the saved report and copy a prompt without using API credits. They ignore any API key in the environment or in a file. Never paste a key into the web page or field notes.

For live analysis you need your own OpenAI project with [GPT-6.3 Astra access](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and API billing.

1. [Download the repository](https://github.com/Wassimply/project-alma/archive/refs/heads/main.zip), unzip it and open a terminal in the project folder with Node.js 22.13 or newer.
2. Run `npm run live`. Enter your key at the hidden prompt. The local server keeps it in memory for this session. The browser never receives it.
3. Open the local link printed in the terminal. Review the data, check the billing box and select **Run analysis**. Each submission requires fresh consent. Use a private computer and keep the server on localhost.
4. Press Ctrl+C in the terminal when finished. Closing the browser tab alone leaves the server running.

Each confirmed analysis sends the simulated records, your note and selected files from your computer to the OpenAI Responses API with response storage disabled. Charges apply to the project associated with the key. Use consented, non-sensitive media only. Photos and audio are inline. MP4 uses a hosted file with one-hour expiry and an immediate deletion attempt. The report remains in the browser tab until reload or a new run. See [OpenAI’s guidance on key safety](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety).

## Reproduce the evaluation

### Groundwater checks

```sh
python3 research/position_only.py wells.json
python3 research/layouts.py
```

The first command downloads the open well records from the South Australian government the first time it runs. Both need NumPy and SciPy. Well positions stay on your computer.

### ALMA Flow

The saved runs J01–J13 and P01–P12 report the model identifier `gpt-6.3-astra`. Keep the exact model ID, prompt, request settings and responses with each replication. The pipe study uses conventional classifiers.

These commands are offline and do not call a model. The Python scorers require Python 3.10+ with no extra packages.

```sh
npm test
node evals/run.js
python3 evals/score.py
node evals/pumps.js
python3 evals/pump_score.py
python3 evals/pipes/benchmark.py
python3 evals/pipes/shift.py
node evals/survey/plan.js
python3 -m unittest discover -s test
```

The runner verifies that the byte representation of each request matches the stored digest. The scorer checks every required field and compares the computed table with the stored scores. The [library](https://wassimply.github.io/project-alma/#notebooks) links to the public notebooks. Notebooks 01–06 can fetch the repository from Colab. For the whole series use Python 3.12 and a trusted checkout.

The replay uses a clean export of Git HEAD. It runs the notebooks in the [offline list](scripts/replay_notebooks.py) from saved material. Notebook 07 omits sections that depend on local observations. Notebook 05 needs the original WaterConnect cache for offline execution. Fresh acquisition and model refits are separate procedures.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/replay_notebooks.py
# Optional with the matching local snapshot
.venv/bin/python scripts/replay_notebooks.py --position-cache data/cache/south-australia-wells.json
```

[Environment snapshot](requirements-lock.txt) records the original macOS notebook packages. Use `requirements.txt` for other systems. To regenerate the PDF drafts, install ReportLab 4.4.10, FontTools and Brotli, then run `python evals/papers.py`, `python evals/paper.py`, `python evals/paper.py groundwater` and `python evals/proposal_pdf.py`. Regenerating fixture images with other plotting versions may change the PNG bytes. Use the committed stimuli for exact request checks.

**Paid replication** uses a separate command-line workflow. In the evaluation workflow below, only scripts launched with `--live` read `OPENAI_API_KEY` from the shell or an ignored local `.env` following [.env.example](.env.example). They can also read a dotenv file referenced by `ALMA_KEY_FILE` in that local file. These commands create a separate run for 13 inputs, two requests at a time. Each response is capped at 1,200 output tokens. Existing predictions are verified and skipped. A model alias can change and outputs may vary.

```sh
node evals/run.js --live --run=replication
python3 evals/score.py --run replication --write
```

The separate MIMII run is optional and paid. Use `node evals/pumps.js --live --run=replication` for 12 requests capped at 650 output tokens each, then `python3 evals/pump_score.py --run replication --write`. The model gets the first-channel audio in order without archive names, IDs or class labels.

[MIT license](LICENSE) for original Project ALMA code. [Geist Sans and Geist Mono](https://vercel.com/font) from Vercel’s `geist` package v1.10.0 are bundled under the [SIL Open Font License](public/fonts/LICENSE.txt). The [MIMII audio extracts and derived plots](evals/mimii/README.md) remain under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), including those embedded in the site and notebook. The well scores and counts are computed from [WaterConnect Groundwater Data](https://www.waterconnect.sa.gov.au/Systems/GD), © Crown in right of the State of South Australia, under [CC BY 3.0 Australia](https://creativecommons.org/licenses/by/3.0/au/). Well positions are not redistributed here. The other sources and their terms are in the [dataset inventory](research/DATASETS.md). The underlying hosted model is a separate service. To propose work, [open a research issue](https://github.com/Wassimply/project-alma/issues/new?template=research.md).
