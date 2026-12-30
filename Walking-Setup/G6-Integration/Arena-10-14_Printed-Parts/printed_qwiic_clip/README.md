# Qwiic sensor edge clip (10-14 arena)

One printed part, no hardware. Two spring jaws grip the edge of the 1.6 mm arena PCB; the
Adafruit Qwiic sensor board (25.4 x 17.78 x 1.6 mm) slides into a channel just outboard of the
edge, sensor side up, both JST connectors free.

![close-up](render_close.png)
![on the arena](render_context.png)

- `qwiic_edge_clip.py` - CadQuery model (all dimensions are parameters at the top); writes
  `qwiic_edge_clip.step` / `.stl`. 29.1 x 5.3 x 29.3 mm, 2.3 cm3.
- Print with the profile on the bed (the STL is already oriented): no supports, and the layers
  run along the jaws, so the spring does not load the layer bonds.
- Grip: the jaw mouth is 1.4 mm for a 1.6 mm board (`BUMP` = 0.15 per jaw). Too loose: raise
  `BUMP`. Too tight to push on: lower it.
- The jaws reach 7 mm onto the PCB (`JAW_DEPTH`) and are 29.3 mm long. The chosen edge location
  needs that strip free of parts on both faces.
- The sensor board slides in from the open end, like a drawer, until it meets the two corner
  stops (`BOARD_SLOT` 1.85 mm for a 1.6 mm board, 0.25 mm clear each side, so it slides freely).
- Once home it is held in every direction:
  - the last 10 mm of the free rail is cut loose from the base and acts as a spring finger; its
    0.9 mm hook snaps behind the board and its sloped face keeps pressing the board against the
    stops (0.12 mm preload in the model), so there is no play along the channel;
  - at the stop end, a wedge on the free rail and two pads under the board take up the side
    and slot play over the last 3-4 mm (0.05 mm left each way).
  Pull the finger aside to release the board. Still no supports.

Print history: (1) slot 1.65 mm, 0.15 mm side clearance, 0.5 mm detent: jaws hold the arena
PCB very well, but the board could not be pushed in. (2) slot 1.85 mm, 0.25 mm side clearance,
0.6 mm detent: works, but the board could slide and rattle in the channel. (3) this version,
with the latch finger and seating wedges: printed, the boards go in and stay put.

## Over-the-board version (`qwiic_over_clip.step` / `.stl`)

Same jaws, but the sensor channel sits on a deck cantilevered inboard, so the sensor board is
over the arena PCB instead of hanging off the edge. Flip the clip and the sensor is underneath,
facing down.

![over the board, and a second clip flipped](render_over_top.png)
![the flipped clip seen from below](render_over_underside.png)

- 21.9 x 10.8 x 29.3 mm, 2.8 cm3; same drawer rails, latch finger and seating wedges; overhangs the PCB edge by only 2.2 mm and reaches 19.7 mm
  onto the board. Same print orientation, no supports.
- Inboard of the 7 mm jaws the deck is 2.5 mm above the PCB surface (`OVER_CLEAR`), so it
  clears small SMD parts. Raise `OVER_CLEAR` for taller parts.
- Only the jaw on the far side from the sensor flexes; the sensor-side jaw is solid up to the deck.

Same print history as above; this version is printed and fits.
