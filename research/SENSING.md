# Ground sensing: which methods, and what to build

Draft, 22 December 2026.

The [Tug Hill pilot](fusion/README.md) now tests archived professional recordings against nearby discharge records. ALMA has yet to build or validate the proposed hardware or test bedrock-depth accuracy on the required hidden sites. Specifications are proposals. Figures marked *(calc.)* are our own calculations and have not been measured.

## The answer in short

1. **No sensor finds water by itself.** Most methods measure a property such as electrical resistance or layer depth. A hydrogeologist then infers water from it.
2. **For 20 to 150 m, three methods are defensible:** transient electromagnetic sounding, electrical resistivity, and magnetic resonance sounding. The third needs a specialist partner.
3. **Passive listening stays in the plan, with a narrower job.** It can estimate how deep the hard rock lies. Whether that helps choose better wells is untested, so we test it on free data first.
4. **Hire first, compare second, build third.** A home-built sensor needs a professional one beside it to prove anything, so building first saves nothing.
5. **The current recorder is a starting idea, not a groundwater instrument.** It is an unbuilt design for pipe leaks, with one vertical sensor and 60-second captures. That rules out three-direction listening. One simpler use, recording hammer blows, gets a desk look in phase 1 of the [roadmap](ROADMAP.md). It stays under ALMA Flow until something is shown.

## Comparing the methods

"Checked against wells" means published comparison with real boreholes.

| Method | What it measures | Useful depth | Main problem in dry MENA ground | Checked against wells | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Transient electromagnetic (TEM)** | Ground conductivity by depth, using a wire loop on the surface | About 80 m with a 50 m loop in [Jordan](https://ijog.geologi.esdm.go.id/index.php/IJOG/article/view/714/378) | Power lines, pipes and fences within 100 m. Weak on fresh water in hard rock | Yes: Oman, Tunisia (Cap Bon), Jordan, [Cambodia](https://link.springer.com/article/10.1007/s10040-018-1726-1) | **Top three.** No electrodes, so dry sand matters less |
| **Electrical resistivity** (sounding or imaging) | Resistance of layers, through electrodes in the ground | 50 m needs about 170 to 290 m of cable. 100 m needs 330 to 580 m. The range depends on the layout and the rule used *(calc.)* | Poor contact in dry sand. Clay and salty water look alike. **Dangerous current** | Yes, with mixed results | **Top three.** The most practical first test in Tunisia |
| **Induced polarisation** (added to resistivity) | How the ground holds charge | Less than resistivity | Needs good contact | One site in [Vietnam](https://orbi.uliege.be/bitstream/2268/322155/1/JoCH_PrePrint_Clean%20Version15012024.pdf) separated clay from brackish sand | **Add to resistivity.** Tests the clay-or-salt problem directly |
| **Magnetic resonance sounding** | A signal from hydrogen in the water itself | 100 to 150 m | Power lines. Pulses of up to 300 A | Yes: [Burkina](https://doi.org/10.3997/1873-0604.2005015), depth within 12%, thickness within 17% | **Top three, partner only.** Gives water content, not salt |
| **Passive seismic, three directions (HVSR)** | Depth to a hard layer | Up to about 100 m if the sensor responds cleanly down to about 0.7 Hz, which is not yet shown for low-cost sensors. About 17 m with plain 4.5 Hz geophones. Both assume 300 m/s *(calc.)* | Quiet sites, wind, gradual layers | Yes for depth. **None found for yield** | **First desk test.** Hypothesis for wells |
| **Passive seismic, change over time** | Shifts in a known aquifer | Varies | Needs months at one place | Yes, beside existing wells | Monitoring only |
| **Seismic refraction** (hammer blows, a line of vertical sensors) | Depth where sound speeds up, such as a water table in loose ground or hard rock | Shallow with a hammer. Not reviewed in depth here | Needs a long line and quiet ground. A hard dry layer can look the same | The [US EPA](https://www.epa.gov/environmental-geophysics/seismic-refraction) lists depth to the water table among its uses | **Desk look.** The closest match to the vertical sensor we already chose. Says nothing about salt or yield |
| **Frequency-domain electromagnetic** | Average conductivity, quickly | About 40 m | Salty topsoil hides what lies below | Some | Good quick survey, by hire |
| **Audio-magnetotellurics** (natural electric and magnetic signals together) | Resistance by depth | Tens to hundreds of metres | Power lines, poor contact in dry ground | Not reviewed in detail | Possible with a partner. Not the same as the water-finder boxes below, which read only the electric field |
| **Very low frequency (VLF)** | Steep fractures that conduct | About 10 to 40 m | Needs a distant transmitter. Salty cover | No strong check found | Cheap helper in hard rock |
| **Ambient noise arrays** (several recorders at once) | Layer depths, from how ground vibration travels between recorders | Not reviewed in depth | Clocks must agree within about 1 millisecond | In one [Australian study](https://meetingorganizer.copernicus.org/EGU2016/EGU2016-11040.pdf), half the estimates did worse than single-recorder listening | Later option. Does not show water |
| **Gravity** | Shape of a buried basin | Hundreds of metres | Needs precise heights | Not reviewed in detail | Ask ONM, Tunisia's mines office, for its existing data |
| **Magnetics** | Dykes and faults | About 100 m | Metal, vehicles | Indirect only | Helper in hard rock |
| **Ground radar** | Sharp water table in clean dry sand | A few metres, up to 50 m in ideal sand | Fails in clay and salt | Special cases | Niche |
| **Water-finder boxes** sold online (PQWT, ADMT) | Natural electric field only | Sold as 150 m or more | No independent proof found | No blind test found | Do not rely on them. A blind test would be a useful small study |
| **Seismoelectric, radon, self-potential** | Weak secondary signals | Not established, or shallow | Noise | [British tests](https://nora.nerc.ac.uk/16693/1/WC9759_EKS_ODA_1997.pdf) could not confirm seismoelectric sounding | Do not build first |
| **Phone sensors** | Movement | None | Phone noise is about 120 times above even a noisy site's ground vibration *(calc.)* | No | Phone is the screen, not the sensor |

Water-level loggers and salinity probes for existing wells stay as a secondary track.

## Why passive listening keeps a place

**Established.** Soft ground over hard rock resonates. The pitch gives the depth, if the speed of sideways-shaking (shear) waves in the ground is known. These are much slower than ordinary sound, and a water table changes them little. That is why listening cannot show water. At 300 m/s, a 30 m layer resonates at 2.5 Hz and a 100 m layer at 0.75 Hz.

**Hypothesis.** In hard-rock areas, thicker weathered ground gives better wells. If a cheap sensor maps that thickness, it might improve site choice. In Burkina, the thickness measured **in boreholes** did matter. Nobody appears to have tested the version measured by sound.

**Against it.** The reading cannot show water level, yield or salt. A [USGS laboratory test](https://manual.raspberryshake.org/_downloads/RS4D-ASL-SRL.pdf) found that the Raspberry Shake 4D cannot record background noise accurately, except in very noisy places. The 3D model listed below is a relative of it. We found no independent noise test of the 3D. Bedrock stations in Saudi Arabia were among the quietest sites measured, so the best geology may be too quiet.

**Where to try it.** Wadi gravel or fans over hard rock. **Not** the Medjerda plain at first: its stacked clays and sands may give no clear peak. That is our inference, not a field result.

## Order of testing

**Each method takes these steps on its own.** If one fails a gate, only that method stops, and only for that kind of ground. A weak listening result does not hold up the electrical tests.

Steps S0 to S3 match phases 1 to 4 of the [roadmap](ROADMAP.md). One piece of bench work comes earlier. In phase 1, if about US$565 of parts is funded, the PRISM receiver is assembled and tested on known resistors. That checks the electronics only.

| Step | What | Pass mark | Cost before shipping and tax |
| --- | --- | --- | --- |
| **S0. Desk, listening only** | Process open USGS recordings (139 soundings at Tug Hill, New York, with nearby well depths) and predict hidden rock depths | Median error no more than 20% on at least 20 hidden wells, and smaller than assuming the usual rock depth nearby. Five or fewer of 20 within 20% is a fail. Anything between is no answer. These recordings come from a professional instrument, so a pass says nothing about a cheap one | None |
| **S1. Hire, known wells** | Electrical soundings by a professional crew at wells whose depth, yield and salt are known. TEM beside them if a university has one. A rented three-direction seismic recorder where the geology suits | **Electrical and TEM:** 20 hidden pairs of one fresher and one saltier well. **15 or more right passes. 10 or fewer fails. 11 to 14 is no answer:** measure 22 more pairs, and 27 right out of all 42 passes. Luck passes 5% of the time, and an instrument that is right 70% of the time passes 83%. If S3 will test yield, the same test must first pass on yield. **Listening:** depth to rock within 20%, because sound cannot show salt | 300 Tunisian dinars (TND) a sounding, so about 12,000 TND for 20 pairs, or about 25,000 for 42. About 1,900 TND a day for a 96-electrode crew. All at 2019 prices. Seismic rental US$550 a week |
| **S2. Cheap beside professional** | One low-cost unit at the same spots on the same days. For listening, buy or rent it. For resistivity we found no suitable ready-made one, so use the published PRISM receiver, already bench-tested in phase 1, with a certified transmitter | Resistivity within 10%, resonance within 5%, on at least 10 sites. For listening, also the 20 hidden boreholes in the table of tests below | See the module table |
| **S3. Matched pairs** | Experiment D: hidden pairs of one fresher and one saltier well. Yield is a separate test with its own pairs. Rules for hiding the answer are in [EVALUATION.md](EVALUATION.md#the-experiments-made-testable) | At least 27 right out of 42 | About 25,000 TND for the 84 **professional** soundings, at 2019 prices. The affordable unit and its operator are extra |
| **S4. Build our own design** | A new open instrument, only if S1 to S3 pass **and** no existing product meets the need | Matches the reference unit | Not estimated yet |

**If S1 ends in a fail, and not in "no answer",** cheaper versions of the same method are dropped for that geology. Every result is published.

## Proposed hardware architecture

**One common kit, separate sensing modules.** The kit handles time, position, storage and the field record. Modules plug in only after they pass their gate. Hired instruments save into the same format, so the data are useful from day one.

```
 Phone (screen, photos, notes)
      | local Wi-Fi
 Raspberry Pi hub ---- GPS clock ---- battery
      |
      +-- Module 1: three-direction seismic    (passive)
      +-- Module 2: resistivity receiver       (listens only)
      |        ^ separate certified transmitter, trained operator
      +-- Module 3: open TEM sounder           (research question)
      +-- Import: files from hired instruments
```

### Common kit

| Part | Proposed choice | Reason |
| --- | --- | --- |
| Hub | Raspberry Pi Zero 2 W, $15 | Stores, checks and serves data |
| Sampling | A separate small microcontroller | A Pi running Linux cannot time samples reliably |
| Time and place | GPS receiver with a pulse output, $46 | USB clocks can lag by up to half a second |
| Phone | Any recent phone over local Wi-Fi | Start, stop, photos, field sheet. Never the sensor |
| Power | 12 V LiFePO4 battery, or a certified power bank | Quiet supply, safe in heat |
| Data | Raw recordings in standard formats (miniSEED, StationXML), plus a field sheet with failures | Reusable by others. Exact positions stay out of public files |

### Module 1: three-direction seismic

| Option | Price | Verdict |
| --- | --- | --- |
| Rent a Tromino | $50 a day, 7-day minimum, $200 fee | **First.** Also the reference |
| Buy a Raspberry Shake 3D with GPS | $1,605 outdoor version | One unit, for the side-by-side test |
| Buy an AnyShake Explorer | $585 full kit in 2025. Current price not checked | Open design. The best starting point if we build |
| Build from parts | $201 for bare parts, without amplifier, case, battery or labour | **Last** |

**Target specification.** Three matched sensors. Noise at least 10 dB below the site's own in the band used. Clean response from about 0.7 Hz, which is what a 100 m layer needs at 300 m/s. At least 10 minutes per reading for a 1 Hz target, longer for a deeper one, and three points per site.

### Module 2: resistivity receiver

This is the best candidate for something ALMA could build, because a receiver puts no current into the ground. In the field it still connects to ground that a transmitter has made live, so only a trained crew uses it there. The design starts from [PRISM](https://doi.org/10.1016/j.ohx.2026.e00837), an open 24-bit board at about $360 plus a $205 case. PRISM has been tested only on a bench and does not record induced polarisation, so adding that would be real work.

| Item | For about 50 m | For about 100 m |
| --- | --- | --- |
| Outer electrode spread | 250 to 290 m | 520 to 580 m |
| Inner spacing | 25 m | 50 to 100 m |
| Signal in clay-rich ground (10 ohm-m) at 50 mA *(calc.)* | About 0.25 mV | About 0.12 to 0.24 mV |
| Receiver | At least 100 megohm input, 24-bit, 10 microvolts or better after averaging | Same |

[OhmPi](https://doi.org/10.1016/j.ohx.2026.e00811), the best-known open board, resolves 0.076 mV steps. That is too coarse for these depths.

**The transmitter is not ours to build now.** Useful currents are 50 to 200 mA at 200 to 400 V. Use a certified commercial unit with a trained operator.

### Module 3: open transient electromagnetic sounder

We found **no open-hardware version** of this instrument. The search was not exhaustive. A battery system with a 50 m loop and 4 A mapped to about 80 m in Jordan, so the power need is modest. The hard parts are switching off within microseconds and a clean receiver.

This is the most original instrument question ALMA could ask. It needs an electronics engineer and a geophysicist, so it is listed as a **research idea**, not a commitment.

## Tests before any field claim

| Test | Pass mark (proposed) |
| --- | --- |
| Own noise: sensors replaced by resistors, then three units side by side overnight | 10 dB below site noise |
| Match between the three directions, checked again after transport | Within 5% |
| Clock over 24 hours with power cuts | No unlogged gaps. Within 1 second for single readings, 1 millisecond for arrays |
| Resistivity on a box of known resistors | Within 1% from 10 ohm to 68 kilo-ohm, as PRISM achieved |
| Beside a professional unit, 10 or more sites, three days | Resonance within 5%. Resistivity within 10% |
| Known rock depth, **20 usable hidden boreholes**, plus a few open ones to set the local wave speed | Median error no more than 20% on the hidden ones, and smaller than assuming the usual depth nearby. Plan about 29 hidden sites, since roughly 30% of readings fail |
| Failed readings | Published as a share of all readings |

## Safety and permission

- **Current can kill.** US safety guidance gives 50 to 150 mA as enough to stop breathing. OhmPi's own range reaches 100 mA, so low cost and 50 V do not make it safe. The same guidance says a person can be unable to let go from about 6 to 30 mA.
- **While a transmitter is connected, the electrodes, cables and ground near them are live.** No ALMA volunteer runs a transmitter, or touches electrodes, cables or the receiver while one is connected. The trained crew fences off the line, keeps people and animals away, and stops for lightning or wet weather.
- **Nobody drives electrodes or strikes the ground where old munitions may lie.**
- **Permission to survey.** Article 10(9) of the Tunisian water code requires the ministry's authorisation for groundwater research works ("travaux de recherche"), with no depth limit. We read the 2013 edition, and it does not define the term in the articles we read. **Ask a lawyer before any fieldwork.** The safest route is to work under a public body.
- **Places to avoid without official clearance.** The southern border buffer zone, extended for a year from 29 August 2026. Old wartime munitions have been reported near Medjez el-Bab in the Medjerda valley.
- **Landowners** give written permission. Well positions are not published.
- Rules in other countries were not checked.

## What a cheap instrument could honestly offer

It would not see deeper or more accurately than a hired survey. It could offer repeat visits, more sites, open raw data, published errors and local training. Those are the claims to make.
