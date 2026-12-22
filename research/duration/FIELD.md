# Tunisia · First field comparison

**Question.** Does a ground measurement made at a proposed borehole improve the prediction of usable water over a map and local records? The Tunisian seismic archive supports testing the recording duration. It has no drilling outcomes.

## Design before collection

- Work with a drilling partner who will record every consecutive attempt in the chosen study areas, including unsuccessful attempts. Register regions, dates, eligibility, survey protocol and the minimum useful flow and maximum salinity for the agreed end use before viewing outcomes. Record the intended depth and test protocol in advance. Sampling only successful wells cannot estimate the false-positive rate.
- Choose one aquifer for development and reserve another geographic area for an untouched test. Group nearby sites and all repeat visits to each location together. Determine the test sample size from the desired precision, dry-hole frequency and geographical clustering after the feasibility phase. Record how the partner selected locations. This evaluates sites people chose to drill, not arbitrary land.
- Record at the exact planned collar before drilling. Store a local pseudonymous ID with coordinates and uncertainty in a separate restricted file. Keep the original trace, clock, sensor response, axis orientation, sampling rate, weather and field notes. Record offset to the actual drilled collar. Separate measurements after drilling or while pumping.
- Use a professional three-component instrument alongside the proposed low-cost device on a subset of sites. Compare simultaneous overlapping records. The Raspberry Pi can log a compatible sensor. A single vertical channel does not measure the horizontal-to-vertical ratio. Keep the phone for timing, form entry and location logging.
- Start with at least 30 minutes of stationary three-axis recording. At a subset, collect two consecutive half-hours and repeat on another day. Retain full waveforms and compare 250 seconds, ten minutes and 29 minutes from the same centre. Log gaps, clipping, coupling problems and vehicle or pump activity. Exclude unusable intervals before seeing outcomes. This duration is an initial setting for testing, not a field standard or validated optimum.
- If available, collect an independent resistivity profile and measured water conductivity with temperature, plus lab salinity where appropriate. Resistivity depends on subsurface material as well as pore water. Do not infer potability from conductivity or vibrations.

## Freeze and score

1. Lock a map and historical-record baseline. Freeze a second prediction using the same inputs plus the seismic features. Keep a third arm for resistivity if comparable coverage exists. Do not use drilling depth achieved, observed lithology, later imagery or pumping results as pre-drilling features.
2. Timestamp the anonymous predictions before the drilling report arrives. Keep model scores away from the drilling team during validation. Use only independently decided drilling locations.
3. Capture completion status, dry or producing outcome, achieved depth, borehole log, stabilized flow, test duration and method, drawdown, conductivity and sampling time. Record failures and reasons. Retain unknown results as missing. A failed rig is not a dry hole.
4. Primary endpoint is the prespecified usable-water threshold. Report the counts of true and false positives and negatives, calibration and success at a fixed investigation budget versus the baseline. Include abstentions and geographic uncertainty. Report yield ranking, salinity and depth as separate secondary outcomes. Repeated traces count as a single site.
5. If the seismic arm cannot improve on the same map baseline in the held-out area, report the result and revise the sensor or target before a larger campaign.
