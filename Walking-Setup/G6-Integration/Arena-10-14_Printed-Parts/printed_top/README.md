# Printed top for the 10-14 arena

A minimal 3D-printed ring that drops onto the top edge of the top row of panels and ties the ten columns together. It follows the 14-sided panel ring over the ten populated slots (P1–P10) and is open over the four empty slots.

![front](render_front.png)

![back](render_back.png)

Renderings of the ring on the 10-14 arena with two rows of panels (the height of the panels above the arena board is approximate).

![sections](sections.png)

## Files

| File | Use |
|---|---|
| `printed_top_10-14.stl` | Print this. Already flipped: plate on the bed, no supports. |
| `printed_top_10-14.step` | Same part in arena orientation (top view, arena center at the origin, z = 0 at the panel top edge). |
| `printed_top_10-14.py` | Parametric source (CadQuery). Rebuilds both files and checks the ring against the ten panel tops. |

## What holds the panels

- **Back wall and ribs.** The two female receptacles on the back of each panel sit in a pocket: a wall 0.3 mm behind them and a rib beside the outer end of each one. The ribs between neighbouring panels fix the panel spacing; the wall stops the columns from leaning outward.
- **Front lip.** A 0.5 mm deep lip rests against the LED-free strip at the top of the board (the first LED row starts 0.6 mm below the edge). It stops the columns from leaning inward and hides no LEDs.
- **Seam clips.** At each panel seam a 2.2 mm deep clip reaches over the front of the two panels. It clears the LEDs by 0.3 mm and hides the corner LED of the top row on each panel. Set `CLIP_DEPTH = 0` in the script for a ring without clips.

The ring is held down by its own fit; there are no screws.

## Size and printing

- 209 × 175 × 8.4 mm, about 16 cm³. Fits a 220 × 220 mm bed.
- 0.2 mm layers, 0.4 mm nozzle. PLA or PETG; use black to keep reflections down.
- Clearance to the panel is 0.3 mm on every face (`CLEAR`), and 0.4 mm beside each receptacle end (`RIB_CLEAR`; the measured gap between neighbouring receptacles is about 2 mm). If the first print is tight or loose, change these and rebuild.

## Where the dimensions come from

- `arena_10-14/arena_10-14.kicad_pcb` in LED-Display_G6_Hardware_Arena: panel socket pin line 101.38 mm from the arena center, 14 slots, P1–P10 populated.
- Panel STEP models (v0.3.1 and v0.5.2, same at the top edge): board 45 × 45 × 1.6 mm; receptacles 13.2 mm wide, centered ±15.4 mm from the panel center, flush with the top edge, 2.29 mm proud of the back; LEDs 0.5 mm tall.
- Assumed: the header pin axis is 1.355 mm behind the board's back face (0.64 mm pin, from the STEP pin envelope). This sets the radial position of the ring; it has not been checked on a built arena.
