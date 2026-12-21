# Project ALMA research agenda

**Can a grower reduce irrigation water use without an unacceptable loss of marketable yield?**

Project ALMA is an open research initiative for water security in the Middle East and North Africa. Our first proposed field study concerns drip-irrigated tomatoes in northern Tunisia. We study a specific decision a grower faces when readings disagree. Which measurement or inspection would reduce uncertainty enough to justify changing the irrigation schedule?

The project has published code, benchmark results and a proposed field protocol. No farms have enrolled. We have no estimate of water savings, yield effects or regional water availability.

## Evidence to date

| Question | Current evidence | What remains unresolved |
| --- | --- | --- |
| Does a leak detector transfer to an unfamiliar network? | In [40 laboratory scenarios](../evals/pipes/README.md), a nearest-neighbour classifier flagged 1 of 8 intact cases when demand was held out, 7 of 8 when layout was held out and all 8 when both were held out. | One rig supplied both layouts. Training sets shrank with each split. Testing on independent installations is still needed. |
| Can a language model identify unusual pump sounds? | In [four industrial pump pairs](../notebooks/02_pumps.ipynb), each played in both orders, the model chose the abnormal clip in 4 of 8 presentations. Choosing the second clip every time tied that score. | Only one pair was correct in both orders. The source labels describe machine operation. They cannot establish irrigation leakage. |
| Does the model change its answer when the evidence changes? | In [13 synthetic controls](../notebooks/01_evaluation.ipynb), the model matched 8 of 8 records, 2 of 2 charts and 2 of 3 sound pairs. It chose a clip in a negative control. | The model saw explicit decision rules. These cases share inputs and test each modality separately. They cannot measure the value of combining sensors. |

The [saved farm report](../results/narrative-review.md) uses a different prompt. Its qualitative review is separate from the scored cases. The technical report covers the two language model evaluations. The [pipe notebook](../notebooks/03_pipe_transfer.ipynb) documents the independent classifier study.

## Proposed experiments

These are proposals for discussion. Each needs local partners, permissions and a protocol agreed before data collection.

### 1. Verify an inspection priority

Pair cloud-screened satellite observations with meter history, geolocated plot boundaries and soil measurements close in time. Record acquisition times and the share of each plot covered by usable pixels. Flag mixed pixels and missing coverage. The current Jendouba example supplies simulated indices only.

Compare a meter-only rule with the same rule plus field measurements, then add satellite information. Ask an agronomist who has not seen the rankings to adjudicate each inspection. Include plots that received no alert. At a fixed inspection budget, compare verified faults found and faults missed on farms excluded from development.

### 2. Test ground vibration sensing

The [recorder design](../hardware/README.md) would pair a geophone and Raspberry Pi with an existing smartphone. Its signal path, noise floor and recording reliability still require bench tests. The industrial pump clips and laboratory pipe traces cannot validate this instrument.

On independently verified intact and leaking lines, compare a pressure-only baseline with pressure plus vibration. Record sensor placement, soil condition, demand, pump state and background activity. Keep all segments from one installation in the same split. Report false alarms per operating hour and missed events at a threshold selected before testing.

### 3. Measure the effect of acting on an alert

The [proposed field protocol](../output/pdf/ALMA-trial.pdf) pairs independent irrigation units and randomizes the offer of human-reviewed alerts within each pair. Both groups receive the same measurement visits. Growers decide what to do.

Measure seasonal irrigation applied per planted hectare (m³/ha) and marketable yield (kg/ha). Before allocation, agree on the largest tolerable yield loss with growers and an independent agronomist. A positive conclusion requires evidence of both lower water application and yield within that margin. Report both effects, their uncertainty, inspection costs and any missed faults. Basin-wide conservation would need a separate water balance.

## Reuse and participation

[Reproduce the existing analyses](../README.md#reproduce-the-evaluation) without an API key. Include the dataset version, split, comparator, scoring code, model identifier where applicable and failed cases in any replication. Use a separate results directory.

[Propose a study](../CONTRIBUTING.md) in Arabic, French or English. Use synthetic examples in public issues. Keep precise locations, grower identities and private recordings out of public submissions.
