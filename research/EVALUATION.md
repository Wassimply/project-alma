# How the models will be judged

Draft, 22 December 2026. Not reviewed by a hydrogeologist yet. Everything here is **proposed**, except where it says a check was already run.

## The answer in short

1. **Every score must beat a map that knows only where existing wells are.** That simple baseline is stronger than it sounds.
2. **We count separate areas, not wells.** Wells in one valley share geology, so 25 of them are not 25 independent tests.
3. **AI is tested against a good simple model on identical inputs.** Otherwise a win could come from the better data.
4. **Language models get one planned test as predictors.** Their safer job is reading old well reports.
5. **Records of past wells can only show that a model re-ranks places people already chose to drill.** Predictions sealed before drilling are a stronger test, but they still cover only places the agency chose.

**Words used here.** *AUC:* the chance that a good well is ranked above a poor one, where 0.5 is guessing. *Baseline:* the simple method a new one must beat. *Fold:* one share of the data held back for testing. *Leakage:* the answer slipping into the inputs. *Null result:* a fair test that found no useful gain. *Rung:* one step of the ladder from A to E. *Gradient boosting:* a strong simple model made of many small decision trees. *Embeddings:* ready-made summaries of satellite images, produced by a large AI model. *Range:* the values that still fit the data, at 95% confidence. *Calibration:* whether things given a 70% chance happen about 70% of the time.

## What we predict

These are five separate questions. A map that answers one says nothing about the others.

| Question | Measured by | Scored? |
| --- | --- | --- |
| **Occurrence.** Is there usable groundwater? | Wet or dry hole | Only where failures are recorded |
| **Productivity.** How much can a well give? | Yield against a threshold set by use. Better, yield per metre of drawdown | **Main target** |
| **Quality.** Is it fresh enough? | Dissolved salts or conductivity | Yes, separately. Salt is not the only risk, so it never means "safe to drink" |
| **Accessibility.** How deep is it? | Depth to water, well depth | Yes, separately |
| **Sustainability.** Can pumping last? | Water levels and pumping over years | **Not scored.** A drilling record is one moment. Shown as a warning layer |

**The threshold is set by use, by a hydrogeologist, before any result.** For example, 0.2 L/s may be enough for a hand pump, while irrigation needs several L/s.

## The experiments, made testable

The first plan was a ladder of five experiments, A to E. Four changes make it able to answer the question.

| Rung | Inputs | Compared with |
| --- | --- | --- |
| **A0** *(added)* | Position only. Rainfall only. Elevation only. Average success per rock type. Nearest well. An expert-weighted map | Chance |
| **A1** | Satellite, terrain and climate layers, chosen by hand | Best of A0 |
| **A2** *(added)* | Satellite embeddings instead of hand-chosen inputs | A1 |
| **B** | A1 + mapped rock type and faults | A1. The gain must also hold when both are given position, because a rock unit marks a region too |
| **C** | B + existing professional geophysics | B |
| **D** | B + affordable ground sensors | Luck first. Then map B **and** a professional instrument, on the same pairs |
| **E** | Best inputs + multimodal AI | Gradient boosting on the **same information**, **and** hydrogeologists given the same files |

For E, images and text are first turned into numbers by an open model, so the simple model can use them too.

**Change 1: A0 comes first.** Otherwise experiment A takes credit for wells that resemble their neighbours.

**Change 2: every comparison uses the same wells, folds and model.** A was planned in one country and C in another. Subtracting those scores would measure the country, not the input.

**Change 3: D is a test on pairs, not a map score.** Showing a 0.05 gain on a map would need about 1,000 wells in 40 areas, each with a sensor reading. Hidden pairs ask a simpler question: is the sensor clearly useful by itself? 42 pairs (84 readings) can show a sensor that is right 70% of the time. They would miss one that is right 60% of the time about two times in three.

**Hiding the answer is not enough.** A working well often has a pump, pipes, a power line and green fields. A failed one often has none, and the crew can see that. So:

- No well is used in two pairs, and pairs are spread over as many separate places as possible. The 27 of 42 rule assumes independent pairs. If all 42 came from 7 places that share some luck, luck alone could pass about 9% of the time instead of 4%.
- Both wells in a pair must look alike on the ground.
- Both are measured at the same distance, clear of metal and power lines.
- The analyst sees only numbered readings.
- The crew writes down its own guess first. If those guesses do as well as the sensor, the sensor gets no credit.
- Salt is measured again on the same visit where water can be sampled.

**Change 4: E is a two-by-two test.** Simple and best inputs, each with a simple model and with multimodal AI. This separates better data from better AI.

## Why position matters: a check already run

*Our result, as a planning check.* In arid South Australia, 6,539 water wells have a yield or are marked dry, after two uranium mines are left out. A model that knew **only the wells' positions** tried to rank those above the median yield over those below.

| How the test wells were held out | Typical distance to the nearest training well | AUC |
| --- | --- | --- |
| At random | 1 km | **0.79** |
| 50 km blocks | 15 km | **0.71** |
| 100 km blocks | 24 km | 0.69 |
| 300 km blocks | 62 km | 0.65 |
| Learned from wells before 2000, tested on 1,798 later ones | | **0.63** |

Setting the threshold anywhere from 0.2 to 3 L/s changes these scores by up to about 0.05. The largest change is on the later wells, which fall from 0.63 to 0.58 at 0.2 L/s.

**What it means.** On the same 6,539 wells, the way the test is set up moves the score by 0.13. The gains we hope for are 0.03 to 0.05. The later wells are a smaller and different set, so their 0.63 cannot be set directly against the 0.79. Tested at random, those same later wells score 0.75 ([notebook](../notebooks/05_position_baseline.ipynb)). A map reported at 0.79 on a random split may know nothing except where its neighbours are. Anyone can rerun this with [position_only.py](position_only.py).

**Two more warnings from the same wells.**

- **Well depth alone scores 0.68.** So a map could learn how wells were built, and not where water is.
- **Areas 50 km apart are not fully separate.** Their average yields still resemble each other up to about 300 km apart.

## How the data are split

| Test | Used for |
| --- | --- |
| **Whole areas held out** (50 km squares, repeated with 100 km, and with 300 km in South Australia) | The main score. Every range is shown, and the widest one decides |
| **A whole region outside the planning area**, its yields not looked at until the end | The final check |
| **Trained on old wells, tested on later ones** | Closest to real use |
| Random split | Shown beside the others, never alone |

Every score states the block size and the distance to the nearest training well.

## Keeping the answer out of the inputs

| Trap | Rule |
| --- | --- |
| Greenness and farmland show where people already pump | Most wells are older than the satellites. In South Australia about 13% are recorded as drilled since Sentinel began in 2014, and 11% since AlphaEarth's data began in 2017. Another 20% have no date. So hand-chosen inputs use Landsat images from before drilling where they exist. Sentinel and embedding results are also scored on wells drilled after the image, and that score is printed beside the main one. Every test is repeated with a ring around each well removed |
| Water-table models, recharge maps, soil maps and some productivity maps are built from the same inputs or from boreholes | Kept out of the main models. Tested separately |
| Embeddings encode location | Test whether each input set can predict position |
| Sensors were only used at promising sites | Add a control that knows only **whether** a survey exists. Repeat with sensor values shuffled |
| All wells were sited by someone, often using geophysics | Record how each site was chosen. Where geophysics chose it, a null for geophysics proves little |
| Yield also depends on the well: its depth, width, pump and purpose | Never used as inputs, because nobody knows them before drilling. We report how well they predict yield by themselves. The main result is repeated for wells of similar depth and, where recorded, similar purpose |
| Failed wells often go unrecorded | Never replace them with random points in a main result. Never read a zero as dry unless the source says so |
| Hidden pairs and folds chosen after seeing results | Fixed and dated in a public protocol first |

## Models

Everything except paid language models runs free on an ordinary laptop. We checked licences on 22 December 2026.

| Role | Model | Note |
| --- | --- | --- |
| Main model, under about 200 wells | Regularised logistic regression, at most about 10 inputs | |
| Main model, larger sets | Random forest and gradient boosting (scikit-learn, LightGBM) | The bar every AI model must clear |
| Strong location baseline | Kriging or a Gaussian process | Best or close to best on 29 spatial test boards in one 2026 comparison |
| Extra competitor | TabICLv2 (`jingang/TabICL`, BSD-3) | Weaker when whole groups are held out |
| Geospatial foundation models, used through their ready-made embeddings | AlphaEarth (`GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`, CC BY 4.0), then Tessera (`geotessera/TESSERA-V-1.1`) as a second source. Prithvi-EO 2.0 and TerraMind wait until A2 shows a real gain | AlphaEarth was trained to reproduce terrain, climate and gravity too, so it is **not** "satellite only" |
| Combining the sources (feature fusion) | Two ways, both tested. One model sees all inputs at once. Or one model per source, then a simple combiner | The second may cope better when some wells lack a sensor reading. Proposed, not tested |
| Signal processing and spectral analysis | hvsrpy for listening. pyGIMLi or ResIPy for resistivity, not checked yet | Turns raw recordings into depths and layers before any model sees them |
| Multimodal language model | Not chosen yet | The protocol names the exact dated identifier before the run |
| **Excluded** | OlmoEarth (`allenai/OlmoEarth-v1_3-Base`) | Its licence bars extractive uses and names drilling. Needs written permission |
| **Research only** | TabPFN (`Prior-Labs/tabpfn_2_5`, `tabpfn_3`, `tabpfn_3_5`), Google TabFM (`google/tabfm-1.1.0-pytorch`) | Licences bar production use |

**Model-agnostic by design.** Each model reads the same table and writes the same prediction file, so any can be swapped. Every run records the exact model identifier, version or commit, date, settings, input file checksum, prompt and cost.

## Multimodal language models: three separate jobs

| Job | What it does | Rule |
| --- | --- | --- |
| **E1. Reader** | Turns scanned French and Arabic well reports into tables | Every value keeps its page image and quote. A person checks a sample. Restricted files stay on local models |
| **E2. Predictor** | Ranks the same hidden sites as the simple model | **One** planned round. Place names and coordinates removed first, then restored to see what changes |
| **E3. Assistant** | Runs the tools and drafts explanations, while the simple models make the numbers | Never states a drilling point |

**The memory problem.** A model may have seen published wells during training. So E2 uses unpublished or newly drilled wells where possible, removes names and places, and reports separately on wells from before and after the model's training date.

**Pass mark for E2.** The same rule as every map test, against gradient boosting on the same information in unseen areas. If it is rejected, language models make no predictions and keep the reading job (E1) and the assistant job (E3). If there is no clear answer, we publish that and the question stays open.

## Uncertainty

- **Every map cell shows a range, not one number.** The range is checked: when the map says 90%, the truth should fall inside about 90% of the time **in areas it never saw**. Standard methods reached only about 85 to 87% in published spatial tests.
- **Cells unlike the training data are left blank.** So are rock types with no training wells.
- **Scores reported together:** AUC gain with its range, calibration, and boreholes needed per successful well, compared with local practice.

## How many wells

We use 500 wells as a **planning assumption for a strong claim**, not as an entry rule. Smaller studies are welcome if they print their limits.

From [layouts.py](layouts.py), for a true AUC gain of 0.05. Each range runs from cautious to hopeful guesses about how alike the two maps' errors are.

| Test wells | Areas | Chance of showing the gain | Chance of a clear "no useful gain" when there is none | What may be said |
| --- | --- | --- | --- | --- |
| 200 | 10 | 29 to 69% | 12 to 30% | "Exploratory" |
| 500 | 20 | 50 to 97% | 20 to 63% | "Suggestive" |
| 480 | 40 | 60 to 99% | 27 to 68% | "Evidence", if the whole range is above zero |
| 1,000 | 40 | 78 to 100% | 36 to 90% | "Evidence", same condition |

- **A claim needs at least 40 areas of 50 km.** Spreading the same number of wells over more areas makes the test stronger. The range is also worked out with larger areas.
- **Experiment E needs more: about 1,200 wells in 60 areas.** An AI model and a simple model make less similar errors, so comparing them is noisier. The table above is for two versions of the same map.
- **Very small studies mostly miss real effects.** With 59 wells, treated as fully independent, a true gain of 0.05 would show about 15% of the time ([power.py](power.py)).
- **"It does not help" also needs data.** Many tests will end as "no answer". Each one prints this chance beforehand.

## Rules for calling a result

| Result | Rule |
| --- | --- |
| **Supported** | The whole range is above zero, and its top reaches 0.03 or more. For the main result, the measured gain in the untouched region must also be above zero, and must still be there when both maps are given position |
| **Rejected** (no useful gain) | The whole range lies below 0.03 |
| **No answer** | Anything else. Published as such |

**A supported gain may still be small.** The measured gain and its range are always printed. We call a gain useful only if the whole range is above 0.03.

**One main result only: does geology add to satellite, terrain and climate layers for yield (B against A1), in shallow, recharged aquifers?** A hydrogeologist separates these from deep fossil aquifers before any result, and the two are never pooled. Everything else is labelled exploratory. With four comparisons on the four scored targets, the chance of at least one false alarm would be about one in three, if they were independent.

**This sentence goes beside every score from past wells:** *"This tests re-ranking of places people already chose to drill. It does not show that new water was found, or that the method beats a hydrogeologist."*
