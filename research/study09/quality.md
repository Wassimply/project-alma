# Study 09A · Can depth help prioritize groundwater samples?

**A simple rule found a useful local pattern in northeast Tunisia.** At Oussja, 63 existing wells had the depth and elevation a survey team could know before sampling. Eight lacked a conductivity reading. Of 16 choices made by taking the deepest wells, 12 passed the conductivity screen, two failed and two remained unknown. Choosing the highest sites gave the same counts.

The test asks which existing wells to sample first. The data cannot establish where to drill, how much water a new well will yield, or whether a water source is safe.

[Original design](quality_protocol.md) · [Five survey results](../../results/groundwater/study09/quality.json) · [Follow-up design](quality_checks.md) · [Follow-up results](../../results/groundwater/study09/quality_checks.json)

## What a team would have known when selecting wells

The original analysis required complete data. A [follow-up](quality_checks.md) restored every Oussja well with depth and elevation before selecting one quarter, rounded up. This gives a more realistic candidate list. Seven of the 70 records still lacked a required predictor. A positive screen means reported electrical conductivity of at most 3,000 µS/cm.

| Method | Possible passes in 16 checks |
|---|---:|
| Highest elevation first | 12–14 |
| Deepest first | 12–14 |
| Iraqi model using local depth percentiles | 11–14 |
| Iraqi model using depth in metres | 6.12–8.63 |
| Iraqi model using depth and elevation in metres | 3.71–5.74 |
| Uniform selection | 5.33–7.37 |

Fractions give the expected count across equally likely ways to resolve ties. The ranges account for missing conductivity measurements. Sampling uncertainty is additional. Giving each unknown well the same outcome under both methods, the percentile model gains **4.40 to 7.90 expected passes** over uniform selection and **3.80 to 6.45** over the unscaled model. It ties or trails either simple rule by one. These bounds cannot establish statistical reliability across regions.

## Why local ranks help here

The [northern Maysan training inventory](https://data.mendeley.com/datasets/rg23vtdw8s/1) covers depths from 40 to 130 metres. Of 55 complete Oussja records, 53 fall outside this range. A tree model using metres assigns the same score to many shallow wells. Ranking depths within each inventory lets a moderately deep well in Tunisia be compared with a moderately deep one in Iraq. The transformation uses all candidate depths, with no local chemistry labels.

In that original 55-well comparison, 21 wells passed. The percentile model selected 12 passing wells in 14 picks, against 6.30 expected for the raw depth model and 5.35 at random. Deepest first and highest first each selected 12. Those two shortlists overlapped by 11 wells. Depth and elevation had a Spearman rank correlation of 0.905, so we cannot identify which factor explains the pattern. Changing the threshold to 2,700 or 3,300 µS/cm after scoring yielded 12 or 13 passes respectively for the same 14 percentile choices.

**The result did not establish transfer across surveys.** Every one of 16 Erbil records passed, so every method selected four passes. A subsequent test in Mosul used the same eight wells across four campaigns. The depth percentile model selected one passing well in two each time. Uniform selection expected 1 to 1.5. This was a follow-up on eight sites, with agricultural use concentrated among deeper wells.

## A separate test of reported dissolved solids

The screen for reported total dissolved solids (TDS) was at most 2,000 mg/L. Three Tunisian surveys supplied 82 existing wells with a total depth and a usable TDS entry. These records are separate from the conductivity test. No model consistently improved on uniform sampling. Values below are expected passes in the stated quota.

| Survey | Passes among eligible wells | Quota | Uniform | Depth in metres | Local depth percentile |
|---|---:|---:|---:|---:|---:|
| Sidi Bouzid | 9/38 | 10 | 2.37 | 2.31 | 3 |
| Continental Intercalaire | 4/25 | 7 | 1.12 | 1.12 | 1 |
| Rejim Maatoug | 0/19 | 5 | 0 | 0 | 0 |
| All three inventories | 13/82 | 22 | 3.49 | 3.43 | 4 |

The [FAO salinity categories](https://www.fao.org/4/T0234e/T0234E01.htm) supply comparison values. They refer to conductivity at 25 °C. Temperature compensation and independent TDS measurement could not be verified consistently. Conductivity was analyzed in its reported units after unit conversion. No conductivity measurement was converted to TDS. Suitability depends on other factors including crop, soil, drainage and chemistry.

## Source and methods audit

The original five tests covered 153 complete records, 137 in Tunisia and 16 in Iraq. The restored Oussja inventory and Mosul follow-up are separate checks. The source tables had been inspected before scoring. This is retrospective geographic transfer. Some target surveys predate the training observations, and Maysan dates are approximate. There is no claim of forward validation.

- **Training.** Ghalib et al., [northern Maysan v1](https://doi.org/10.17632/rg23vtdw8s.1), CC BY 4.0. The [Study 08 source register](../fieldbench/SOURCES.md) supplies the data and Mapzen Skadi terrain provenance. The same selection of 124 distinct locations from 125 records applies to both screens. Elevation uses the nearest terrain cell. Each destination with elevation uses its published values. Differences in resolution and coverage may affect transfer.
- **Sidi Bouzid.** Yangui et al., [Table 1](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2010/hichem%20yengui%202010.pdf#page=5). June 2005, 14 boreholes and 24 dug wells. Depth and TDS are tabulated across two pages.
- **Continental Intercalaire.** Dhaoui et al., [Table 1](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2016/Dhaoui%20et%20al%20JEnvRad%202016.pdf#page=4). May and November 2010, 25 records. Twenty-four depths fall outside the Maysan range.
- **Rejim Maatoug.** Houcine et al., [Table 1](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2014/Jarraya%20et%20al%20JHydroEnvRes%202014.pdf#page=5). The 2010 study reports 31 samples in the table. Only the first 19 have both total depth and TDS. The EC column has ambiguous scale and is excluded.
- **Oussja Ghar el Melah.** Ben Ammar et al., [Table 1](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2016/Ben%20Ammar%20et%20al%20EnvEarthSc%202016.pdf#page=6). March–May 2010. Field EC in mS/cm follows the article text, converted to µS/cm by multiplying by 1,000. No static water level, ions or contemporaneous chemistry enter prediction.
- **Sfax.** Ben Cheikh et al., [Table 1](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2012/BenCheikh%20et%20al%20QuatInt%202012.pdf#page=5). Excluded because depth describes the water-bearing formation.
- **Erbil.** Seeyan et al., [Tables 1 and 7](https://www.mdpi.com/2073-4441/14/18/2783), CC BY 4.0. February 2022. Sixteen wells, reported elevation retained including one unusually high value. Use field EC because TDS closely follows a fixed multiplier of conductivity.
- **Mosul.** Altahaan and Dobslaw, [Tables 1–5](https://www.mdpi.com/2071-1050/18/2/603), CC BY. Use reported well means for winter and summer in 2022 and 2023. The public article provides summaries. The raw samples are available by request.

The archived Tunisian papers are publicly readable. Their redistribution rights are unverified. ALMA publishes only aggregate analyses. Input PDFs, coordinates, identifiers and row-level predictions remain in private caches. No paid API calls or new field measurements were used in this arm.

## Reproduction

Use Python 3.12 and the [Study 08 dependencies](../fieldbench/requirements.txt). From the project root, fetch the pinned sources, freeze scores, then evaluate each analysis. Fetch reuses only the required existing cache files when present.

```sh
python -m research.study09.quality fetch
python -m research.study09.quality freeze
python -m research.study09.quality score
python -m research.study09.quality_checks fetch
python -m research.study09.quality_checks freeze
python -m research.study09.quality_checks score
python -m unittest discover -s test -p 'test_study09_quality.py'
```

The saved reports include checksums of the designs and prediction files. Confirm the hashes match after replication. The two trials use the same [Study 08 estimator](../fieldbench/benchmark.py). No well-level source records, labels or scores are required for the aggregate tests.

**Next test.** Compare the depth and elevation rules against the percentile model in independent coastal catchments with complete dated conductivity records. Freeze all candidate lists before sampling. Include the cost of obtaining depth records and measuring conductivity. The present study cannot justify field advancement on water quality.
