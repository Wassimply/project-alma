# Project ALMA

**Open research on water security in the Middle East and North Africa**

[Website](https://wassimply.github.io/project-alma/) · [Research paper](output/pdf/ALMA-paper.pdf) · [Results](https://wassimply.github.io/project-alma/#research) · [Notebooks](https://wassimply.github.io/project-alma/#notebooks) · [Research agenda](docs/RESEARCH.md) · [Manifesto](https://wassimply.github.io/project-alma/#manifesto) · [Contribute](CONTRIBUTING.md)

Can farmers reduce irrigation water use while maintaining marketable yield? Project ALMA studies how field measurements, acoustic sensing and machine learning can help growers decide what to inspect when readings disagree. Our first case is drip-irrigated tomatoes in Tunisia.

**Research status.** We have tested a pipe classifier on laboratory measurements and evaluated a multimodal language model on industrial pump audio and synthetic farm cases. The proposed field trial has yet to enroll farms. We have no measured water savings or yield effects.

## Jendouba simulation

The [interactive farm](https://wassimply.github.io/project-alma/#overview) uses a [synthetic case](data/jendouba.json) describing 12 ha of mid-season tomatoes divided into four plots. In the [meter history](data/history.csv), consumption rises 39.7% from the first five-day average while pressure falls 34% and runtime holds at six hours. ALMA AI suggests verifying line pressure and discharge across plots before changes. The cause and recoverable water remain unknown.

The map is illustrative. The exercise has no live satellite feed, real pump recordings, confirmed leaks, harvest measurements or hardware controls. The river illustration and procedural ASCII surface are artwork. The farm records and parameter choices only support this simulation.

## Proposal: let each pipe be its own control

[![Cutaway of a tomato row with a recorder listening above a buried pipe](docs/survey.jpg)](https://wassimply.github.io/project-alma/#recorder-3d)

[Open the 3D survey](https://wassimply.github.io/project-alma/#recorder-3d) · [Read the paper (PDF)](output/pdf/ALMA-paper.pdf) · [Read the proposal (PDF)](output/pdf/ALMA-proposal.pdf)

In published laboratory recordings, changing the pipe layout altered the sound more than a leak did in [29 of 32 matched comparisons](results/pipes/shift.json). A detector trained on one farm may therefore fail on the next. We propose a survey that compares a buried line only with itself. A geophone stays planted at a marker for two recordings, one with the line holding pressure and one with the pressure released. The marker where the difference stands out is where a person digs and checks.

A [planning simulation](evals/survey/) sets the first target. It locates 97% of simulated leaks when repeated captures spread by 1.5 dB, 88% at 2 dB and 59% at 3 dB, with about one false alarm in a hundred intact lines. Its sound levels are assumptions. The recorder is unbuilt and nothing has been measured in soil.

## What we measured

| Experiment | Executed notebook | Inputs and scoring | Saved answers |
| --- | --- | --- | --- |
| 13 synthetic controls | [Farm records, charts and sounds](notebooks/01_evaluation.ipynb) | [Cases](evals/cases.json) · [Scorer](evals/score.py) | [J01–J13](results/baseline/) |
| 12 industrial comparisons | [Pump audio](notebooks/02_pumps.ipynb) | [Recordings](evals/mimii/) · [Scorer](evals/pump_score.py) | [P01–P12](results/pumps/baseline/) |
| 48 matched pairs from the same lab data | [Pipe layout against leak](notebooks/04_layout_shift.ipynb) | [Analysis](evals/pipes/shift.py) · [Survey simulation](evals/survey/) | [Distances](results/pipes/shift.json) |
| 40 lab scenarios | [Pipe layout transfer](notebooks/03_pipe_transfer.ipynb) | [280 traces and methods](evals/pipes/) · [Models](evals/pipes/benchmark.py) | [Predictions](results/pipes/scores.json) |

[Evaluation scripts](evals/) · [App tests](test/alma.test.js) · [Research tests](test/test_research.py) · [Automated checks](https://github.com/Wassimply/project-alma/actions/workflows/checks.yml)

### Can leak detection transfer between pipe layouts?

We trained lightweight offline models using [Aghashahi, Sela and Banks’ laboratory dataset](https://doi.org/10.17632/tbrnp6vrnj.1). A six-sensor nearest-neighbour detector found 32 of 32 induced leaks and raised one false alarm in eight intact controls with demand held out. All 40 nearest neighbours came from the same layout as the query. With a different layout the model raised seven false alarms. With both layout and demand held out it raised eight and missed one leak. [Results, limitations and calibration experiments](evals/pipes/README.md).

An exploratory [follow-up](evals/pipes/shift.py) measured how far each change moves the same six sensors. The median change was 9.6 dB per feature for a leak, 7.9 dB for demand and 13.2 dB for layout. An intact pipe in the other layout differed more than a leaking pipe in the same layout in 29 of 32 comparisons. With the same leak on both layouts the count was 25. Hydrophones gave 32 and then 15, so the effect depends on the sensor and on the comparison. No condition was recorded twice, so ordinary variation between recordings is unknown.

The [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) feature table combines spectra from pipe accelerometers, hydrophones and dynamic pressure sensors. These are measurements of one rig. This experiment used a nearest-neighbour classifier. The two studies below evaluated a multimodal language model.

### Real industrial recordings

We ran **12 comparisons on 16 [Hitachi MIMII](https://doi.org/10.5281/zenodo.3384388) recordings**. We presented each pair to the model without labels or filenames. On four normal/abnormal pairs played in both orders, it selected the labeled anomaly in **4/8 presentations**, matching an always-B rule. Only one pump ID was correct in both orders. Two of four normal-only pairs produced false alarms. There were no abstentions.

This small, correlated sample cannot determine farm reliability. An industrial anomaly label does not establish that a pump is leaking. [Pump notebook](notebooks/02_pumps.ipynb) · [Selection and attribution](evals/mimii/README.md) · [Predictions](results/pumps/baseline/)

### Synthetic controls

We scored one model response per structured case against [separate reference labels](evals/gold.json). The model received the decision rules. Cases reuse evidence across conditions.

| Modality | Full matches | Interpretation |
| --- | ---: | --- |
| Farm records | 8/8 | Arithmetic, changed runtime, label rotation, missing values and zero denominators |
| Chart images | 2/2 | Read labeled bars and identify a zone above field capacity |
| Synthetic sound pairs | 2/3 | Found both burst orders. Chose B when neither control contained a burst |

In [J01](results/baseline/J01.json) and [J02](results/baseline/J02.json), the daily volume rose by the same 39.7%. The model distinguished a higher flow rate in J01 from a longer runtime at steady flow in J02. This suggests a useful role in checking meter records. The false alarm in J13 is a reason to test more negative pairs. These small counts cannot establish accuracy on farms. No water savings have been measured. The [original narrative](data/astra-sample.json) has a different prompt and its [qualitative review](results/narrative-review.md) is separate.

- [Let each pipe be its own control](output/pdf/ALMA-paper.pdf), a research paper by [Wassim Zoghlami](https://de.linkedin.com/in/wassimzoghlami). Preprint, not peer reviewed
- [Evaluation working paper](output/pdf/ALMA-evaluation.pdf), [proposed field trial](output/pdf/ALMA-trial.pdf) and [ground survey proposal](output/pdf/ALMA-proposal.pdf), all working drafts that have not been peer reviewed
- [Research agenda and proposed experiments](docs/RESEARCH.md) · [Simulation walkthrough](docs/WALKTHROUGH.md)
- [Raw answers and scores](results/baseline/) and [stimulus construction](evals/fixtures.py)

## Field recorder · design concept

[Explore the 3D survey](https://wassimply.github.io/project-alma/#recorder-3d) · [Parts, budget and field protocol](hardware/README.md) · [Download GLB](docs/recorder.glb)

![Exploded view of the proposed recorder with geophone, converter, Raspberry Pi, battery and phone](docs/recorder.jpg)

The proposed single-channel recorder pairs a vertical geophone with a Raspberry Pi Zero 2 W, a differential converter and an existing smartphone. The phone would control recording over local Wi-Fi. The website simulates the survey step by step, including the readings, and calculates storage. Hardware assembly, signal conditioning, acquisition software and field validation are still open.

## Start the app

Use Node.js 22.13+ or 24 LTS. The app has no npm dependencies.

```sh
npm start
```

Open [localhost](http://127.0.0.1:4173). The English, French and Arabic views include a farm map, chart, inspection notes, report export and the research library. To present without a server or Wi-Fi, download [the standalone HTML](https://raw.githubusercontent.com/Wassimply/project-alma/main/docs/index.html) and open it in a browser. GitHub Pages serves the same file. Run `npm run build` to regenerate it from tracked inputs.

### Use your own API key

The [public demo](https://wassimply.github.io/project-alma/#assistant), downloaded HTML, `npm start` and `npm run dev` let you read the saved report and copy a prompt without using API credits. They ignore any API key in the environment or in a file. Never paste a key into the web page or field notes.

For live analysis you need your own OpenAI project with [GPT-6.3 Astra access](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and API billing.

1. [Download the repository](https://github.com/Wassimply/project-alma/archive/refs/heads/main.zip), unzip it and open a terminal in the project folder with Node.js 22.13 or newer.
2. Run `npm run live`. Enter your key at the hidden prompt. The local server keeps it in memory for this session. The browser never receives it.
3. Open the local link printed in the terminal. Review the data, check the billing box and select **Run analysis**. Each submission requires fresh consent. Use a private computer and keep the server on localhost.
4. Press Ctrl+C in the terminal when finished. Closing the browser tab alone leaves the server running.

Each confirmed analysis sends the simulated records, your note and selected files from your computer to the OpenAI Responses API with response storage disabled. Charges apply to the project associated with the key. Use consented, non-sensitive media only. Photos and audio are inline. MP4 uses a hosted file with one-hour expiry and an immediate deletion attempt. The report remains in the browser tab until reload or a new run. See [OpenAI’s guidance on key safety](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety).

## Reproduce the evaluation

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

The runner verifies that the byte representation of each request matches the stored digest. The scorer checks every required field and compares the computed table with the stored scores. Every notebook can be read on the [website](https://wassimply.github.io/project-alma/#notebooks) without an account. On Google Colab the first cell fetches this repository. To rerun all four on your computer, use Python 3.12.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/jupyter-execute --inplace notebooks/01_evaluation.ipynb
.venv/bin/jupyter-execute --inplace notebooks/02_pumps.ipynb
.venv/bin/jupyter-execute --inplace notebooks/03_pipe_transfer.ipynb
.venv/bin/jupyter-execute --inplace notebooks/04_layout_shift.ipynb
```

[Environment snapshot](requirements-lock.txt) records the original macOS notebook packages. Use `requirements.txt` for other systems. To regenerate the PDF drafts, install ReportLab 4.4.10, FontTools and Brotli, then run `python evals/papers.py` and `python evals/paper.py`. Regenerating fixture images with other plotting versions may change the PNG bytes. Use the committed stimuli for exact request checks.

**Paid replication** uses a separate command-line workflow. Only evaluation scripts launched with `--live` read `OPENAI_API_KEY` from the shell or an ignored local `.env` following [.env.example](.env.example). They can also read a dotenv file referenced by `ALMA_KEY_FILE` in that local file. These commands create a separate run for 13 inputs, two requests at a time. Each response is capped at 1,200 output tokens. Existing predictions are verified and skipped. A model alias can change and outputs may vary.

```sh
node evals/run.js --live --run=replication
python3 evals/score.py --run replication --write
```

The separate MIMII run is optional and paid. Use `node evals/pumps.js --live --run=replication` for 12 requests capped at 650 output tokens each, then `python3 evals/pump_score.py --run replication --write`. The model gets the first-channel audio in order without archive names, IDs or class labels.

## Open research roadmap

| Component | Current scope | Research question |
| --- | --- | --- |
| `alma-flow` | [Meter and ET calculations](lib/flow.js) | Can locally measured soil storage and rainfall improve short-horizon estimates? |
| `alma-field` | [Multimodal assistant](lib/astra.js) | When should a model abstain and request another observation? |
| `alma-acoustics` | [Lab classifiers](evals/pipes/) and [ground recorder concept](hardware/) | Can a geophone distinguish verified leaks from ordinary irrigation noise on an unseen farm? |
| `alma-earth` | Supplied NDVI and NDMI only | How often do optical and field observations disagree after quality screening? |
| `alma-mcp` | Proposed | Which read-only observations need tools with explicit provenance? |
| `alma-robotics` | Future research | How should a grower authorize and independently verify any intervention? |

[MIT license](LICENSE) for original Project ALMA code. [Geist Sans and Geist Mono](https://vercel.com/font) from Vercel’s `geist` package v1.10.0 are bundled under the [SIL Open Font License](public/fonts/LICENSE.txt). The [MIMII audio extracts and derived plots](evals/mimii/README.md) remain under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), including those embedded in the site and notebook. The underlying hosted model is a separate service. To propose work, [open a research issue](https://github.com/Wassimply/project-alma/issues/new?template=research.md).
