# Groundwater field kit · proposed design

**Proposed. Unbuilt and untested.** This is a drawing of an idea, not an instrument. It does not find groundwater. No sensor finds water by itself: a method measures a property of the ground, and a hydrogeologist decides what it may mean.

No hydrogeologist has reviewed this design. It follows [research/SENSING.md](../research/SENSING.md), where the prices and limits below come from. Several prices have no linked source yet.

![Drawing of the opened kit: a hub, a battery, a round seismic sensor, a resistivity receiver with four stakes and two cable reels, and a phone](../docs/field-kit.jpg)

[Download the 3D model](../docs/field-kit.glb) · [Source geometry](../public/fieldkit.js) · [Older leak recorder](README.md)

The older leak recorder is a different design. It belongs to ALMA Flow and cannot do this job.

## What each part would do

| Part | What it would do |
| --- | --- |
| **Hub** | A Raspberry Pi Zero 2 W stores, checks and serves the data. A separate small microcontroller takes the samples, because a Pi running Linux cannot time them reliably. A satellite positioning (GPS) receiver gives time and place |
| **Battery** | A 12 V lithium iron phosphate (LiFePO4) pack in its own case, cabled to the hub. A certified power bank is the other choice |
| **Module 1, three-direction seismic** | Records natural ground vibration in three directions with three geophone elements: two lie flat and one stands upright. It has levelling feet, a bubble level and a north mark. The aim is to estimate the depth to hard rock. A [printable case for bench tests](sensor-case/README.md) is drawn in detail |
| **Module 2, resistivity receiver** | Measures small voltages between steel stakes (electrodes) in the ground while a separate transmitter sends a current. It only listens. These stakes only measure voltage. The two stakes that carry the current, and their cables, belong to the transmitter crew and are not drawn. The colours match each stake to its lead and socket |
| **Phone** | The screen and the field sheet: start, stop, photos and notes. It is never the sensor |

The hub would save raw recordings in standard formats, with a field sheet that also lists failed readings. Exact positions stay out of public files.

## What it cannot do

- It cannot tell whether a well would give water, how much, or for how long.
- **Module 1 cannot show water level, yield or salt.** Whether depth to rock helps choose better wells is a **hypothesis**. It has not been tested.
- **Module 2 cannot always tell clay from salty water.** They can look alike in a resistivity reading.
- Module 2 does nothing without a transmitter, and the kit does not include one.
- It would not see deeper or more accurately than a hired survey. It could offer repeat visits, more sites, open raw data, published errors and local training.

## Safety: the transmitter is not part of this kit

**The current can kill.** Useful surveys send 50 to 200 milliamps at 200 to 400 volts into the ground. The model leaves the transmitter out on purpose.

- Only a trained crew brings and runs a transmitter, and it must be a certified commercial unit.
- While one is connected, the electrodes, the cables and the ground near them are live. That includes the measuring stakes drawn here. No ALMA volunteer runs it, or touches the electrodes, cables or receiver.
- The crew fences off the line, keeps people and animals away, and stops for lightning or wet weather.
- Nobody drives electrodes where old munitions may lie.
- Surveys may need official permission. In Tunisia, ask a lawyer before any fieldwork.

## Prices we have

There is no total, because several parts have no price yet. These figures come from [SENSING.md](../research/SENSING.md), and the dates from [ROADMAP.md](../research/ROADMAP.md). Shipping and tax were not worked out.

| Item | Price in US dollars | Note | Source |
| --- | --- | --- | --- |
| Raspberry Pi Zero 2 W | $15 | | Not linked yet |
| GPS receiver with a pulse output | $46 | | Not linked yet |
| Module 1, rented Tromino | $50 a day, 7-day minimum, $200 fee | First choice, and the reference | Supplier list, October 2026. Not linked yet |
| Module 1, Raspberry Shake 3D with GPS | $1,605 | Outdoor version | Shop, December 2026. Not linked yet |
| Module 1, AnyShake Explorer | $585 | Full kit in 2025. Current price not checked | Not linked yet |
| Module 1, built from parts | $201 | Bare parts only. No amplifier, case, battery or labour. Last choice | Not linked yet |
| Module 2, PRISM board and case | About $360 plus $205 | An open design by others, tested only on a bench | [Published paper, 2026](https://doi.org/10.1016/j.ohx.2026.e00837) |

Not priced: the microcontroller, battery, cases, connectors, cables, reels, stakes and labour.

**The order is hire, compare, then build.** ALMA would build its own design only if the earlier tests pass and no existing product meets the need.

## Open questions

1. Can affordable geophone elements respond cleanly down to about 0.7 vibrations a second (0.7 Hz)? That is the target for a layer 100 m thick, if shear waves travel at 300 m a second. The older recorder lists a 4.5 Hz element.
2. Would the sensor's own noise stay at least 10 decibels below the ground's at quiet sites?
3. How many receiver channels are needed, and where should the stakes go? Four sockets is a drawing choice. A geophysicist should check the layout described here.
4. Can the receiver reach at least 100 megohm input and 10 microvolts or better after averaging, in heat and dust?
5. How would a crew get good contact in dry sand?
6. Would the cases, seals and battery survive summer sun, dust and transport?
7. Can measuring induced polarisation be added? It may help separate clay from salty water. PRISM does not record it.

## About the 3D model

The model is drawn at true scale in metres. The closed kit covers 0.96 by 0.56 m and stands 0.21 m high.

Only part of it comes from the plan. Case shapes, stake length, connectors, board layouts, the supply board, the wiring and the cable lengths are drawing choices. The wires from the case sockets to the boards are not drawn. Do not manufacture from this mesh.

**The two reels show only a short length of cable.** In the layout [SENSING.md](../research/SENSING.md) describes for a depth near 50 m, the measuring stakes stand about 25 m apart. The current stakes stand about 250 to 290 m apart, and their cable comes with the transmitter.

To make the files again:

```
node hardware/field-kit.mjs
node --test test/fieldkit.test.js
```

The first command writes `docs/field-kit.glb` from the same shapes the website draws. Its animation, "Open the cases", lifts the lids. The second checks the sizes, the names, that the inner wires reach their parts, and that the saved file matches the source exactly. [solids-glb.mjs](solids-glb.mjs) does the conversion without any library.

`docs/field-kit.jpg` is a still made by hand with the website's 3D engine. The commands do not remake it. The phone in it shows an example field sheet with no readings.
