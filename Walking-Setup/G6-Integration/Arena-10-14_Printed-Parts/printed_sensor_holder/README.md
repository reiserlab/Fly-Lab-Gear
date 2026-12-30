# Printed light-sensor holder for the 10-14 arena

Holds one Qwiic / STEMMA QT sensor board at a time on the arena axis, facing the panels, at six selectable heights. It hangs from the printed top ring (`../printed_top`), so it centers itself.

![render](render_with_holder.png)

![overview](overview.png)

## Parts

| File | Part | Print |
|---|---|---|
| `sensor_spider_10-14.stl` | T-shaped bridge with a hub. Three notches underneath straddle the top ring at P2, at P9 and at the P5/P6 seam. The P2–P9 bar is two rails with a slot between them, for the carriage. | As exported, hub up. 215 × 122 × 27 mm, no supports (the notches are 9–11 mm bridges). |
| `panel_carriage_10-14.stl` | Second hub that slides on the P2–P9 bar, to put either wand in front of the middle of P2 or P9. | As exported, hub top on the bed. 24 × 27 × 24 mm, no supports. |
| `sensor_wand_10-14.stl` | Plate for one board on a Ø10 mm post with six pin holes. | As exported, pegs up. 28.5 × 117 × 9 mm, no supports. |
| `fiber_wand_10-14.stl` | Second stick for the same hub: a pinch clamp for the 6.35 mm barrel of an Ocean Optics CC-3 / CC-3-UV-S cosine corrector, on the same post with the same six holes. | As exported. 16 × 114 × 12 mm, no supports. |
| `printed_sensor_holder_10-14.py` | Parametric source (CadQuery). Reads the ring dimensions from `../printed_top/printed_top_10-14.py` and checks both parts against the ring and the panels. | |

Hardware, all M3: one M3 × 25 (or longer) as the hub pin, optionally two M3 × 6 or × 8 as a backup hold-down for the board, and one M3 × 12 for the fiber-wand clamp.

## Use

1. Put the top ring on the arena, then drop the spider onto it with its long bar across P2–P9 and the short arm on the P5/P6 seam.
2. Press one board upright onto the four pegs of the wand (snap fit). The pegs are spread 0.2 mm outward across the board (`PEG_SPREAD`) so they grip the holes; the first wand, without the spread, was almost but not quite a press fit and needed a screw. With the spread, the fit is right on one board and slightly loose on another (the hole sizes vary between boards), which is as tight as it should go; use a screw or a dab of glue on a loose board. If it ever works loose, drive the two M3 screws beside the board (they self-tap into the plate) until their heads rest on the board edges; do not overtighten. The Qwiic connectors end up at the top and bottom of the board. To compare sensors, swap boards on the same seat.
3. Slide the post up through the hub and push the pin through the hub and one post hole.

**Height.** Post hole 0 is the one nearest the sensors. Sensor center below the top edge of the top panel row:

| Hole | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| mm | 22.5 | 33.75 | 45.0 | 56.25 | 67.5 | 78.75 |

Holes 0 and 4 are the centers of the top and bottom rows of the two-row arena, hole 2 is the boundary between them. At hole 5 the wand ends 93 mm below the top edge.

**Direction.** The hub has seven cross holes, 360/14° apart, so the sensors can face the center of any of the ten panel columns, or one of the four empty slots for a background reading. The sensors face along the pin.

**Sensor position.** The board center is on the arena axis, with the sensor face about 1 mm in front of it. The three boards are swapped on the same seat (snap fit on four pegs), so each one measures from the same point.

## Single-panel carriage

![carriage](render_carriage.png)
![carriage close-up](render_carriage_close.png)

To measure one panel close up instead of from the arena axis, hang the wand in the carriage instead of the hub. The carriage sits on the two rails of the P2–P9 bar, on either side of the hub, so the wand is centered on P9 or on P2. A ridge under the carriage drops into one of six grooves across the rails: the post axis is then 15, 25, 35, 45, 55 or 65 mm from the LED face (the sensor face is about 1 mm closer, the diffuser 2.5 mm closer). Lift the carriage to move it; gravity holds it.

The carriage's pin hole runs along the bar, so the wand faces the panel (or, turned round, away from it), and it is at the same height as the hub's, so the height table above holds. Both wands fit; the same M3 pin is used.

Not yet printed: the fit of the carriage on the rails (0.3 mm each side) and the ridge in the grooves are untested.

## Ring mount (any panel)

![ring mount from inside](render_ring_mount_inside.png)
![ring mount from outside](render_ring_mount_outside.png)

`ring_mount_10-14.stl`: a hub that hooks onto the top ring over the middle of any one panel, without the spider. A leg goes down the outside of the ring and a 1 mm barb hooks under the ring's outer wall; the arm rests on top of the ring and a small lip sits inside it. The weight of the wand tips the arm inward, which the barb resists, so it needs no hardware. Fit it tilted (barb first), then lower the hub end.

- 46.5 x 45 x 34 mm, 24 cm3. Print it on its side as exported, no supports.
- Centering: the lip inside the ring runs from one inner corner of the ring to the other. The panel faces on either side angle inward, so the mount cannot slide along the ring (0.2 mm play each way) and the post is centered on the panel. The body is therefore off-center on the hub: it reaches one corner, and a tab reaches the other.
- Post axis 25 mm from the LED face (`RM_D`); pin hole at the hub height, along the radius, so the wand faces the panel and the height table holds.
- Not yet printed: the barb engagement, the tilt-on fit and the centering are untested.

## Fiber wand (cosine corrector)

The two wands swap by pulling the hub pin; the spider stays on the arena. The fiber wand needs one M3 × 12 screw for the clamp (it self-taps into the far side).

1. Push the cosine corrector through the clamp bore from the post's rounded side, tip first, until the diffuser face is flush with the flat (bed) face of the clamp. The fiber and corrector stay screwed together.
2. Tighten the M3 screw until the barrel no longer turns. Do not overtighten.
3. Hang the wand in the hub with the flat face toward the panel to measure.

- The diffuser center is at the same height as the sensor centers for the same hole number, and on the arena axis like the middle sensor.
- The diffuser face is 2.5 mm in front of the arena axis; the sensor surfaces on the other wand are about 1 mm in front.
- **The fiber leaves straight back, toward the opposite side of the arena.** Facing P4 to P7, it runs out through the open back of the arena. Facing the other columns, it meets the opposite panels about 100 mm behind the diffuser, which is less than the bend radius a 400 µm fiber allows. Check the bend limit for your fiber before using those directions.
- Support the fiber outside the arena so its weight does not tilt the wand.

## Assumptions to check

- **Cosine corrector barrel 6.35 mm.** Confirmed on the lab's CC-3-UV-S. The bore is 6.6 mm with a pinch slit, and the grip is 12 mm long (the barrel has 14 to 15 mm of plain length).

- **Board format.** 25.4 × 17.78 mm with four 2.5 mm holes on a 20.32 × 12.7 mm pattern and the sensor at the board center. Taken from Adafruit's TSL2591 board file and confirmed on the lab's three boards.
- **Bare boards.** The plate is flat; the lab's boards have flat backs.
- **Row pitch 45.0 mm** (measured as closer to 45.0 than 45.4). This sets the hole spacing (a quarter of it) and which holes are row centers.
- **Clear height.** The arena is two rows high with about 100 mm from the panel top edge down to the bottom of the arena board. The wand reaches 93 mm below the top edge at hole 5 and sticks 80 mm above it at hole 0.

## Versions for the version 3 top ring

`sensor_spider_10-14_v3` and `ring_mount_10-14_v3` are the same parts cut for the looser ring in
[`../printed_top_v3`](../printed_top_v3) (plain or with post flanges). Build them with
`python3 build_for_ring_v3.py`. The carriage and the wands are shared. Details and checks are in
that ring's README. Not printed.
