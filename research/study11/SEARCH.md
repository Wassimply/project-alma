# Study 11 · Global search and access record

> This is the initial screening record. The [subsequent Ethiopian audit](README.md) verified 14 primary attempts. Those reports now serve as development evidence only.

31 December 2026 · [African and MENA programmes](AFRICA.md) · [Other regions](GLOBAL.md) · [Decision rules](SCREENING.md)

The best route to a professional comparison came from agency planning documents. The catalogue search found complementary electrical profiles, chemistry and lithology archives. They offer different ways to test the method and to check our measurements.

## Search coverage

We searched public project portals, JICA study volumes, geological surveys, academic publications, data repositories and government sources with combinations of electrical sounding, resistivity, electromagnetic survey, well siting, drilling success, dry holes, groundwater yield and measurement terms in several languages. The two regional registers record document locations and requests. They overlap with the automated search and with each other. Do not sum their row counts.

We also ran [28 dataset queries](catalogue.py) through [OpenAlex](https://openalex.org/) and [DataCite](https://commons.datacite.org/). The [machine-readable snapshot](../../results/groundwater/study11/catalogue.json) includes the URLs, UTC dates, response fingerprints, returned counts, record identifiers and flags. No new well-level outcomes were needed.

| Stage | Count | Interpretation |
| --- | ---: | --- |
| First result page per query, maximum 100 | 464 | Rows, including repeated hits |
| Unique identifiers | 361 | DOI where supplied, otherwise OpenAlex ID. Versions can have separate DOIs |
| Electrical and well terms in metadata | 139 | Broad text signals, including unrelated electrical measurements |
| Those with flow, failure or siting terms | 36 | All received a title or metadata disposition in the [triage ledger](../../results/groundwater/study11/triage.json) |
| Of the 139 with a failure term | 13 | Overlaps the 36. A textual match for “dry” never constitutes a drilling outcome |
| New independent cohorts accepted | 0 | No well-level holdout opened. Eligible attempt counts remain unknown |

This is a bounded search. Ranking, first-page limits, missing abstracts, country-specific terminology and coverage can all hide relevant sources. OpenAlex keywords use the keys of its abstract index. Phrase matches can miss words out of order. The broad screening uses title and abstract terms, without inferring the purpose of each study. A follow-up should paginate high-yield queries and ask regional partners to search local completion registers. Refresh to a new file and preserve this snapshot.

## Additional acquisition opportunities

| Record | Opportunity | Access and next check |
| --- | --- | --- |
| [Haryana and Punjab, India](https://zenodo.org/records/20210177) | The depositor lists 523 VES points, 38 borehole lithology records, 129 discharge tests, water levels, EC and fluoride. The counts describe different tables. | Zenodo showed an embargo through 30 April 2027 at review. Check release then, verify CGWB reuse terms and request dated survey-to-hole keys plus unsuccessful attempts from the North Western Region. Check for overlap with the [India lead](GLOBAL.md). |
| [Eastern High Plateaus, Morocco](https://zenodo.org/records/24879930) | 222 boreholes in an archival inventory with depth, discharge, drawdown, conductivity, lithology and quality flags. | Files restricted. Ask the corresponding author through the deposit for a blinded data dictionary, source permissions and sampling dates. Seek an earlier geophysics campaign separately. Water conductivity and subsurface resistivity measure different things. |
| [Kwale soundings](https://doi.org/10.5285/b1d33371-e111-41d6-bd3b-071826b7b66a) and [water monitoring](https://www2.bgs.ac.uk/nationalgeosciencedatacentre/citedData/catalogue/0d062929-97a1-4eac-803f-5258c8d71353.html), Kenya | July–August 2017 soundings and a 2016–18 mixed monitoring inventory of 49 points. A promising route to a separate test of salinity screening. | BGS accessions 114529 and 118189. Follow the OGL acknowledgements on each source. Ask the Gro for GooD data leads for groundwater-only bore IDs, screen intervals, temperature protocol, sampling dates and a station crosswalk. No shared aquifer interval established here. |
| [Batu Gajah, Malaysia](https://doi.org/10.5281/zenodo.25787335) | Three electrical imaging lines and two geological logs. | DataCite lists CC BY 4.0, the file page returned HTTP 429. Obtain original pre-interpretation sections and additional independent holes. The released interpretation is borehole-constrained. |
| [Urban fractured aquifers, Brazil](https://data.mendeley.com/datasets/jkrfp9dn5g/3) | Geology, hydrogeology, GIS and geophysical interpretation. | Ask the depositor for the archived station dates, complete attempts and signed choices. Verify reuse rights for each input layer. Several version IDs refer to the same research. |
| [Maiduguri](https://doi.org/10.6084/m9.figshare.1179419) and [Kumbotso](https://doi.org/10.6084/m9.figshare.1344550), Nigeria | Topic matches for shallow siting and aquifer delineation. | Title leads only. Ask authors for original VES field sheets, dated recommendations and keyed completion registers with permissions. |
| [El Carrizal, Mexico](https://doi.org/10.5281/zenodo.20247980) | The deposit identifies raw electrical survey data. | Request a concordance with the subsequent drilling programme and original planned depths before any linkage. |
| [Dry and seasonal wells, Madagascar](https://ihp-wins.unesco.org/en/dataset/dry-and-seasonal-boreholes-and-wells-madagascar) | A source to investigate the difference between seasonal failure and a dry attempt. | Ask the UNESCO source custodian for construction dates, original outcomes and field definitions. A well that dries up later may have encountered water during drilling. |

All these records currently remain in class C. A request can advance one endpoint while others await suitable evidence. Data access, derivative use and publication of aggregates require their own checks. No request has been sent.
