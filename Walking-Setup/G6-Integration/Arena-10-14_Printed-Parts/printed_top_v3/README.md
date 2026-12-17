# Printed top for the 10-14 arena, version 3

The loose, guided ring from the [10-10 arena](../../Arena-10-10_Printed-Parts) (printed in PETG,
holds well) on the 10-14 arena, and a variant with two flanges for support posts. Neither
10-14 part has been printed.

![overview](render_overview.png)

| Part | File | Print |
|---|---|---|
| Ring | `printed_top_10-14_v3.stl` | as exported (plate on the bed, fingers up), no supports |
| Ring with post flanges | `printed_top_10-14_v3_flanged.stl` | same; turn 45 deg on a 256 mm bed |
| Two-panel test piece (P2, P3) | `test_coupon_10-14_v3.stl` | as exported |

Plates for Bambu Studio: `plate_ring_10-14_v3.3mf`, `plate_ring_10-14_v3_flanged.3mf` (already
turned; 230 x 230 mm), `plate_test_coupon_10-14_v3.3mf`.

## Ring

Same cross-section as the 10-10 ring ([section drawing](../../Arena-10-10_Printed-Parts/section.png)):

- **Front:** two thin fingers at each of the nine seams, one per panel, 14 mm long, slit apart.
  The lower 5 mm slants 2.5 mm inward and catches a panel top leaning up to 3 mm inward. Seated,
  the land is 0.5 mm clear of the LED tops. P1 and P10 have a single finger at their free end.
- **Back:** the outside wall stands 3.2 mm behind the receptacles. A rigid ramp behind each
  receptacle narrows that to 0.5 mm over the last 5 mm of travel and catches a panel top leaning
  up to 3.2 mm outward. The ramps touch the receptacle housing backs only.
- **Seated play** of a panel top: 1 mm. **Covered LEDs:** 4.5 x 14 mm at each top corner.
- No latch. The ring is 215 x 179 x 16.4 mm, 21.8 cm3.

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
- 268 x 179 x 16.4 mm, 36.0 cm3.

**To be measured before printing the flanged ring:** the height of the panel top edges above the
arena board. Post length = that height minus 1.6 mm (plus the 0.6 mm seat). The renderings use an
approximate height.

## Not compatible with the printed 10-14 sensor holder

The spider and the ring mount in `../printed_sensor_holder` were cut to fit the first ring. This
ring is 2.9 mm wider on the outside and 0.5 mm wider on the inside, so those parts do not fit it.

## Checks run in the script

- Both rings against the ten panel tops in their nominal place: 0 mm3.
- One panel top moved 0.4 mm inward or outward: 0 mm3. Moved 1.0 mm: only its fingers (inward)
  or its ramps (outward) overlap.
- A 6.5 mm pin through each of the four board holes: 0 mm3 against the flanges.
- STL meshes watertight; the flanged plate stays 13 mm inside a 256 mm bed.

## Rebuild

    python3 printed_top_10_14_v3.py
    python3 make_plates.py

Needs `cadquery`, `trimesh`.
