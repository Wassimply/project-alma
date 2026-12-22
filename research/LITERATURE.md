# Literature review and gap analysis

Draft, 22 December 2026. Not reviewed by a hydrogeologist yet.

**This is a documented scoping search, not yet a systematic review.** The largest free index, OpenAlex, refused every request on the day because its shared daily quota was used up. The records were screened once, not by two people, with the help of an AI model. [What is missing](#what-would-make-it-systematic) is listed at the end.

How far each source was read is marked: **F** full text read by passage, **A** abstract only, **S** search extract only, **T** title only.

## The answer in short

1. **Maps that combine satellites, terrain and machine learning are common.** Few are tested on what wells really gave, and almost none on wells in separate areas.
2. **Adding ground geophysics probably helps, but the gain has rarely been measured.** One 2026 study from Zimbabwe reports a large gain. We could read only its abstract.
3. **No published link was found between passive seismic readings and well yield.** That does not rule it out. It means nobody appears to have tested it.
4. **No study was found where a language model improved a groundwater prediction.** Nothing shows it cannot either.
5. **The best opening is a fair, open test.** That means the same wells, separate areas, real failed wells, and published code and data.

## What the published scores mean

The usual score is AUC. It is the chance that the map ranks a good well above a poor one: 0.5 is guessing, 1.0 is perfect.

Scores above 0.90 usually come from an easier question. The map is asked to separate known wells from random points, or it is tested on wells right beside the ones it learned from. Tests on **measured yield** mostly fall between 0.70 and 0.88. Nearly all of those used random splits or did not say how they split the wells.

Yields appear in two units. 1 L/s is 3.6 m³/h, so 5 m³/h is about 1.4 L/s.

| Study | Wells | What was tested | Score | Read |
| --- | --- | --- | --- | --- |
| [Mali, 2022](https://hess.copernicus.org/articles/26/221/2022/) | 3,345 boreholes in 650 villages | Village success rate | About 0.89 to 0.91, no spatial split seen | F |
| [Liberia, 2026](https://www.mdpi.com/2306-5338/13/12/326) | 258 | Yield of at least 1 L/s | 0.871 on one random test, **0.772** in cross-validation | F |
| [Ethiopia, 2026](https://doi.org/10.1016/j.ejrh.2026.103869) | 1,903 hand-dug wells | Yield | 0.70 to 0.80 | A |
| [Iraq, Halabja, 2026](https://www.nature.com/articles/s41598-026-49788-2) | 430 | Top third of discharge | 0.751, expert-weighted map | F |
| [Morocco, Lagnadiz, 2026](https://www.mdpi.com/2306-5338/13/9/260) | 22 | Yield of at least 5 m³/h | 0.795, but the range is 0.58 to 0.95 | F |
| [Egypt, Wadi Hodein, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13478504/) | 40 wet, 40 dry or barren points | Presence of groundwater | 0.801 random, **0.764** in separate blocks | F |
| [Egypt, Eastern Desert, 2026](https://www.nature.com/articles/s41598-026-55824-y) | 370 | Presence of a well | **0.541**, close to guessing | F |
| [South Australia, Leigh Creek, 2025](https://doi.org/10.1007/s13201-025-02407-3) | 64 kept of 156 | Wells of at least 5 L/s against 100 random points. The 92 unproductive wells were left out | 0.85 to 0.94 on 19 wells. About 0.80 on all 64 for the two expert models | F |

**The Egyptian warning.** Its author suggests that some of the wells tap deep fossil water that surface maps cannot see. That is plausible but untested, because the study had no well depths. It matters for the Sahara, southern Tunisia, Libya and Arabia. ALMA should separate shallow, recharged aquifers from deep fossil ones and never pool them.

**Closest to experiment A.** [Mahmud and colleagues](https://doi.org/10.1016/j.cageo.2026.106315) have a paper in *Computers & Geosciences* on the limits of predicting borehole yield from satellites alone in Ghana. Its title promises a spatially honest benchmark. We could see only the title (**T**). It has to be read before ALMA fixes its design or claims anything new.

## Which map inputs have support

| Input | Verdict | Why |
| --- | --- | --- |
| Thickness of weathered rock or sediment | **Best supported** in hard rock | In [Burkina Faso](https://doi.org/10.1007/s10040-025-02876-5), 25 to 45 m of weathered rock gave 70% success against 53% overall (2,347 boreholes, F). Success there means only 0.7 m³/h, about enough for a hand pump. At 5 m³/h the figures are 30 to 35% against 15%. That thickness came from drilling, not from a sensor |
| Valley position, slope | Supported | Appears among the leading factors in several yield studies |
| Rainfall, elevation | Often dominate, but may only mark climate zones | Must be run alone as a baseline |
| Lineaments (straight features read as fractures) | **Contested** | Burkina found no significant link. But every site there was chosen using lineaments, which hides their value |
| Drainage density | Mostly habit | Little direct support found |
| Greenness | Ambiguous | Often shows where people already irrigate |
| L-band and P-band radar | Dry sand only | Sees about 1 to 3 m (L) and up to about 5 m (P). Can show buried channels, not aquifers |
| GRACE gravity, InSAR ground motion | Not for choosing sites | GRACE is far too coarse. InSAR mostly shows pumping |

## What ground geophysics adds

- **Zimbabwe, March 2026** ([Chitsa and colleagues](https://doi.org/10.2166/ws.2026.127), A). Rank correlation with actual borehole yield was 0.65 to 0.71 for mapping alone, 0.81 to 0.84 for ground geophysics alone, and **0.92 to 0.94 for both**. This is the very comparison ALMA proposes. The number of boreholes, the scoring method and any separation between areas are unknown to us.
- **Mississippi plain** ([USGS](https://pubs.usgs.gov/sir/2023/5099/sir20235099.pdf), F). Airborne electromagnetics raised a salinity model's R² only from 0.617 to 0.626, on a random split.
- **Zimbabwe siting reports** ([2026](https://doi.org/10.1016/j.htopen.2026.100002), A). Local knowledge with geophysics did better than geophysics alone (odds ratio 4.92). Local knowledge alone did worse (0.38). An odds ratio above 1 means better, but 4.92 does not mean 4.92 times the success rate. The 250 reports were hand-picked, so this shows a link, not a cause.
- **Success rates of geophysics-led programmes range from 21% to 85%.** Geology, yield thresholds and record-keeping differ too much for these to prove anything about geophysics.
- **Evidence against.** Ten years of work in [South India](https://agris.fao.org/search/fr/records/647124443c73b155c8496de9) found no satisfactory link between resistivity and yield (A). In [Benin](https://dspace.uac.bj/bitstreams/562af6a9-7645-49c8-8065-b1cc0c596df1/download), 40% of 3,172 hard-rock wells failed despite geophysics (F).
- **Drilling after mapping.** In [Bidibidi, Uganda](https://link.springer.com/article/10.1007/s10040-021-02352-w), 8 map-guided boreholes averaged 35 m³/h against 3 m³/h for 92 earlier ones (S). The new wells were also designed differently, so the map cannot take the credit. No controlled trial was found.

## What passive listening can and cannot show

**Established.** Comparing horizontal and vertical ground noise (HVSR) estimates how deep a hard layer lies. In one [USGS survey](https://www.usgs.gov/data/passive-seismic-hvsr-data-fountain-creek-co), about 30% of readings were unusable.

**In its favour.**
- In arid [Western Australia](https://doi.org/10.63929/22020586.2025.1.087), HVSR mapped a buried channel and test bores along it reportedly gave 25 to 30 L/s (S). No failed bores, control sites or salinity appeared in the extracts.
- In [Greece](https://doi.org/10.1093/gji/ggab086), HVSR peaks at some fixed stations moved with well levels over 2.5 years (A). That supports watching a known aquifer, not finding one.
- In Japan, a small pickup recorded the sound of air in very shallow groundwater under a [sand dune](https://www2.jpgu.org/meeting/2013DVD/2013/session/PDF/A-HW29/AHW29-05_E.pdf) (A). The loudness was compared with water levels in existing wells. This does not show that sound can find deep, fresh or usable groundwater.

**Not found.** Any test linking HVSR thickness to well yield, or any evidence that passive sound tells fresh water from salty.

## What AI adds so far

- **Satellite embeddings** (ready-made summaries of imagery from large models) gave small gains, within the noise, in one Chinese study of fluoride in groundwater. A second, on water depth at 87 wells, reported no simple baseline, so its gain is unknown. In [Denmark](https://meetingorganizer.copernicus.org/EGU26/EGU26-13089.html) they did about 3% worse than expert-chosen inputs, with less work (A). A [Nigerian preprint](https://eartharxiv.org/repository/view/15434/) reports a gain, checked against soundings and not against wells (A).
- **The closest analogy is gold, not water.** In [Nevada](https://github.com/tianfanghan/greatbasin-gold-mpm), scores rose from 0.774 (optical and terrain) to 0.853 (embeddings), 0.857 (geoscience data) and 0.876 (all). A random split of the same model gave 0.955. The manuscript has not been reviewed.
- **Embeddings also learn where people have already dug.** The same project found this for mines. For groundwater, the equivalent would be irrigated fields around existing wells.
- **Language models** matched or beat published satellite-based benchmarks on tasks such as population density and economic livelihoods ([GeoLLM](https://arxiv.org/abs/2310.06213), A). Those facts are widely written about online. Borehole yields are not.
- **Reading documents looks more promising.** In one study, a mix of ordinary code and language models extracted 92.9% of 591 fields correctly from six [clean English drilling reports](https://arxiv.org/html/2612.09022) on geothermal wells (F). Tables with a fixed layout were read by code. The weakest field, the type of activity, reached 62.5%. No test was found on scanned French or Arabic hydrogeology reports.

## Gap analysis: seven possible contributions

| Possible contribution | Verdict | Nearest earlier work | What is still open |
| --- | --- | --- | --- |
| Affordable multimodal groundwater exploration | **Partly done** | [Mount Cameroon, 2023](https://link.springer.com/content/pdf/10.1007/s42452-023-05458-w.pdf): satellite map with 253 phone-app soundings | Nobody measured whether the cheap sensor improved the map |
| Combining satellites with local geophysics | **Already done** as a combination. **Partly** as a measured gain | Chitsa, 2026. Several Egyptian and Saudi studies | A gain measured on wells in separate areas |
| Assessment where data are scarce | **Already done** | Many studies | Little, stated this broadly |
| Reproducible benchmarks | **Partly done, and the best opening** | Mahmud, 2026 | An open yield benchmark with separate regions, real failures and geophysics |
| Open instruments | **Already done** for resistivity and seismic | [OhmPi](https://doi.org/10.1016/j.ohx.2026.e00811), [PRISM](https://doi.org/10.1016/j.ohx.2026.e00837), [AnyShake](https://github.com/anyshake/explorer) | No open transient electromagnetic instrument was found. No low-cost one was found checked against wells at 50 to 100 m |
| AI that states its uncertainty | **Already done** as a method | [Tarkwa, Ghana, 2026](https://doi.org/10.1007/s41748-026-01360-8) | Checking the stated ranges in unseen regions with real failed wells |
| Transfer across MENA geology | **New, as far as this search found** | None found | Blocked by missing well data, not by ideas |

Two more:

- **Language models for choosing sites:** new as far as found, with no evidence that they help.
- **A test set for reading scanned French and Arabic well reports:** none found. It is useful in its own right, and it helps solve the data shortage.

**Wording to avoid:** "first", "novel combination", "pioneering". **Wording the search supports:** "a measured test on wells in separate areas, including failed wells, with open code".

## What would make it systematic

| Missing step | Why it matters |
| --- | --- |
| Rerun the logged search strings on OpenAlex, then on Scopus or Web of Science through a library | The largest indexes are not covered |
| Fix and publish the search protocol before that rerun | Avoids choosing the rules after seeing the results |
| A second person screens at least a sample | One reader misses things |
| Obtain six papers in full: Mahmud (Ghana), Chitsa (Zimbabwe), West Musgrave (Australia), the Aswan magnetic resonance study, the Madagascar HVSR survey and the Nigerian preprint | Each could change the plan |

**What was searched on 22 December 2026.** DOAJ, Europe PMC and Semantic Scholar, with Crossref for lookups. The mapping search gave 930 unique records. About 308 titles were screened, about 200 records read at abstract level, 47 studies tabulated and about 21 opened in full. By keyword count, 192 abstracts used machine learning and only 7 mentioned testing in separate areas. That count misses some.

| Search | Index | Records |
| --- | --- | --- |
| "Groundwater potential" and "machine learning" | DOAJ / Europe PMC / Semantic Scholar | 81 / 26 / 211 |
| Machine learning, geophysics and yield | DOAJ / Semantic Scholar | 2 / 7 |
| Drilling success and geophysics | DOAJ / Semantic Scholar | 11 / 191 |
| Passive seismic and well yield | DOAJ / Semantic Scholar | 0 / 4, none relevant |
| Low-cost sensor and satellite | DOAJ / Semantic Scholar | 1 / 82, none relevant |
