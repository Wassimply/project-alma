# Study 09B · Tanzania’s electrical survey and drilling records

**Adding electrical profiles to terrain yielded no additional water encounters on three selections.** The strongest constraint was geography. All three clearly documented dry attempts came from one region. When we held it out, the model had no dry examples to learn from.

[Local comparison plan](tanzania_protocol.md) · [Analysis](tanzania.py) · [Aggregate results](../../results/groundwater/study09/tanzania.json) · [Checks](../../test/test_study09_tanzania.py)

## How we linked the records

The Japan International Cooperation Agency (JICA) published a survey of Tanzania’s Internal Drainage Basin. Its [geophysical report, Table 5-6](https://openjicareport.jica.go.jp/pdf/11873395_02.pdf#page=54) lists interpreted vertical electrical soundings, with dates, positions, layer resistivities and boundary depths. The [selection notes](https://openjicareport.jica.go.jp/pdf/11873395_02.pdf#page=63) describe how surveyors chose targets. These choices also reflected access and topography. We could assess only places they actually drilled.

Of 30 attempts in [Table 6-1](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=3), 11 had no matching area sounding within 100 m. For two more, the closest station disagreed with the named target. One survey date followed the drilling log date. We excluded all 14. We read dates from the [scanned drilling logs, PDF pages 2–16](https://openjicareport.jica.go.jp/pdf/11873403_06.pdf#page=2), checking the printed location against the matched sounding. The join uses the drilling sequence and place rather than national identifiers, two of which appear interchanged. The log header and summary can differ. Reported distances below use Table 6-1.

- **16 pairs** remained across five administrative regions. Twelve shared the exact printed coordinates. The largest offset was 38 m and the shortest lead time was 26 days. This checks the reported sequence. It cannot establish whether investigators revised the interpreted layer models after drilling.
- **Nine finds** had recorded critical yields from 2.4 to 33.1 m³/h in [Table 6-2](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=36). That measures a test result. Long-term pumping and water quality remain separate questions.
- **Three dry attempts** explicitly reported no groundwater to the reached depth in the [drilling narratives](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=22). The depth people planned in advance was unavailable.
- **Four unresolved records** included two with no water level found and two reporting a level but no clear strike. We kept these locations eligible for selection and excluded their uncertain labels from discovery training. Absent pumping records never counted as failures.

## What the comparison shows

We made predictions for each region with data from the others. Three regions met the four-candidate minimum. Each contributed exactly four candidates and one selection. Tied choices share credit equally. For example, a tie between one confirmed find and three dry attempts contributes 0.25 expected hits when selecting one site. The bounds below assign every unresolved record its least or most favorable outcome. They are not confidence intervals.

| Method | Expected water encounters in three selections |
|---|---:|
| Uniform choices | 1.75–2.25 |
| Lower ground relative to surroundings | 2–3 |
| More conductive profile | 2 |
| Terrain model | 1.25–2.25 |
| Electrical model | 1.25–2.25 |
| Both inputs | 1.25–2.25 |

The paired gain from both inputs over terrain was exactly zero under every assignment of missing outcomes. Against the simple conductive profile rule, the difference ranged from −0.75 to +0.25. Lower ground deserves another test, although only one eligible region had both confirmed finds and dry attempts.

**Checks.** Restricting links to exactly coincident coordinates left just one eligible selection. Terrain and the combined model both found water. Training only on confirmed 2006 outcomes left zero dry examples, so both approaches tied all five 2007 candidates. Selecting two gave an expectation of 0.8 finds. With the wider water-level proxy, terrain picked three records with measured levels and the combined model picked two. None of these checks estimates the benefit of five earlier local observations.

This is a partial electrical pilot. It includes no matched three-axis recordings, and the vertical profiles do not measure lateral anomaly width. [Mapzen Skadi](https://registry.opendata.aws/terrain-tiles/) provides retrospective terrain context. Its historical availability in this form is unverified. Only one survey programme was available. The results establish neither cost savings nor a case for field advancement.

## Reproduce

The public checks use the saved summary. The three numerical checks run when NumPy and scikit-learn are present. For a full rerun, use Python 3.12, pypdf 7.4.2, NumPy 2.5.5, SciPy 1.18.1 and scikit-learn 1.10.0. Run from the repository root.

```sh
python -m unittest discover -s test -p 'test_study09_tanzania.py'
python research/study09/tanzania.py --prepare --fetch
python research/study09/tanzania.py --score
```

Preparation retrieves missing sources, verifies the PDFs and writes a local prediction file. Omit `--fetch` for an offline rerun with the cache. Scoring requires the same cohort, plan and prediction hashes. Different numerical environments may produce a different lock and need review. This is a local reproducibility check. The reports and some outcomes were visible during planning.

[JICA’s site policy](https://www.jica.go.jp/english/policy/index.html) and [terrain source terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) apply to the respective sources. Raw files, geographic coordinates, individual matches and model predictions stay under `data/cache/study09/tanzania/`. The public result contains only aggregate statistics and hashes. No model API is used.
