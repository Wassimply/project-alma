# Study 09B • Jangany instrument comparison

## Design fixed before scoring

Use the [Jangany measurements](https://zenodo.org/records/12570786) and [Study 08 API record](../fieldbench/astra/README.md) already examined in ALMA. Five profile lines belong to one campaign. The study team has seen these data and their earlier scores. This analysis is a sensor comparison. It contains no independent groundwater outcomes, so every result is exploratory.

**Question.** Does the horizontal-to-vertical spectral ratio (H/V) predict a separate estimate of underground electrical resistivity when the entire target survey line is left out of training? The target is the natural logarithm of the thickness-weighted geometric mean resistivity over 10–40 m, in ohm metres. Use the 35 stations with exact coordinates and consistent station names in Study 08. Do not train on the omitted line or on other measurements from its sites.

**Primary contrast.** Fit ridge regression to the 240 values of the log H/V curve for the central 600 seconds. Score mean absolute error on log resistivity against a prediction of the median log resistivity on all other lines. Report station-weighted error, equally weighted line error, the number of lines improved, and results after omitting each whole line and refitting all remaining folds.

**Other comparisons.** Use the centered 250 s and full 1,200 s curves. Also fit the log frequency of each window's highest H/V value as a single numerical predictor. Use the existing GPT-6.3 Astra peak estimates from the Study 08 plots and accelerated audio on the same central 600 s as separate single predictors. A fixed hybrid averages the 600 s curve model and Astra plot model in log units. No model gets a published peak as an input.

**Fitting.** Standardize each column on training stations only, use an unpenalized intercept, and set the ridge penalty to the feature count. This is equivalent to using a unit penalty on features scaled by the square root of their dimension. No tuning or refitting after test inspection. Retain all eligible sites, even on lines with a poor result.

**Alignment check.** Within each line, rotate a random ordering by one to reassign every station to another reading on the same line. Repeat 2,000 times using seed 902023 and the same permutation for all predictors. Refit with both development and evaluation recordings reassigned. Report the median reassigned error and the fraction of reassignments with error as low as the matched result, adding one to numerator and denominator. This is a diagnostic of spatial matching. Neighbouring samples are correlated. Do not interpret it as a confirmatory test.

**Reproduction.** Run `python research/study09/jangany.py` with the verified Study 08 Jangany archive, original media cache and saved results. The command checks request integrity offline, rebuilds the H/V spectra and recomputes the electrical targets. It never makes model calls. Run `python research/study09/jangany.py --verify` to check the anonymous line aggregates and input digests without any raw cache. The aggregate report omits station names and coordinates.
