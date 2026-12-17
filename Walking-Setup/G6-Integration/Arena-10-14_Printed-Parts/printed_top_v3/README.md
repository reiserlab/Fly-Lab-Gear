# Printed top for the 10-14 arena, version 3

The loose, guided ring from the [10-10 arena](../../Arena-10-10_Printed-Parts) (printed in PETG,
holds well) on the 10-14 arena, and a variant with two flanges for support posts. The flanged
ring was printed without end caps and works well, but nothing held the two end columns (P1, P10)
against their neighbours. The end caps below were added for that and have not been printed.

![overview](render_overview.png)

| Part | File | Print |
|---|---|---|
| Ring | `printed_top_10-14_v3.stl` | as exported (plate on the bed, fingers up), no supports |
| Ring with post flanges | `printed_top_10-14_v3_flanged.stl` | same; turn 45 deg on a 256 mm bed |
| Two-panel test piece (P2, P3) | `test_coupon_10-14_v3.stl` | as exported |

Plates for Bambu Studio: `plate_ring_10-14_v3.3mf`, `plate_ring_10-14_v3_flanged.3mf` (already
turned; 230 x 230 mm; six tie posts inside the ring, two spare), `plate_tie_posts_x4.3mf`, `plate_test_coupon_10-14_v3.3mf`.

## Ring

Same cross-section as the 10-10 ring ([section drawing](../../Arena-10-10_Printed-Parts/section.png)):

- **Front:** two thin fingers at each of the nine seams, one per panel, 14 mm long, slit apart.
  The lower 5 mm slants 2.5 mm inward and catches a panel top leaning up to 3 mm inward. Seated,
  the land is 0.5 mm clear of the LED tops. P1 and P10 have a single finger at their free end.
- **Back:** the outside wall stands 3.2 mm behind the receptacles. A rigid ramp behind each
  receptacle narrows that to 0.5 mm over the last 5 mm of travel and catches a panel top leaning
  up to 3.2 mm outward. The ramps touch the receptacle housing backs only.
- **End caps:** past the free edge of P1 and of P10 the ring continues 4.1 mm and carries a
  wall that comes down beside the board's side edge, joined to the outside wall. Its inner face
  is tapered, 25 deg from vertical: 2.5 mm clear of the nominal board edge at the bottom, 0.5 mm
  when seated (`CAP_CLEAR`). An end panel that has drifted away from its neighbour is pushed
  back as the ring goes on. The caps are rigid and touch the board edge only.

  ![end cap](render_end_cap.png)
- **Seated play** of a panel top: 1 mm. **Covered LEDs:** 4.5 x 14 mm at each top corner.
- No latch. The ring is 215 x 181 x 16.4 mm, 22.5 cm3.

## Flanged variant

![flange](render_flange.png)

The grey posts in the renderings are stand-ins (12.7 mm diameter); their length is not known.

- A flange behind P2 and one behind P9. Each has two 6.6 mm holes straight above the arena
  board's 6.5 mm mounting holes: H1 / H2 at x = -127, y = +/-25.4 and H3 / H4 at x = +127,
  y = +/-25.4 (from the arena centre, `arena_10-14.kicad_pcb`).
- Flange 4 mm thick, top flush with the ring. Underside flat, 1.6 mm below the panel top edges,
  with a 0.6 mm deep, 13.2 mm seat under each hole for a 12.7 mm (1/2 in) post. Three ribs run
  from the ring wall under each flange, between the holes.
- A 12.7 mm post stands 13.1 mm outside the ring wall.
- 268 x 181 x 16.4 mm, 35.8 cm3.

**To be measured before printing the flanged ring:** the height of the panel top edges above the
arena board. Post length = that height minus 1.6 mm (plus the 0.6 mm seat). The renderings use an
approximate height.

## Tie posts (flange to arena board)

![tie post](tie_post.png)

`tie_post_10-14.stl`: a flat, 3.6 mm thick part that snaps into a flange hole and the arena
board hole below it. No screws or inserts. Four are needed. Not printed.

- **Bottom:** a split pin snaps through the board's 6.5 mm hole; two legs stand on the board.
  The pin reaches 5.2 mm below the board, so the board must stand at least that far off the table.
- **Top:** a split pin goes through the flange hole and its barbs hook over the flange's top
  face. Pinch the two prongs together to release.
- **Middle:** a zigzag spring (calculated 0.36 N/mm, PETG) inside a frame. A T-head stops
  against the frame after 4 mm, so the post cannot be stretched further.
- **It is a tie, not a prop.** The ring still rests on the panels. The post is 1.5 mm shorter
  than the estimated distance, so each post pulls the ring down with about 0.5 N.
- **Height.** The panel top edge is taken as 98.75 mm above the board's top face (8.5 mm socket,
  two 45 mm rows, seating). This is an estimate, not a measurement. The post latches for
  97.25 to 101.25 mm. Outside that, change `PANEL_TOP_H` in `tie_post_10_14.py`.
- **Fitting:** snap the four posts into the board first, then lower the ring over them and the
  panels. The post can face either way in the round holes.
- **Printing:** flat, as exported. In-plane gaps are 0.6 mm or more. `plate_ring_10-14_v3_flanged.3mf`
  has six posts (two spare) lying inside the ring; `plate_tie_posts_x4.3mf` has the posts alone.

Checks (`tie_post_10_14.py`): the pin clears both holes (corner radius 3.08 mm against 3.25 and
3.30); each prong moves in 1.0 mm to pass, strain 0.7 %; standing at the holes the post clears
ring, panels and board in both orientations; with the ring lifted 0.5 mm the barbs catch; the
T-head is free at rest and collides past 4 mm.

## Sensor holder for this ring

![holder](render_with_holder.png)

The first spider and ring mount were cut for the first ring and do not fit this one (2.9 mm wider
outside, 0.5 mm wider inside). Versions cut for this ring are in `../printed_sensor_holder`:
`sensor_spider_10-14_v3.stl` and `ring_mount_10-14_v3.stl` (plate: `plate_spider_ring_mount_v3.3mf`).
The carriage and the wands are unchanged. Not printed.

- **Spider:** no lugs outside the ring at P2 and P9, so the bar lies flat on a post flange. It is
  located by its two shoulders inside the ring at P2 and P9, and by the notch at the P5 / P6 seam.
  Fits the plain and the flanged ring.
- **Ring mount:** hook lengthened to 1.8 mm to reach past the 0.8 mm chamfer under the ring wall.
  On the flanged ring it fits every panel except P2 and P9 (the flanges; use the carriage there).
  The flanges are cut back towards the ring so the mount fits P1, P3, P8 and P10.

## Checks run in the script

- Both rings against the ten panel tops in their nominal place: 0 mm3.
- One panel top moved 0.4 mm inward or outward: 0 mm3. Moved 1.0 mm: only its fingers (inward)
  or its ramps (outward) overlap.
- An end panel moved 0.4 mm along the ring, away from its neighbour: 0 mm3. Moved 1.0 mm: only
  the end cap overlaps (P1 and P10).
- A 6.5 mm pin through each of the four board holes: 0 mm3 against the flanges.
- STL meshes watertight; the flanged plate stays 13 mm inside a 256 mm bed.
- `../printed_sensor_holder/build_for_ring_v3.py`: spider against both rings and the panels 0 mm3,
  collides when shifted 0.5 mm in any direction; carriage and both wands at the nearest and
  farthest stop 0 mm3; ring mount 0 mm3 on the plain ring, and on the flanged ring on every panel
  except P2 and P9; lifted 0.5 mm its hook catches the wall.

## Rebuild

    python3 printed_top_10_14_v3.py
    python3 ../printed_sensor_holder/build_for_ring_v3.py
    python3 tie_post_10_14.py
    python3 make_plates.py
    python3 draw_tie_post.py

Needs `cadquery`, `trimesh`, `matplotlib`.
