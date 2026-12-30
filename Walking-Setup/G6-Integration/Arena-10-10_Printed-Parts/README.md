# Printed parts for the G6 10-10 arena

A loose top ring for the closed ten-panel cylinder, and a cross-member that carries the
light-sensor holder from the [10-14 set](../Arena-10-14_Printed-Parts). Printed so far: the
two-panel test piece of ring v1, the full ring v1 (could not be pushed on) and the cross-member.
The current ring (v3) is printed in PETG and holds well.

![overview](render_overview.png)

| Part | File | Print |
|---|---|---|
| Top ring | `printed_top_10-10.stl` | as exported (plate on the bed, fingers up), no supports |
| Sensor cross-member | `sensor_bar_10-10.stl` | as exported (upside down, legs up), no supports |
| Two-panel test piece of the ring | `test_coupon_10-10.stl` | as exported |

Plates for Bambu Studio: `plate_ring_v3.3mf`, `plate_ring_and_bar.3mf`, `plate_test_coupon.3mf`.

## Top ring

The panel tops of an assembled arena are never exactly in line. A ring that must fit all ten
at once therefore has to be loose and has to steer the panels as it goes on.

| Ring | Idea | Result |
|---|---|---|
| 10-14 | close fit on every face | hard to put on; connector pins bent |
| v1 | loose lip in front, 20 spring blades on the receptacle backs | printed; about 110 N to push on, never seated |
| v2 | softer blades, staggered | not printed; dropped |
| v3, current | loose cap, two guide fingers at every seam in front, rigid ramps behind | printed in PETG, holds well |

![sections](section.png)

![corner fingers](render_corner_fingers.png)

- **Corner fingers.** At each seam two thin fingers, one per panel, hang 14 mm down in front of
  the panel corners. A 0.5 mm slit separates them, so each flexes on its own (0.8 mm thick,
  3.8 mm wide, calculated 3.1 N/mm at the land, PLA).
- **Entry.** The lower 5 mm of each finger slants 2.5 mm inward. A panel top that leans up to
  3 mm inward is caught and steered outward as the ring comes down.
- **Land.** Above the slant the finger stands 0.5 mm clear of the LED tops. A panel in its
  nominal place is not touched. A panel leaning 1 mm inward pushes its fingers back 0.5 mm,
  about 1.5 N each.
- **Where a leaning panel is touched.** On the tops of the outer two LED columns, rows 3 and 4.
  The bare board margin beside the seam is 0.6 mm wide, too narrow for a separate contact strip
  next to the slit.
- **Back ramps.** The outside wall stands 3.2 mm behind the receptacles. Behind each receptacle
  (two per panel, near the corners) a 3 mm wide ramp on the wall narrows that to 0.5 mm over the
  last 5 mm of travel, 27 deg from vertical. A panel top leaning up to 3.2 mm outward is caught
  and steered inward. The ramps are rigid and touch the receptacle housing backs only.
- **Seated play.** 0.5 mm in front plus 0.5 mm behind: a panel top can sit anywhere in 1 mm.
- **Seat.** The plate rests on the board top edges and is relieved 0.4 mm above the receptacles.
- **Covered LEDs.** 4.5 mm x 14 mm at each top corner of each panel: two columns, six rows.
- **Hold.** Weight and the fingers only; there is no latch. Hold the ring down when releasing
  the cross-member's snap legs.

Not known until printed: whether 0.5 mm clearance each side and 3 mm of entry are enough for the
real panel tops, how much force the rigid back ramps need when several panels lean outward, and whether the ring stays put without a latch.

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

- Ring against the ten panel tops in their nominal place: 0 mm3. One panel moved 0.4 mm inward:
  0 mm3; 1.0 mm inward: only its two fingers overlap. 0.4 mm outward: 0 mm3; 1.0 mm outward:
  only the two back ramps overlap.
- Twenty separate finger cross-sections in the exported STL at three heights.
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

## Single-panel light shroud

`panel_shroud_10_10.py` writes `panel_shroud_10-10` (the funnel), `shroud_rails_10-10`,
`shroud_clip_10-10` and `shroud_foot_clip_10-10` (.step/.stl). Print all four in black, as exported,
no supports. `plate_panel_shroud.3mf` has every part: the funnel, the rails, two clips and two foot
clips (one spare of each clip).

![funnel at the top row](render_shroud_top.png)
![funnel at the bottom row](render_shroud_bottom.png)
![tab and clip on the ring](render_shroud_clip.png)
![foot clip on the arena board](render_shroud_foot_clip.png)

A funnel with one Qwiic / STEMMA QT sensor board inside, facing one panel. It slides on two rails
that hang from the top ring, and stops in front of the top row, the bottom row or two heights in
between. The other panels can then be switched on and off while the sensor reads this one (for
example, to see whether a panel dims as the arena's load goes up).

- **Funnel**: the same part for every position. The board snaps onto four pegs on the inside of the
  back wall, the same seat as the sensor wand; its surface is about 29 mm in front of the LEDs. The
  cable plugs into the board's upper connector through a slot in the top wall. A 3.2 mm hole behind
  the board is for pushing it off the pegs. The mouth is 31.4 x 41.8 mm inside: all 20 LED rows of
  one panel and the middle 14 of its 20 columns. It is narrower than the panel so that it passes
  between the ring's corner fingers, and so its edge is 5 mm away from the neighbouring panels.
- **Rails**: a tab on the ring's plate, two rails 4.5 mm in front of the LEDs and a bar across the
  bottom. A V rib on each side of the funnel runs in a V groove in each rail; a nub on the funnel
  clicks into a dimple at each stop. The top stop is also a hard stop (under the frame's top block),
  the bottom stop too (on the bottom bar).
- **Stops**: sensor 22.8, 37.8, 52.8 and 67.8 mm below the panel top edge (row centres are 22.5 and
  67.5). The rails lean 0.5 degrees, so the mouth is 1.0 to 1.4 mm from the LED tops at the top stop
  and 1.4 to 1.8 mm at the bottom stop. It does not touch the panels.
- **Clip**: a C over the tab and under the ring's outside wall. It keeps the frame from tipping
  toward the panels and from sliding back inward.
- **Foot clip**: holds the bottom of the frame. A post under the frame's bottom bar hangs into the
  round hole of the arena board, 0.3 mm inside its edge, so the bottom cannot swing toward the panels.
  The foot clip is pushed outward onto the board's edge, one pair of jaws each side of the post,
  between the panel's two sockets, until its back bar is behind the post; the bottom then cannot
  swing inward either. The post is free up and down in the clip, so the height of the arena board
  does not matter. The jaws grip the board by friction only (about 2.6 N each on a 1.6 mm board).

Fitting:

1. Off the arena, press the funnel between the rails near the middle of their length (the rails
   spring apart over the V ribs, about 3 N each), then slide it to a stop.
2. The mouth reaches under the ring's plate, so the assembly cannot come straight down. Lower it into
   the arena about 3 mm inward of its place until the tab rests on the ring, then push it outward
   until it stops against the ring's inner edge.
3. Push the clip onto the ring from outside, between the two guide ribs, until its ridge drops into
   the groove in the tab.
4. From inside the arena, push the foot clip outward onto the edge of the arena board's hole, its
   two arms either side of the post, until it stops.

To change row, take the assembly off and slide the funnel; at the two middle stops it can also be
slid in place.

Checked in the script, at every stop: no overlap of the funnel with the ring, the panel column, its
two neighbours or the rails. For the top and bottom stops: the assembly clears everything while it
is lowered and pushed outward, and cannot come straight down. The rails clear the ring, the panels,
the arena board and the sockets; the foot clip clears the rails and panels in place and while it is
pushed on, and holds the post in both directions; the funnel cannot leave the rails inward, upward past the top stop or downward
past the bottom stop; the clip goes on from outside without touching the ring and cannot lift; the
plug passes the slot.

Not checked or not known: how much light still gets in through the 1.0 to 1.8 mm gap at the mouth
and through the cable slot (a strip of black felt on the mouth edge and tape over the slot would
close them); how opaque the black filament is at 1.6 mm; the feel of the detents and of the V ribs
in the grooves (0.2 mm clearance); the clip's hold; the foot clip's grip (it assumes a 1.6 mm board
and needs 1.1 mm of free space under the board at the edge of the hole); a printed part.

## Servo panel scanner

`panel_scanner_10_10.py` writes six parts and a fit coupon (.step/.stl). Two 9 g micro servos point one
Qwiic / STEMMA QT light sensor at each of the 20 panels in turn. **Not printed yet.**

![scanner on the arena, top row](render_scanner_top.png)
![from behind the head, bottom row](render_scanner_bottom.png)
![section through the head and the axle](render_scanner_section.png)

| Part | File | Job |
|---|---|---|
| Bar | `scanner_bar_10-10` | snaps across the top ring (same legs as the cross-member); holds the pan servo |
| Axle | `scanner_axle` | hollow; drops in from above, its flange rests on the bar and carries the rotor; the cables leave through it |
| Pinion | `scanner_pinion` | 20 teeth, pressed on the pan servo |
| Rotor | `scanner_rotor` | 44-tooth gear and the yoke for the head |
| Head | `scanner_head` | sensor box and square horn, turned directly by the tilt servo |
| Lid | `scanner_lid` | back of the head; the sensor board snaps onto its four pegs |

- **Pan** is geared 2.2 : 1, because a 180 degree servo cannot reach ten columns directly. The ten
  columns (324 degrees) take 147 degrees of servo travel.
- **Tilt instead of lift.** The sensor surface sits where the pan and tilt axes cross: on the arena axis,
  45 mm below the panel top edge, where the fly would be. All columns are at the same distance, the
  border between the rows is at 0 degrees, and one row is +/-16.6 degrees from it. A rack would view
  each panel squarely, but needs 45 mm of guided travel and a moving servo.
- **View.** Baffles in the horn limit the view to one panel: about 87 % of its width and 80 % of its
  height at perfect aim. The calculated direct light from beyond the panel is 0 up to 2 degrees of
  pointing error, 0.2 % at 3 degrees of pan and 0.9 % at 3 degrees of tilt. Light that bounces off
  other surfaces is not included.

### Print

Print `plate_scanner_coupon.3mf` first. **The servo dimensions in the script are nominal, not taken from a
drawing or a measured servo.** The coupon has the servo window with its two screw holes and four spline
bores (4.65, 4.75, 4.85, 4.95 mm, marked with 1 to 4 dots). Set `SPLINE_BORE` to the one that presses on
firmly (now 4.75). Also measure, on the servo, from the output side of the mounting tabs: to the top of
the case (4.3 assumed), of the round boss (8.3) and of the spline (11.5).

`plate_panel_scanner.3mf` has all six parts in print orientation. No supports; the only flat
overhangs are short bridges (up to 13 mm, over the servo window). Print the head and the lid in black.

Also needed: two MG90S or SG90 servos with their small screws, four M3 x 8 screws, a PCA9685 servo
board (the web tools already drive one over Qwiic) with its own 5 V supply, a Qwiic cable of 200 mm or more.

### Assemble

1. Screw the pan servo to the bar from above, shaft down, shaft end toward the centre. Set it to 1500 us
   and press the pinion on from below.
2. Drop the axle through the bar. Push the rotor up onto it from below (flat to flat), with the yoke
   pointing square to the bar, give or take half a column, so that the middle of the range faces a seam.
   Fix it with an M3 x 8 through the collar.
3. Snap the sensor board onto the lid, plug in the cable, and close the head with two M3 x 8.
4. Hold the head between the arms and put an M3 x 8 through the plain arm; leave it just loose enough to
   turn. Set the tilt servo to 1500 us, hold the head level, push the servo in from outside until its
   spline is in the head, and screw it to the arm.
5. Feed the servo lead, then the sensor cable, up through the axle. Leave a slack loop above it: the
   rotor turns +/-162 degrees and must not go round further.
6. Lower the assembly into the ring and press the two legs down.

### Positions

Nominal pulse widths, for 1900 us per 180 degrees. Each servo differs, so calibrate: light one panel, step the servo
until the reading peaks, and note the pulse. Always approach from the same side; this removes the
play in the servo and the gears.

| Column in the range | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Pan, us | 723 | 895 | 1068 | 1241 | 1414 | 1586 | 1759 | 1932 | 2105 | 2277 |

Tilt: 1500 +/- 175 us. Keep it within 1270 to 1730 us: past about 25 degrees up, the horn meets the pinion.
At 50 Hz the PCA9685 steps by 4.9 us, which is 1.0 degree of pan and 0.5 degree of tilt.

Rig file entry for the Studio (its default range of 1000 to 2000 us does not reach all the columns):

    - name: scanner
      kind: pca9685
      address: 0x40
      config: {freq_hz: 50}
      channels:
        pan: {channel: 0, min_us: 700, max_us: 2300}
        tilt: {channel: 1, min_us: 1270, max_us: 1730}

### Checked in the script

No overlap between bar, axle, rotor, pinion, servos, ring and head; gears over one tooth of travel; yoke and
tilt servo under the pan servo and pinion every 30 degrees of pan; head from -30 to +22 degrees of
tilt. The largest radius of the head is 58.0 mm; the ring's corner fingers start at 64.8 mm and the LEDs at 68.6 mm.

Not checked: real servo dimensions and travel, the press fits, the play of a printed gear pair, how
freely the cable follows, and reflected light. The sensor chip is assumed to be at the centre of its board.
