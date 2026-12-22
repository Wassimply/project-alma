# Tug Hill feasibility study, 22 December 2026

These choices were written after checking station counts and approximate match distances, before scoring models or looking at test discharges. This is an exploratory, local plan, not a preregistration.

* Question: does adding three-component ambient vibration data to historical satellite reflectance and surficial geology improve prediction of a **nearby completed well's reported test discharge**? This is a spatial association study. The NY public export gives no individual drilling dates, and vibration recordings may postdate drilling. It cannot establish discovery, water quality, causation or sustainable supply.
* Use USGS Tug Hill, NY DEC water wells since April 2000, May 1999 Landsat 5 and mapped surficial geology. Remove inconsistent survey coordinates, invalid signals and missing inputs. Pair each station with its nearest measured well within 250 m, then retain only the closest station for each well. Missing yields stay missing. No reuse of yields in a test set. Check 100 m and 500 m separately. Match by distance without using yield magnitude. No depth, drilling details, well identifiers, published resonance picks or site names as model inputs.
* Primary score is mean absolute error on ln(1 + discharge in US gallons per minute). Report median absolute error in gpm and rank correlation too. Compare the training median, position, satellite, vibration, satellite + geology, and all three with a fixed small-sample random forest. Compare the same anonymous test set to a single multimodal assessment. No tuning against held-out scores.
* Order by northing, reserve the northernmost third (up to 10 stations), exclude training examples within 1 km of test stations or wells. Show anonymous satellite patches, mapped units and vibration spectra, plus training discharges, in one chart packet. Keep outcomes local and score after freezing predictions. Secondary check: leave one site out with the same buffer. Tiny samples, correlated sites and uncertain well locations make small differences inconclusive. Do not change thresholds to obtain a positive result.
* Secondary diagnostic: compare a simple, automatic spectral peak to USGS published picks. Agreement with expert processing of the same signal is not independent validation of water yield. No cheap sensor or MENA validation is implied.

## Multimodal expansion before scoring

Access to GPT-6.3 Astra was confirmed. In addition to the northern holdout, use two disjoint middle and southern test blocks on the primary cohort, each in an independent stateless request with its own training set. This gives one out-of-sample prediction per station. Use ceil(n/3) for the north, split the rest in half. Do not feed previous responses or scores to any run. Repeat the northern request twice for a variability check only. Use the first prediction for the main result. The in-chat model does not choose or modify these predictions.

After receiving the five fusion responses, before calculating any scores, add three matched Astra input controls per block (satellite, vibration, satellite + geology). Keep row order, labels, scale and model fixed. No repeated sampling to select the best result. These controls are exploratory. The model input is a spectrally processed measurement, not raw audio.

## Post hoc specificity check

After observing lower Astra error with spectra, test whether correct pairing matters. Within each held-out block rotate query curves and their numerical summaries by one, two and three rows. Keep training examples, query imagery, geology, ID, formatting and prompt fixed. Use three rotations per block to compare typical model error with the original. This is a descriptive negative control, not a significance test. Never select the best rotation.

## Correction after header audit

Initial results used archive folders, station table and DMS checks. Subsequent inspection detected duplicated waveforms and discrepancies between recorder GPS, time, IDs and catalog. Preserve the initial run separately as superseded. For every station require a unique waveform payload across the whole archive, matching header ID, date matching the catalog exactly, unambiguous header GPS within 50 m of the station table, plus the original screens. These stricter exclusions are post hoc. Repeat the same models and rotations with no other changes. Do not treat the corrected sample as an independent replication.

After the corrected scores were visible, add a descriptive ranking diagnostic. Only compare pairs in the same held-out group, skip equal measured flows, and give tied forecasts half credit. Do not count these dependent comparisons as independent observations.
