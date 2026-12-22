# ALMA · What must the recorder achieve?

**A simulated planning exercise.** It contains no soil, farm or geophone measurement. It tells us which bench result would make a field survey worth attempting.

We simulate walking a 24 m buried line with markers every 1.2 m. Leaks, sound fittings and pumps vary in strength from line to line. Three reading rules see the same lines.

| Rule | What is recorded | How it is read |
| --- | --- | --- |
| Single listen | One capture while irrigating | Each marker against its neighbours |
| Irrigating minus rest | Two captures, probe untouched | Difference against the median of the line |
| Pressure minus rest | Outlets shut and line pressurised, then pressure released | Difference against the median of the line |

Every rule gets its own threshold, set to raise an alarm on about one in a hundred of 10,000 separate intact lines and then frozen. The proposed farm test stops at the first alarm on 29 intact lines, so a looser setting would almost certainly fail it. A leak is located when the flagged marker is within one spacing of it. Each condition has 2,000 lines.

## Results

| Spread of repeated captures | Single listen | Irrigating minus rest | Pressure minus rest |
| ---: | ---: | ---: | ---: |
| 1.5 dB | 4% | 82% | 97% |
| 2 dB | 4% | 65% | 88% |
| 3 dB | 3% | 35% | 59% |
| 6 dB | 2% | 4% | 9% |

At 1.5 dB, irrigating minus rest raises an alarm on 84% of lines with a noisy but sound fitting. Pressure minus rest does so on 1%, close to its rate on plain intact lines. That advantage comes from the assumption that fittings are silent without flow. A leak level equal to the quiet background at 1 m is located on 23% of lines, and 5 dB above it on 80%.

The bench limit is therefore a spread of 2 dB. Even then the farm test is strict. A survey with the simulated alarm rate of 1.3% would get through 29 intact lines without an alarm about two times in three.

These numbers set targets for the [proposal](../../output/pdf/ALMA-proposal.pdf). They do not predict field accuracy. The model uses one frequency band, uniform soil and normal errors. It ignores resonances, reflections, wind gusts and leaks that keep draining after the inlet closes.

## Reproduce

```sh
node evals/survey/plan.js
```

This checks the stored [results](../../results/survey/plan.json). Add `--write` after changing an assumption in [survey.js](../../public/survey.js). The website uses the same model for its simulated walk.
