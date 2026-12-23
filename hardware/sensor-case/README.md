# Three-direction sensor case · bench prototype

**Proposed. Never printed, built or tested.** This is a printable case for three vibration sensors (geophone elements): one upright, one lying east to west, one lying north to south. It would let us compare a low-cost sensor with a rented instrument. It does not find groundwater, and no hydrogeologist has reviewed it.

![Animation: three sensors drop into a round base, clamps hold them, a lid closes, three bolts level it, and each sensor lights up for the direction it would feel. The shaking is exaggerated](../../docs/sensor-case.gif)

[Turn it in 3D](https://wassimply.github.io/project-alma/#sense/case) · [Download GLB](../../docs/sensor-case.glb)

![The closed case: a grey drum with a bubble level on the lid, three blue levelling knobs and a cable outlet](closed.jpg)

![The same case taken apart: lid, three blue clamps and the three sensor elements](open.jpg)

![The case from above without its lid, with north at the top](inside.jpg)

## What it can and cannot do

- **These elements are the wrong choice for deep rock.** Their signal fades quickly below 4.5 vibrations a second (4.5 Hz). The [SESAME field guidelines](https://www.slideshare.net/oncel/hv-user-guidelines) advise against sensors whose natural frequency is above the lowest one of interest. In ground where shear waves travel at 300 m/s, 4.5 Hz matches a layer about 17 m thick. ALMA's target of 100 m needs about 0.75 Hz.
- So this case is for bench work and shallow sites, beside a trusted instrument. Whether 4.5 Hz elements can be pushed lower is an [open question](../FIELD-KIT.md#open-questions).
- It holds the sensors only. The amplifier, converter and recorder are not included.
- The plan has not changed: hire, compare, then build.

## Files

| File | Print | Size in mm |
| --- | ---: | --- |
| [base.stl](base.stl) | 1 | 143.2 × 138.6 × 55.2 |
| [lid.stl](lid.stl) | 1 | 130.4 × 117.2 × 11.0 |
| [strap.stl](strap.stl) | 2 | 12.0 × 46.8 × 6.0 |
| [ring.stl](ring.stl) | 1 | 27.4 × 44.8 × 6.0 |
| [knob.stl](knob.stl) | 3 | 21.6 × 21.6 × 10.0 |
| [sensor-case.3mf](sensor-case.3mf) | all eight pieces | two 180 mm plates side by side: the base on one, the rest on the other |

[BRIEF.md](BRIEF.md) describes the same design for Claude 3D Builds or a CAD designer.

## Parts to buy

**Measure your parts before printing.** Sizes differ between makers. They are the first lines of [case.py](case.py).

| Part | How many | Size used here |
| --- | ---: | --- |
| [PS-4.5B upright element](https://www.tinyosshop.com/ps-4.5b-geophone) | 1 | 25.4 mm across, 36 mm tall, 80 g. $35 when checked in December 2026. The seller allows ±10% on frequency and ±7.5% on signal strength |
| [PSH-4.5B flat element](https://www.tinyosshop.com/psh-4.5b-geophone) | 2 | The same size and price. An upright element does not work on its side |
| Round bubble level | 1 | Up to 25.5 mm across and 10 to 11.5 mm tall, without a screw flange |
| PG7 cable gland with nut | 1 | 12.5 mm thread, 8 mm long, for 3 to 6.5 mm cable. Nuts are 15 to 19 mm across their flats, depending on the maker |
| M3 heat-set insert | 12 | 4.6 mm across, 5.7 mm long, 4.0 mm hole |
| M3 × 16 socket head screw | 12 | Six for the clamps, six for the lid |
| M6 × 60 bolt, threaded to the head | 3 | Stainless steel |
| M6 nut | 9 | Three for each foot |
| Silicone cord, 2 mm | 0.35 m | Lid seal |
| Shielded cable with three pairs, small cable tie | 1 each | Keep the cable short |

The three elements come to $105. The other parts are not priced yet.

## Print

Every part prints without supports, the way up it is saved, on a 180 mm bed.

- **Material:** ASA or PETG. PLA softens in summer sun.
- **Settings to start from:** 0.4 mm nozzle, 0.2 mm layers, five walls and at least 40% infill. They are a starting guess, not a tested recipe.
- Two thin layers cover the bolt hole above each nut slot, so that it prints without sagging. They are drilled out later.
- Print one strap and one knob first, and try an M3 screw and an M6 bolt head in them. To test the sensor seats, print only the bottom 20 mm of the base.

## Put it together

1. Melt the 12 inserts into their holes, level with the plastic. Let them cool.
2. Fit the cable gland now, while the case is empty. Hold its nut in the recess inside and turn the gland from outside. A 19 mm nut is gripped by the recess. Hold a smaller one with long-nosed pliers, or set its size in `case.py` before printing.
3. Drill out the thin layer above each nut slot at 6.5 mm and clear the slot. Only then slide a nut in.
4. Drop each bolt through a knob and tighten a second nut under the knob. Spin on a third as a lock nut, then screw the bolt down through the foot.
5. Solder the wires to the elements. Mark which terminal is positive.
6. Stand the upright element in its round seat. Lay the two flat ones in their V-shaped beds. Their terminals point east on the east to west element, and north on the other.
7. Screw each clamp down until the screw heads just touch it, then a quarter turn more. **Do not tighten until the gap closes:** a strap can crack first. Plastic relaxes over time, so check the clamps before each trip.
8. Pass the cable through the gland and tie it to the bar inside.
9. Clear any loose strands from the groove in the lid. Hold the cord in it with a few dabs of silicone grease, then close the lid. It fits one way only, with N over the foot opposite the cable.
10. Glue the bubble level into its cup. Wind all three bolts up until the case sits flat on its own underside, on a surface you know is level. If the bubble is off centre, mark where it sits. That mark is your level.

## Use

- Set the feet on firm ground, asphalt or concrete. For soil, grind a point on the bolts and press them in. The guidelines warn against foam, cardboard and other soft layers, and against putting weight on the sensor.
- One full turn of a knob tilts the case by about half a degree. The feet reach up to 27 mm below the case. Keep them as short as the ground allows, then tighten the lock nuts.
- **Find north with a compass held well away from the case.** The elements contain magnets and will pull the needle.
- Cover the case with a bucket or box that does not touch it. Wind is a known source of error at low frequencies.
- The guidelines ask for at least 10 minutes a reading at 1 Hz and 20 minutes at 0.5 Hz.

## Checked so far, on the computer only

- Each printed part is one closed solid, and no part has to bridge more than 11 mm of air. The thinnest walls are 1.8 mm in the base, on each side of the cable-tie slot, and 0.9 mm at the rim of the lid. The ridge that presses on the seal is 1.6 mm wide. Nothing overlaps in the assembled case, using plain stand-ins at the listed sizes. The elements rest on their seats and drop in from above, a 7 mm screwdriver reaches every screw, and the lid fits one way only.
- **The case should not ring at the frequencies that matter here**, from under 1 to about 20 Hz. A simple stiffness model of the case on its feet puts the lowest vibration at about 130 to 190 Hz on hard ground, with the feet 28 to 20 mm out, and near 90 Hz on soft soil. It assumes solid plastic, glued joints and typical values for PETG and soil.
- Three separate reviews by AI agents found faults in the first version, such as a lid that fitted in six directions and a wall only 0.5 mm thick beside the cable. These are fixed. No engineer has checked the design.

## Still to find out

1. Do the parts print, fit and hold in real plastic?
2. **Are the three elements alike enough?** The method compares the flat ones with the upright one, so a difference between them looks like a feature of the ground. Measure each element's natural frequency, damping and signal strength, and correct for them before comparing anything.
3. Do they point the right way? Tap the case. The matching channel should move most. Its first swing should be south for a tap from the north, west for a tap from the east, and down for a tap from above.
4. Does the case keep out dust and rain? Do not count on the seal.
5. Does it stay stiff and level after a day in the sun?
6. Does it give the same peak as a rented Tromino on the same spot? This one decides whether the case is worth taking further.

## Make the files again

This needs [Blender](https://www.blender.org) 5. The stiffness estimate needs Python with numpy and scipy.

```
blender -b --factory-startup -P hardware/sensor-case/case.py
blender -b --factory-startup -P hardware/sensor-case/check.py
blender -b --factory-startup -P hardware/sensor-case/picture.py
python hardware/sensor-case/stiffness.py 2.5 20 hard
blender -b --factory-startup -P hardware/sensor-case/web.py
node hardware/sensor-case.mjs
node --test test/sensor-case.test.js
npm run build
```

`web.py` writes the same shapes with fewer facets for the website, `sensor-case.mjs` writes `docs/sensor-case.glb` and `npm run build` rebuilds the site. The tests compare the website's shapes with the STL files. `docs/sensor-case.gif` and `docs/sensor-case.jpg` are recordings of the website's animation, and the commands do not remake them. Print from the STL or 3MF files, not from the GLB.

Changing a size at the top of `case.py` moves the seats with it, but larger elements, such as 2 Hz ones, need a new layout. Run `check.py` after every change.
