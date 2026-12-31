# Study 06: ranking well yield in South Australian drylands

Status: finished 2026-12-28. Exploratory, not peer reviewed. An independent check is recorded at the end; read it before quoting the headline.

## What was asked

Can more map data, better learners and an AI model's reading of geology rank the yield of water wells better than the Study 05 recipe, on wells in dry country that no earlier ALMA study has touched?

## Result in one paragraph

On 15,871 of 15,953 sealed dryland wells in 49 eligible areas (50 km squares the method never trained on), the new method ranks 56.3% of well pairs inside an area correctly. The Study 05 recipe gets 55.3%, position alone 53.3%, chance is 50%. The gain over Study 05 is +1.0 point (95% range +0.1 to +2.1). It is real by the test set in advance, and it is small. Of the wells the new method puts in the best tenth of an area, 38% are in that area's best fifth by yield (Study 05 recipe 35%, position 31%, chance 20%). In the truly arid part (aridity index under 0.2; 2,175 wells) no method is reliably better than chance inside an area: new 51.6% (48.5 to 55.1).

## The sealed scores

**Denominator clarification, 31 December 2026.** The original brief gives the full sealed inventories. Within-area rankings require an eligible square. For drylands, 15,871 of 15,953 wells contributed. For the arid subset, 2,098 of 2,175 contributed in 30 squares. See [the scored counts](../../results/groundwater/arid/sealed.json) and [calculation](final.py). This clarification leaves all estimates unchanged.

Share of pairs ranked correctly inside 50 km squares, sealed dryland wells (aridity index under 0.5). Ranges come from resampling whole squares 4,000 times.

| Method | Inside areas | 95% range | Best tenth in best fifth |
|---|---|---|---|
| New York model, no retraining | 50.0% | 47.3 to 52.8 | 22% |
| Position only | 53.3% | 49.2 to 56.7 | 31% |
| Earlier recipe (position and surface rock) | 54.4% | 50.4 to 57.6 | 33% |
| Study 05 recipe (terrain, drainage, geology) | 55.3% | 51.0 to 58.6 | 35% |
| **New method** | **56.3%** | 52.7 to 59.6 | 38% |
| New method with satellite added (kept apart) | 58.1% | 54.1 to 61.3 | 43% |
| New method with vegetation added (kept apart) | 56.7% | 53.7 to 59.1 | 39% |

Paired differences on the same squares:

- New minus Study 05 recipe: +1.01 (+0.09 to +2.06)
- New minus earlier recipe: +1.98 (+1.05 to +3.20)
- New minus position: +3.02 (+1.85 to +4.36)

Full tables for the arid part, the 26 to 32°S band, rock types and drilling dates are in `results/groundwater/arid/sealed.json`.

## What the new method is

- Inputs: position, 58 terrain numbers, 14 drainage numbers, 24 wide-area relief numbers (10 to 50 km), Study 05-style geology, state geology layers, airborne radiometrics, magnetics and gravity, worldwide layers, and 53 rock attributes that two blind AI readers assigned to 552 anonymised rock-unit descriptions.
- Learner: the Study 05 pair of models, with a robust loss on the boosted trees and the extra trees fitted to ranks.
- A second part, weight 0.3: a model that imitates blind AI readers' 0 to 10 prospect scores for 2,600 development sites. The readers saw facts in words and never a yield.
- Never used: depth, water level, salinity, aquifer name, drilling date, purpose, and layers built from bores.

## What helped and what did not

1. **The New York model does not transfer.** Applied unchanged it scores 50.0% inside areas and ranks the region backwards (46%).
2. **Geophysics, wide-area relief and extra geology add a little** over terrain plus mapped rock. Each alone is inside the noise in development; together with the robust learner they pass the sealed test.
3. **Coarse climate layers hurt** the within-area score in development and were left out.
4. **AI-read rock attributes** on their own, with no position, reached 55.0% in development: the reading carries real information. Added to everything else the gain is about a third of a point.
5. **AI as a direct judge.** On 300 sealed pairs of wells (same area, at least 2 km apart, yields differing threefold or more), the stronger reader picked the better well 56.7% of the time (51 to 62), the lighter reader 48.0%. The new method gets 55.7% on the same pairs. The AI judge matches the trained model and does not beat it. When the stronger reader said it was fairly sure (35 pairs) it was right 69% of the time.
6. **Vegetation across the year and across decades** (green, dry and bare cover at the 10th, 50th and 90th percentile of the year for 1990, 2000, 2010 and 2020, plus surface-water frequency): alone it scores 55.7% inside areas in development. Added to the method it gives +0.5 on the sealed wells (−0.6 to +1.5), and nothing on wells drilled after the imagery. Not a reliable gain.
7. **Satellite embeddings (2018)** add +1.8 points on the sealed wells (+0.9 to +2.9). On the 885 sealed wells drilled in 2019 or later the gain is +0.3 (−0.7 to +1.4). The picture may be showing irrigation from bores that already exist. This cannot be claimed as detecting groundwater and stays out of the main method.

## What this does not show

- It does not show the method works in MENA. South Australia has open records and mapped geology at a level most of the region lacks.
- In truly arid country the result is at chance inside an area. The gain comes from semi-arid farming country.
- Yields are drillers' reports of mixed age and quality; 15% of dryland development wells are undated.
- The new method was the best of about 60 recipes on development wells. The sealed test protects against that, but the sealed gain's lower limit is close to zero.
- The rock descriptions shown to the AI readers were not fully blind: some formation and map-sheet names remain.
- Nearby existing wells predict better than any map method here (five nearest wells: 63.9% in development). Where wells exist, use them.

## Independent check (separate agent, own code)

Reproduced: every sealed score to two decimals with brute-force pair counting, the fingerprint of the locked predictions, the split by position (0 mismatches over 163,630 wells), and the 1,250 m gap (closest kept training well 1,250.7 m). No input is derived from yield, depth, water level, salinity, date or purpose. The AI student uses no yield.

Weak points it found, which stand:

1. **The gain is fragile.** The largest square holds 26% of the dryland wells and the top three hold 51%. Dropping the largest square gives +0.94 (−0.09 to +2.42). Weighting squares equally gives +0.44 (−1.54 to +2.34). The lower limit of the headline range moved between +0.02 and +0.12 over repeated resampling. One training seed was used; seed noise was not measured.
2. **"Drylands" here is mostly semi-arid country near Adelaide.** Four squares there hold 60% of the scored wells. These squares dilute the gain; they do not create it: without them the gain is +1.84 (+0.39 to +3.42). That cut was made after the fact and is not a confirmed result.
3. **Neither part of the new method passes alone.** Trained part minus Study 05: +0.64 (−0.49 to +1.84). Adding the AI student: +0.35 (−0.11 to +0.83).
4. **By rainfall** (added after the check, from the locked predictions): under 250 mm, new 53.6% against 53.3% (difference −3.4 to +2.8); 250 to 400 mm, 52.0% against 49.4% (+0.9 to +4.9); 400 to 600 mm, 58.1% against 57.8% (−1.6 to +1.6).
5. **Departures from the plan.** The best-tenth measure here is "in the best fifth of the same area" (base rate 21%), not the plan's "top third of development yields". The salinity comparison in the plan was not run. Wells drilled since 2010 and since 2019 are scored in squares with 8 or more wells, not 10. Text labels are coded by how common they are among development and sealed well sites, which uses sealed positions (not outcomes) and applies to every method alike.
6. **Data quirks that do not change the result:** 200 sealed dryland wells record a yield of 0 without being marked dry; 197 share coordinates with another well; 69 report over 100 L/s.

Not checked by anyone: whether a second training seed gives the same answer, and whether the AI readers stayed blind beyond what their instructions asked.

## Data and licences

Wells: WaterConnect, Government of South Australia, CC BY. Terrain: Copernicus GLO-30. Geology and geophysics: Geological Survey of South Australia and Geoscience Australia, CC BY. Vegetation: Digital Earth Australia, CC BY 4.0. Notes: the gravity grid and CRUST1 state no licence; the GEM fault map is share-alike (left out of the main method); the weathering index uses satellite input; radiometrics have gaps. Well positions are not published.

## Files

- `PLAN.md`: the plan written before any score, with the changes made after it.
- `wells.py`, `dem.py`, `terrain.py`, `wide.py`, `src_*.py`, `geo05.py`, `llmgeo.py`, `features.py`: data and inputs.
- `bench.py`, `recipes.py`, `develop.py`, `compare.py`: development on unsealed wells; every recipe is in `results/groundwater/arid/development.json`.
- `distil.py`, `pairs.py`: AI site scores and the pair-judging test.
- `final.py`: locks predictions (`locked.json` holds the fingerprint) and scores the sealed wells once (`sealed.json`).
- The vault (88 squares, 9,352 scored wells) has not been read. It is kept for a test designed with a hydrogeologist.
