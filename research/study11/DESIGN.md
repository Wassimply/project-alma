# Study 11 · Independent pre-drilling evaluation

[Public plan](PLAN.md) · [Study 10](../study10/README.md) · [Private field record template](../study10/FIELD.md) · [Sample size scenarios](power.py)

**Status.** Design for review, 31 December 2026. We inspected publications and previous ALMA results. No attempt-level cohort has been accepted or scored. This document sets the design before data acquisition. Publish the exact eligibility manifest, comparator choices, model settings and analysis commit before unlocking independent outcomes.

## 1. Decisions and hypotheses

| Decision | Eligible evidence | Primary measure within each geography | What success permits |
| --- | --- | --- | --- |
| Water encounter | A dated strike or measured flow and documented dry attempts at comparable depth limits | Confirmed encounters per fixed budget | Limited prospective verification of water encounter |
| Useful flow | Comparable sustained pump tests covering duration, depth, drawdown and intended use | Sources meeting the locally agreed requirement per budget | Prospective verification of that flow requirement |
| Conductivity | Direct field or lab measurements with dates, units and temperature convention | Sources meeting the agreed conductivity screen per budget, conditional on water | Separate verification of screening capability |

The primary hypothesis concerns encounters. For each of the three outcomes we distinguish transfer to a new region from training with earlier local examples. The six decisions can progress independently. Initial airlift, later operation, seasonal persistence and measured dissolved solids are separate diagnostics. No conversion of conductivity into a drinking-water suitability claim.

## 2. Source register at design time

| Source and observed evidence | Current role and missing information |
| --- | --- |
| [Séno, Burkina Faso, 2016, pp. 563–580](https://www.davidpublisher.com/Public/uploads/Contribute/58d8b0ba4824c.pdf), DOI 10.17265/2162-5263/2016.12.001, especially PDF pp. 1, 4 and 6 | Priority lead. The report describes electric surveys preceding 513 boreholes. The detailed analysis uses 191, with 145 positives and 46 negatives against a 0.4 m³/h criterion. The 322 outside that analysis must be accounted for. Do not equate 46 negatives with 46 dry holes. Need the original curves, timing, complete attempt register, outcome definitions, linkage keys and reuse rights. |
| [Guéra, Chad](https://doi.org/10.1007/s10040-024-02766-2) | Possible independent geology check. Electrical resistivity tomography (ERT) and vertical electrical sounding (VES) are different observations. Keep ERT separate. A reported low-discharge category below 0.5 m³/h cannot establish dryness. Check dates, selection and individual outcomes. |
| [Mateur, Tunisia](https://doi.org/10.3390/ijgi13090333) | MENA interpretation check. The paper describes 69 VES stations and 19 boreholes, with well logs used for calibration. These are not 69 independently labelled drilling attempts. Only earlier, uncalibrated measurements with separate validation wells could qualify. |
| [Tanzania JICA survey](https://openjicareport.jica.go.jp/pdf/11873395_02.pdf) and [drilling report](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=3) | Development fixture only. [Study 09](../study09/tanzania.md) already linked 16 attempts, including three confirmed dry and four unresolved. Rehearse joins and missingness without reusing them as independent evidence. |
| [Turkana Batch 2](https://tenders.go.ke/storage/Documents/1794918447922-drilling-development-and-test-pumping-of-production-boreholes-batch-2-sites-in-turkana.pdf#page=176) | Watch for authorized public completion records. There are 25 proposed holes and two share a map reference. A scheduled coordinate cannot substitute for an as-built match. No observed results here. |

The Ghana source and all earlier ALMA cohorts are development evidence. Public information is the first route. No partner cooperation or Tunisian field access is assumed. The first release is an availability table with licences, field dates, eligibility and attrition counts for every candidate. A failed data search is a reported outcome of the audit.

## 3. Lock the cohort and the decision

1. **Separate custody.** Obtain source terms, version and checksums. A custodian isolates outcomes and records each original attempt, intended use, local flow and chemistry limits, site options, cost schedule and depth ceiling. If the same analyst has seen outcomes, mark the cohort exploratory. Do not release private coordinates.
2. **Verify timing.** Require dated pre-drilling raw curves or an original interpretation demonstrably archived before drilling. Exclude inversions calibrated using the target well, completion depth, later water levels, later imagery and post-drilling geology. Log instrument, electrode geometry, spacing, units, acquisition date and inversion version. Do not assume the third layer means fractured bedrock elsewhere.
3. **Match once.** Use stable survey and attempt identifiers with location checks. For missing IDs require a unique reciprocal match within 50 m, compatible dates and no competing station or attempt within 100 m. Flag conflicts for independent review before outcomes. Repeat with exact IDs only and 25 m and 100 m radii as sensitivities. Group repeated visits, retries, relocated holes, shared profiles and duplicates before splitting.
4. **Account for selection.** Use consecutive attempts with explicit failure reasons and the original candidate list if available. A comparison on historical drilled sites supports reordering that set only. Genuine prospective benefit needs complete outcome ascertainment or a pre-agreed independent sampling design. Never label unattempted sites as dry.
5. **Lock area boundaries.** Use project and hydrogeological boundaries set before scoring. Hold out entire campaigns and aquifer areas for transfer. Exclude training observations within 2 km of test locations or on a shared line. For the local arm use only earlier eligible observations from other spatial blocks with the same exclusions. Report losses to buffer rules and area counts. Keep geographically dependent blocks together for inference.

## 4. Fair baselines and the role of AI

- Capture original hydrogeologist ranks and available evidence with timestamps. Without comparable expert ranks, report a model benchmark only. No claim about outperforming field practice.
- Always include uniform selection, position alone, terrain and drainage, and a trained non-electrical baseline with only contemporaneous data. Preserve the same features and learner in a second model adding the electrical measurements.
- The Ghana rule favors lower minimum apparent resistivity in a prospectively identified fractured interval. Two readers independently identify the interval using blinded curves and regional geological context. Record agreement and alternative inversions. If the interval is ambiguous, abstain and charge the screening cost. Fill unused slots by the locked baseline. Report coverage and both fallback and complete-case results.
- Train regularized regressions and tree models on development areas. Choose one decision policy and one strongest eligible comparator per endpoint and setting using development data alone, including expert practice where recorded. Freeze a separate ordered expert comparison and show every comparator. Holdout performance never selects the winner.
- Test GPT-6.3 Astra only where the terms permit anonymous inputs. First score extraction of the target interval and resistivity from original curves against independent blinded interpretations. Then compare a direct ranking and an extraction-assisted model with conventional processing given the same inputs. Remove place names, captions, annotations, water marks indicating outcomes, and coordinates. Freeze prompts, example selection, model version, missing-response policy and usage logs. No new calls are part of this plan.
- Shuffle profiles within area, using a fixed seed before scoring. For direct pair prompts reverse order. A material gain that persists after shuffling triggers a leakage investigation. Publish ablations and failures.

## 5. Spending, uncertainty and stopping

For each area, fix the candidate set, depth limit, intended use and budget before scoring. Charge for the whole candidate survey, model, travel, unsuccessful holes, repeats and tests. Allocate the remaining budget down each frozen list at quoted costs. Show counts at equal budget and a diagnostic fixed top quarter rounded up. If local costs are missing, report sensitivity curves and withhold the spending decision.

For each area, define one budget unit as the quoted price of a standard drilling attempt there. Let B be the common budget in those units and H the number of qualifying sources each policy selects within B. The paired score is `100 × (H_policy − H_comparator) / B`. It measures additional qualifying sources for the cost of 100 standard attempts. Break-even is zero because the budget already includes all survey costs. Report the largest survey fee per candidate that preserves a gain by rerunning both lists across the fee schedule. For a screening study restricted to known water-bearing wells, count qualifying conductivity screens and use the local sampling visit as the standard cost unit. That comparison applies only to screening.

Count an explicit dry hole as a failure for water and flow. A mechanical failure consumes money and remains unknown for geological encounter. Missing or contradictory outcomes stay unknown. Report lower and upper paired differences, cancelling identical selections and cost terms before assigning missing outcomes. For chemistry, publish coverage of water-bearing sites and tests. If the decision reverses under plausible missing outcomes, gather information first.

Use paired differences for each independent area and average areas equally. Report candidate-weighted results separately. For six potential advances, use two-sided Bonferroni-adjusted intervals controlling family error at 5%. Before unblinding, simulate power and interval coverage using actual blinded area sizes, dependence, abstentions, missingness and the cost schedule. Plan at least 80% power at the locally justified gain beyond costs. Use whole-area paired resampling with 50,000 draws and seed 112027 when simulation supports coverage. If too few independent areas or coverage fails, report exploratory counts and bounds. Do not treat all pairs or repeated visits as independent samples.

The [normal approximation](power.py) illustrates the scale. With area-level SD of 15 extra hits per 100 above cost and a target gain of 10, it suggests 28 independent areas. At a gain of five it suggests 109. These are scenarios, not measured variability or a universal threshold. Replace them with the locked design simulation before testing.

**Advance only when** the corrected lower bound clears break-even against the locked strongest comparator, the result withstands missingness and matching checks, and an independent regional replication agrees in direction. An encounter gain can justify an encounter-only field trial. If the evidence is limited to previously productive wells, report conditional ranking only. Publish the full result regardless of direction.

## 6. Deliverables in order

1. Public source and exclusion ledger with a go or stop decision for each endpoint.
2. Blinded simulation, cost model, data dictionary, source hashes and frozen protocol.
3. Independent predictions with coverage, calibration, paired outcomes, sensitivity analyses and reader errors.
4. Executed notebook, reproducible code, working paper and updated research page. Record any deviations alongside the final analysis.
