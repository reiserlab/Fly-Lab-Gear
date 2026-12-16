# Printed parts for the G6 10-10 arena

A loose-fit top ring for the closed ten-panel cylinder, and a cross-member that carries the
light-sensor holder from the [10-14 set](../Arena-10-14_Printed-Parts). The two-panel test piece
has been printed; the full ring and the cross-member have not.

![overview](render_overview.png)

| Part | File | Print |
|---|---|---|
| Top ring | `printed_top_10-10.stl` | as exported (plate on the bed), no supports |
| Sensor cross-member | `sensor_bar_10-10.stl` | as exported (upside down, legs up), no supports |
| Two-panel test piece of the ring | `test_coupon_10-10.stl` | as exported |

Plates for Bambu Studio: `plate_ring_and_bar.3mf`, `plate_test_coupon.3mf`.

## Top ring

The 10-14 ring was a close fit on every face. It was hard to put on, panels had to be levered,
and connector pins bent. This ring is loose everywhere and is held by springs instead.

![sections](section.png)

- **Rigid parts are loose.** Front lip 0.5 mm clear of the board, corner keepers 0.8 mm clear of
  the LEDs, tapered entries. The ribs beside the receptacles are gone and the plate is relieved
  above them, so the ring rests on the board edge only.
- **Two spring blades per panel.** Each is a thin wall cut free from the plate, with a pad that
  presses on the back of one receptacle housing, towards the board. The pad is set 1.3 mm into the
  receptacle's nominal position. Calculated force per pad:

  | Level | Blade | Open test piece | Closed ring (up to) | Peak strain |
  |---|---|---|---|---|
  | 1 (test piece only) | 0.9 mm | 1.1 N | 1.9 N | 0.98 % |
  | 2 (the ring) | 1.05 mm | 1.8 N | 3.0 N | 1.14 % |

  An open test piece gives less than the closed ring: nothing holds it radially except its own
  front lip, so it backs off by the lip clearance (0.5 mm) before the springs load. The first test
  piece had a 0.6 mm setback, which left about 0.1 mm of spring travel and almost no force.
- **Test piece.** Panel 1 (one notch in the inner edge) has level 1 blades, panel 2 (two notches)
  has level 2. Printed and tried on two panels: level 1 was weak, level 2 felt right, so the ring
  uses level 2.
- **Why the receptacle housings.** The back of the board is populated to within 0.9 mm of its top
  edge, so there is no free board area for a pad with a lead-in. The housings are the only flat
  surface there. The load is light and pushes the housing onto the board.
- **What sets the shape.** The springs push each panel top inward until neighbouring boards meet
  at their front corners (the boards are 45 mm wide and the front faces form a ten-sided ring of
  44.93 mm sides, so they meet at the nominal position). The front lip is a backstop only.
- **On and off.** Straight down and straight up. The pads have 45 deg lead-ins top and bottom.

Not known until the full ring is printed: the real spread of the panel tops, and
whether PLA blades relax over weeks at about 1 % strain (PETG tolerates it better). `PRELOAD` and
`SPRING_T` in `printed_top_10_10.py` set the force.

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
