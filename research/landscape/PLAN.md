# Landscape study: plan written before any sealed outcome was opened

Written 2026-12-23, after development on known wells and before the flows, depths or rock depths of the sealed wells were downloaded.
Position lists only were used to choose the sealed wells. Changing anything below after scoring must be reported as a change.

## Questions

1. **Flow.** Does adding terrain, drainage, mapped geology and satellite features rank well flow better than the earlier recipe (position and mapped surface geology)?
2. **Bedrock depth.** Does reading the ground recording with AI, and leaning on the landscape when the reading is unsure, estimate depth to bedrock better than taking the tallest resonance peak?
3. **Peak reading.** Do the AI readers agree with the published USGS peak more often than the tallest peak does?

## Sealed test data

- Ten recording surveys never used by ALMA: Broome, Chenango, Delaware, Franklin 2019, Genesee Valley, New York City and Long Island, Orange, Owasco Inlet, Rensselaer, Saratoga.
- **Flow:** every New York State well with a flow on record within 5 km of one of their stations: 3,016 wells. List hash (SHA-256): `34feadec6866965715e021059eb42d4f343ce7be78a72fae4e327836f4f879d0`. A further 543 wells within 1,250 m of a sealed well are used for nothing.
- **Bedrock:** stations with a rock depth in the USGS table; otherwise the nearest state well that reached rock within 250 m. One station per well, the closest.
- Training wells: 107,077. No sealed well's flow, depth, casing, water level or rock depth has been downloaded.

## Frozen methods

- **Flow, new:** the average of standardised predictions from boosted trees (1,200 trees) and extra trees (300 trees) on position, 58 terrain, 29 geology and aquifer-map, 14 drainage and 128 satellite-embedding features (AlphaEarth 2018, 40 m). Target: log(1 + gallons per minute).
- **Flow, earlier recipe:** position and mapped surface geology, with the learner that suited it best in development (150 gentle boosted trees).
- **Depth, new:** probability of each candidate peak = mean of GPT-6.3 Astra (picture plus landscape hint) and a blinded Opus 5.6 reader (same picture and hint). Reading depth = 366.85 × f^-1.038 ft (published USGS relation). Final log depth = p × reading + (1 − p) × landscape estimate, with p the probability of the chosen peak.
- **Depth, earlier method:** tallest peak between 0.39 and 43 Hz with the same USGS relation.
- **Landscape estimate:** boosted trees for log sediment thickness, trained on wells more than 5 km from any station, treating wells that never reached rock as "deeper than drilled".

## Scores and success

| Question | Main score | Success |
|---|---|---|
| Flow | Share of well pairs ranked correctly inside each survey area, areas pooled by pairs | New minus earlier above zero, 95% range excludes zero |
| Bedrock depth | Root-mean-square log error, upstate stations | New smaller than earlier, 95% range of the difference excludes zero |
| Peak reading | Share within 20% of the USGS peak, all fresh stations with one | AI minus tallest above zero, 95% range excludes zero |

Ranges come from 4,000 resamples: 2.5 km blocks of wells within survey area for flow, stations within survey for the others.
Reported either way: median error, share within a factor of 1.5, ranking within survey, the landscape alone, the USGS expert peak as a reference, New York City and Long Island on their own (different geology, not in the main depth score), and the best-ranked tenth of wells in each area (share with at least 20 gpm, share under 3 gpm).
Exploratory only: whether the recorded thickness adds to flow at the few stations with a sealed well within 500 m.

## Tried during development

Flow, judged on 20 km areas left out of training (chance 50%): position 52.3; earlier recipe 53.2 to 54.2 by learner; geology and aquifer maps 54.7; satellite alone 54.9; terrain 55.9; terrain, geology and aquifers 56.9; plus drainage 57.0; everything 57.0 to 57.4 by learner; learning local contrast 55.9; a ranking objective (no better, combined 57.1); extra trees 57.1; boosted and extra trees 57.5 (chosen); adding strong and weak chances 57.5; a small neural network on terrain pictures (first area 55.2 against 57.2).
Depth, 51 known boreholes, typical error factor: tallest peak 2.48; landscape alone 2.23; Astra 1.84; Opus 1.83; the two averaged 1.84; leaning on the landscape when unsure 1.62 (chosen); half landscape below 0.6 confidence 1.64; adding the trained picker 1.67; USGS expert peak 1.57.
Peak reading, 322 known recordings: tallest 77.0%; trained picker 83.2%; Astra 83.5% with the hint and 84.8% without; Opus 84.5%; combinations 84.5 to 85.4%.

## Changes made before any rock depth was opened

- **A fault in our file reader.** Text exports with an extra time-marker or satellite column were read with the wrong number of columns, which mixed up the three axes. The AI readers exposed it by calling 18 recordings hopeless. The reader now counts the columns in the file itself. It affected 26 upstate recordings and all of New York City and Long Island; these were redrawn and read again by both AI readers from new pictures. Two development recordings (Oneonta, OGHVSR1 and OGHVSR2) had the same fault and stay in the trained picker as they were; they carry no drilled rock depth.
- **Left out:** three upstate recordings (two last under three minutes, one published file is empty) and two in New York City that are too short.
- **Recordings and instrument files disagree** at a few stations, including four in Rensselaer. The published text export is kept throughout, as in all earlier ALMA work.
- The flow part of this plan was already scored when the fault was found. It uses no recordings and is unaffected.

## Corrections made after scoring

Two independent checks were run after everything was scored. The text above is left as it was written, and these statements in it are wrong:

- **"No sealed well's flow has been downloaded" was false.** Files from the earlier duration and raw studies already held the flows of 944 of the 3,016 wells (Owasco 653, Chenango 154, Franklin 65, Broome 39, Delaware 33). No script of this study read them, and none of those wells was used for training or tuning. The 2,072 other wells are also scored on their own.
- **"Ten recording surveys never used by ALMA" was false for Franklin.** Its two stations, FHVSR1 and FHVSR10, are the same files as two recordings in the known Salmon River survey, used in development. The main depth and peak scores now leave them out, and the planned version is reported beside them.
- **One station per well, the closest.** The distance to a borehole named by USGS is mostly unknown, so ties were broken by station name. Upstate this matters little. In New York City it does, and the range over random choices is reported.
- The plan was not registered anywhere outside this computer. Its order of events rests on local file times.
