# Dataset inventory

Draft. Access and licences were checked on 22 December 2026.

This page shows what data exist and what we may do with them. It does not show that any of them finds water.

## The answer in short

1. **Satellite, terrain and climate data are not the problem.** They are free, and most need no login.
2. **Well records are the problem.** We found no open file for any MENA country that holds position, yield and failed wells at a useful scale.
3. **Geology is the second problem.** The only free digital map of Tunisia we could verify is drawn at 1:5,000,000. At that scale half a millimetre on paper is 2.5 km on the ground.
4. **So the first tests run abroad,** in South Australia and California. They test the method, not MENA.
5. **Being visible on a web map is not permission to use it.** The most useful MENA layers state no licence.

## Borehole records

| Dataset | Holds | Failed wells | Licence | Fit | Limits |
| --- | --- | --- | --- | --- | --- |
| **South Australia, arid zone** ([WaterConnect](https://www.waterconnect.sa.gov.au/Systems/GD)) | 16,497 water wells, 9,576 with a yield. After leaving out two uranium mines, **6,539 with a yield or marked dry, in 269 areas** of 50 km. 4,726 of them also have salinity | 240 marked dry | [CC BY 3.0 Australia](https://creativecommons.org/licenses/by/3.0/au/), as stated beside the download | **A0, A, B first** | "Dry" may mean dried up later: 35 of the 240 have a recorded yield or salinity. The official definition was not found. 1,337 wells have no drilling date |
| **California** ([state data portal](https://data.cnra.ca.gov/dataset/aem)) | 4,414 wells with yield and depth within 500 m of an airborne survey line, in 80 areas | No flag. Statewide, 2,117 of 238,845 yield records say zero, and the meaning is unclear | Wells public domain. Survey terms not stated | **C** | Only about 80 of the 8,991 wells within 1 km are in true desert. Only 366 state a position good to 50 ft |
| **US well inventory** ([v1.3.0](https://zenodo.org/records/25338963)) | 7.9 million wells with hydraulic records, including Nevada (34,020) and Utah (12,217) | Not checked | CC BY 4.0 | Extra dry regions | How many have a yield is not yet counted. One author, paper in review |
| **Yemen** (national database, shown by Groundwater Relief) | 64,289 site codes, 42,581 of them with a conductivity reading | No | **None stated. Ask first** | Best MENA set for **salinity** | Only 99 rows with yield |
| **Eastern Chad** (same organisation) | 533 boreholes, 55 coded SEC, read as dry | Yes, if the code means that | **None stated. Ask first** | Wet or dry, hard rock | Productive wells have no yield figure |
| **Zinder, Niger** ([PANGAEA](https://doi.org/10.1594/PANGAEA.778418)) | 3,681 depths to water | No | CC BY 3.0 | Depth to water | No yield |
| **Bagoué, Côte d'Ivoire** ([Zenodo](https://doi.org/10.5281/zenodo.5560936)) | 431 boreholes with flow and resistivity | 61 with zero flow | CC BY 4.0 | Its own resistivity features only | **Not for maps.** 201 rows share 64 positions, some with different rock types |
| **Wadi Hodein, Egypt** ([Zenodo](https://zenodo.org/records/21502023)) | Study data, 4.57 GB, not opened | Some, per the paper | CC BY 4.0 | Small MENA check | 40 wet and 40 dry or barren points |
| **Gafsa, Tunisia** ([open data portal](https://catalog.agridata.tn/dataset/les-puits-profonds-realises-en-2018-dans-la-region-de-gafsa)) | About 38 boreholes with depth, flow, level and salinity | **3 marked failed** | Tunisian open licence | Proof that such records exist | **No positions** |
| **Burkina Faso** ([paper](https://doi.org/10.1007/s10040-025-02876-5)) | 2,347 boreholes, 36% dry, each with a survey | Yes | Not public. Ask the authors | Would be the best African set for C and final siting | Every site was chosen with lineaments |
| **Upper San Pedro, Arizona** | About 1,856 wells near an open survey | No clear flag | **On hold.** Another inventory withdrew this agency's records over its terms | Possible untouched test region | Registry shows owners' names |

**Not usable:** Spain (119,583 "zero" flows almost certainly mean unknown). IGRAC's global layer (no wells for Tunisia, Algeria, Morocco, Libya or Egypt). WPDx (no yield, no MENA country).

**The Tunisian lead.** The Gafsa files show that at least one regional office records failures. The first request to a Tunisian partner can be small and exact: positions for about 38 boreholes that are already published.

## Satellite and terrain layers for experiment A

Coverage was checked over Tunisia. It still has to be checked over South Australia, where experiment A runs first, and over California. WaPOR's 100 m layer covers selected countries only. Its 300 m layer is global.

| Layer | What it adds | Detail | Login | Licence |
| --- | --- | --- | --- | --- |
| Copernicus DEM | Height, slope, valley position | 30 m | None | Free worldwide licence |
| Drainage and height above drainage | Where water gathers | Computed from the DEM | None | Ours to share |
| Sentinel-2 | Plants that stay green in the dry season, surface rock | 10 to 20 m, 2015 onward | None on AWS | Open |
| Landsat | Imagery **before** a well was drilled | 30 m, 1982 onward | None | Public domain |
| Sentinel-1 radar | Surface texture and moisture | 10 m, 2014 onward | None to search | Open |
| ECOSTRESS or Landsat heat | Cooler ground | 70 to 100 m | NASA account | Open |
| ASTER emissivity | Quartz against carbonate rock | 100 m, 2000 to 2008 | NASA account | Open |
| EMIT | Surface minerals | 60 m, patchy | NASA account | Open |
| CHIRPS v3 | Rainfall | About 5 km, 1981 onward | None | CC BY 4.0 |
| Historical climate | Temperature and evaporation over decades | Candidates such as TerraClimate and ERA5-Land. **Not checked yet** | To check | To check |
| Lineaments | Straight lines that may mark fractures | Drawn from the DEM, Sentinel-1 and Sentinel-2 by a rule fixed beforehand, and checked by two people | None | Ours to share. The evidence is contested, so they are tested as a **separate input** |
| WaPOR v3 | Water used by plants | 100 m and 300 m | None | CC BY 4.0. The 20 m Jendouba and Kairouan layers are **non-commercial** |
| JRC surface water | Past open water | 30 m, 1984 to 2024 | None | Free with credit |
| WorldCover | Farmland, to be masked | 10 m, 2020 and 2021 | None | CC BY 4.0 |
| AlphaEarth embeddings | Ready-made summary, for rung A2 | 10 m, yearly from 2017 | Earth Engine | CC BY 4.0 |
| NISAR L-band radar | Shallow buried channels in dry sand | 20 to 80 m, from June 2026 | NASA account | Open. **Wait for a full year** |

### How the layers become inputs

*Proposed. Not written yet.*

1. A script fetches each layer and logs its version, date and checksum.
2. Every layer is put on one common grid, for example 30 m.
3. Each pixel gets the same list of features, such as slope, distance to drainage, dry-season greenness, radar texture and rainfall.
4. The features are read at each well and in a ring around it, with images from before drilling where they exist.
5. One command rebuilds the whole table from the raw files, so others can check it.

## Geology and hydrogeology for experiment B

| Source | Scale | Access | Limits |
| --- | --- | --- | --- |
| **South Australia surface geology** ([mesac1026](https://catalog.sarig.sa.gov.au/dataset/mesac1026)) | 1:100,000 | Open, CC BY 4.0 | Used first |
| California, Nevada and Utah | Not checked yet | Not checked yet | Needed before experiment C and the dry western US test, because map B uses geology |
| **Tunisia, ONM maps** | 1:50,000 north and centre, 1:100,000 south | 100 to 120 TND a sheet, 2019 prices. Scans only | ONM keeps ownership. Layers drawn from them may not be shareable |
| Tunisia, hydrogeological maps | 1:50,000 (1951 to 1960), 1:200,000 (1965 to 1972) and 1:500,000 (1964 to 1991) | No download found | Probably based on wells, so the answer may leak in |
| Egypt, Conoco geology | 1:500,000 | Open server | Licence field blank. Ask first |
| Algeria, Morocco, Jordan | Good paper maps exist | No official open download found | Jordan sells some digitally |
| Libya | 1:2,000,000 | Free scan | Old and coarse |
| British Geological Survey Africa atlas | 1:5,000,000 | Open, share-alike | **Too coarse,** and its productivity classes use borehole yields |

If good Tunisian maps cannot be obtained, B in Tunisia is reported as **untested**, not as negative.

## Existing geophysics for experiment C

| Source | What it holds | Status |
| --- | --- | --- |
| **California airborne electromagnetic survey** | Resistivity by depth across farm basins | First test. The drillers' notes on sand and clay, needed for its control, are not checked yet |
| **Frome survey, South Australia** ([Geoscience Australia](https://pid.geoscience.gov.au/dataset/ga/72589)) | 32,300 km of lines, CC BY. The catalogue says version 4.0, the file itself 3.0 Australia | 734 labelled wells within 1 km, in 46 areas, 13 of them marked dry. Used to repeat C, not to lead it. A [2025 study](https://doi.org/10.1007/s13201-025-02407-3) found only weak links there with yield (R² 0.23) and salt (0.3) |
| Nevada surveys | About 29,800 km of lines, CC0 | Well service was down on the day |
| **Tunisia, ONM gravity database** | About 48,324 stations in the north and centre, roughly one per km² | Shows basin shape, not water. 40 TND a point in 2019. Worth asking about |
| **USGS passive seismic** | 139 recordings at Tug Hill with well depths, and others | Free test for the listening idea |
| Los Planes, Mexico | 57 recordings in arid ground, CC0 | Second listening test |
| Jangany, Madagascar | Passive seismic beside electromagnetics, CC BY 4.0 | Third listening test |

## Layers kept out, and why

| Layer | Reason |
| --- | --- |
| Global water-table models | Four of them disagree by more than 100 m over about a third of the land |
| Africa recharge map | Close to rescaled rainfall |
| SoilGrids, depth to bedrock, GLHYMPS | Predicted from the same terrain, climate and geology. Tested separately |
| GRACE, SMAP, IMERG | One cell covers far more than a well site. GRACE's native cell is larger than the whole Lower Medjerda study area |
| Ready-made InSAR | None for Tunisia, apart from one old frame. It mostly shows pumping. We can process our own from Sentinel-1 if a question needs it |
| EnMAP, PRISMA | Access or redistribution limits. Revisit if minerals prove useful |

## The biggest trap

Greenness, plant water use and farmland show **where people already pump**. A model can score well by finding existing farms. In a published study of the Lower Medjerda, land use came out as the most important factor. That may be the same effect. [EVALUATION.md](EVALUATION.md) sets the tests against it.

## Rules for our own data

- A register lists each source, its licence, the date fetched, a checksum and what we may publish.
- Non-commercial and share-alike layers are never mixed into an open release.
- We never publish well positions, owners' names or conflict-area data ourselves. Where a source already publishes its wells under an open licence, as South Australia does, the benchmark gives that source's well numbers and a script that fetches the rest.
- **Downloads are checked for completeness.** The South Australian service silently stops at 10,000 rows. An early download here missed 1,379 wells that way, and only a second, independent count caught it.
