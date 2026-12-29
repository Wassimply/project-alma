# Study 08 · Which measurements help find groundwater?

[GPT-6.3 Astra analysis](astra/README.md) · [Working paper](../../docs/study-08.pdf) · [Interactive report and cost calculator](../../results/groundwater/fieldbench/study-08.html) · [Executed notebook](../../notebooks/12_field_benchmarks.ipynb) · [Study protocol](PROTOCOL.md) · [Source register](SOURCES.md) · [Results](../../results/groundwater/fieldbench/)

**Electrical surveys are the strongest lead for the next discovery experiment.** A simple rule based on the width of a conductive anomaly matched a trained model in Côte d’Ivoire. The ground recorder also showed promise for measuring subsurface structure. The best clue for water quality in Iraq was the known depth of an existing well.

We want to help communities in the Middle East and North Africa find new sources of usable water. The next step is independent testing with public data. **Neither decision is ready for field validation in Tunisia.** The discovery study needs reliable dry-hole records with geophysics. The quality study needs more independent wells with dates, depth and directly measured chemistry.

![Success counts on equally sized shortlists in Côte d’Ivoire, Kenya and Iraq](../../results/groundwater/fieldbench/shortlists.png)

## What we counted

Imagine a survey team can inspect about a quarter of the candidates in each area. We asked which method would select more successful sites from historical records. We rounded the quota up within each group of at least four candidates. Each method saw the same candidate list in its comparison.

- **Discovery** asks whether a drilling attempt encounters water at the planned depth. Where logs were incomplete we tested two narrower outcomes, a positive reported rate or a record showing yield rather than dry status. Zero flow or a dry status years later can have other causes.
- **Quality** asks which existing wells to sample. We used a proposed screening limit of 2,000 mg/L total dissolved solids (TDS), the upper boundary of the slight to moderate restriction category in [FAO Table 1](https://www.fao.org/4/T0234e/T0234E01.htm). Suitable irrigation also depends on crop, soil, drainage, water demand, flow, sodium and other chemistry. Livestock and domestic supplies require their own evidence. We made no safety or combined suitability rating.
- **Measurement** asks whether a sensor can reproduce a reference observation. Reliable ground resonance can support a geological survey. On its own it cannot establish water presence, flow or salinity.

The older ALMA percentage measured which well in a pair had greater flow. The fractions below count successes among a fixed number of selections. They answer different questions and cannot be compared as an increase in accuracy.

## 1 · Groundwater discovery

### Bagoué, Côte d’Ivoire

The [public archive](https://zenodo.org/records/5571534) contained two identical copies of a 431-row table. Of these boreholes, 370 reported flow and 61 reported zero. The authors say the coordinates were altered for privacy. We used them only to keep repeated location tokens together, joined duplicate electrical records into the same group, and balanced those groups across ten artificial partitions. With six training splits, every prediction came from a fit that excluded its partition.

| Method | Flow above zero, out of 110 | Flow above 1 m³/h, out of 110 |
|---|---:|---:|
| Expected from uniform selection | 94.5 | 55.4 |
| Rock class model | 101 | 78 |
| Width alone | 110 | 101 |
| Width × magnitude rule | 110 | 106 |
| Width and magnitude model | 110 | 106 |
| Six electrical features | 110 | 107 |

**How much did the model add?** The electrical model selected nine more positive-flow wells than the rock model. Once we compared it with the simple width rule, the gain was zero. For the more demanding flow target it gained one selection over the product rule. We tested that target and the simpler rules after seeing the first scores. Width describes the horizontal extent of a conductive zone. Magnitude describes the resistivity contrast. See [Kouadio et al.](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2021WR031623).

**Why check for leakage?** The supplied fracture index is zero or missing in 60 of 61 zero-flow rows and positive in all 370 positive-flow rows. Another derived field, ohmic area, is zero or missing in 56 zero-flow rows. We cannot verify the timing of every interpreted feature. Omitting both still produced 110 positive-flow picks with width and magnitude. The archive contains 271 preprocessed profiling spreadsheets, without an established one-to-one mapping to all 431 outcomes. Recomputing the predictors from independently selected raw profiles remains necessary.

**A harder check.** We held out each of four rock classes and excluded training rows with a test coordinate token or identical width–magnitude pair. In 109 selections stratified by rock, the two-feature model selected 109 positive rates, including 101 above 1 m³/h in the separate higher-flow task. The simple product rule selected 109 and 96, respectively. This tests changes in rock class within a single dataset. No area-based uncertainty claim follows from masked geography.

The six-feature model’s mean absolute flow error was 0.43 m³/h versus 1.28 for rock class. Flow test duration and drawdown are absent from the main table, so a reported rate does not establish sustainable supply. [Grouped predictions](../../results/groundwater/fieldbench/bagoue.csv) · [Reduced inputs](../../results/groundwater/fieldbench/sensitivity.json) · [Rule and rock checks](../../results/groundwater/fieldbench/challenge.json)

### Transfer from South Australia to northern Kenya

We fitted a separate terrain model on 2,083 dated Australian development records and froze all Kenyan predictions before calculating scores. The model used elevation and relief at four scales. The comparator favoured sites lower than their surroundings. The two countries use different terrain products. This checks one transferable map method. The Kenyan inventory could not validate the Bagoué electrical result.

| Check | Result |
|---|---|
| Inventory | 1,414 water points, 465 unique locations with positive recorded depth after excluding repeats |
| Evidence | 260 with reported yield, 40 coded dry without conflicting water evidence, 165 unresolved |
| Comparable groups | 285 scoreable points in 22 squares, 246 with yield |
| Equal quota | 74 of 81 with yield for the model, 69 of 81 for the terrain rule |
| Extra successes per 100 | +6.2, with a paired 95% interval from −3.3 to +15.9 |
| Remove one square | Gains range from +3.8 to +8.9 per 100 |
| Include unresolved locations | Under extreme assignments the difference in a new 123-pick comparison ranges from −21.1 to +39.0 per 100 |

The base rate was already 86.3%. Only four retained negatives explicitly said “dry hole”. The model predicted 98.8% success on average and its overall ranking AUC was 0.538. Its confidence was too high. Five nearby versus five distant training examples yielded 72 successes each. We cannot treat 74/81 as the probability that a new well will succeed.

Separately, [JICA’s Turkana report](https://openjicareport.jica.go.jp/pdf/12246922_02.pdf#page=168) recorded 27 attempts at 25 named sites, seven dry attempts and 19 numeric tests among the 20 water finds. Only 20 rows could even be linked by an unambiguous name. The planning coordinates represent survey areas. We kept these reports separate. None of the 173 geolocated Rural Focus soundings was within 100 m of an inventory point.

[Kenya protocol](KENYA.md) · [Kenya results](../../results/groundwater/fieldbench/kenya.json)

### Australian development check

From 78,519 development records, 5,547 had positive recorded depth and dates from 2019 onward. Removing 152 rows with repeated coordinates left 1,750 positive, 349 dry and 3,296 unresolved records. We excluded conflicting status and measurement combinations. Of the 347 negatives with model coverage, 280 came from a single square. No sealed or reserved outcome file was loaded.

On the 1,998 eligible records, five nearby training wells yielded 436 successes in 518 picks. Satellite information and terrain together selected 446, and adding previously generated AI rock attributes selected 450. A position model alone selected 469. The nominal gain over the five-well comparison from position disappeared when one area was removed. Study 06 supplied the archived AI attributes and satellite inputs. We did not rerun those readers. [Detailed Australian results](../../results/groundwater/fieldbench/australia.json)

## 2 · Water quality

### Maysan, Iraq

The [Maysan dataset](https://data.mendeley.com/datasets/rg23vtdw8s/1) contains 125 wells. We retained the shallower well at one repeated coordinate. Of 124 distinct points, 120 in ten eligible squares provided 22 qualifying samples. We used the satellite observations from February and July 2018, preceding the reported 2019–24 sampling period. There were 110 distinct points with both satellite seasons available. Individual sample dates were unavailable, so we did not assign rainfall or sampling seasons.

| Input | Passing wells out of 34 | Mean absolute TDS error, mg/L |
|---|---:|---:|
| Five nearest training wells | 6 | 1,704 |
| Position | 7 | 1,513 |
| Terrain | 5 | 1,591 |
| Both Sentinel-2 seasons | 8 | 1,537 |
| Terrain and Sentinel-2 | 9 | 1,519 |
| Terrain, Sentinel-2 and well depth | 9 | 1,488 |
| Existing well depth | 11 | 1,366 |

Depth gained 14.7 qualifying wells per 100 tests against the five-well rule. The 95% interval was −3.8 to +34.4. The baseline has many tied scores. Averaging over all possible tie breaks gives 8.5 expected passes instead of the six from the fixed seed, versus 11.1 for depth. Removing all flagged samples left only 68 eligible wells and 19 picks. Depth selected four passes and the two-season model selected five. Quality flags use chemistry, so this is a sensitivity check only.

Depth is known for an existing well. It cannot tell us where to drill without more evidence. A terrain model trained on California data selected six of 34 in Iraq against ten using a simple higher-elevation rule. Of the 124 target sites, 111 fell outside the training elevation range. [Iraq predictions](../../results/groundwater/fieldbench/maysan.csv) · [Transfer](../../results/groundwater/fieldbench/transfer.json)

### California and Kenya

We retained 94 reported TDS values among 143 California observations and excluded 49 estimates derived from conductivity. Choosing the shallowest screen at each location left 78 sites. We matched 48 to an electrical profile within 300 m with at least half of the screened interval resolved. The median offset was 110 m. Only three samples were from years after the 2016 survey. This is an analysis of historical association.

Only three of the 43 eligible wells met the limit. With 14 tests, terrain and screen depth selected two, as did adding electrical data. Mean absolute TDS error fell from 6,523 to 5,945 mg/L. The larger USGS release was used only to check overlap. We excluded published maps derived from test chemistry.

The Kenyan laboratory inventory yielded 78 unique matches within 25 m. Only 37 fell in eligible groups. Applying the Iraq terrain model selected 12 of 13 below the separate 2,000 ppm boundary, the same as the elevation rule. Five nearby and five distant examples each selected ten. Just six sites qualified for the equal-quota depth comparison. Of the 78 matches, 65 had TDS-to-conductivity ratios within 2% of their median. Conversion from conductivity is possible. We kept these results separate from the primary measured-TDS comparison.

## 3 · Ground sensing and multimodal AI

![Recording duration, resonance and repeatability](../../results/groundwater/fieldbench/recordings.png)

The [published Madagascar study](https://www.sciencedirect.com/science/article/pii/S0926985125002538) describes 41 survey points and 30-minute recordings at 250 Hz. The [available archive](https://zenodo.org/records/12570786) has 38 distinct raw files with 240,000 samples per axis at 200 Hz, or **20 minutes each**. It has 37 electrical models. We required identical profile positions and consistent station names, yielding 35 matches. The archived files lack an independent well chemistry and drilling outcome table for this comparison. The survey coordinates come from the accompanying tables because the waveform headers report no GPS.

We cut centred windows, estimated the horizontal-to-vertical spectral ratio (H/V) over 1–40 Hz using 20-second segments, and dropped the loudest 15%. The full duration reproduced 33 of 38 published picks within 20%, up from 26 at 250 seconds. Median disagreement between the halves of the log spectra fell from 0.176 to 0.097. The median frequency error was 0.051 octaves against 0.509 for readings reassigned within lines. Rank correlation between peak frequency and 10–40 m resistivity was 0.30. These are signal checks using the authors’ processing of the same records. No verified groundwater outcome follows.

**GPT-6.3 Astra.** We reran the comparisons through the API. Of 38 Madagascar stations, Astra matched 3 reported peaks from accelerated audio and 33 from frequency plots. Separate WAV files gave 1 match at ten minutes and 3 at twenty. In four New York surveys, it matched 14 of 122 from audio and 104 from plots. The best simple peak rule matched 34 in Madagascar and 99 in New York. The evidence supports using processed signals, while the value of AI beyond numerical methods remains uncertain.

On California resistivity images, Astra chose the less saline well in 16 of 24 pairs. It chose the same site in both orders for all 24. Its individual probability estimates selected none of the three wells below the screening limit in 14 picks. The full numerical model selected two, with or without the additional Astra score.

[API study, comparisons and caveats](astra/README.md) · [API results](../../results/groundwater/fieldbench/astra/summary.json) · [New York replication](../../results/groundwater/fieldbench/astra/transfer.json)

**Earlier comparator.** The archived offline run is preserved separately for audit. It gave a constant score on single images, matched 1/38 peaks from audio and selected the less saline well in 10/24 pairs in each order.

[Waveform audit](../../results/groundwater/fieldbench/madagascar.csv) · [Reader and settings](../../results/groundwater/fieldbench/reader.json) · [Pair checks](../../results/groundwater/fieldbench/pair_checks.csv)

## 4 · Decision and cost

For each study we require a reliable gain in an independent survey and lower cost per confirmed success over credible price ranges. Each comparison uses 10,000 paired resamples of whole areas with fixed predictions. These intervals describe variation over the observed groups. They omit training, model selection, missing data and survey design uncertainty. Artificial groups cannot validate geographic transfer.

If a baseline spends 100 units for 69 successes, the candidate can spend at most 107.25 units for 74 at the same unit cost. The Kenya point estimate therefore allows a **7.2%** premium. Its interval includes zero benefit. In Bagoué, the simple width rule and the trained electrical model tied, leaving no observed premium for additional modelling. Neither example is a local price quote. The [interactive calculator](../../results/groundwater/fieldbench/study-08.html) lets you change the assumed cost.

Budget every candidate’s screening, acquisition, staff and computation. Include failed attempts, drilling and completion for discovery, or sampling, transport and laboratory testing for existing wells. A free public archive does not establish the cost of repeating a survey. We have no reliable local pricing that resolves the uncertainty.

**Next discovery test.** Fix the width and width × magnitude rules before scoring them against the trained model on an independent survey. Require site coordinates, raw electrical profiles recorded before drilling, dry-hole logs, depths and pumping tests. Include profiles at unsuccessful sites. Document how access restrictions and surveyors’ choices influenced which sites were drilled.

**Next quality test.** Compare existing depth against terrain, seasonal imagery and measured electrical profiles on a new regional inventory with well depths, sampling dates, independently measured TDS and explicit reuse terms. Charge for every confirmation sample. Advance either study alone if it meets both criteria.

## Reproduction

The [notebook](../../notebooks/12_field_benchmarks.ipynb) rechecks saved predictions offline. See [SOURCES.md](SOURCES.md) for access, dependencies and commands to refit the models.
