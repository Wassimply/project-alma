# Study 06 plan: does more geo data, better learners and AI-read geology rank well yield better in drylands?

Written 2026-12-28, before any model in this study was fitted or scored.
Exploratory. No hydrogeologist has reviewed these rules and nothing here is registered outside this computer. It does not replace experiments A and B of the roadmap. A fifth of the areas is set aside untouched for that reviewed test.

## Why this study

Study 05 ranked well flow at 56.0% of pairs in New York with terrain, drainage and mapped geology. Those wells are spent, and New York is humid. The next step it named was a test somewhere else. South Australia is the only dry region where we hold open well records with yields and failed wells.

## Questions

1. **Main.** On dryland wells in areas never used for training, does a model with more geo data, better learners and AI-read geology rank yield better than the Study 05 recipe retrained on the same wells?
2. Does the Study 05 recipe itself beat position alone here? (Experiment A in spirit, without thresholds.)
3. Does the New York model that uses only worldwide inputs rank South Australian wells at all, with no retraining?
4. Can a language model, given the same facts in words, pick the stronger of two wells as often as the trained model? (Experiment E in spirit, small.)

## Wells

- Source: WaterConnect, Government of South Australia, CC BY. Every drillhole of class WW (water well) in the state.
- A well counts when it has a recorded yield in litres per second, or is marked DRY with no yield, which is taken as zero. Same rule as the position baseline of 22 December.
- Left out: the two uranium mine well fields of the position baseline, wells with no position, and exact repeats of position and yield.
- **Drylands:** aridity index (yearly rain over potential evaporation) below 0.5, the UN definition. Reported apart: arid (below 0.2) and the 26 to 32 S box of the position baseline. If the aridity layer cannot be obtained, mean yearly rain below 400 mm stands in.
- Wells outside the drylands may be used for training only.

## Split, fixed by position alone

- 50 km squares on the Australian Albers grid (EPSG:3577), origin at zero.
- Each square gets a role from the SHA-256 of its "column,row" name, last digit of the integer modulo 10: 0 to 5 development, 6 and 7 sealed test, 8 and 9 **vault**.
- **Vault** squares are never read by any script of this study. They stay fresh for the reviewed experiment.
- Sealed outcomes are written to their own file and read by the scoring step only.
- Training wells within 1,250 m of a sealed or vault well are dropped.
- Development uses five folds of whole squares, with the same 1,250 m gap.

Note: all these yields were downloaded on 22 December for the position baseline (arid box) or today (rest of the state). The baseline looked at position only. No feature of any kind has been compared with any yield before this plan.

## Scores

| Score | Definition |
|---|---|
| **Main: pairs ranked correctly inside an area** | In each 50 km square with at least 10 scored wells, the share of pairs with different yields put in the right order (ties in prediction count half). Squares are averaged with weights equal to their number of wells. Guessing gives 50% |
| Region-wide ranking | Share of all pairs of sealed dryland wells put in the right order |
| Best-ranked tenth | Among the top tenth by prediction in each square: share of wells in the top third of development yields, and share that are dry or below the bottom third |

Ranges: 4,000 resamples of whole squares. **Success for question 1: new minus Study 05 recipe is above zero on the main score and the 95% range excludes zero.** Reported whatever happens: every baseline, the arid subset, the 26 to 32 S box, results by rock type and by rainfall band, and the same comparison for salinity as a second outcome (exploratory).

## Methods compared on the sealed wells

| Name | Inputs | Learner |
|---|---|---|
| Position | Easting and northing | 150 gentle boosted trees (the earlier recipe's learner) |
| Earlier recipe | Position and the mapped surface geology unit | Same |
| **Study 05 recipe** | Position, 58 terrain numbers and 14 drainage numbers built with the Study 05 code, mapped geology unit, shares of rock groups nearby and distance to faults | 1,200 boosted trees plus 300 extra trees, averaged after standardising. Unchanged from Study 05 |
| New York worldwide model | Terrain and drainage only | Study 05 learner trained on the New York wells, applied here without retraining |
| **New** | Chosen in development from the candidates below | Chosen in development |

Satellite embeddings (AlphaEarth) are a candidate input for the new method. They are left out of the Study 05 recipe here because the embedding could only be fetched at a coarser scale than in New York; this is a change from Study 05 and is reported as one.

## Candidates for the new method

- **Geo data:** national airborne radiometrics (potassium, thorium, uranium), magnetics and gravity; the weathering intensity index; climate (rain, evaporation, aridity); soil and regolith grids; worldwide magnetics, gravity, lithology, permeability and river layers; AlphaEarth satellite embeddings.
- **AI-read geology:** a language model reads each map unit's published description, with the unit's name removed, and scores about a dozen properties (grain size, cementation, fracturing, karst, clay, salt-bearing, age). The scores replace or join the unit labels. The readers never see a well.
- **Learners:** boosted trees with other settings and objectives (ranking, quantile), CatBoost, extra trees, a small neural network, nearest neighbours in feature space, blends, training on several outcomes at once, adding the New York wells.
- **Not allowed as inputs:** well depth, water level, salinity, aquifer name, drilling date, anything known only after drilling; land use, greenness or crops; any layer built from bore records. Depth-to-bedrock grids trained on bore logs are tested apart and kept out of the main method.

Every recipe tried is logged with its development score in `results/groundwater/arid/development.json`. The new method is frozen when development stops improving, then the sealed wells are scored once.

## The language model as a judge (small, exploratory)

300 pairs of sealed wells from the same square, at least 2 km apart, with yields differing by at least a factor of three. A blinded Claude reader sees each well's inputs in words, with no coordinates, place names or unit names, and picks the stronger. Scored against the new method on the same pairs. No paid service is called.

## What would count as a failure

- The new method does not beat the Study 05 recipe on sealed wells: reported as such. Sealed wells are then spent and any further attempt needs fresh wells and a new plan.
- The Study 05 recipe does not beat position alone: terrain and geology did not carry over to drylands.

## Changes made after this plan was written (all before the sealed wells were scored)

1. **Drylands are defined from Australian station rainfall** (`cl_a_aridity`: station rainfall over CHELSA evaporation), not from CHELSA rainfall, which reads about a third too high around Adelaide. Decided before any drylands score was computed.
2. **Satellite and vegetation inputs stay out of the main method.** Green ground can show irrigation from bores that already exist. Both are locked as separate variants and reported with a split by drilling date.
3. **The method to beat is the full Study 05 recipe**, which scored higher in development than the lighter learner used for the sweeps.
4. **The frozen new method** was chosen on development wells only, after about 60 recipes: the Study 05 learner with a robust loss and rank-based extra trees, on terrain, drainage, wide-area relief, geology, geophysics and worldwide layers plus the AI readers' rock attributes, blended with a model that imitates the AI readers' blind 0 to 10 site scores (weight 0.3). Because it was the best of many, its development gain is flattering; only the sealed score counts.
5. **AI site scores** were added to the plan: blind readers scored 2,600 development sites from facts in words, never seeing a yield.
6. **The rock descriptions were not fully blind**: some formation and map-sheet names remain in the text the readers saw.
7. **Layers left out of every main recipe** because they are built partly from bores or interpretation of them: depth to bedrock, regional fault compilation, palaeovalley, palaeochannel and karst maps, regolith depth.
8. **Licence notes**: the gravity grid and CRUST1 state no licence; the GEM fault map is share-alike; the weathering index uses satellite input; airborne radiometrics have gaps.
