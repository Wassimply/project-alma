# Studies 01–08 and candidate sources · Planning review

This review records what was known from catalogue entries before extraction. See [the study report](README.md) for actual eligibility.

ALMA’s strongest lead for finding water is an electrical survey result in Côte d’Ivoire. The clearest result for AI is its ability to read ground vibration plots. A new study needs to measure whether either capability helps people choose better sites in a different area.

# Evidence from Studies 01–08

Each result has its own denominator. A well ranking compares two reported flow rates. A resonance match checks a reading against an expert’s estimate. A shortlist counts outcomes among a fixed number of selected sites. Only the last measure directly tests the selection decision, and historical records cover places someone already chose to drill.

## Ground motion and well flow

**[01 · Combining satellite, geological and vibration data](https://wassimply.github.io/project-alma/study-01.html)**. Across 20 producing wells, matching vibration information cut Astra’s average error on a logarithmic scale by about 12%. Astra correctly ranked 53.7% of pairs by flow. A random forest had the lowest average error. All 20 wells produced water, so this test could not measure dry holes avoided.

**[02 · Audio in new areas](https://wassimply.github.io/project-alma/study-02.html)**. Astra’s audio ranking reached 75% at Tug Hill, 53.4% at Springville and 38.6% at Oneonta. The apparent local gain failed to travel. A [follow-up with local examples](https://github.com/Wassimply/project-alma/tree/main/research/duration) also failed to establish an advantage.

**[03 · Recording time in Tunisia](https://wassimply.github.io/project-alma/study-03.html)**. At Tamra, Tataouine and Thala, increasing the window from 250 seconds to 29 minutes reduced disagreement between successive readings by a median 56.8% over nine station days. These were fixed professional stations. A separate New York check ranked depth to bedrock correctly in 75% of 66 comparisons from 21 depth records.

**[04 · Adding estimated bedrock depth](https://wassimply.github.io/project-alma/study-04.html)**. On 50 additional New York wells, maps ranked 62.0% of flow pairs correctly. Adding depth from a short recording yielded 65.2%, and using the long recording yielded 61.5%. Shuffling the short estimates among sites matched or beat the reported gain in 20.2% of runs.

**Correction to the early studies.** The [Study 05 audit](https://github.com/Wassimply/project-alma/blob/main/research/landscape/README.md#corrections) identified two misread Oneonta recordings. The earlier results preserve the original runs. Use the corrected reader for any replication. The Tunisian records come from a different network.

## What helps in new areas

**[05 · Terrain, geology and drainage](https://wassimply.github.io/project-alma/study-05.html)**. On 3,016 held-out New York wells, pair ranking rose from 51.8% to 56.0%. Among the top tenth of wells, 104 of 302 delivered at least 20 US gallons per minute. That is 34.4%, compared with 25.2% for the earlier model’s shortlist. This is the strongest reason to keep a map benchmark.

**[06 · Transfer to drylands](https://wassimply.github.io/project-alma/study-06.html)**. Across 15,953 South Australian wells in 49 held-out areas, the new method reached 56.3% against 55.3% for the earlier approach. In the 2,175 most arid wells it reached 51.6%, with a 95% interval of 48.5% to 55.1%. Report dry areas separately. AI reading of rock descriptions reached 55.0% alone in development, with little extra gain once other data were included.

**07 · Airborne electrical surveys in South Australia**. In this unpublished development study, adding electrical sections within 250 metres reduced yield ranking by 10.7 percentage points. The electrical model ranked lower salinity correctly 59.6% of the time across eight areas. Its advantage over the simple rule remained uncertain. The local research record is `research/em/README.md`.

## Study 08 and the strongest leads

**[Groundwater discovery in Côte d’Ivoire](https://github.com/Wassimply/project-alma/tree/main/research/fieldbench)**. In the [Bagoué archive](https://zenodo.org/records/5571534), 370 of 431 boreholes had positive flow. A simple rule based on conductive zone width and the electrical model each selected 110 positives in 110 picks. A rock model selected 101. The locations are masked and the timing of some features is unclear. Replication needs independent, dated profiles. Vertical soundings alone cannot reproduce the horizontal width rule.

**A stricter comparison.** In [Study 08’s exploratory test](https://github.com/Wassimply/project-alma/blob/main/research/fieldbench/README.md#bagou%C3%A9-c%C3%B4te-divoire), the width rule selected 101 of 110 with reported flow above 1 m³/h. Width times magnitude selected 106 and the six-feature model selected 107. The target was added after seeing the first results. A new study can preselect a flow threshold and test the best simple rule on independent records.

**[Terrain in northern Kenya](https://github.com/Wassimply/project-alma/blob/main/research/fieldbench/KENYA.md)**. A model trained in Australia selected 74 sites with reported yield in 81 picks, compared with 69 using a terrain rule. The gain was 6.2 per 100 picks, with a 95% interval of −3.3 to +15.9. Only four retained negatives explicitly identified a dry hole. The remaining uncertainty matters for discovery.

**[Water quality in Iraq](https://data.mendeley.com/datasets/rg23vtdw8s/1)**. In the [ALMA comparison](https://github.com/Wassimply/project-alma/tree/main/research/fieldbench), existing well depth selected 11 of 34 wells meeting the study’s salinity screen. Terrain plus seasonal imagery selected nine and the nearest wells rule selected six. The difference was uncertain. Actual drilled depth belongs in an existing well test only.

**[Astra on ground motion](https://wassimply.github.io/project-alma/study-08.html)**. The same ten-minute windows from Madagascar and New York yielded 137 of 160 matches from plots, 133 from conventional peak detection and 17 from accelerated audio. A match meant a resonance estimate within 20% of the published value. Astra trailed the numerical rule by one site in Madagascar and led by five in New York. A consistent AI advantage remains open.

**[Astra on salinity](https://github.com/Wassimply/project-alma/tree/main/research/fieldbench/astra)**. Astra picked the less saline well in 16 of 24 pairs, versus 15.5 for a simple electrical rule with half credit for ties. On the separate threshold test it selected zero qualifying wells in 14 picks. The full numerical model selected two, with or without Astra. Only three of 43 wells qualified. Report both ordering and actual qualifying picks.

# Public data leads for Study 09

These sources merit a records audit. The counts below describe published material. Eligibility for a new test depends on dates, coordinates, reuse terms, distinct sites, measured outcomes and enough independent areas.

## Drilling and geophysics

**South Africa · Bedford and Adelaide**. [Table 4-3 of the government report](https://www.dws.gov.za/ghreport/reports/2.2%282747%29.pdf#page=24) lists 30 attempts with dates, locations and airlift yields. One attempt was recorded dry on 9 April 2010. Another had a strike on 12 April. The report advises against routine abstraction at two other low-yield holes despite both encountering water. Some backfilled holes also had water.

**Local calibration example.** Set a prediction date before a later group of attempts. All methods receive the same earlier local results or none. Score both runs on the later sites. Group related retries and same-day attempts together. Only use information known by the prediction date. Check coordinate and pumping date inconsistencies. Airlift yield during drilling and a later pump test are different measurements.

[Mapumulo’s six boreholes](https://www.dws.gov.za/ghreport/reports/2.2%281272%29.pdf#page=18) offer a second small check of record matching. Verify the licence before reuse. The South African reports alone cannot establish a regional gain.

**Tanzania · Internal Drainage Basin**. [JICA’s electrical survey, Table 5-6](https://openjicareport.jica.go.jp/pdf/11873395_02.pdf) gives dates, coordinates and interpreted subsurface layers. [The drilling report, Tables 6-1 and 6-2](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=3) describes 30 test holes, 18 pumping tests, several explicit dry outcomes and some chemistry. Two printed coordinate pairs appear to match survey targets. Check all links, ambiguous water levels, units and [pump logs](https://openjicareport.jica.go.jp/pdf/11873403_06.pdf#page=17). No matching seismic archive is confirmed.

JICA describes [pumping tests at 18 constructed wells](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=25). Absence of a pump test does not establish a dry hole. For example, [the first drilling log](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf#page=10) shows a water level in the header while the drilling narrative describes finding none. Keep conflicting records unresolved until their timing and source can be reconciled.

**Malawi**. The [openwashdata drilling records](https://github.com/openwashdata/drillingdata) describe 152 observations, including locations, water strikes, depth, yield and conductivity. Check dry outcomes and repeated sites. The geophysics field indicates whether a survey occurred. It cannot substitute for the actual measurements.

**Madagascar**. The [Jangany archive](https://zenodo.org/records/12570786) supplied 38 usable waveforms, of which 35 matched electrical profiles in [ALMA’s audit](https://github.com/Wassimply/project-alma/tree/main/research/fieldbench). These are useful for checking how to combine measurements. Independent drilling outcomes and water samples for the same sites are missing.

**Mali · A design reference**. A [Koulikoro and Bamako study](https://hess.copernicus.org/articles/26/221/2022/hess-26-221-2022.html) used a flow above 0.5 m³/h for a hand pump. Its predictions concern villages and the records need prior authorization. The threshold illustrates why intended use matters. It is not a universal supply standard.

## Water quality

**Tunisia**. Published tables from the [Sidi Bouzid plain](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2010/hichem%20yengui%202010.pdf#page=5) and [Sfax basin](https://gnssn.iaea.org/main/NCP/Tunisia/LRAE/Documents/Publications/2012/BenCheikh%20et%20al%20QuatInt%202012.pdf#page=5) report depth and total dissolved solids. Check sample dates, measurement methods, location precision, duplicates and reuse rights before proposing a geographic test. The tables could support a depth comparison even if map matching fails.

**Iraq · New quality pilots**. The [Erbil Plain study](https://www.mdpi.com/2073-4441/14/18/2783) describes 16 wells sampled in February 2022, with depth, location and conductivity. Check coordinate conventions and the origin of reported dissolved solids. This small sample has little scope to evaluate the 2,000 mg/L cutoff. Its continuous conductivity readings are more useful.

The [Mosul study](https://www.mdpi.com/2071-1050/18/2/603) covers eight wells sampled repeatedly across seasons in 2022–23. Keep repeated draws with the same well. Depth and land use vary together. Public summaries can inform a seasonal check. The underlying measurements require a request to the authors. Neither Iraqi study supplies dry holes.

**Benin**. The [dry season](https://doi.pangaea.de/10.1594/PANGAEA.816556) and [rainy season](https://doi.pangaea.de/10.1594/PANGAEA.816559) campaigns offer a possible check of seasonal changes in electrical conductivity. Keep repeated observations of one groundwater source together. Report conductivity separately from measured total dissolved solids.

**What is still missing.** None of these sources yet establishes a large set with electrical profiles, seismic recordings and independent drilling outcomes at the same sites. An electrical comparison can proceed on its own where the records support it. The full multimodal question remains open until the measurements can be paired.
