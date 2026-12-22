# ALMA field recorder · design 01

This is the ALMA Flow recorder for pipe leaks. It is not a groundwater instrument. The proposed groundwater kit has its own notes in [FIELD-KIT.md](FIELD-KIT.md).

**An unbuilt, one-channel ground-vibration recorder.** A grower carries a phone, a Pi and a removable vertical geophone. The Pi would keep sampling even if the phone loses Wi-Fi. Follow the [3D survey](https://wassimply.github.io/project-alma/#recorder-3d) to see how it would be used.

![Exploded view of the recorder on a tomato row, with geophone, converter, Raspberry Pi, battery and phone](../docs/recorder.jpg)

[Download the 3D model](../docs/recorder.glb) · [Source geometry](build.mjs) · [Laboratory benchmark](../evals/pipes/PROTOCOL.md)

## How it would be used

1. Mark the line every 1.2 m. Clear the route for other buried services.
2. Shut the outlets with the inlet open. Read the meter and gauge. Steady flow into a closed line points to leakage or a valve that does not seal.
3. Plant the probe at a marker and record 60 seconds **under pressure**.
4. Shut the inlet, release the pressure and record 60 seconds **at rest**. Do not touch the probe between the two.
5. Repeat at each marker. Subtract rest from pressure and compare every marker with the median of its own line.
6. Dig where one marker passes the threshold. Verify the pipe before any repair.

This assumes that a leak is quiet without pressure and a sound fitting is quiet without flow. An outlet valve that passes water breaks the second assumption. The [proposal](../output/pdf/ALMA-proposal.pdf) tests both on a controlled line before any farm survey.

## The 3D survey

The website draws the scene in the browser with its own WebGL2 code and no libraries. [unit.js](../public/unit.js) holds the recorder at true size, [scene.js](../public/scene.js) the field and laboratory rigs, and [survey.js](../public/survey.js) the simulated readings. The recorder is enlarged 2.4 times beside the line and the line is shortened, as the caption states. `docs/survey.jpg`, `docs/survey-rest.jpg` and `docs/recorder.jpg` are stills from that scene. The laboratory lamps show the stored [benchmark predictions](../results/pipes/scores.json).

## Parts inventory

![A geophone and spike laid flat beside two separate boards and a phone in an open field kit](../docs/recorder.svg)

This drawing and the GLB are an unpacked inventory view. The probe lies flat for transport. During measurement it must be vertical and coupled to the ground. Boards are shown separately for inspection. Leads, power bank, the final protective enclosure and internal wiring are omitted. Dimensions and connector positions are illustrative. Do not use the mesh for manufacturing.

| Assembly | Parts represented |
| --- | --- |
| Carry tray | Four feet, base, inset liner, edge strips, corner fasteners, two probe stops |
| Probe | Connector, neck, back cap, knurled retaining rings, sleeve, end cap, mounting boss, ferrule, spike and tip |
| Pi | Four spacers, 65 × 30 mm board, processor, radio shield, storage slot, HDMI port, two USB ports, 40-pin header and mounts |
| Converter | Four spacers, circuit board, converter package, auxiliary chip, reference, input blocks, header, capacitors, trim control and mounts |
| Phone | Back, frame, glass, bezel, earpiece, camera aperture, controls and a recording indicator |

## Cost target in US dollars

| Item | Planning amount | Function |
| --- | ---: | --- |
| [Raspberry Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) | $15 | Local recording and Wi-Fi. Allow for a fitted GPIO header. |
| [Waveshare High-Precision AD/DA board](https://www.waveshare.com/high-precision-ad-da-board.htm) | $34.99 | One differential input on an ADS1256. This design does not sample multiple channels simultaneously. |
| [PS-4.5B vertical element](https://www.tinyosshop.com/ps-4.5b-geophone) | $35 | 4.5 Hz nominal natural frequency. Budget separately for a ground case and spike. |
| Input conditioning, shielded cable, case, spike and mounts | $25–55 allowance | Estimate subject to analog design and local fabrication |
| microSD, 5 V USB power bank and header | $15–30 allowance | Reuse compatible parts where possible |
| Existing smartphone | $0 incremental | Local controls, field notes and optional coordinates |

The three priced parts total $84.99. Plan for **about $125–170** before shipping, tax and labor. This estimate excludes buying a phone. Verify current local pricing, part availability, header clearance and board compatibility before ordering. No vendor endorsement is implied.

## Intended signal path

1. Connect the vertical geophone through a shielded pair to a low-noise differential conditioning and protection stage. Design bias, impedance, gain and an analog anti-alias filter for the sensor and input limits. A passive sensor needs a suitable analog front end. Keep it off digital GPIO pins.
2. Feed one differential ADC input. The [ADS1256 data sheet](https://www.ti.com/lit/ds/symlink/ads1256.pdf) lists a 2,000-sample/s setting. Log conversion-ready events, sequence gaps and overruns while reading over SPI. A 24-bit output word does not establish 24 useful bits of precision. Verify the noise floor and effective rate on the assembled Pi.
3. Save raw signed counts and metadata locally before preview or upload. A 60 s capture at 2,000 samples/s has 120,000 samples, or 360,000 payload bytes with packed 24-bit words. Add headers and metadata separately. Use an authenticated local network and keep exact coordinates private by default.
4. A proposed phone page would arm, start and stop recordings, show clipping and gap counts, and export a trace with UTC, relative position, sensor orientation, mount, soil condition, calibration, flow, pressure and operator-confirmed labels. The public preview has no connection to hardware, microphone or GPS. Acquisition software and a tested analog circuit are still needed.

## Validation before field claims

Check gain, bandwidth and timing with known bench signals, then log quiet background and pump-on controls. Survey only a marked, utility-cleared test bed with permission. Use a surface mount where ground penetration is unsafe. Repeat positions over a metered test line with known intact and controlled leak conditions. Record wind, vehicles, pump state, moisture and pressure. Repeat on other days and other sites. Hold out entire installations and report missed leaks and false alarms separately.

A single probe can compare positions sequentially. It cannot estimate simultaneous arrival time differences. Compare spectra to a known local baseline before attempting a multi-probe design with shared clocks. The [ground-vibration study by Scussel et al.](https://doi.org/10.1016/j.jsv.2023.117873) motivates this experiment. ALMA's current [pipe recordings](https://doi.org/10.17632/tbrnp6vrnj.1) were acquired on a lab rig with different sensors. Neither the 8–3,800 Hz laboratory features nor their trained classifiers can be applied directly to this 2 kHz ground recorder.

## Regenerate the illustration

The drawing and GLB share a list of solids in millimetres. With Node 22+ and [Anatomy by Ryan](https://skills.wheresryan.sh/anatomy) installed, set `ANATOMY_KIT` to its `kit` directory or use the default Codex installation. Run `node hardware/build.mjs --audit` from the repository root. The regular site build consumes the checked-in assets without that dependency.
