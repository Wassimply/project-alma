# Phased roadmap

**Current priority · independent validation.** [Study 11](https://wassimply.github.io/project-alma/study-11.html) traced 14 primary drilling attempts in Ethiopia. The [retrospective benchmark](study11/README.md) gives partners a way to check how well expert recommendations align with actual drilling. We will use the reviewed reports for development and reserve a fresh campaign for an independent test of groundwater discovery.

[Paper](../docs/study-11.pdf) · [Notebook](../notebooks/20_study11_ethiopia.ipynb) · [Completed work](README.md) · [Partner brief](study11/PARTNERS.md)

## Original roadmap of 22 December 2026

The sections below preserve the initial research sequence and historical cost assumptions for reference. For current stages, funding needs and governance see [the application outline](study11/PARTNERS.md).

There are no dates. The phases depend on replies from other institutions, and we have no basis for guessing how long those take. Each phase has a gate instead: something that must be true before the next one begins.

## The order

| Phase | What happens | Gate to continue |
| --- | --- | --- |
| **0. Foundations** | Read the six key papers in full. Finish the literature search. Collect the open data and write the code. Draft the test rules. Choose the untouched region for the final check. Find a hydrogeologist | The Ghana paper has been read. A hydrogeologist has reviewed the rules, and the project lead has approved them. Only then are they dated publicly. **The listening test, the bench work and the report-reading set can start sooner**, because they set no groundwater threshold |
| **1. Desk and bench research**, three tracks at once | **Earth:** experiments A0, A and B, then C, then a first transfer test (HT) in the dry western US. **Sense:** the listening test on free recordings, a desk look at hammer refraction, a paper design of the common kit, then bench tests of a resistivity receiver on known resistors. Its parts cost about US$565 and are bought only once a budget is agreed. **Intelligence:** a test set for reading scanned well reports | **No shared gate.** Each track goes on by its own result. Phase 2 starts once a field partner, written permission, a legal answer and a budget are in place |
| **2. Known wells, hired instruments** | Professional soundings at wells with known depth, yield and salt, under a public partner. Where wells lie close together, this also starts on final siting (HC2) | **Electrical:** right on at least 15 of 20 hidden pairs of fresher and saltier wells. 11 to 14 is no answer and calls for 22 more pairs. **Listening:** depth to rock within 20% |
| **3. Affordable beside professional** | One low-cost unit next to the hired one: a bought or rented three-direction recorder, and the bench-tested receiver | Agreement within the limits in [SENSING.md](SENSING.md). The low-cost recorder must also find the depth to rock at 20 hidden boreholes (HS, step 2) |
| **4. The hard tests** | **D:** hidden pairs of wells. **HC2:** final siting, finished here on 42 pairs of neighbouring wells if enough are found. **E:** multimodal AI against a simple model and against hydrogeologists | Pass rules in [PROPOSAL.md](PROPOSAL.md) |
| **5. Sealed predictions** | An agency already drilling receives sealed predictions before each hole. Its own experts rank the same holes. Every result is published | About 60 independent holes |
| **First MENA test** *(starts as soon as records arrive, without waiting for phases 2 to 5)* | Repeat A and B on wells from the region. The Medjerda in Tunisia is the first candidate. Two smaller checks may come sooner: Wadi Hodein in Egypt from open data, and salinity in Yemen if its owners agree in writing | Written permission. A hydrogeologist has sorted the wells by aquifer type |
| **6. Transfer** | Repeat in a second MENA geology | Agreements and data from that country |

**Hardware does not wait for satellites, and AI does not wait for hardware.** Phase 1 runs its three tracks at once. The gates of phases 2 and 3 apply to sensing only. Experiment E can run on the best inputs available once its wells and hydrogeologists are found, even if no field work has started.

**What a failure does.** It closes one path, not the project. If satellites add nothing for yield, we test salinity and depth. If airborne geophysics adds nothing to regional maps, ground sensing at the final siting scale is still an open question.

## Feasibility

| Work | Feasibility | Depends on |
| --- | --- | --- |
| A0, A and B in South Australia | **High** | A hydrogeologist to set the thresholds, and a second region for the final check. The data are open |
| C in California | **Medium to high** | One line from the state confirming reuse terms, a usable geological map, and the drillers' notes on sand and clay |
| C repeated near Frome, Australia | **Medium** | Few wells, and an earlier study found weak links there |
| First transfer test, dry western US | **Medium** | Counting how many Nevada and Utah wells have a yield |
| Listening test on free recordings | **High** | Test rules fixed in advance |
| Bench tests of a resistivity receiver | **High** | About US$565 of parts, and someone able to assemble them |
| Benchmark for reading French and Arabic reports | **Medium** | Reports we may lawfully share |
| Any experiment in Tunisia | **Blocked today** | Well records with positions, yields and failures |
| Hired soundings in Tunisia | **Medium** | A public partner, written permission, a legal answer, a budget |
| D, hidden pairs | **Low to medium** | At least 42 suitable pairs |
| E, multimodal AI as predictor | **Medium** as an exploratory run. **Low today** for a claim | At least 1,200 wells in 60 areas for a claim, as many as possible unpublished. No source found yet. Hydrogeologists willing to judge about 155 pairs. A budget |
| Sealed predictions | **Low today** | An agency's trust, which the earlier phases have to earn |
| Building our own new instrument | **Low today** | Phases 2 and 3, the paired test in phase 4, an electronics engineer, a geophysicist |

## Costs

Prices come from published lists, except where a row says it is our own sum or estimate. Nothing has been spent.

**Words used.** *TND* is the Tunisian dinar. *ONM* is Tunisia's national mines office, which publishes prices for hired surveys. A *sounding* is one measurement of the ground layers below a single point.

| Item | Cost | Source and date |
| --- | --- | --- |
| Experiments A0 to C | No data purchase found | Open data, an ordinary laptop |
| Listening test on free recordings | None | Open data |
| One electrical sounding in Tunisia | 300 TND | ONM list, **December 2019** |
| Hired testing in phase 2, 20 pairs, 40 soundings | About 12,000 TND. About 25,000 if the result is unclear and all 42 pairs are needed | Our sum from the same list. Travel and interpretation not confirmed as included |
| Crew with a 96-electrode resistivity system, one day | About 1,900 TND before fuel | Our sum from the same list |
| Experiment D, the 84 **professional** soundings only (42 pairs) | About 25,000 TND | Our sum from the same list. The affordable unit and its operator are extra. Testing yield as well needs another 42 pairs |
| Geological map sheet, 1:50,000 | 100 TND | Same list. Half price for teaching bodies and students |
| Rented seismic recorder | US$550 a week, plus shipping | Supplier list, October 2026 |
| Raspberry Shake 3D with GPS | US$1,605 | Shop, December 2026 |
| Parts and case for PRISM, an open resistivity receiver | US$565 | Published paper, 2026 |
| Reading 1,000 scanned pages, three times each | US$1 to 50 | Our estimate from list prices |
| Language model as predictor, a few hundred wells. A claim needs about 1,200 | Free on a local model. A few US dollars through a paid service | Our estimate |
| Hydrogeologists' time to judge about 155 pairs | **Not known** | Needs quotes |
| One deep borehole in Tunisia | Roughly 300,000 to 1,500,000 TND | Press extracts only |
| Hydrogeologist, lawyer, insurance, travel | **Not known** | Needs quotes |

**What this shows.** One deep borehole may cost far more than the professional soundings in the paired test. It does not show that ALMA lowers anyone's costs. No source supports that claim yet.

## Who is needed

| Role | Needed from | Why |
| --- | --- | --- |
| **Hydrogeologist** | Phase 0, before the protocol | Sets the thresholds, groups the aquifers, checks every map |
| Geophysicist | Phase 2 | Interprets soundings |
| Data owner (Tunisia's national water authority DGRE, a regional agriculture office, or a university) | Phase 1 onwards | Well records with failures |
| Lawyer in Tunisia | Before any Tunisian well record is received, and before any fieldwork | Whether records may leave the country, whether a survey needs authorisation, and what happens if a tested well is unauthorised |
| Certified operator | Phase 2 | Nobody else runs a current source |
| Electronics engineer | Phase 1 | To assemble and bench-test the receiver. Later only if we build our own design |

## What we can do alone, and what we must not

| Alone | Never alone |
| --- | --- |
| Licences, audits and protocols | Set yield or salt thresholds |
| Running A0 to C on open foreign data, once the rules are reviewed | Interpret soundings or group aquifers |
| Reprocessing open seismic recordings | Put current into the ground |
| Bench tests of electronics on known resistors, with a small test signal and no field transmitter | Recommend a drilling point |
| The report-reading benchmark | Publish a potential map of a MENA area, or any well position |
| Publishing null results | Say water is safe to drink |

## Second track, kept small

| Work | Status |
| --- | --- |
| Monitoring existing wells (level and salinity loggers) | Secondary. Useful to partners, and it helps show whether pumping can last |
| Reservoir mapping | Optional and paused. No result exists |
| ALMA Flow (leaks, pumps, irrigation) | Unchanged. All published work stays |

## Main risks

| Risk | Response |
| --- | --- |
| No MENA well data ever arrives | Publish the open benchmark, and say plainly that MENA is untested |
| The Ghana paper already answers experiment A | Cite it and reuse its method if open. Still run A, because B is measured against it and a result from Ghana does not settle dry ground. Claim less novelty for A |
| The map learns where farms are, not where water is | Baselines, imagery from before drilling, rings around wells removed |
| A map is read as a drilling instruction | Broad areas only, partner approval, no public MENA map before phase 5 |
| Success speeds up over-pumping | Show depletion and salt beside potential. Leave out areas where drilling is prohibited |
| Someone is hurt by equipment | Hired, insured, trained crews only |
