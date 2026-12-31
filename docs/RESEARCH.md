# Project ALMA research agenda

**Open research for water security in MENA and Africa.** We assess water encounter, useful flow and water quality separately. We compare expert practice, geospatial models, electrical measurements and AI on the same decisions.

[Search publications](https://wassimply.github.io/project-alma/#papers) · [Research notebooks](https://wassimply.github.io/project-alma/#notebooks) · [Study 11 · Ethiopia](https://wassimply.github.io/project-alma/study-11.html) · [Paper](study-11.pdf) · [Methods](../research/study11/README.md) · [Notebook](../notebooks/20_study11_ethiopia.ipynb)

## Groundwater

| Research question | Current evidence | Next comparison |
| --- | --- | --- |
| Can maps rank well flow? | [New York](study-05.html), [South Australia](study-06.html) and [Kenya](study-10.html) gave different results | Compare new regions with local calibration |
| How can AI interpret vibration measurements? | [Study 08](study-08.html) compared plots and audio at 160 stations | Check whether any interpretation improves an actual site choice |
| Which sites merit further study? | [Study 09](study-09.html) compared decisions across seven countries | Separate dry holes, low flow and unresolved attempts |
| Can an electrical survey guide drilling? | [Study 10](study-10.html) found a strong ranking among producing wells in Ghana | Test the rule on independent drilling attempts, including dry holes |
| Which recommended sites were drilled? | [Study 11](study-11.html) found nine provisional matches within 50 m among 14 Ethiopian attempts, assuming a shared coordinate grid | Verify field identifiers and compare outcomes on a fresh set of sites |
| How would a low-cost instrument compare? | [Proposed kit](https://wassimply.github.io/project-alma/#sense/kit) | Compare with professional measurements on the same sites |

The [research guide](../research/README.md) links to the methods, evidence and protocols.

## ALMA Flow: irrigation and leaks

**Can a grower reduce irrigation water use without an unacceptable loss of marketable yield?**

This earlier work continues as one part of the project. Its first proposed field study concerns drip-irrigated tomatoes in northern Tunisia. No farms have enrolled. We have no estimate of water savings, yield effects or regional water availability.

### Evidence to date

| Question | Current evidence | What remains unresolved |
| --- | --- | --- |
| Does a leak detector transfer to an unfamiliar network? | In [40 laboratory scenarios](../evals/pipes/README.md), a nearest-neighbour classifier flagged 1 of 8 intact cases when demand was held out, 7 of 8 when layout was held out and all 8 when both were held out. | One rig supplied both layouts. Training sets shrank with each split. Testing on independent installations is still needed. |
| What moves the sound of a pipe most? | Across the same laboratory scenarios, an intact pipe in the other layout differed more than a leaking pipe in the same layout in [29 of 32 comparisons](../results/pipes/shift.json). | The analysis is exploratory and there are only four layout pairs. With the same leak on both layouts the count was 25 of 32, and hydrophones fell from 32 to 15. No condition was recorded twice. No geophone was used. |
| Can a language model identify unusual pump sounds? | In [four industrial pump pairs](../notebooks/02_pumps.ipynb), each played in both orders, the model chose the abnormal clip in 4 of 8 presentations. Choosing the second clip every time tied that score. | Only one pair was correct in both orders. The source labels describe machine operation. They cannot establish irrigation leakage. |
| Does the model change its answer when the evidence changes? | In [13 synthetic controls](../notebooks/01_evaluation.ipynb), the model matched 8 of 8 records, 2 of 2 charts and 2 of 3 sound pairs. It chose a clip in a negative control. | The model saw explicit decision rules. These cases share inputs and test each modality separately. They cannot measure the value of combining sensors. |

The [saved farm report](../results/narrative-review.md) uses a different prompt. Its qualitative review is separate from the scored cases. The technical report covers the two language model evaluations. The [pipe notebook](../notebooks/03_pipe_transfer.ipynb) documents the independent classifier study.

### Proposed experiments

These are proposals for discussion. Each needs local partners, permissions and a protocol agreed before data collection.

#### 1. Verify an inspection priority

Pair cloud-screened satellite observations with meter history, geolocated plot boundaries and soil measurements close in time. Record acquisition times and the share of each plot covered by usable pixels. Flag mixed pixels and missing coverage. The current Jendouba example supplies simulated indices only.

Compare a meter-only rule with the same rule plus field measurements, then add satellite information. Ask an agronomist who has not seen the rankings to adjudicate each inspection. Include plots that received no alert. At a fixed inspection budget, compare verified faults found and faults missed on farms excluded from development.

#### 2. Test ground vibration sensing

**[Read the paper](../output/pdf/ALMA-paper.pdf)**, [the full proposal](../output/pdf/ALMA-proposal.pdf) or [walk through it in 3D](https://wassimply.github.io/project-alma/#recorder-3d).

The [recorder design](../hardware/README.md) would pair a geophone and Raspberry Pi with an existing smartphone. Each buried line acts as its own control. The probe stays planted at a marker while the operator records the line under pressure with its outlets shut, then at rest with the pressure released. A leak needs pressure to make noise. Steady background noise is present in both recordings and largely cancels in the difference. Each marker is then compared with the median of its line.

The work has four stages with limits fixed in advance.

1. **Bench.** The spread of repeated captures is at most 2 dB, with 95% confidence. The [planning simulation](../evals/survey/README.md) explains this limit.
2. **Controlled line.** The surveyor locates at least 15 of 20 leaks without knowing their positions. A noisy but sound fitting tests the main assumption. Any alarm in 20 runs with that fitting and no leak also stops the work.
3. **Independent farms.** The frozen threshold raises no alarm on 29 intact lines. Each line counts once. Someone who has not seen the recordings establishes which lines are intact.
4. **Season trial.** Only a method that passes stage 3 enters experiment 3 below.

With the outlets shut, a meter can already show that a line is losing water. It cannot show where. The survey has to add the position, and we compare it with a single recording made during irrigation. The industrial pump clips and laboratory pipe traces cannot validate this instrument.

#### 3. Measure the effect of acting on an alert

The [proposed field protocol](../output/pdf/ALMA-trial.pdf) pairs independent irrigation units and randomizes the offer of human-reviewed alerts within each pair. Both groups receive the same measurement visits. Growers decide what to do.

Measure seasonal irrigation applied per planted hectare (m³/ha) and marketable yield (kg/ha). Before allocation, agree on the largest tolerable yield loss with growers and an independent agronomist. A positive conclusion requires evidence of both lower water application and yield within that margin. Report both effects, their uncertainty, inspection costs and any missed faults. Basin-wide conservation would need a separate water balance.

## Reuse and participation

[Reproduce the existing analyses](../README.md#reproduce-the-evaluation) without an API key. Include the dataset version, split, comparator, scoring code, model identifier where applicable and failed cases in any replication. Use a separate results directory.

[Propose a study](../CONTRIBUTING.md) in Arabic, French or English. Use synthetic examples in public issues. Keep precise locations, grower identities and private recordings out of public submissions.
