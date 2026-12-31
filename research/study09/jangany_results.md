# Jangany • How much can one ground instrument predict about another?

At 35 matched stations in Madagascar, a model using Astra’s interpretation of a vibration plot reduced average error in predicting an electrical resistivity estimate by **7.36%** against a training median. A hybrid reached **7.58%**. The preselected numerical curve comparison gave a much smaller 1.74% reduction. These are errors on a logarithmic scale for one survey. The records contain no drilling success, water chemistry or flow outcomes.

[Analysis plan](jangany.md) · [Aggregate results](../../results/groundwater/study09/jangany.json) · [Source archive](https://zenodo.org/records/12570786) · [Archived Astra evaluation](../fieldbench/astra/README.md)

## Predictions on lines excluded from training

Each fit used four survey lines to predict the fifth. We measured mean absolute error on the natural logarithm of electrical resistivity estimated over 10–40 m. The station column gives each matched location equal weight. The line column weights each of the five profile lines equally. Smaller errors are better.

| Predictor | Station error | Line error | Change in station error | Lines improved |
| --- | ---: | ---: | ---: | ---: |
| Median of the other lines | 0.4788 | 0.4398 | Reference | — |
| Full H/V curve, 250 s | 0.4609 | 0.4415 | −3.73% | 3 |
| Full H/V curve, 600 s · primary | 0.4704 | 0.4545 | −1.74% | 3 |
| Full H/V curve, 1,200 s | 0.4575 | 0.4421 | −4.45% | 3 |
| Numerical peak, 250 s | 0.4728 | 0.4352 | −1.25% | 2 |
| Numerical peak, 600 s | 0.4848 | 0.4518 | +1.26% | 1 |
| Numerical peak, 1,200 s | 0.4930 | 0.4589 | +2.98% | 2 |
| Astra peak from accelerated audio, 600 s | 0.4752 | 0.4366 | −0.74% | 2 |
| Astra peak from H/V plot, 600 s | 0.4436 | 0.4060 | −7.36% | 2 |
| Equal average of plot and 600 s curve predictions | 0.4425 | 0.4157 | −7.58% | 3 |

Astra estimated resonance frequency during Study 08. Here a separate ridge regression learned to predict electrical resistivity from that estimate. This reuse required zero new API calls. The analysis verified the original media and 76 saved Astra responses, of which 70 belong to the 35 matched sites. All 38 original recordings had distinct nonflat axes, 200 samples per second and 20 minutes of data. We independently recomputed the electrical targets and checked the site names and coordinates against the source tables.

## Stability and limits

The plot model performed substantially better on two lines and worse on three. When we removed one line at a time and reran every remaining fit, the pooled gain ranged from 0.34% to 17.60%. For the hybrid, omitting one line reversed the direction of the gain. Averaging errors equally across lines favoured the plot model.

We also reassigned the measured inputs to different sites on each line and repeated the fits 2,000 times. Using the correction specified in the plan, scores at least as good as the original occurred for 18.89% of controls for the primary curve, 2.55% for the plot and 4.50% for the hybrid. Multiple comparisons, spatial dependence and reuse of a single campaign limit interpretation. Test the plot and numerical methods on independent surveys before drawing broader conclusions.

The 10–40 m electrical estimate depends on an inversion model. Even accurate predictions of that estimate could reflect geology shared by both signals. Whether either measurement helps find usable groundwater remains open.
