# Brief for Claude 3D Builds

3D Builds is a beta in the Claude app for [Pro, Max and Ultra plans](https://claude.com/resources/articles/claude-3d-builds). It [opens STEP, STL, 3MF and OBJ files](https://support.claude.com/en/articles/19151300). Attach [sensor-case.3mf](sensor-case.3mf), [open.jpg](open.jpg) and [inside.jpg](inside.jpg), then paste everything below the line. A design built there from solids can also be exported as STEP, which our own mesh files cannot.

---

Design a printable case that holds three geophone elements at right angles, for a bench prototype. Build it from the sizes below as editable solids. The attached 3MF is the current design. Where this text leaves out a size, measure it there. Keep every size as a named parameter, because bought parts vary.

**What it holds**

- Three cylinders, 25.4 mm across and 36 mm long, 80 g each. One stands upright, one lies east to west, one lies north to south. Their axes must be at right angles to each other within 1 degree.
- Leave a space 16 mm across and 10 mm long for terminals: at the east end of the east to west element, the north end of the north to south element, and the top of the upright one.
- A round bubble level, 25.5 mm across and up to 11.5 mm tall, in the middle of the lid.
- A PG7 cable gland on the south side.

**What matters most**

1. Stiffness. Vibration must pass from the feet to the elements without the case moving on its own. Keep the lowest vibration above 150 Hz on hard ground with the feet 20 mm out.
2. Hard contact. Each element rests directly on the base, with no foam or rubber under it.
3. Level and direction. Three feet, one of them due north. North and east are marked on the lid, and the lid fits one way only.

**Layout**, in mm from the centre of the drum: x east, y north, z up from the underside. Angles run from east toward north.

| Item | Position and size |
| --- | --- |
| Drum | 114 outside, 104 inside, floor 5 thick, walls to z = 54 |
| East to west element | centre x −14, y 23, z 18.7 |
| North to south element | centre x 24, y −12, z 18.7 |
| Upright element | x −21, y −19, standing on the floor at z = 5 |
| V-shaped beds | 90 degrees, 26 long, sides up to z = 15.3 |
| Upright seat | a collar 25.9 inside, 32.6 outside, 14 tall. The ring clamp must press on the element and not on this collar |
| Clamp columns | 8.8 across, 17.4 to each side of the element's axis. For the upright element they lie on a line at 132 degrees |
| Column tops | z = 30.8 beside the flat elements, z = 35 beside the upright one |
| Lid columns | 10.4 across at radius 60, at 0, 66, 120, 180, 240 and 300 degrees. The one at 66 keys the lid |
| Feet | bolts at radius 70, at 90, 210 and 330 degrees, in lugs 22 wide and 16 high with flat ends at radius 79.6 |
| Cable gland | x 0, z 18. 12.9 hole through a wall 3.5 thick, in a flat pad 30 wide and 34 high whose face is at y −59 |
| Recess for the gland nut | 19.4 wide and 23.1 high, with a roof that slopes at 45 degrees |
| Cable-tie bar | 12 × 8, 8 tall, centred on x 2, y −38, with a 4.4 × 2.6 slot from side to side |

**Parts and fastenings**

- Base, lid, two flat straps, one ring clamp and three knobs.
- Straps: 12 wide, 6 thick, with round ends. The columns stop 0.6 mm below them, so a strap presses on its element and not on the columns. A strap may crack before this gap closes, so the screws must not be tightened that far.
- Ring clamp: 27.4 across, 6 thick, with a 17 mm opening for the terminals and an ear for each screw.
- M3 × 16 screws everywhere, through 3.4 mm holes into heat-set inserts. Each insert hole is 4.0 mm wide for the first 6.2 mm, then 3.4 mm wide. It is 12 mm deep in total in the lid columns and 11 mm under the clamps.
- Feet are M6 × 60 bolts through 6.5 mm holes. A nut sits in a slot that opens outward, 10.4 wide and 5.6 high, with 5 mm of plastic below it. Leave a 0.4 mm skin across the hole above the slot, to be drilled out after printing. A second nut locks the bolt to its knob. A third one, on top of the lug, locks the foot.
- Knobs: 22 across, 10 high, with a hexagonal pocket 10.3 across its flats and 4.3 deep. They must stay under 26 across to clear the drum.
- The lid is 6 mm thick. A groove 2.8 wide and 2.6 deep at radius 54.5 holds a 2 mm silicone cord. A ridge on top of the wall, 1.6 wide and 1.2 high, presses on it.
- The cup for the bubble level is 25.9 across. Its floor is 1 mm below the top of the lid and its rim 5 mm above.

**Printing**

- ASA or PETG, 0.4 mm nozzle, 0.2 mm layers, 180 mm bed. No supports: nothing steeper than 45 degrees except short bridges up to 11 mm.

**Please check**

- Nothing overlaps, every screw can be reached from above with the lid off, and each element drops in from above.
- Stress on one foot with 150 N pushing up at the nut, and on one strap with 60 N at each screw.
- Tell me which of these sizes you changed, and why.

This is a proposal. Do not describe it as tested, waterproof, or able to find water.
