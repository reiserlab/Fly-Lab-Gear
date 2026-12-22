#!/usr/bin/env python3
"""Light shroud for one Qwiic / STEMMA QT sensor board on the 10-10 arena's printed top ring
(version 3). It hangs from the ring over one panel of the top row, holds the board on the
panel's centre line facing the panel, and walls the panel off from its neighbours, so the
sensor reads one panel while the others are switched on and off.

Two parts, both printed without supports (print them in black):

  shroud   a four-sided funnel. Its mouth stands RIM_TOP..RIM_BOT in front of the LED tops and
           covers one panel; the board snaps onto four pegs on the inside of its back wall
           (same seat as the sensor wand). A flat tab at the top lies on the ring's plate.
  clip     a C that is pushed onto the ring from outside, over the tab and under the ring's
           outside wall. A ridge under its upper jaw drops into a groove in the tab.

The mouth reaches under the ring's plate (the plate overhangs the LEDs by 2.4 mm), so the shroud
cannot come straight down: lower it SLIDE further inward than its final place, then push it
outward until the web meets the plate's inner edge, then push the clip on. The two top corners
of the mouth step in around the ring's corner fingers (GUARD_*).

Frame: the ring's slot frame for the panel at 0 deg (x radial outward, y along the panel,
z up, z = 0 at the panel top edge). s = A_LED - x is the distance in front of the LED tops.

Run:  python3 panel_shroud_10_10.py        (needs cadquery)
Writes panel_shroud_10-10 and shroud_clip_10-10 (.step in the arena frame, .stl as printed).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("top", os.path.join(HERE, "printed_top_10_10.py"))
top = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top)
A_LED = top.A_LED

ROW_PITCH = 45.0
Z_C = -ROW_PITCH / 2          # sensor height: centre of the top row

# ---- board and seat (as on the sensor wand) -------------------------------------
BOARD_W, BOARD_H, BOARD_T = 17.78, 25.4, 1.6
HOLE_DX, HOLE_DY = 12.7 / 2, 20.32 / 2
PEG_D, PEG_H, PEG_SPREAD = 2.2, 2.4, 0.2
SENSOR_PROUD = 1.0            # sensor surface in front of the board (about)

# ---- funnel ---------------------------------------------------------------------
WALL = 1.6
BACK_T = 3.0
S_SEAT = 32.0                 # board seat (inside face of the back wall), in front of the LED tops
RIM_TOP, RIM_BOT = 1.0, 1.6   # mouth to the LED tops, at the top and at the bottom edge
IN_RIM = (20.7, -1.9, -43.9)  # inside of the mouth at s = RIM_TOP: half width, top z, bottom z
IN_BACK = (13.0, -7.5, -37.5)  # inside at the board seat
SLIDE = 4.0                   # the shroud is lowered this far inward of its final place
PLUG = (4.0, 5.4, 1.2)        # cable slot in the top wall: half width, s from seat-5.4 to seat-1.2
POKE_D = 3.2                  # hole behind the board, to push it off the pegs

# ---- guards around the ring's corner fingers --------------------------------------
GUARD_U = top.SEAM_U - top.FINGER_W - 0.6          # pocket starts here (finger edge - 0.6)
GUARD_S = top.LAND_CLEAR + top.FUNNEL + top.FINGER_T + 0.7 + SLIDE + 0.5   # pocket depth in s (finger tips reach 4.5)
GUARD_Z = top.Z_TIP - 1.0
GUARD_T = 1.4

# ---- web and tab -----------------------------------------------------------------
WEB_CLEAR = 0.3               # web to the plate's inner edge
WEB_T = 3.0
TAB_T = 3.0
TAB_LIFT = 0.2                # tab underside above the plate (nominal)
TAB_HALF = 15.0
S_PLATE_IN = top.PLATE_IN                 # plate inner edge, in s
S_WALL_OUT = -(top.A_OUT - A_LED)         # ring's outside face, in s
Z_TAB0 = top.PLATE_T + TAB_LIFT
Z_TAB1 = Z_TAB0 + TAB_T
GROOVE_S = 0.0                # groove across the tab top, in s
GROOVE_DEPTH = 0.15

# ---- clip ------------------------------------------------------------------------
CLIP_HALF = top.GUIDE_GAP - 0.25          # fits between the ring's two guide ribs
JAW_T = 1.6
JAW_GAP = 0.2                 # upper jaw above the tab
SPINE_T = 2.5
SPINE_CLEAR = 0.3
HOOK = 1.8                    # lower jaw under the ring's outside wall
HOOK_T = 2.0
HOOK_CLEAR = 0.1
RIDGE = 0.5                   # ridge under the upper jaw (below the jaw's underside)
JAW_REACH_S = 2.0             # the upper jaw ends here


def sx(s):
    return A_LED - s


def loft(s0, r0, s1, r1):
    """Ruled solid between two rectangles (half width, z top, z bottom) at s0 and s1."""
    def wire(s, r):
        h, zt, zb = r
        p = [cq.Vector(sx(s), -h, zb), cq.Vector(sx(s), h, zb), cq.Vector(sx(s), h, zt), cq.Vector(sx(s), -h, zt)]
        return cq.Wire.makePolygon(p + [p[0]])
    return cq.Workplane("XY").add(cq.Solid.makeLoft([wire(s0, r0), wire(s1, r1)], True))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def inside(s):
    return lerp(IN_BACK, IN_RIM, (S_SEAT - s) / (S_SEAT - RIM_TOP))


def outside(s):
    h, zt, zb = inside(s)
    return (h + WALL, zt + WALL, zb - WALL)


def rim_s(z):
    zt, zb = outside(RIM_TOP)[1], outside(RIM_TOP)[2]
    return RIM_TOP + (RIM_BOT - RIM_TOP) * (zt - z) / (zt - zb)


def prism_sz(pts, u0, u1):
    return top.prism_xz([(sx(s), z) for s, z in pts], u0, u1)


def shroud():
    outer = loft(S_SEAT + BACK_T, outside(S_SEAT), -3.0, outside(-3.0))
    f = outer.cut(loft(S_SEAT, inside(S_SEAT), -4.0, inside(-4.0)))
    for sg in (-1, 1):                                              # guards round the corner fingers
        lo, hi = sorted((sg * (GUARD_U - GUARD_T), sg * 24.0))
        s1 = GUARD_S + GUARD_T
        g = (cq.Workplane("XY").polyline([(sx(0), GUARD_U - GUARD_T), (sx(0), 24.0), (sx(s1 + 24.0 - GUARD_U + GUARD_T), 24.0),
                                          (sx(s1), GUARD_U - GUARD_T)]).close()
             .extrude(-GUARD_Z + GUARD_T).translate((0, 0, GUARD_Z - GUARD_T)))
        g = g if sg == 1 else g.mirror("XZ")
        f = f.union(g.intersect(outer))
        lo, hi = sorted((sg * GUARD_U, sg * 30.0))
        f = f.cut(top.box(lo, hi, sx(GUARD_S), sx(-5), GUARD_Z, 10))
    # web with a 45 degree gusset (printable), and the tab on the ring's plate
    s0 = S_PLATE_IN + WEB_CLEAR
    mid = lambda s: outside(s)[1] - WALL / 2
    f = f.union(prism_sz([(s0, mid(s0)), (s0, Z_TAB1), (s0 + WEB_T, Z_TAB1),
                          (s0 + WEB_T + Z_TAB1 - mid(15.0), mid(15.0))], -TAB_HALF, TAB_HALF))
    f = f.union(top.box(-TAB_HALF, TAB_HALF, sx(s0 + WEB_T), sx(S_WALL_OUT), Z_TAB0, Z_TAB1))
    f = f.cut(cq.Workplane("XZ").circle(RIDGE).extrude(2 * TAB_HALF + 2)                       # groove
              .translate((sx(GROOVE_S), TAB_HALF + 1, Z_TAB1 + RIDGE - GROOVE_DEPTH)))
    f = f.cut(prism_sz([(S_WALL_OUT - 0.1, Z_TAB1 + 0.1), (S_WALL_OUT + 1.5, Z_TAB1 + 0.1),
                        (S_WALL_OUT - 0.1, Z_TAB1 - 0.8)], -TAB_HALF - 1, TAB_HALF + 1))       # lead-in for the clip
    # mouth plane (tilted: RIM_TOP at the top, RIM_BOT at the bottom)
    f = f.cut(prism_sz([(-6, 12), (rim_s(12), 12), (rim_s(-60), -60), (-6, -60)], -30, 30)
              .intersect(top.box(-30, 30, sx(8), sx(-6), -60, Z_TAB0 - 0.5)))
    for su, sz in ((-1, 1), (1, -1), (1, 1), (-1, -1)):                                         # pegs
        f = f.union(cq.Workplane("YZ").circle(PEG_D / 2).extrude(PEG_H + 0.01)
                    .translate((sx(S_SEAT) - 0.01, su * (HOLE_DX + PEG_SPREAD), Z_C + sz * HOLE_DY)))
    f = f.cut(top.box(-PLUG[0], PLUG[0], sx(S_SEAT - PLUG[2]), sx(S_SEAT - PLUG[1]), Z_C + BOARD_H / 2, 0))   # cable slot
    f = f.cut(cq.Workplane("YZ").circle(POKE_D / 2).extrude(BACK_T + 2).translate((sx(S_SEAT + BACK_T + 1), 0, Z_C - 6)))
    return f.clean()


def clip():
    s_sp = S_WALL_OUT - SPINE_CLEAR                    # spine's inside face
    zj = Z_TAB1 + JAW_GAP                              # upper jaw underside
    zh = -top.WALL_DEPTH - HOOK_CLEAR                  # lower jaw top
    c = prism_sz([(s_sp - SPINE_T, zh - HOOK_T), (s_sp + HOOK, zh - HOOK_T), (s_sp + HOOK, zh), (s_sp, zh),
                  (s_sp, zj), (JAW_REACH_S, zj), (JAW_REACH_S, zj + JAW_T), (s_sp - SPINE_T, zj + JAW_T)],
                 -CLIP_HALF, CLIP_HALF)
    c = c.union(cq.Workplane("XZ").circle(RIDGE).extrude(2 * CLIP_HALF).translate((sx(GROOVE_S), CLIP_HALF, zj))
                .intersect(top.box(-CLIP_HALF, CLIP_HALF, sx(GROOVE_S + 2), sx(GROOVE_S - 2), zj - RIDGE, zj + 0.5)))
    return c.clean()


def board():
    b = top.box(-BOARD_W / 2, BOARD_W / 2, sx(S_SEAT), sx(S_SEAT - BOARD_T), Z_C - BOARD_H / 2, Z_C + BOARD_H / 2)
    for su in (-1, 1):
        for sz in (-1, 1):
            b = b.cut(cq.Workplane("YZ").circle(1.25).extrude(4).translate((sx(S_SEAT) - 1, su * HOLE_DX, Z_C + sz * HOLE_DY)))
    return b


def this_panel():
    """The panel under the shroud, full height, and the top of the lower row's panel."""
    h = top.BOARD_W / 2
    p = top.panel_top(ROW_PITCH - 0.05)
    p = p.union(top.box(-h, h, top.A_FRONT, top.A_BACK, -2 * ROW_PITCH, -ROW_PITCH - 0.05))
    return p.union(top.box(-h + top.LED_MARGIN, h - top.LED_MARGIN, A_LED, top.A_FRONT,
                           -2 * ROW_PITCH, -ROW_PITCH - top.LED_MARGIN))


def vol(wp):
    return sum(x.Volume() for x in wp.solids().vals())


if __name__ == "__main__":
    sh, cl = shroud(), clip()
    for name, part in (("shroud", sh), ("clip", cl)):
        bb = part.val().BoundingBox()
        print(f"{name}: solids {len(part.solids().vals())}  {vol(part) / 1000:.1f} cm3  "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    ring = top.build()
    pn = this_panel()
    for a in (-36.0, 36.0):
        pn = pn.union(top.place(this_panel(), a))
    mv = lambda part, ds=0.0, dz=0.0: part.translate((-ds, 0, dz))
    print(f"sensor surface about {S_SEAT - BOARD_T - SENSOR_PROUD:.1f} mm in front of the LED tops, "
          f"{-Z_C:.1f} mm below the panel top edge; the panel's edge is {math.degrees(math.atan(22.5 / (S_SEAT - BOARD_T - SENSOR_PROUD))):.0f} deg off its axis")
    print(f"mouth inside {2 * IN_RIM[0]:.1f} x {IN_RIM[1] - IN_RIM[2]:.1f} mm, {RIM_TOP} mm (top) to {RIM_BOT} mm (bottom) "
          f"in front of the LED tops; guards hide {22.5 - GUARD_U + GUARD_T:.1f} mm x {-GUARD_Z + GUARD_T:.1f} mm at each top corner")
    print(f"seated: shroud vs ring {vol(sh.intersect(ring)):.4f}, vs panels {vol(sh.intersect(pn)):.4f}; "
          f"clip vs ring {vol(cl.intersect(ring)):.4f}, vs panels {vol(cl.intersect(pn)):.4f}, vs shroud {vol(cl.intersect(sh)):.3f} "
          f"mm3 (ridge in the groove, {RIDGE - JAW_GAP - GROOVE_DEPTH:.2f} mm preload)")
    worst = max(vol(mv(sh, SLIDE, dz).intersect(ring)) + vol(mv(sh, SLIDE, dz).intersect(pn)) for dz in (0, 1, 3, 8, 15, 30, 50))
    print(f"lowering it {SLIDE} mm inward of its place (0 to 50 mm up): worst overlap with ring and panels {worst:.4f} mm3")
    worst = max(vol(mv(sh, ds).intersect(ring)) + vol(mv(sh, ds).intersect(pn)) for ds in (0.5, 1.0, 2.0, 3.0))
    print(f"sliding it outward into place: worst overlap {worst:.4f} mm3; straight down instead (2 mm up, no inward shift): "
          f"{vol(mv(sh, 0, 2.0).intersect(ring)):.2f} mm3 (must collide)")
    print(f"pushed 0.5 mm further outward: vs ring {vol(mv(sh, -0.5).intersect(ring)):.2f} (web on the plate edge, must collide), "
          f"vs panels {vol(mv(sh, -0.5).intersect(pn)):.4f}")
    worst = max(vol(mv(cl, -d).intersect(ring)) for d in (1, 2, 4, 8, 14))
    print(f"clip pushed on from outside: worst overlap with the ring {worst:.4f} mm3; clip lifted 0.5 mm: "
          f"{vol(mv(cl, 0, 0.5).intersect(ring)):.2f} mm3 (must collide); 1 mm from home vs tab "
          f"{vol(mv(cl, -1.0).intersect(sh)):.2f} mm3 (ridge on the tab: {RIDGE - JAW_GAP:.2f} mm snap)")
    bd = board()
    plug = top.box(-3.2, 3.2, sx(S_SEAT - BOARD_T), sx(S_SEAT - BOARD_T - 3.2), Z_C + BOARD_H / 2 - 4.5, 2.0)
    print(f"board on the pegs: overlap {vol(bd.intersect(sh)):.3f} mm3 (press fit of the four pegs only); connector and plug "
          f"through the slot {vol(plug.intersect(sh)):.4f} mm3")
    L = JAW_REACH_S - (S_WALL_OUT - SPINE_CLEAR) - 2.0
    k = 3 * 2400.0 * (2 * CLIP_HALF) * JAW_T ** 3 / 12 / L ** 3
    print(f"clip jaw: about {k:.0f} N/mm at the ridge, {k * (RIDGE - JAW_GAP):.0f} N to push on, "
          f"strain {150 * JAW_T * (RIDGE - JAW_GAP) / L ** 2:.2f} % while it passes")
    kw = dict(tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(sh, os.path.join(HERE, "panel_shroud_10-10.step"))
    cq.exporters.export(cl, os.path.join(HERE, "shroud_clip_10-10.step"))
    p = sh.rotate((0, 0, 0), (0, 1, 0), -90)                     # back wall on the bed, mouth up
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "panel_shroud_10-10.stl"), **kw)
    p = cl.rotate((0, 0, 0), (1, 0, 0), 90)                      # on its side
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "shroud_clip_10-10.stl"), **kw)
