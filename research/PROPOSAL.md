# Research proposal

Draft, 22 December 2026. Project ALMA studies water security in the Middle East and North Africa, starting with groundwater discovery. The proposed experiments require hydrogeological review before the protocol is fixed. The listening test on open recordings can proceed separately because it sets no groundwater threshold.

## Title

**Do satellites, geology, ground sensing and AI, combined, identify promising groundwater better than existing methods? A stepwise test on real boreholes, including the failures.**

## Summary

Water agencies across the Middle East and North Africa (MENA) choose drilling sites with maps, geophysics and local knowledge. Boreholes still fail or turn out salty. Combining satellites, geology, ground sensing and AI might help. Many published maps report high scores, but few are tested on measured yield in areas the model has not seen.

ALMA will add one source of information at a time and measure what each one contributes. The first tests use open records from Australia and California, because we found no open file from the region that holds position, yield and failed wells at a useful scale. Ground sensing is tested at wells whose results are known but hidden from the crew. The final test is predictions sealed before drilling. Every result is published, including the negative ones.

## The question

> Can multimodal AI combining satellite observations, geological information, geospatial features and locally acquired geophysical signals improve the identification of potential groundwater resources compared with existing approaches?

This is one question with four parts. Each can fail on its own.

1. Does each new **source of information** help?
2. Does **affordable** sensing capture enough of what professional sensing captures?
3. Does **multimodal AI** help beyond a good simple model given the same information?
4. Does the answer **hold in new places**, and before drilling?

## Hypotheses

All are **hypotheses**. None has been tested by ALMA.

**The score.** Map tests use AUC (area under the curve), the chance that a good well is ranked above a poor one. Guessing scores 0.50. A *gain* is how much the score rises. "Unseen areas" are 50 km squares the model never learns from, checked again with larger squares.

**The pass rule for maps.** Each result comes with a *range*: the values that still fit the data, at 95% confidence.

| Result | Rule | What we may say |
| --- | --- | --- |
| **Supported** | The whole range is above zero, and its top reaches 0.03 or more | There is a gain. Its size is whatever the range says. We call it useful only if the whole range is above 0.03 |
| **Rejected** | The whole range is below 0.03 | Any gain is too small to matter here |
| **No answer** | Anything else | Published as such. It does not close the question |

### Map tests

The *target* is the true gain each test is built to detect. It is not a pass mark, because a true gain of 0.05 measures below 0.05 about half the time.

**Showing a gain is easier than showing a useful one.** If geology's true gain is exactly 0.03, we would show that it helps 42 to 90% of the time at the largest area size, but could call it useful only about 2 to 5% of the time. If the true gain is 0.05, that rises to 36 to 97% counted in 100 km squares, and 24 to 74% in 300 km squares.

| | Hypothesis | Target | Where |
| --- | --- | --- | --- |
| **HA** | Satellite, terrain and climate layers predict yield better than the best simple baseline | 0.05 | Arid South Australia |
| **HB** *(main result)* | Adding mapped rock type and faults predicts yield better than those layers alone | 0.03 | Same wells |
| **HC** | Adding existing professional geophysics predicts yield better than HB's inputs alone | 0.03 | California, repeated near Frome, Australia |
| **HE** | Multimodal AI beats a good simple model (gradient boosting, many small decision trees) given the same information | 0.05 | **No place chosen yet.** A claim needs at least 1,200 wells in 60 areas. Fewer is exploratory. South Australia has enough wells, but they are published, so a model may have seen them |
| **HT** | A gain found in one region survives in another the model never saw, against that region's own baselines | Set once wells are counted | Dry western US first. A MENA country once records exist |

### Field and expert tests

| | Hypothesis | Supported if | Rejected if | Where |
| --- | --- | --- | --- | --- |
| **HS** | Passive listening measures depth to rock. Step 1 uses free recordings from professional instruments. Step 2 uses a low-cost device | Median error of 20% or less on 20 hidden boreholes, and smaller than simply assuming the usual rock depth nearby | Five or fewer of the 20 fall within 20%, or the error is no smaller than that simple guess | Open US recordings, then wadi fill over hard rock |
| **HC2** | Within a few hundred metres, professional geophysics picks the better spot | At least 27 of 42 hidden pairs | 21 or fewer of 42 | No open data. Needs a partner |
| **HD** | An affordable sensor picks the **fresher** of two wells. Yield is a separate test with its own 42 pairs | At least 27 of 42 hidden pairs, **and** more than the crew's own guesses written down first | 21 or fewer of 42. That rules out a sensor right 65% of the time or more, but not one right 60% | Known wells, with a partner |
| **HH** | Multimodal AI beats hydrogeologists given the same files | A clear lead on about 155 hidden pairs | The whole range is below the smallest useful lead, fixed beforehand | Same wells as HE |
| **HP** | Predictions sealed before drilling rank real outcomes better than chance | The whole range is above chance on about 60 independent holes | The whole range is below a score fixed beforehand | With an agency already drilling |

Between "supported" and "rejected" the result is again **no answer**.

**The codes.** HA to HE follow experiments A to E. HS is the listening test, HC2 is final siting, HH is AI against human experts, HT is transfer, HP is sealed predictions.

**Four conditions.**

- **HB must not win by knowing the region.** A rock unit also marks a place. So the gain must still be there when both maps are given position.
- **HB must hold in an untouched region.** The measured gain there must be above zero. A worthless input would manage that about half the time, so this is a warning check, not a second proof. If it fails, HB is reported as "no answer". The region is not chosen yet, and the chances below do not include this step.
- **HC needs a working control.** Resistivity must first predict the sand and clay that drillers wrote down, in unseen areas, better than position and depth, with the whole range above zero. Otherwise the geophysics or the matching is faulty and HC gives no answer.
- **HD is shown next to two others.** The picks of map B and of a professional instrument on the same pairs are printed beside it. Beating luck alone does not show that the sensor adds anything.

**HB is the one main result.** The others are labelled exploratory until repeated.

## Why these places

| Place | Used for | Strength and limit |
| --- | --- | --- |
| **Arid South Australia** | HA, HB | 6,539 usable wells in 269 areas, open geology at 1:100,000, and a dry climate. It is not MENA |
| **California** | HC | Mostly irrigated farm basins. About 80 of its wells near survey lines are in true desert. **"No gain" there does not decide whether affordable sensing deserves a test** |
| **Dry western US** (Nevada, Utah) | HT | Open records. How many have a yield is not yet counted, so the strength of this test is unknown |
| **Known wells with a partner** | HC2, HD | Depends on access |
| **Medjerda, Tunisia** | First candidate for a MENA test, starting with salinity, once records exist | Its layered clays suit electrical methods better than listening |
| **A second MENA geology** | HT | Not chosen. It depends on who shares data |

## How strong each test can be

These are simulations by [layouts.py](layouts.py), using how real wells are spread over areas. Two things had to be guessed: how much of a map's error neighbouring wells share, and how alike two maps' errors are. The low figure uses cautious guesses, the high figure hopeful ones. HA and HE compare two different kinds of map, so their guesses are more cautious.

The figures also assume that half the wells count as good and that the first map scores 0.70 (0.75 for HE). In South Australia only 18% of the wells give 3 litres per second (L/s) or more. With one good well in five, HB's cautious figure for 100 km squares falls from 62% to about 51%. Each chance comes from 200 or 500 simulated studies, so it can be off by several points. The chances will be worked out again once a hydrogeologist has set the threshold.

| Map test | Target | If the gain is real: chance of showing that there is one | If there is none: chance of saying so clearly |
| --- | --- | --- | --- |
| HA, South Australia: 6,539 wells, 269 areas | 0.05 | 96 to 100% | 66 to 98% |
| ... counted as 91 areas of 100 km | 0.05 | 80 to 100% | 42 to 94% |
| ... counted as 15 areas of 300 km | 0.05 | 54 to 90% | 32 to 70% |
| **HB**, same wells, 269 areas | 0.03 | 88 to 100% | 84 to 100% |
| ... counted as 91 areas of 100 km | 0.03 | 62 to 100% | 60 to 100% |
| ... counted as 15 areas of 300 km | 0.03 | 42 to 90% | 40 to 94% |
| HC, California: 4,414 wells, 80 areas | 0.03 | 52 to 100% | 53 to 100% |
| ... counted as 34 areas of 100 km | 0.03 | 44 to 98% | 44 to 94% |
| HC near Frome: 734 wells, 46 areas | 0.03 | 33 to 83% | 31 to 81% |
| ... counted as 15 areas of 100 km | 0.03 | 27 to 72% | 28 to 72% |
| HE, 1,200 wells in 60 areas | 0.05 | 77 to 98% | 33 to 64% |
| ... counted as about 25 larger areas | 0.05 | 54 to 96% | 20 to 51% |
| HE, 600 wells in 40 areas, exploratory | 0.05 | 53 to 85% | 21 to 44% |

**Why several area sizes.** In South Australia, yields still resemble each other up to about 300 km apart, so neither 50 km nor 100 km squares are fully separate. Each result is worked out at every size, and the widest range decides. How far yields resemble each other in California has not been measured yet.

| Other test | If the method is this good | Chance of passing | If it is poor |
| --- | --- | --- | --- |
| HC2 or HD, 42 pairs, 27 to pass | Right 70% of the time | 84% | Luck passes 4%. A useless sensor is clearly rejected 56% of the time, and the rest is mostly "no answer". A weak sensor (60%) is missed two times in three |
| HS, 20 hidden boreholes | True error of 15% | 89% | A poor method (30% error) passes 7%. The 89% covers the 20% mark alone. It is lower if the simple guess is already good |
| HH, 155 pairs | AI right 75%, experts 60% | 77% | Only a large lead can show |
| HP, 60 holes, half of them failing | Score of 0.70 | 81%. It falls to 63% if only one hole in five fails | Luck passes about 3% |

**Smaller studies are allowed.** They are called exploratory and print their chance of missing a real effect beside the result.

## Method in brief

1. **Data.** Open sources with a licence register. See [DATASETS.md](DATASETS.md).
2. **Targets.** Five separate questions: is water there (*occurrence*), how much can a well give (*productivity*), how salty is it (*quality*), how deep is it (*accessibility*), can pumping last (*sustainability*)? Productivity is the main one. Salt and depth are tested the same way, as exploratory results. Occurrence is scored only where failed wells are clearly recorded. Sustainability is not scored, because a drilling record is one moment.
   In South Australia, wells marked dry without a yield count as zero. "Dry" there may mean dried up later, so results are also shown without them.
3. **Thresholds.** Set by use, by a hydrogeologist, before results.
4. **Models.** Simple first, identical wells and folds for every comparison. See [EVALUATION.md](EVALUATION.md).
5. **Aquifer types.** Shallow recharged and deep fossil aquifers are analysed apart, because surface rock may say little about a deep one. The main result (HB) uses the shallow group. A hydrogeologist sets the split before any result. The 6,539 wells above still mix both, so the count and the chances will be worked out again.
6. **Sensing.** Hired, then compared, then built. See [SENSING.md](SENSING.md).
7. **Registration.** Protocol, folds and pass marks are dated publicly before the outcome data are joined to the inputs.

**Disclosure.** Well positions and yields in South Australia have already been looked at, to plan the study. They were never compared with satellite, geology or geophysics layers. The protocol will say so. Every yield in that area has now been used, so no part of it can serve as the untouched check. That check will use a region outside it, chosen in phase 0 before anyone looks at its yields.

## What this design cannot show

- **That new water was found.** Every recorded well was placed by someone for a reason. Past records test whether a model re-ranks those places well.
- **That ALMA beats current practice.** HH and HP can only give early evidence. HP still tests places the agency chose, and its experts will rank the same holes beforehand. Showing that we beat them needs a larger test, not sized yet.
- **That a well will last, or that its water is safe to drink.**
- **That results from Australia or California hold in MENA.**

## Safeguards

| Area | Rule |
| --- | --- |
| **Aquifers** | Depletion and salt are shown beside potential. Areas where drilling is prohibited are left out |
| **Maps** | Broad areas with a range. Never a drilling point. No public map of a MENA area without the responsible authority and a hydrogeologist |
| **People** | Written permission from landowners and well owners. No names or positions published. Some farm wells are unauthorised, so the public body first agrees in writing that our records will not be used against well owners. Without that, we test only at public or authorised wells |
| **Law** | Legal advice before ALMA receives any Tunisian well record, and before any survey there. Records that name people or give well positions do not leave the country until a lawyer confirms they may. Work under a public body |
| **Safety** | Trained, insured crews only for anything that puts current into the ground or into a wire loop |
| **Drilling** | ALMA does not drill, fund drilling or recommend a drilling site |
| **Access** | Benefits discussed with communities before fieldwork, not after |

## Partners

We invite regional partners to shape the study design, define local priorities and advise on access to well records.

## Outputs

An open benchmark, a protocol, research papers, code that rebuilds every figure, and a public log of what failed.

## When we would stop

| If | Then |
| --- | --- |
| HA and HB are both rejected | Stop yield maps from the surface **for that kind of ground**. Test salinity and depth, and move effort to ground sensing. MENA stays untested, not ruled out |
| HC is rejected with its control passed | Stop adding airborne surveys to regional maps for that kind of basin. Final siting (HC2) and ground surveys stay open |
| HS is rejected | Stop passive listening for that kind of ground. The electrical tests go on |
| The **professional** instrument is right on 10 or fewer of 20 pairs at known wells | Stop the affordable version of that method for that geology |
| HE is rejected | Language models make no predictions. They keep reading reports and running tools |
| No MENA well records arrive | Publish the benchmark and say plainly that the region is untested |
