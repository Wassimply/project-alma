# How to run an independent comparison

[Design](DESIGN.md) · [Decision rules](SCREENING.md) · [Code](benchmark.py) · [Example generator](example.py)

## First request to an archive holder

> **Subject — Independent evaluation of archived groundwater survey decisions**
>
> Project ALMA is an independent open-source initiative. We are seeking an archive partner to evaluate whether electrical measurements can improve site selection for the same budget. We would like to begin with the data dictionary, the original survey and recommendation dates, and a description of how planned sites, relocations and drilling attempts were recorded.
>
> Could your team identify the custodian of the original recommendations and advise whether the records include unsuccessful attempts, planned and achieved depths, pumping tests and conductivity? We would welcome an arrangement in which the records stay with you and only approved aggregate comparisons leave your institution. Please send no well coordinates or individual results at this stage.
>
> We propose a joint protocol review and an attribution agreement before analysis. The results would be reported in either direction, subject to agreed privacy protections.

The opened Ethiopian reports 163–176 are development records only. Use separate, unseen campaigns for the independent comparison. For Ethiopia ask specifically for GW4E documents 53, 131 and 139, the authorization register and the link to completion reports 163–176. Ask which signed version reached the crew, and why the main and marking records differ. Preserve earlier versions. For Ghana ask for the [IWASH contractor tables](AFRICA.md). For Tunisia ask the [Mateur authors](https://doi.org/10.3390/ijgi13090333) for separate pre-calibration and evaluation inventories. These are drafts for review. No invitations have been sent.

### Demande initiale en français

> **Objet — Évaluation indépendante des études géophysiques avant forage**
>
> Le projet ALMA étudie les moyens de mieux choisir les sites de forage à budget constant. Pour commencer, nous souhaitons connaître les dates des campagnes, la structure des fichiers et la manière dont les sites recommandés ont été reliés aux forages réalisés, y compris les tentatives infructueuses.
>
> Pourriez-vous nous indiquer qui conserve les recommandations initiales, les profondeurs prévues et atteintes, les essais de pompage et les mesures de conductivité ? Nous proposons que les données restent chez vous et que seuls des résultats agrégés et autorisés soient diffusés. À ce stade, merci de ne transmettre ni coordonnées précises ni résultats individuels. Nous souhaitons convenir ensemble du protocole et des modalités de reconnaissance des contributions.

## Separate roles and files

1. **Archive custodian.** Obtain source-specific permissions and sign a record of campaign versions, rights, complete attempt counts and exclusions. Retain the identity crosswalk, coordinates, sample identifiers and unmasked reports. Classify conflicts before releasing any predictors. Never include a label in a file name or masked ID. Hash the exact outcome file privately before receiving predictions.
2. **Local hydrogeologists.** Establish the intended use, depth policy, geology, measurements, planned constraints, area boundaries and costs without test outcomes. Confirm dated recommendations and alternatives. Two readers independently identify the relevant interval. Supply their agreement record. Resolve any version discrepancy using the signed instruction in force on the decision date. Leave unresolved orders unranked and exclude the expert comparison.
3. **Analysis team.** Retain all withdrawals in the source ledger. Freeze masked predictors, splits, trained models, costs, selection rules, tie order, exclusions and candidate ranks. Give the expert and ALMA exactly the same choices. An analyst who has inspected labels cannot provide independent validation of those records.
4. **Independent statistician.** Verify matching, chronology, the 2 km buffer, lack of shared survey lines and separation of local examples. Review blinded power and coverage, timestamp the receipt externally and sign off before the custodian scores once. Report only disclosure-checked aggregates. A local hash establishes file consistency. It cannot verify independence or a prior public timestamp.

The underlying [field templates](../study09/field/README.md) include source, drilling, pumping and chemistry metadata. Keep raw records in approved storage with a documented retention and destruction schedule. Never commit production packages, lock files or per-area outputs. A public issue can contain a catalogue reference and a general description.

## Operational data dictionary

The JSON contracts cover **one endpoint and one setting per package**. Start with the generated fictional files. The engine compares supplied ranks and a physical rule. It cannot validate testimony, derive an expert order from drilling results, or ensure a custodian scores only once.

| Field | Custodian check |
| --- | --- |
| `case`, `setting`, `endpoint` | `development` or `candidate`, `transfer` or `local`, `encounter`, `flow` or `conductivity`. A candidate designation conveys no approval. |
| `source_digest`, `settings_digest`, `training_digest`, `custody_digest`, `outcome_digest` | SHA-256 of exact source manifest, settings and simulation, training/split manifest, signed custody record and separate outcome file. The signed record must not contain answers on the analyst side. |
| `id`, `profile`, `campaign`, `area`, `choice_set` | Random masked attempt ID, adjudicated unique profile ID, campaign, connected independent analysis area and actual local decision set. Keep related campaigns in one area. Local priorities never rank different communities against one another. Each set has one agreed cutoff before any of its attempts started. |
| `depth_policy`, `depth_limit_m`, `geology_code` | Approved policy reference, planned maximum depth in metres and pre-drill geological class. Validate policy comparability externally. Retain design depth and drilling logs separately. |
| Dates | ISO YYYY-MM-DD. Acquisition ≤ decision < first drilling. Date expert choices no later than decision. The private file includes provenance of the interpretation and original timestamp. Exclude same-day decisions without unambiguous timing in this implementation. |
| `rule`, `measurement`, `readers_agree` | `ves` uses the minimum apparent resistivity in the agreed fractured interval in Ω·m, lower first. `width` uses the horizontal anomaly width in m, wider first. Never substitute one for the other. Set disputed measurements to null. Fill remaining places in comparator order. |
| `scores` | Higher scores first. Required position-only, terrain, strongest trained non-electrical conventional policy and corresponding electrical model. Supply real `expert` scores as negative ranks if available. Optional `hybrid` and `ai`. Charge for all inputs. Set `comparator` on development evidence only. Independent agreement is required on which conventional policy is strongest. All policies must rank the same eligible set. |
| `budgets`, `cost`, `attempt_cost` | Budget per choice set, per-candidate survey fee per method, downstream site costs in units of one standard attempt or sampling visit. Normalize before scoring. Include allocated travel, dry attempts, retests and fees. Use null for all cost inputs when unknown. No spending claim then. |
| `status`, `reached_m`, `strike_m` | One row per ID. Water needs a dated strike within the limit or a positive measured rate at an eligible depth. Explicit dry at planned depth counts as failure. Mechanical, early, unknown and conflicting outcomes stay unresolved. Never include undrilled sites in a retrospective drilled-only frame. Record them in the separate source ledger. |
| `sustained_m3h`, `hours`, `drawdown_m` | Comparable pump test only. Use `threshold` in m³/h, `pump_hours` minimum duration and `max_drawdown_m` upper limit. Keep transient airlift measurements separate. If the agreed protocol is missing, record null. |
| `ec25_us_cm` | Known water sources only, with traceable collection dates, depths and EC in µS/cm standardized to 25 °C. Lower or equal to `threshold` passes the screen. No TDS conversion or safety decision. All non-applicable fields are null. |

## Try the two roles with invented data

From the repository root, use a fresh destination. The example deliberately keeps both files locally for demonstration. The helper prints a digest of the lock. The score step checks that receipt before reading labels. For a real comparison the custodian holds the sealed outcomes on a separate system and checks an independently recorded digest.

```sh
python3 -m research.study11.example data/cache/study11/demo
cd data/cache/study11/demo
export PYTHONPATH=../../../..
receipt=$(python3 -m research.study11.benchmark predictors.json lock lock.json)
python3 -m research.study11.benchmark predictors.json score outcomes.json "$receipt"
```

The primary budget run buys the longest affordable prefix. It includes a locked uniform lottery with seed 112027 and the masked set ID, with no extra geophysics. The fixed-quarter diagnostic requires at least four candidates and reports the exact uniform expectation. Differences are bounded under missing outcomes with shared selections cancelled. Aggregate within connected areas, then weight areas equally. The returned bounds represent unknown outcomes, not statistical confidence intervals. The package is descriptive until a qualifying cohort supports the prescribed simulation, prespecified sensitivity checks, external registration, and independent replication.


## Link the campaign without exposing coordinates

Before creating a prediction package, the custodian can run `python3 -m research.study11.linkage private/roster.json`. The private roster contains exactly these four keys.

- `attempts` lists masked `id`, drilling `start` and `signed_station` from the original record, or null for a missing ID.
- `surveys` lists masked `id`, acquisition date `measured`, first documented availability `archived` and Boolean `calibrated_on_target`. Use null for an unavailable date. Withhold unverified calibration cases pending review.
- `links` lists all potential `attempt` and `station` pairs with `distance_m` up to 100 m plus signed matches beyond that radius. The custodian computes offsets privately using consistent coordinates and checks the graph is complete. Include competing and excluded attempts when constructing distances.
- `complete_through_m` is the verified search radius. Use at least 100. The script cannot detect omitted neighbors in an incomplete graph.

The tool returns aggregate holds for missing dates, outcome-informed interpretations, ambiguous or reused profiles and location conflicts. Its primary fallback requires reciprocal uniqueness through 100 m and a distance of at most 50 m. The 25 m, 100 m and signed-only runs show sensitivity. As a conservative review flag, a signed match over 100 m away or with a nearer alternative goes to adjudication whatever the scenario. An accepted link is pending source review. Reconcile omissions, multiple campaigns, relocations and area splits before scoring. Preserve the private crosswalk and release only approved pooled counts. [Executable example](../../test/test_study11_benchmark.py)
