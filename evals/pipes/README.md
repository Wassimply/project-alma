# ALMA · Can a leak detector transfer between pipe layouts?

We trained on labeled **laboratory** measurements. The binary target is the presence of an induced leak. The model never sees filenames, demand settings or the names of the physical defects. Run [notebook 03](../../notebooks/03_pipe_transfer.ipynb) to inspect the results, including a second implementation of the nearest-neighbour prediction.

## Findings

The nearest-neighbour detector looks up the closest training example in a vector of 54 instrument features. The same 40 scenarios are evaluated in every row.

| Held out in each test fold | Training size | Leaks detected | False alarms | Balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| One demand setting | 30 | 32/32 | 1/8 | 93.75% |
| One pipe layout | 20 | 32/32 | 7/8 | 56.25% |
| All examples sharing either layout or demand with the test | 15 | 31/32 | 8/8 | 48.44% |
| Always signal a leak | — | 32/32 | 8/8 | 50.00% |

All 40 nearest neighbours in the demand test came from the same layout as the query. The only false alarm was the intact branched network at zero demand. The encouraging score supports further tests within a familiar installation. In the strict test the model flagged all intact cases and missed a longitudinal crack in the looped network at zero demand. The three splits differ in training size as well as operating conditions, so the drop cannot be attributed solely to layout.

We also evaluated centroids, individual instruments, gain normalization, and a paired noise check. In 20 matched hydrophone cases the centroid decisions were identical across the quiet and noisy variants. Both versions raised four false alarms in four controls. Identical decisions do not establish noise robustness.

**Follow-up.** We designed two calibration strategies after seeing the initial gap. An offset based on three local intact references missed 27 of 32 leaks. Voting on separate corrections missed 28. For 15 of 40 scenarios the reference choice changed the prediction. An intact-only hydrophone detector caught 19 of 32 leaks with two false alarms. These methods get extra local information. Their performance needs replication in additional installations.

**How far does each change move the sound?** We compared pairs of scenarios that differ in one respect and took the root-mean-square difference across all 54 features. The layout medians rest on only four pairs.

| Sensors | Leak appears, 32 pairs | Demand changes, 12 pairs | Layout changes, 4 pairs | Layout exceeds leak | Same leak on both layouts |
| --- | ---: | ---: | ---: | ---: | ---: |
| All six | 9.6 dB | 7.9 dB | 13.2 dB | 29/32 | 25/32 |
| All six, loudness removed | 6.3 dB | 5.2 dB | 10.5 dB | 31/32 | 26/32 |
| Hydrophones | 9.5 dB | 6.0 dB | 15.0 dB | 32/32 | 15/32 |
| Accelerometers | 8.2 dB | 10.1 dB | 9.3 dB | 18/32 | 25/32 |
| Pressure | 3.6 dB | 3.0 dB | 14.5 dB | 31/32 | 28/32 |

The last column is a stricter check. It compares two layouts that carry the same leak. The overall direction holds, but the hydrophone result does not. No condition was recorded twice. Two different leaks in the same pipe already differ by a median of 6.6 dB, so we cannot separate the leak effect from ordinary variation between recordings.

This analysis was designed after we saw the transfer gap. It motivates comparing a line with itself in the [ground survey proposal](../../output/pdf/ALMA-proposal.pdf) and the [research paper](../../output/pdf/ALMA-paper.pdf). [Notebook 04](../../notebooks/04_layout_shift.ipynb) · [Code](shift.py) · [Stored values](../../results/pipes/shift.json)

[Protocol and feature definitions](PROTOCOL.md) · [All predictions by scenario and fold](../../results/pipes/scores.json) · [Tests](../../test/test_pipes.py)

## Reproduce

From the repository root, Python 3.10+ can rerun every classifier from the committed features without installing anything, contacting a model or accessing a network.

```sh
python3 evals/pipes/benchmark.py
python3 evals/pipes/shift.py
python3 -m unittest discover -s test
```

To rebuild the features, use the notebook environment in the [main guide](../../README.md#reproduce-the-evaluation). Download the publisher’s [version 1 archive](https://data.mendeley.com/public-api/zip/tbrnp6vrnj/download/1) (about 1.08 GB) outside the repository. Pass the complete ZIP to the extractor.

```sh
.venv/bin/python evals/pipes/extract.py /path/to/tbrnp6vrnj-1.zip
```

The extractor checks the published SHA-256 digests of all three instrument archives, reads the source files without executing bundled code, checks the timestamp grids and compares its result with [features.csv](features.csv). Each row includes the original path, file fingerprint, sample count, sample rate and nine log powers. Avoid recomputing physical frequency bands from the article’s nominal 51.2 kHz rate. The timestamp grids in all 160 exported CSVs match 25.6 kHz per channel. The hydrophone files follow the supplied mono, little-endian, signed 32-bit PCM specification at 8 kHz. Source lengths vary. We retain the first 30 seconds in each file. Append `--write` to the extractor and then the benchmark only when intentionally regenerating reviewed artifacts.

## Source and license

Mohsen Aghashahi, Lina Sela and M. Katherine Banks (2022). [Dataset of Leak Simulations in Experimental Testbed Water Distribution System, v1](https://doi.org/10.17632/tbrnp6vrnj.1). Mendeley Data. [Measurement paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147960/). The recordings are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). ALMA releases the derived table, plots and evaluation data under that license with the transformations described above. No endorsement is implied.

The source is one 47 m PVC testbed with two configurations. The 280 labeled recordings are correlated. Two additional standalone background files were excluded. The 240 primary traces and 40 quiet alternatives give 40 distinct condition groups. We make no claim of synchronized channels, calibrated leak flow, geophone performance, localization or water savings.
