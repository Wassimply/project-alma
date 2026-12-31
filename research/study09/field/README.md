# Study 09 · Blinded field trial templates

**Planning only. No trial is underway.** These blank forms provide no authorization to drill, collect samples or use water. They give no site advice. A local partner and agreed field plan are prerequisites for any future work in Tunisia.

[Eligibility helpers](../eligibility.py) and [synthetic tests](../../../test/test_study09_eligibility.py) illustrate the rules below. Review records before passing them to these checks. Supply a single well’s samples and the laboratory methods approved for its trial. For the candidate check, retain every raw attempt in the register and pass only one eligible representative per retry cluster in each choice group.

Follow [the approved design, sections 7–9 and 12](../DESIGN.md#12--conditional-field-validation). Only an independently supported, cost-effective gain qualifies the corresponding method, outcome and setting. A discovery gain can qualify while productivity is unknown. Salinity screening qualifies separately.

## Separate the records

Copy the headers into restricted storage outside the public repository. Never commit completed forms. Use random study tokens, never names, addresses, exact locations or real well numbers. Keep any location crosswalk and source documents separately with the local custodian. All references below are opaque local tokens.

| Template | Keeper | One row per |
| --- | --- | --- |
| [trial.csv](trial.csv) | Coordinator | Predeclared choice group within a trial |
| [register.csv](register.csv) | Coordinator | Scheduled attempt or existing well, including later cancellations |
| [predictions.csv](predictions.csv) | Model team only until unblinding | Registered site and method role |
| [drilling.csv](drilling.csv) | Drilling team | Registered discovery site, even if cancelled |
| [pump_tests.csv](pump_tests.csv) | Pump test team | Discovery site, including any without a comparable test |
| [lab.csv](lab.csv) | Sample custodian and laboratory | Sampling event, including a status row for each untested quality site |

The coordinator assigns a unique `site_key` within `trial_key`. Use both to join records. A site belongs to one `choice_group` in that trial. Use one task and setting per trial. Group related retries under the same `retry_cluster` and linked campaigns under the same `independent_survey_key`. Keep a distinct record for each attempt. Count a site once per comparison.

Use UTC timestamps such as `2027-01-15T09:00:00Z`, decimal numbers and the units in each header. Leave inapplicable fields empty. Record a reason for missing required evidence. Zero is a measured value. It never stands for missing data.

## Lock before work starts

1. Set `task` to `discovery` or `quality` and `setting` to `no_local` or `five_prior`. Reference the qualifying analysis, frozen budget and, if applicable, the same five earlier examples for both methods. Specify the models and the decision deadline. Register every candidate before scoring.
2. For discovery, the independent drilling team chooses the sites and planned depth limits. Set the use, minimum rate and minimum test duration in advance. For quality, register existing wells and any already known depths. Lock the laboratory protocol, salinity threshold and random draw outside the shortlists. The proposed screen is measured TDS ≤2,000 mg/L. Keep this separate from conductivity.
3. Use only inputs available by scoring time. Preserve a checksum of the evidence for each prediction. Use `method_role` values `reference` and `challenger`, with one probability from 0 to 1 per site and role. Log `score_status` as `valid`, `fallback` or `failed`. For a fallback or failure, set `score_reason` to `missing_input`, `invalid_output`, `technical` or `other`. Only a predeclared fallback may replace an unavailable score. An incomplete pair of ranked lists prevents the main comparison.
4. Rank by descending probability, then ascending shared random `tie_order`. Rank 1 is best. For each group of at least four sites, mark the first quarter rounded up as `selected=1` and all others as `0`. Smaller groups are descriptive. Seal the register, predictions, tie order, budget and protocol with timestamped checksums before the deadline and before drilling or sampling. Retain every version and record deviations separately.

**Keep teams blind.** Drillers follow the independent schedule. Give them only site tokens, assigned work and blank outcome forms. The quality coordinator selects the union of both shortlists plus a seeded random sample outside them, without replacement. If too few remain, use all remaining wells and document the shortfall. Send a shuffled worklist without ranks or selection flags. The lab receives coded samples only. The custodian links results back to sites. Only the scorer opens the sealed predictions after outcome review.

## Interpret the records

- **Drilling.** Use `attempt_status` values `completed`, `stopped`, `cancelled` or `unknown`. Use `stop_code` values `limit`, `water`, `technical`, `access`, `cancelled`, `other` or `unknown`. A documented first strike no deeper than the planned limit counts, including one without a pump test. Failure requires explicit evidence of dry conditions through that limit. An early stop without a strike, missing log, unexplained zero yield or conflict remains unresolved.
- **Pump test.** Use `test_status` values `comparable`, `noncomparable`, `untested` or `unknown`. Record the prespecified test rate and duration. Record all water levels as metres below one fixed datum, and recovery time from pump stop. Keep the complete series under `record_ref`, following the [UNICEF Rwanda pump test form](https://www.unicef.org/rwanda/media/6711/file/ToR-Borehole_Drilling.pdf#page=18). At the required duration, a rate at or above the minimum passes and a lower rate fails. Short tests, airlift estimates and missing tests leave productivity unresolved.
- **Laboratory.** Use `sample_status` values `tested`, `untested`, `rejected` or `unknown`. Assign a unique `sample_key` to each collected sample. Use the earliest eligible sample and preserve repeats for audit. Compare independently measured TDS in mg/L with `max_tds_mg_l`. Values at or below it pass and higher values fail. Conductivity-derived TDS and conflicting results remain unresolved.
- **Missing evidence.** Use `missing_reason` values `cancelled`, `early_stop`, `no_log`, `no_test`, `short_test`, `airlift_only`, `no_sample`, `outside_draw`, `rejected`, `derived_tds`, `unknown_units`, `unknown_date`, `conflict` or `other`. Document exceptions under the relevant source reference. Use `outside_draw` for a registered well outside the assigned quality sample.

## Check before unblinding

- Reconcile all registered sites and check unique keys, timestamps, both method rows, equal quotas, tie order and actual starts after the lock. Flag strikes or dry findings beyond depth reached, conflicting logs and any breach of blinding. Keep cancellations and unresolved outcomes in their ranked positions.
- Validate units and chronology. Confirm that pump duration, drawdown, recovery records and laboratory methods are comparable. Review eligibility without model scores. A portable instrument needs a reference comparison before attributing results to it.
- Report confirmed successes, failures and unresolved picks for each method. Give the same outcome to a shared site in both lists when bounding the gain. Report overlap, pump test coverage, flow among comparable tests, productivity bounds across all picks, laboratory coverage and untested wells. Apply the [predeclared cost and uncertainty rules](../DESIGN.md#7--score-the-decision-and-quantify-uncertainty).

This trial measures ranking among independently planned sites. It cannot establish the effect of changing drilling locations, sustained supply, safe drinking water or suitability for a particular crop.
