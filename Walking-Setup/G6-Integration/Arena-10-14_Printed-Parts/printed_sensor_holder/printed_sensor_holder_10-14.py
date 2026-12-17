#!/usr/bin/env python3
"""Light-sensor holder for the G6 10-14 arena: one Qwiic / STEMMA QT board at a
time on the arena axis, facing the panels, at selectable heights. The boards
are swapped on the same seat, so every sensor measures from the same point.

Two printed parts, used with the printed top ring (../printed_top):

  spider   a T-shaped bridge that drops onto the top ring. Three notches
           underneath straddle the ring (at P2, at P9 and at the P5/P6 seam),
           so the hub is on the arena axis. The hub has seven cross holes,
           one per panel-slot direction (360/14 deg apart).
  carriage a second hub that slides on the P2-P9 bar (two rails with a slot), to put
           either wand in front of the middle of P2 or P9 at indexed distances.
  wand     a flat plate for one board, on a round post that
           slides through the hub. A 3 mm pin (M3 x 25 screw) through the hub
           and one of the six post holes sets the height; the hub hole chosen
           sets which panel the sensor faces.

Boards: Adafruit STEMMA QT 1.0 x 0.7 in format (25.4 x 17.78 mm, four 2.5 mm
holes on a 20.32 x 12.7 mm pattern, sensor at the board center), mounted
upright (long side vertical). Four pegs hold the board (snap fit); two optional
M3 screws beside it can hold it down by the edges (head overlap about 0.9 mm). Measured from Adafruit's TSL2591 board file;
the AS7343 (6477) and VEML7700 are assumed to share it.

  fiber wand  a second stick for the same hub: a pinch clamp for the 6.35 mm
           barrel of an Ocean Optics CC-3 cosine corrector on an SMA fiber.
           Same post holes, so the diffuser sits at the same heights as the
           sensors. It faces the bed side of the print.

Run:  python3 printed_sensor_holder_10-14.py     (needs cadquery)
Writes sensor_spider_10-14, panel_carriage_10-14, sensor_wand_10-14 and fiber_wand_10-14
(.step, .stl).
All STLs are in print orientation (no supports).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
# Which top ring the spider and the ring mount are cut for: "v1" (../printed_top, close fit) or
# "v3" (../printed_top_v3, loose guided ring, with or without post flanges). Set the environment
# variable G6_TOP_RING=v3, or run build_for_ring_v3.py. Carriage and wands are the same for both.
RING = os.environ.get("G6_TOP_RING", "v1")
V3 = RING == "v3"
_spec = importlib.util.spec_from_file_location(
    "top", os.path.join(HERE, "..", "printed_top_v3", "printed_top_10_14_v3.py") if V3 else
    os.path.join(HERE, "..", "printed_top", "printed_top_10-14.py"))
top = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top)

# ---- arena -----------------------------------------------------------------
ROW_PITCH = 45.0              # vertical pitch of the panel rows (measured)
N_ROWS = 2

# ---- sensor board (upright: x = across, y = up) ------------------------------
BOARD_W, BOARD_H, BOARD_T = 17.78, 25.4, 1.6
HOLE_DX, HOLE_DY = 12.7 / 2, 20.32 / 2     # mounting holes from the board center
N_BOARDS = 1                  # one board at a time, on the arena axis (swap boards to compare sensors)
BOARD_PITCH = 21.5            # spacing of the two optional M3 hold-down screws, one each side of the board

# ---- shared ------------------------------------------------------------------
POST_D = 10.0
BORE_CLEAR = 0.4              # hub bore = POST_D + this
PIN_D = 3.4                   # holes for the 3 mm pin
CLEAR = 0.3

# ---- spider ------------------------------------------------------------------
ARM_W = 12.0
BRIDGE_T = 4.0                # thickness over the ring
LUG_T = 2.5                   # part of the arm outside the ring
Z_BOTTOM = -0.4               # underside; stays above the first LED row (-0.595)
HUB_D = 24.0
HUB_H = 20.0                  # above the arms
Z_TOP = top.PLATE_T + BRIDGE_T
Z_PIN = Z_TOP + 11.6          # hub cross holes (18.0 above the panel top edge)

# ---- single-panel carriage: slides on the P2-P9 bar, which is two rails with a slot ----
RAIL_W = 5.5                  # each rail
SLOT_W = POST_D + 1.0         # the wand post hangs through the slot
BAR_W = SLOT_W + 2 * RAIL_W   # the P2-P9 bar (22 mm)
SLOT_X0 = HUB_D / 2 + 4.0     # slot start, from the arena axis
SLOT_END_WALL = 4.0           # solid bar left before the ring notch
INDEX_D = (15, 25, 35, 45, 55, 65)       # carriage stops: post axis to the LED face, mm
INDEX_DEPTH = 1.0             # V grooves across the rail tops
CAR_L = 24.0                  # carriage length along the bar
CAR_BASE_T = 3.0
CAR_SKIRT_T, CAR_SKIRT_H = 2.0, 4.0
CAR_CLEAR = 0.3               # each side, skirts to rails

# ---- wand (print orientation: x across, y along the post, z up from the bed) --
PLATE_T = 3.0
PLATE_MARGIN = 1.8
PEG_D, PEG_H = 2.2, 2.4       # locating pegs, one in each board hole
PEG_SPREAD = 0.2              # each peg moved outward, across the board, for a press fit
                              # (0.15 takes up the hole clearance, the rest is interference)
CLAMP_SCREW_D = 2.8           # M3 self-tap holes beside the boards; the screw heads hold the board edges
CLAMP_SCREW_GAP = (BOARD_PITCH - BOARD_W) / 2   # screw axis to board edge (1.86 mm)
SCREW_PAD = 3.5               # plate beyond the outer screws
POST_Z = 4.3                  # post axis above the bed (flat on the bed side)
NECK_T = 6.0
HOLE_STEP = ROW_PITCH / 4     # 11.25 mm between post holes
N_HOLES = 6                   # lowest: sensor center 78.75 mm down, wand end 93 mm down
FIRST_DEPTH = 22.5            # sensor center below the panel top edge, hole 0
HOLE0_Y = Z_PIN + FIRST_DEPTH  # hole 0 above the sensor center
PLATE_HALF_H = BOARD_H / 2 + PLATE_MARGIN
PLATE_HALF_W = (N_BOARDS - 1) / 2 * BOARD_PITCH + BOARD_W / 2 + CLAMP_SCREW_GAP + SCREW_PAD
NECK_Y0 = PLATE_HALF_H        # top of the plate
POST_Y0 = NECK_Y0 + 4.5       # the round post starts here
NECK_Y1 = POST_Y0 + 2.5       # nothing wider than the post above this
POST_Y1 = HOLE0_Y + (N_HOLES - 1) * HOLE_STEP + 6.0


def cbox(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def spider():
    """Arena frame: origin on the arena axis, z = 0 at the panel top edge."""
    a = math.pi / top.N_SLOTS
    x_out = top.A_OUT + CLEAR                       # notch, outside of the ring
    x_in = top.A_IN - CLEAR                         # notch, inside of the ring
    y_out = top.A_OUT / math.cos(a) + CLEAR         # ring corner at the 90 deg seam
    y_in = (top.A_IN - math.sin(a) * ARM_W / 2) / math.cos(a) - CLEAR
    s = cbox(-(x_out + LUG_T), x_out + LUG_T, -BAR_W / 2, BAR_W / 2, Z_BOTTOM, Z_TOP)
    s = s.union(cbox(-ARM_W / 2, ARM_W / 2, 0, y_out + LUG_T, Z_BOTTOM, Z_TOP))
    s = s.union(cq.Workplane("XY").circle(HUB_D / 2).extrude(Z_TOP + HUB_H - Z_BOTTOM)
                .translate((0, 0, Z_BOTTOM)))
    for sgn in (-1, 1):                             # notches over the ring
        # v3: no lug outside the ring at P2 / P9, so the bar also lies flat on a post flange;
        # the two inside shoulders locate the bar along its length
        lo, hi = sorted((sgn * x_in, sgn * (x_out + LUG_T + 1 if V3 else x_out)))
        s = s.cut(cbox(lo, hi, -BAR_W, BAR_W, Z_BOTTOM - 1, top.PLATE_T))
        lo, hi = sorted((sgn * SLOT_X0, sgn * (x_in - SLOT_END_WALL)))   # slot for the carriage
        s = s.cut(cbox(lo, hi, -SLOT_W / 2, SLOT_W / 2, Z_BOTTOM - 1, Z_TOP + 1))
        for d in INDEX_D:                           # index grooves on the rail tops
            s = s.cut(index_key(INDEX_DEPTH).translate((sgn * (top.A_LED - d), 0, Z_TOP)))
    s = s.cut(cbox(-ARM_W, ARM_W, y_in, y_out, Z_BOTTOM - 1, top.PLATE_T))
    s = s.cut(cq.Workplane("XY").circle((POST_D + BORE_CLEAR) / 2).extrude(100)
              .translate((0, 0, -20)))
    for k in range(top.N_SLOTS // 2):               # one cross hole per slot direction
        hole = (cq.Workplane("YZ").circle(PIN_D / 2).extrude(HUB_D + 4, both=True)
                .translate((0, 0, Z_PIN)).rotate((0, 0, 0), (0, 0, 1), k * 360.0 / top.N_SLOTS))
        s = s.cut(hole)
    return s.clean()


def index_key(depth):
    """90 deg V across the bar, point down, top face at z = 0 (groove cutter / carriage ridge)."""
    return (cq.Workplane("XZ").polyline([(-depth, 0), (depth, 0), (0, -depth)]).close()
            .extrude(BAR_W / 2 + 5, both=True))


def carriage():
    """Sits on the two rails of the P2-P9 bar; its ridge drops into an index groove. Origin on
    the bore axis, z = 0 at the rail tops (arena z = Z_TOP). The cross hole runs along the bar,
    at the same height as the hub's, so the wand faces the panel and the height table holds."""
    half = BAR_W / 2 + CAR_CLEAR + CAR_SKIRT_T
    c = cbox(-CAR_L / 2, CAR_L / 2, -half, half, 0, CAR_BASE_T)
    c = c.union(cq.Workplane("XY").circle(HUB_D / 2).extrude(HUB_H))
    for sgn in (-1, 1):                             # skirts outside the rails
        lo, hi = sorted((sgn * (BAR_W / 2 + CAR_CLEAR), sgn * half))
        c = c.union(cbox(-CAR_L / 2, CAR_L / 2, lo, hi, -CAR_SKIRT_H, 0))
    ridge = index_key(INDEX_DEPTH - 0.2).intersect(cbox(-2, 2, -BAR_W / 2, BAR_W / 2, -2, 0.1))
    c = c.union(ridge)
    c = c.cut(cq.Workplane("XY").circle((POST_D + BORE_CLEAR) / 2).extrude(100)
              .translate((0, 0, -20)))
    c = c.cut(cq.Workplane("YZ").circle(PIN_D / 2).extrude(HUB_D + 4, both=True)
              .translate((0, 0, Z_PIN - Z_TOP)))
    return c.clean()


def carriage_in_arena(d, side=1):
    """Carriage at the stop d mm from the LED face of P9 (side = 1) or P2 (side = -1)."""
    return carriage().translate((side * (top.A_LED - d), 0, Z_TOP))


# ---- ring mount: a hub that hooks onto the top ring over any one panel ---------------
RM_D = 25.0                   # post axis to the LED face
RM_W = 24.0                   # width along the ring
RM_LEG_T = 2.5                # leg down the outside of the ring
RM_BARB = 1.8 if V3 else 1.0  # hook under the ring's outer wall (v3: past its 0.8 mm chamfer)
RM_BARB_H = 1.5
RM_LIP = 1.0                  # lip inside the ring (stops it sliding outward)
RM_LIP_CLEAR = 0.4
Z_WALL_BOTTOM = -top.WALL_DEPTH
RM_INDEX_PLAY = 0.2           # each way along the ring, between the two inner corners
RM_TAB_T = 3.0                # radial thickness of the centering tab
_a = math.pi / top.N_SLOTS * 2          # angle between neighbouring panel faces
# half-length of the inner lip that just fits between the ring's two inner corners
RM_HALF = ((top.A_IN - RM_INDEX_PLAY * math.sin(_a))
           - (top.A_IN - RM_LIP_CLEAR) * math.cos(_a)) / math.sin(_a)


def ring_mount():
    """Arena frame, on the panel at 0 deg (P9); rotate about z for another panel. One x-z
    profile extruded along the ring, so it prints on its side without supports; the bore gets
    a small 45 deg roof on the up side. Fit it tilted: hook the barb under the ring's outer
    wall, then lower the hub end until the arm rests on the ring.

    Centering: the lip inside the ring runs from one inner corner of the ring to the other
    (the panel faces on either side angle inward), so the mount cannot slide along the ring.
    The body reaches one corner (the bed side of the print); a tab on the other side reaches
    the other corner and prints standing on the body."""
    x_out, x_in = top.A_OUT + CLEAR, top.A_IN - RM_LIP_CLEAR
    xh, r = top.A_LED - RM_D, HUB_D / 2
    z_barb = Z_WALL_BOTTOM - CLEAR
    prof = [(xh - r, Z_BOTTOM), (xh + r, Z_BOTTOM), (xh + r, top.PLATE_T - RM_LIP),
            (x_in - 0.6, top.PLATE_T - RM_LIP), (x_in, top.PLATE_T - RM_LIP + 0.6),
            (x_in, top.PLATE_T), (x_out, top.PLATE_T), (x_out, z_barb),
            (x_out - RM_BARB - CLEAR, z_barb), (x_out - RM_BARB - CLEAR, z_barb - RM_BARB_H),
            (x_out + RM_LEG_T, z_barb - RM_BARB_H), (x_out + RM_LEG_T, Z_TOP),
            (xh + r, Z_TOP), (xh + r, Z_TOP + HUB_H), (xh - r, Z_TOP + HUB_H)]
    m = (cq.Workplane("XZ").polyline(prof).close().extrude(RM_HALF + RM_W / 2)
         .translate((0, RM_W / 2, 0)))                       # y from -RM_HALF to RM_W / 2
    tab = cbox(x_in - RM_TAB_T, x_in, RM_W / 2 - 1, RM_HALF, top.PLATE_T - RM_LIP, Z_TOP)
    tab = tab.cut(cq.Workplane("XZ").polyline([(x_in - 0.6, top.PLATE_T - RM_LIP),
                                               (x_in, top.PLATE_T - RM_LIP),
                                               (x_in, top.PLATE_T - RM_LIP + 0.6)]).close()
                  .extrude(100, both=True))
    tab = tab.cut(cbox(x_in - 0.01, x_in + 5, -100, 100, top.PLATE_T, Z_TOP + 1))
    m = m.union(tab)
    rb = (POST_D + BORE_CLEAR) / 2
    bore = cq.Workplane("XY").circle(rb).extrude(100).translate((xh, 0, -20))
    roof = (cq.Workplane("XY").polyline([(-rb * 0.7071, rb * 0.7071), (rb * 0.7071, rb * 0.7071),
                                         (0, rb * 1.4142)]).close().extrude(100)
            .translate((xh, 0, -20)))
    m = m.cut(bore).cut(roof)
    m = m.cut(cq.Workplane("YZ").circle(PIN_D / 2).extrude(HUB_D + 4, both=True)
              .translate((xh, 0, Z_PIN)))
    return m.clean()


def wand():
    """Print orientation. Sensor centers are at y = 0; boards sit on z = PLATE_T."""
    w = cbox(-PLATE_HALF_W, PLATE_HALF_W, -PLATE_HALF_H, PLATE_HALF_H, 0, PLATE_T)
    for i in range(N_BOARDS):
        cx = (i - (N_BOARDS - 1) / 2) * BOARD_PITCH
        for sx, sy in ((-1, 1), (1, -1), (1, 1), (-1, -1)):   # pegs
            w = w.union(cq.Workplane("XY").circle(PEG_D / 2).extrude(PEG_H)
                        .translate((cx + sx * (HOLE_DX + PEG_SPREAD), sy * HOLE_DY, PLATE_T)))
    for i in range(N_BOARDS + 1):                   # M3 clamp screws beside the boards
        sx = (i - N_BOARDS / 2) * BOARD_PITCH
        w = w.cut(cq.Workplane("XY").circle(CLAMP_SCREW_D / 2).extrude(PLATE_T + 2)
                  .translate((sx, 0, -1)))
    # neck: thin web (the cable passes over it) + two side ribs
    leg_x = BOARD_PITCH / 2
    w = w.union(cbox(-leg_x - 2, leg_x + 2, NECK_Y0, POST_Y0, 0, PLATE_T))
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * (leg_x - 2), sgn * (leg_x + 2)))
        w = w.union(cbox(lo, hi, NECK_Y0 - 3, NECK_Y1, 0, NECK_T))
    w = w.union(cbox(-leg_x - 2, leg_x + 2, POST_Y0, NECK_Y1, 0, NECK_T))
    post = (cq.Workplane("XZ").circle(POST_D / 2).extrude(-(POST_Y1 - POST_Y0))
            .translate((0, POST_Y0, POST_Z)))
    post = post.intersect(cbox(-POST_D, POST_D, POST_Y0 - 1, POST_Y1 + 1, 0, 2 * POST_D))
    w = w.union(post)
    for i in range(N_HOLES):
        w = w.cut(cq.Workplane("XY").circle(PIN_D / 2).extrude(2 * POST_D)
                  .translate((0, HOLE0_Y + i * HOLE_STEP, -1)))
    return w.clean()


# ---- fiber wand (print orientation; the diffuser faces the bed, -z) -------------
CC_D = 6.35                   # cosine corrector barrel (CC-3 / CC-3-UV-S)
CC_BORE_CLEAR = 0.25
CLAMP_L = 12.0                # grip length along the barrel (14-15 mm available)
CLAMP_HALF_W = 8.0
CLAMP_TOP, CLAMP_BOTTOM = 8.0, -11.0
SLIT_W = 1.2
SCREW_Y = -7.3                # M3 x 12 pinch screw across the slit
FIBER_POST_Z = 2.5            # post axis above the bed = diffuser in front of the axis


def fiber_wand():
    """Print orientation. The barrel axis is at x = 0, y = 0, along z; the
    diffuser face goes flush with the bed face (z = 0)."""
    w = cbox(-CLAMP_HALF_W, CLAMP_HALF_W, CLAMP_BOTTOM, CLAMP_TOP, 0, CLAMP_L)
    post = (cq.Workplane("XZ").circle(POST_D / 2).extrude(-(POST_Y1 - CLAMP_TOP + 2))
            .translate((0, CLAMP_TOP - 2, FIBER_POST_Z)))
    post = post.intersect(cbox(-POST_D, POST_D, 0, POST_Y1 + 1, 0, 2 * POST_D))
    w = w.union(post)
    w = w.cut(cq.Workplane("XY").circle((CC_D + CC_BORE_CLEAR) / 2).extrude(CLAMP_L + 2)
              .translate((0, 0, -1)))
    w = w.cut(cbox(-SLIT_W / 2, SLIT_W / 2, CLAMP_BOTTOM - 1, 0, -1, CLAMP_L + 1))
    for x0, x1, d in ((-CLAMP_HALF_W - 1, 0, PIN_D), (0, CLAMP_HALF_W + 1, 2.8)):
        w = w.cut(cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0)
                  .translate((x0, SCREW_Y, CLAMP_L / 2)))
    for i in range(N_HOLES):
        w = w.cut(cq.Workplane("XY").circle(PIN_D / 2).extrude(2 * POST_D)
                  .translate((0, HOLE0_Y + i * HOLE_STEP, -1)))
    return w.clean()


def wand_in_arena(w, hole, facing_deg=0.0, post_z=POST_Z, flip=False, x=0.0):
    """The wand as installed: pinned at post hole `hole`, facing `facing_deg`; x = post axis
    along the P2-P9 bar (0 = the hub, top.A_LED - d = the carriage at stop d)."""
    w = w.translate((0, 0, -post_z))                             # post axis -> origin
    if flip:                                                     # faces the bed side
        w = w.rotate((0, 0, 0), (0, 1, 0), 180)
    w = w.rotate((0, 0, 0), (1, 0, 0), 90)                       # wand y -> arena z
    w = w.rotate((0, 0, 0), (0, 0, 1), 90)                       # facing -> +x
    w = w.translate((0, 0, Z_PIN - (HOLE0_Y + hole * HOLE_STEP)))
    return w.rotate((0, 0, 0), (0, 0, 1), facing_deg).translate((x, 0, 0))


def vol(wp):
    return sum(s.Volume() for s in wp.solids().vals())


if __name__ == "__main__":
    sp, wd, fw, car = spider(), wand(), fiber_wand(), carriage()
    ring, panels = top.build(), top.panels()
    for name, part in (("spider", sp), ("wand", wd), ("fiber wand", fw), ("carriage", car)):
        bb = part.val().BoundingBox()
        print(f"{name}: solids {len(part.solids().vals())}  {vol(part) / 1000:.1f} cm3  "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    print(f"spider vs top ring: {vol(sp.intersect(ring)):.4f} mm3   "
          f"spider vs panels: {vol(sp.intersect(panels)):.4f} mm3")
    for h in (0, N_HOLES - 1):
        placed = wand_in_arena(wd, h, 0.0)
        bb = placed.val().BoundingBox()
        print(f"hole {h}: sensor center {FIRST_DEPTH + h * HOLE_STEP:.2f} mm below the panel "
              f"top edge; wand z {bb.zmin:.1f}..{bb.zmax:.1f}; "
              f"wand vs spider {vol(placed.intersect(sp)):.4f} mm3")
        placed = wand_in_arena(fw, h, 0.0, FIBER_POST_Z, flip=True)
        bb = placed.val().BoundingBox()
        print(f"   fiber wand: z {bb.zmin:.1f}..{bb.zmax:.1f}, diffuser face x = {bb.xmax:.2f}; "
              f"vs spider {vol(placed.intersect(sp)):.4f} mm3")
    for d in (INDEX_D[0], INDEX_D[-1]):             # carriage at its nearest and farthest stop
        x = top.A_LED - d
        cp = carriage_in_arena(d)
        ws = wand_in_arena(wd, 0, 0.0, x=x)
        wf = wand_in_arena(fw, 0, 0.0, FIBER_POST_Z, flip=True, x=x)
        print(f"carriage {d} mm from the LEDs: vs spider {vol(cp.intersect(sp)):.4f}, vs ring "
              f"{vol(cp.intersect(ring)):.4f}; sensor wand vs spider {vol(ws.intersect(sp)):.4f}, "
              f"vs carriage {vol(ws.intersect(cp)):.4f}, vs panels {vol(ws.intersect(panels)):.4f}; "
              f"fiber wand vs spider {vol(wf.intersect(sp)):.4f}, vs carriage "
              f"{vol(wf.intersect(cp)):.4f}, vs panels {vol(wf.intersect(panels)):.4f} mm3; "
              f"wand front x = {ws.val().BoundingBox().xmax:.1f}, fiber front x = "
              f"{wf.val().BoundingBox().xmax:.1f} (LED face {top.A_LED:.1f})")
    rm = ring_mount()
    bb = rm.val().BoundingBox()
    ws = wand_in_arena(wd, 0, 0.0, x=top.A_LED - RM_D)
    wf = wand_in_arena(fw, 0, 0.0, FIBER_POST_Z, flip=True, x=top.A_LED - RM_D)
    print(f"ring mount: solids {len(rm.solids().vals())}  {vol(rm) / 1000:.1f} cm3  "
          f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm; vs ring {vol(rm.intersect(ring)):.4f}, "
          f"vs panels {vol(rm.intersect(panels)):.4f}, sensor wand {vol(rm.intersect(ws)):.4f}, "
          f"fiber wand {vol(rm.intersect(wf)):.4f} mm3")
    print("heights (mm below the panel top edge):",
          ", ".join(f"{i}:{FIRST_DEPTH + i * HOLE_STEP:.1f}" for i in range(N_HOLES)))
    cq.exporters.export(sp, os.path.join(HERE, "sensor_spider_10-14.step"))
    cq.exporters.export(sp.translate((0, 0, -Z_BOTTOM)),
                        os.path.join(HERE, "sensor_spider_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(car, os.path.join(HERE, "panel_carriage_10-14.step"))
    cq.exporters.export(car.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, HUB_H)),
                        os.path.join(HERE, "panel_carriage_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)       # hub top on the bed
    cq.exporters.export(rm, os.path.join(HERE, "ring_mount_10-14.step"))
    for dy in (-0.5, 0.5):          # centering: half a millimetre along the ring must collide
        print(f"   shifted {dy:+.1f} mm along the ring: vs ring "
              f"{vol(rm.translate((0, dy, 0)).intersect(ring)):.3f} mm3")
    cq.exporters.export(rm.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, RM_HALF)),
                        os.path.join(HERE, "ring_mount_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)       # on its side, roof up
    cq.exporters.export(wd, os.path.join(HERE, "sensor_wand_10-14.step"))
    cq.exporters.export(wd, os.path.join(HERE, "sensor_wand_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(fw, os.path.join(HERE, "fiber_wand_10-14.step"))
    cq.exporters.export(fw, os.path.join(HERE, "fiber_wand_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)
