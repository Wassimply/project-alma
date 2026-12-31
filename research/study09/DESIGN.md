# Study 09 · Approved design before the source audit

**Study question.** With the same money for surveying, drilling or sampling, can teams across MENA and Africa identify more sites that meet a defined water target? The primary comparison is between decisions on the same candidates. A good instrument reading is a separate result.

This is a proposed protocol for approval. Lock the source list, outcome definitions, analysis settings, costs and model versions before scoring. Record the date and each amendment. Identify earlier exposure to records. Call the study preregistered only if a public record predates scoring.

# 1 · What could advance

| Test | Candidates | Proposed primary comparison |
| --- | --- | --- |
| 09A · Regional | Every eligible historical attempt or existing well in each survey | Best proposed map method against the strongest established benchmark available there |
| 09B · Multimodal | The subset with verified maps, electrical measurements and ground motion at the same sites | All three inputs against the strongest method using fewer inputs, including maps alone |

Run each test separately for two decisions. Discovery selects drilling candidates where water could be reached by the planned depth. Quality selects existing wells for a salinity test. Each decision can advance on its own. Keep records from the Middle East, North Africa and the rest of Africa identifiable in the results. Count each site once in a given comparison.

Repeat each comparison in two settings where data permit. One uses no drilling or chemistry outcomes from the target area. The other uses the same small set of earlier, local outcomes for all methods. A method can qualify for either setting. Describe a gain from local examples as conditional on comparable records being available.

**Example of a decision.** If an area has 20 candidates, each method selects five. Four confirmed strikes versus three would give one extra hit in five selections, or 20 per 100. That is an illustration. It provides one area’s evidence, even if the models compared hundreds of pairs. The independent survey is the unit for inference.

**Deliverable.** Register at most eight primary comparisons, one per test, decision and setting. List every cell as confirmatory, exploratory or unavailable before accessing test outcomes. A missing sensor cohort leaves 09A intact. Results on smaller combinations may guide the next study and cannot establish the value of all three inputs.

# 2 · Establish the cohorts before paid inference

Begin with the [evidence and source register](EVIDENCE.md). Record the catalogue, version, access date, checksum, reuse and API permissions, duplicate releases, location precision, time coverage, units and who has already seen the outcomes. Keep exact positions, site identifiers and crosswalks local.

| Candidate evidence | First check | If the check fails |
| --- | --- | --- |
| South African drilling reports and Malawi records | Are individual attempts dated and distinct, with explicit dry and wet logs? | Use for extraction checks or descriptive yield analysis |
| Tanzania’s Internal Drainage Basin | Link predrilling electrical soundings to the actual attempts and verify each ambiguous log | Report maps plus electricity separately if possible |
| Madagascar’s Jangany records | Can the same points be linked to dated drilling or chemistry? | Test signal processing only |
| Tunisia and other MENA chemistry tables | Confirm depth, location, sampling date and independently measured dissolved solids | Test depth alone, or describe coverage only |
| Benin campaigns | Separate groundwater from other sources and repeated seasonal readings | Keep conductivity as a separate measurement |

**Eligibility audit.** One row represents one attempted hole or one existing well at the decision date. Keep the earliest eligible sample for the main quality analysis. Group later samples, redrills, close retries, survey lines, duplicate media and linked data releases before any split. Trace each row back to a source page or table. Count every exclusion and all cancellations.

**Feasibility checklist.** Search public geological agencies, drilling registers and research archives for underrepresented dry regions. Log unsuccessful searches. If the same records appear in a paper and a government inventory, keep one original. Track how many areas have confirmed negatives. Use inventories restricted to working wells only for productivity or chemistry analyses where their sampling frame fits.

**Independent review.** Separate identifiers and outcomes from predictors. A data custodian resolves outcome conflicts from original logs without viewing predictions. Flag unresolved cases. Published cases examined during planning are development examples. Assign their linked groups to development. Keep previously scored surveys for development or explicit replication checks on reused data.

**Time rule.** Set a decision date before drilling or collecting a water sample. Require evidence that a feature could have been observed by then. Keep later maps made from earlier imagery in a separate retrospective analysis if their availability is uncertain. Never infer planned depth from the final log. Unknown dates rule out a chronological claim.

**Match the instruments.** Require a documented site link or a unique position match within combined reported location uncertainty on the same target and survey footprint. Freeze the matching rule in metres for each instrument and survey before opening outcomes. If coordinates are masked, dates conflict or two holes fit, exclude the link from 09B. Show distances and counts. Test relaxed matches only as sensitivity checks.

**Decision after the audit.** Produce counts by source, area, time, sensor combination and outcome availability. Report actual independent survey groups, prior exposure and likely statistical power. If only pilot evidence exists, finish the pilot and specify the missing records. Do not spend a full inference budget on a contrast that cannot answer its question.

# 3 · Define outcomes independently of model inputs

| Outcome | Positive | Negative | Keep unresolved or separate |
| --- | --- | --- | --- |
| Discovery | Documented first water strike no deeper than the predeclared limit | Explicitly dry through that limit | Incomplete drilling, ambiguous logs, later dry status or zero reported discharge alone |
| Productivity | Pump test meets a use-specific rate and duration fixed before scoring | Comparable pump test falls short | No pump test, noncomparable duration or only an airlift estimate |
| Quality | Independently measured total dissolved solids at or below the locked threshold | Measured concentration above it | Conductivity conversions, unknown units and conflicting samples. Undated measurements are ineligible for a time-based test |

**Discovery.** Freeze planned depth before any predictions. When only depth reached is known, report strikes by reached depth as a separate retrospective endpoint. A verified strike with no pump test is still a discovery. In reports with only positive and zero flow, use those precise labels and never substitute them for verified strikes and dry holes.

**Productivity.** Record discharge in m³/h, duration, water level change and recovery. For comparability with Study 08, show reported flow above 1 m³/h as an exploratory analysis when units and methods allow. Set the actual use threshold from a declared local requirement. A short test leaves long-term supply uncertain.

**Quality.** For continuity, propose measured total dissolved solids at or below 2,000 mg/L as the primary irrigation salinity screen, using [FAO Table 1](https://www.fao.org/4/t0234e/T0234E01.htm). Report absolute concentration error separately. Keep electrical conductivity in its own units and task. This screen cannot establish drinking safety, crop suitability, or permission to use a supply.

**Leakage check.** Actual depth, drilling descriptions, pump tests and observation dates after drilling are unavailable to a discovery model. Existing well depth may inform a later sampling decision. Remove concurrent chemistry, derived salinity indices, answer annotations, well names and any map interpolated from held-out labels. A log from a target hole can verify an outcome but cannot predict that hole.

# 4 · Separate development from confirmation

Group connected projects and shared survey areas before splitting. Keep entire independent surveys for the final test. Within development, use grouped validation by area, remove overlaps along survey lines, and exclude training neighbours inside a geographic buffer. Estimate the buffer using survey geometry and development data only. Record distances and test a wider buffer. See [Roberts and colleagues on spatial validation](https://uni-freiburg.de/enr-biometry/wp-content/uploads/sites/386/Roberts_et_al-2017-Ecography.pdf).

**No local records.** Exclude all target survey outcomes. Fit preprocessing, imputation, feature selection, calibration and model settings only on development folds. Use the same date and candidate list for the reference and challenger. Report transfer to completely new countries separately where possible.

**Local records.** Use five earlier independent wells as the proposed default in the area, chosen by a deterministic date and distance rule before seeing their values. Choose the five most recent eligible records strictly before the prediction date, outside the test sites’ buffers. Break time ties by a stable anonymous key. Exclude same-day attempts and shared retry clusters. Use these five only for the local run.

Example features are distance to the nearest example and the inverse-distance weighted success fraction. The model may learn how to use them from simulated local settings in development. Provide Astra with the corresponding anonymized values and relative distances. If five earlier outcomes are unavailable, label the calibrated test unavailable there. Evaluate the change from calibration only on identical target sites.

**Freeze the holdout.** Store a versioned list of eligible candidates, input hashes, group boundaries, local support IDs, thresholds, experimental arms, prompts, tie rules, costs and random seeds. Write a separate prediction file before joining outcomes. Record deviations and keep the first scored run. Any redesign after scoring needs a new independent set for confirmation.

# 5 · Build comparable evidence for each site

**09A · Earth observation.** Begin with terrain height, local relief, slope, drainage, available geology and distance to mapped structures. Compare these with vegetation and moisture indices from the preceding wet and dry seasons. Use [Landsat surface reflectance](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-reflectance) for older periods and Sentinel-2 where dates allow. Keep a terrain-only comparison on the same sites.

Add prior 30-, 90- and 365-day rainfall totals and seasonal anomalies from [CHIRPS](https://chc.ucsb.edu/data/chirps3). Compute normals from prior years only. Define local seasons before scoring. Record source resolution, cloud masks and valid coverage. Exclude images that show the drilling operation. Test the gain from rainfall on the same sites and dates.

**09B · Electrical data.** Record instrument, geometry, units, processing, station spacing, date and interpretation history. Prefer raw profiles processed without drill outcomes. Extract anomaly width and contrast from horizontal profiles. Use layer resistivity and thickness for vertical soundings. Keep airborne conductivity separate. No width estimate should be inferred from a single vertical sounding.

**09B · Ground motion.** Check time alignment, three independent axes, sample rate, flat channels, clipping, gaps and duplicates. Begin with a centered 10-minute window. Repeat the [Study 08 H/V procedure](https://github.com/Wassimply/project-alma/blob/main/research/fieldbench/sensors.py) on compatible records. H/V compares horizontal motion with vertical motion across frequencies. Use a common supported band, peak prominence, peak frequency and agreement between halves.

**Duration and audio.** Keep centered 250-second and longest available windows as secondary comparisons within the same stations. For a controlled audio comparison, encode the same measured samples as three aligned WAV tracks with one gain and a recorded speed factor. Label this as accelerated ground motion. Compare it with the H/V graph and the numerical calculation. Never count different windows as extra wells.

**Fairness.** Publish the sites lost at each matching step. Rerun the 09A reference on the exact 09B subset. Compare the 09B subset with the regional cohort on geology, history and coverage. Distinguish a difference in sites from a gain due to a sensor.

# 6 · Compare the models and isolate Astra’s contribution

| Method | Inputs and purpose |
| --- | --- |
| Simple references | Uniform selection, terrain rule, position only, nearest eligible outcomes, known depth for existing wells and instrument-specific electrical rules |
| Conventional models | Regularized logistic regression and the Study 08 Extra Trees model. Use the same predictors, examples and folds as the challenger |
| GPT-6.3 Astra | Anonymous map panels, numeric context, electrical sections or vibration plots according to the arm. Request a probability for the defined event |
| Hybrid | Add predictions or measurements from Astra to a conventional model. Generate training features out of fold so a site never trains its own reader |

**Choose the comparison before testing.** Within development areas, rank models by equal-survey shortlist gain at the fixed quota. Break ties using lower cost, then fewer inputs. For 09A, compare the proposed map pipeline with the best simple or established map reference. For 09B, compare the full pipeline with the best eligible reduced set. If a reference already wins in development, retain it and report the locked comparison as planned.

**Separate the value of AI from the value of more data.** Give the numerical reader the same underlying values as the image reader. Also test the best numerical pipeline at full precision. For each hybrid, remove the Astra feature and refit on the same folds. An advantage over maps alone does not establish an advantage for Astra. Publish all matched differences and costs.

**Controls.** On development data, shuffle complete sensor records within surveys, remove one input at a time, compare with a position-only rule and mask map text. A shuffled or stripped input that performs as well merits a leakage investigation. For a fixed diagnostic subset, swap the order of panels or paired sites and count each pair once. Keep all such checks secondary.

**Astra run contract.** Follow the [Study 08 request design](https://github.com/Wassimply/project-alma/blob/main/research/fieldbench/astra/DESIGN.md). At execution verify availability and returned identity of `gpt-6.3-astra`. Use independent API requests with fixed settings, no tools, no prior conversations and storage disabled. Keep the API key local. If the named model is unavailable, mark the arm pending and continue the other comparisons.

Send only permitted, anonymized public inputs. Remove precise coordinates, names, source IDs, hidden labels, marked answers and metadata from files. Only the calibrated condition may include authorized examples with known outcomes. Public training exposure by a foundation model cannot be ruled out. Distinguish data hidden from ALMA from data guaranteed unseen by a model.

Freeze the prompt, image scales, output format, examples and input hashes. Require an event probability from 0 to 1 and a flag for unusable input. For a resonance check, request frequency in hertz separately. Validate on development examples. Log request counts, returned model, usage, error class, payload hash, cache hits, latency and cost.

**Example request.** Given this anonymous site’s terrain, preceding rainfall and eligible survey panels, estimate the probability of a documented water strike by the stated planned depth. Return one probability and a validity flag. The quality request instead names the salinity threshold. Freeze distinct templates for each task, keep their evidence consistent and provide no target outcome or explanatory answer in the media.

**Budget and errors.** Before live calls, count unique permitted requests and estimate cost from a small development pilot and current prices. Deduplicate identical requests. Retry only documented transient failures with the same payload and a bounded retry count. Preserve the first valid response. A permanent failure uses the frozen numerical fallback for the operational shortlist. Show failure rates, pure-reader coverage and matched scores separately. Never replace a weak answer.

# 7 · Score the decision and quantify uncertainty

**Equal selections first.** Form groups representing a real choice in the same survey and decision period. Use the [Study 08 quota](https://github.com/Wassimply/project-alma/blob/main/research/fieldbench/benchmark.py) of the top quarter, rounded up, in groups with at least four candidates. Freeze a shared random tie order before labels. Publish group sizes, base rates, picks and overlaps. Smaller groups support descriptive results only.

**Keep unknown outcomes in the ranking.** Study 08’s summary filters missing labels before ranking. Study 09 should form both shortlists first. Count confirmed successes, confirmed failures and unresolved picks. For an outcome missing on only one shortlist, assign it against the challenger for the lower bound and in its favour for the upper bound. A shared well must take the same value for both methods.

**Primary effect.** Within each independent survey group, pool its eligible shortlists and calculate 100 × (challenger successes − reference successes) / picks per method. Report every group, the median across independent groups and the pooled effect weighted by selections. Report bounds from missing outcomes and repeat after leaving each survey out. Group linked campaigns so grid squares, individual wells and pairs cannot inflate the sample size.

**Reliability rule.** The proposed primary test asks whether the method improves decisions in a typical independent survey. Use a one-sided exact binomial test under a win probability of at most one half. A win requires a strictly positive lower bound on the gain. Count ties and unresolved reversals as non-wins. Test only where groups can reasonably be treated as independent and comparable.

Protect the whole family of locked primary comparisons. With m registered claims use 0.05 / m for each one-sided test and corresponding simultaneous lower bounds. Also report an unadjusted paired 95% interval for the median gain by inverting the sign test over survey differences. Use exact order statistics and show when the interval is uninformative. See [NIST on paired signs](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm) and [simultaneous inference](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm).

**Feasibility before funding a large run.** Four wins in four independent surveys give a one-sided probability of 1/16 under chance. Even perfect results there cannot clear 5%. With eight comparisons, even a perfect record needs at least eight independent surveys to clear 0.05 / 8. Realistic sample sizes will depend on the effect and the survey mix.

Before confirmation, show the probability of clearing the test for plausible true survey win rates of 60%, 70%, 80% and 90% using the exact binomial distribution. Estimate likely effects, ties, unresolved outcomes and cost from development data. Report how many additional surveys would give 80% power for the smallest worthwhile gain. Decide the final test size before seeing scores. Avoid repeated looks at the test set.

**How to interpret the test.** A statistical win establishes consistency of the direction under the stated survey assumptions. Check the size independently using extra successes per 100, the aggregate result and the cost analysis below. Mark very small or dependent samples exploratory. Never split a survey into extra units to meet a significance threshold.

**Diagnostics.** Report Brier score, a plot of predicted versus observed probabilities, precision and recall with known outcomes, false positives, area under the precision–recall curve where defined, and errors in original units. Show flow ranking and resonance agreement separately for continuity. Describe geographic and climate variation. Do not use these diagnostics to promote a failed primary comparison.

# 8 · Test economic value

Before scoring, record sources, currency, year and low, central and high local prices for data collection, crew travel, devices, processing, model usage, local calibration, drilling or laboratory tests and confirmation. Include sensor work for every site screened. Distinguish one-time research expenses from repeat deployment cost and state the reuse assumptions.

**Compare both budgets.** First compare cost per confirmed success with equal numbers of selections. Then freeze a common total budget for each area and account for screening all candidates. Take each method’s ranked prefix that fits the remaining budget using cost estimates known before the decision. No method may look at actual yield or final depth when estimating affordability.

Report extra confirmed successes at equal spend, the maximum added survey cost that still breaks even, and sensitivity to unresolved results. A zero-success denominator is undefined. Show total spending and successes directly in that case. With uncertain costs, report the price needed for a gain and hold any claim of proven value.

# 9 · Decide what qualifies

| Finding | Action |
| --- | --- |
| Reliable discovery gain that lowers cost per success and produces more confirmed hits at equal spend across credible prices | Qualify for limited observation alongside already planned drilling. Measure productivity there even when earlier pump tests are missing |
| Reliable salinity screening gain with the same economic evidence | Qualify for blinded laboratory confirmation on new existing wells, independently of discovery |
| Gain only with earlier local examples | Limit the proposed use to districts with comparable earlier records |
| Stronger instrument agreement, partial sensor coverage, few independent surveys or uncertain costs | Report the technical or exploratory result and identify the additional evidence needed |
| No improvement, high cost or evidence of leakage | Keep the strongest reference. Document failures. Resolve leakage before any new independent test |

Use the conservative outcome bounds for both statistical and cost decisions. A gain that disappears under plausible missing outcomes remains unresolved. If the pooled result and the typical survey disagree, show why, limit the claim and seek independent replication before advancing. Report regional scope precisely. Evidence from one country cannot validate all of MENA and Africa.

# 10 · Execution sequence and reproducibility

Keep the [Study 08 implementation](https://github.com/Wassimply/project-alma/tree/main/research/fieldbench) intact. Proposed new work belongs in `research/study09/`, with anonymized outputs under `results/groundwater/study09/` and offline verification under `test/`. Use a separate ignored cache for restricted records. Earlier reserved Australian outcomes remain outside this study.

| Step | Proposed notebook and handoff | Completion check |
| --- | --- | --- |
| 1. Audit public data | `13_sources_and_cohorts.ipynb` · Source manifest, eligibility table and linkage report | All source totals reconcile, overlaps and ambiguous matches are flagged, and each study cell has a feasibility decision |
| 2. Lock outcomes and splits | `14_study09_design.ipynb` · Outcome dictionary, local examples, group assignments, candidate counts and power scenarios | No shared sites or lines, future observations or hidden outcomes reach prediction inputs |
| 3. Run regional comparisons | `15_regional_benchmark.ipynb` · 09A reference scores, challengers and ranked lists | Every method sees its permitted data on the same sites. The regional run stands alone |
| 4. Run matched measurements | `16_multimodal_astra.ipynb` · 09B input checks, matched numerical comparisons, Astra audit and reduced inputs | Site links, timing, sensor quality, request integrity and missing branches are visible |
| 5. Score once | `17_validation_and_cost.ipynb` · Paired comparison table, uncertainty, missingness and cost scenarios | Independent recalculation reproduces counts and advancement decisions |
| 6. Write the evidence | `18_study09_report.ipynb` · Figures, source credits, manuscript tables and release checklist | Every published number traces to a locked result and the report regenerates offline |

**Order of work.** Steps 1 and 2 come first. Use development data for all model choices and create one signed-off analysis specification before test prediction. Steps 3 and 4 can proceed independently on eligible cohorts. Complete the relevant prediction manifests before the scoring process joins any overlapping holdout labels. An unavailable arm must be declared before unlocking those outcomes.

**Separation of responsibilities.** The data process creates anonymous inputs and a separate outcome file. Model runners write immutable predictions keyed by study, site token, setting and method. Only the scoring process joins predictions to outcomes. A reporting process reads aggregate outputs. Restrict test labels during development and record any human exposure.

**Tests before scoring.** Construct small fixtures for an explicit dry hole, a wet hole without a pump test, a cancelled attempt, a duplicate, masked coordinates, mismatched dates, a repeated seasonal sample, a reversed axis, a flat sensor, an unverifiable model response and tied predictions. Verify that hidden-label changes never change predictions.

**Numerical checks.** Verify the quota on odd group sizes, shared unknowns cancelling, one-sided bounds on disjoint unknowns, hand-calculated survey effects, sign-test limits, corrections, zero successes and a high-cost sensor losing despite a higher hit rate. Require deterministic agreement across fresh offline runs.

**Reproduction.** Pin dependencies, seeds, source checksums, prompts, model settings, code revision and a run manifest. Notebooks read saved outputs without network access, API keys or paid calls. Provide separate explicit commands for authorized acquisition and live model work. If redistribution is restricted, distinguish independent aggregate verification from privileged full reproduction.

# 11 · Publish the evidence in proportion to its strength

**Proposed working title.** Groundwater prospectivity in MENA and Africa with Earth observation, electrical surveys and multimodal AI. Narrow the title to the actual countries, inputs and outcomes supported. If only 09A can run, present a regional benchmark and the data gaps for 09B.

Prepare a manuscript and reproducibility package for every completed comparison, including negative and inconclusive results. Start with the study question, geographic coverage and counts. Include a cohort flow diagram, the paired shortlist table, dry outcomes, productivity coverage, performance by area, uncertainty, sensitivity to missingness, model usage and cost per confirmed success.

Reserve a positive public discovery claim for results that pass the independent and economic tests. A technical note can report better instrument interpretation without claiming that it locates groundwater. Identify exploratory analyses, prior exposure and departures from the protocol. State whether any independent review or registration actually occurred.

Before release, verify source terms and attribution, reproduce the figures, remove keys, private locations, unique identifiers and restricted media, and check that the GitHub summary, paper and website use the same denominators. Preparing drafts is part of this design. External posting and contact are separate actions.

# 12 · Conditional field validation

**Discovery.** A qualifying method can enter a small blinded evaluation on sites independently scheduled for drilling. Before drilling, freeze the candidate list, planned depth, use-specific flow threshold, comparator and predictions. Keep scores hidden from crews. Log every planned attempt, cancellation, strike depth, dry finding and reason for stopping.

Measure pumping rate, duration, water level change and recovery using a consistent form such as the [UNICEF Rwanda example](https://www.unicef.org/rwanda/media/6711/file/ToR-Borehole_Drilling.pdf#page=18). Report the fraction with comparable pumping tests, flow among tested wells and best- and worst-case counts of productive picks across the full shortlist. A new portable device would need comparison with a reference instrument before attributing a result to that device.

**Quality.** If only salinity screening qualifies, lock predictions before sample collection. Obtain laboratory measurements from a prospectively defined candidate set covering both shortlists and a comparison sample outside them. Keep laboratory staff blind to scores and report untested wells. No inference about drilling success follows.

**Boundary.** This trial checks ranking within sites already scheduled and the fraction delivering adequate flow. A causal claim that ALMA changes where to drill would require a separate comparative design. Fieldwork in Tunisia remains a later step, contingent on a qualifying result, a local partner and an agreed field plan.
