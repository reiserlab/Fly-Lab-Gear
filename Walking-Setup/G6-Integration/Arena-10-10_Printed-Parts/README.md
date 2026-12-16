# Printed parts for the G6 10-10 arena

A loose-fit top ring for the closed ten-panel cylinder, and a cross-member that carries the
light-sensor holder from the [10-14 set](../Arena-10-14_Printed-Parts). Printed so far: the two-panel test piece, the first full ring (too tight to push on) and the
cross-member. The current ring (v2) and the plain variant have not been printed.

![overview](render_overview.png)

| Part | File | Print |
|---|---|---|
| Top ring | `printed_top_10-10.stl` | as exported (plate on the bed), no supports |
| Sensor cross-member | `sensor_bar_10-10.stl` | as exported (upside down, legs up), no supports |
| Two-panel test piece of the ring | `test_coupon_10-10.stl` | as exported |

Plates for Bambu Studio: `plate_ring_v2.3mf`, `plate_ring_plain.3mf`, `plate_ring_and_bar.3mf`,
`plate_test_coupon.3mf`.

## Top ring

The 10-14 ring was a close fit on every face. It was hard to put on, panels had to be levered,
and connector pins bent. This ring is loose everywhere and is held by springs instead.

![sections](section.png)

- **Rigid parts are loose.** Front lip 0.5 mm clear of the board, corner keepers 0.8 mm clear of
  the LEDs, tapered entries. The ribs beside the receptacles are gone and the plate is relieved
  above them, so the ring rests on the board edge only.
- **Two spring blades per panel.** Each is a thin wall cut free from the plate, with a pad that
  presses on the back of one receptacle housing, towards the board. Calculated values (PLA):

  | Ring | Blade | Setback | Per pad (up to) | Push-on | Pull-off |
  |---|---|---|---|---|---|
  | v1, printed, could not be pushed on | 1.05 mm | 1.3 mm | 3.0 N | about 110 N | about 18 N |
  | v2, current | 0.8 mm | 0.9 mm | 0.9 N | about 11 N | about 5 N |

  v1 failed because all twenty pads had to be forced open at once over 45 deg ramps; the push-on
  force was never added up. v2 has softer blades, 25 deg ramps, and one pad per panel hanging
  2.5 mm lower so the pads open in two groups of ten.
- **Plain variant.** `printed_top_10-10_plain` is the same ring with no blades at all: a loose cap
  that touches the panels only on the board edges. The cross-member fits either ring.
- **Test piece.** Two panels of the v1 design (0.9 mm and 1.05 mm blades, 1.3 mm setback). It
  showed the spring force per pad but, being open and small, not the push-on force of a full ring.
- **Why the receptacle housings.** The back of the board is populated to within 0.9 mm of its top
  edge, so there is no free board area for a pad with a lead-in. The housings are the only flat
  surface there. The load is light and pushes the housing onto the board.
- **What sets the shape.** The springs push each panel top inward until neighbouring boards meet
  at their front corners (the boards are 45 mm wide and the front faces form a ten-sided ring of
  44.93 mm sides, so they meet at the nominal position). The front lip is a backstop only.
- **On and off.** Straight down and straight up. The pads have 45 deg lead-ins top and bottom.

Not known until v2 is printed: whether the rigid lip and corner keepers alone drop freely over
the real panel tops (the plain ring, or v1 with its blades cut off, tests this), and whether
0.9 N per pad is enough to feel held.

## Sensor cross-member

A two-rail bar across a diameter, panel centre to panel centre. The existing panel carriage
(the hub that slides on rails) sits on it and takes the existing sensor wand or fiber wand.

![snap leg](render_snap_leg.png)

- **Hard centre stop:** the slot runs from the arena axis to one end only. The wand post stops
  against the round slot end exactly on the axis, and the carriage also clicks into a groove there.
  A notch on each side of the bar marks the centre.
- **Other stops:** 15 / 25 / 35 / 45 / 55 mm from the LED face of the panel at the slotted end.
  Turn the bar end for end to reach the opposite panel.
- **Hold-down:** a snap leg at each end clicks under the ring's outside wall (45 deg bump, 0.6 mm
  under the wall; calculated 2.2 N to deflect each leg). Pull a leg's lower end outward to release.
- **Centring:** the legs sit between guide ribs on the ring. The ring has ribs at every panel, so
  the bar fits across any of the five diameters.
- **Heights:** the rail tops are at the same height as on the 10-14 spider, so the wand's height
  table is unchanged (22.5 mm to 78.75 mm below the panel top edge).

## Checks run in the scripts

- Ring against the ten panel tops: the only overlap is the twenty spring pads at rest (both levels).
- Cross-member against ring and panels: 0 mm3. Lifted 0.5 mm, both bumps catch the wall.
  Shifted 0.6 mm sideways, the legs hit the guide ribs.
- Carriage and both wands at the axis, 15 mm and 55 mm stops: 0 mm3 against bar, ring and panels.
- Centre stop: the post clears the bar on the axis and collides when pushed 0.3 mm past it.

## Rebuild

    python3 printed_top_10_10.py
    python3 sensor_bar_10_10.py     # reads the 10-14 holder script for the carriage and wands
    python3 draw_section.py
    python3 make_plates.py

Needs `cadquery`, `trimesh`, `matplotlib`.
