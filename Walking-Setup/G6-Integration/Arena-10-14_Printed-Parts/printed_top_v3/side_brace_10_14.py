#!/usr/bin/env python3
"""X-braced side frame and lock strip for the flanged 10-14 top ring. Replaces the snap-in tie
posts (tie_post_10_14.py), whose bottom prongs did not hold.

  side brace   one flat frame per side (behind P2 and behind P9), standing on the arena board
               between the two mounting holes and carrying the flange. Two legs, a top bar and
               an X. Bottom: a short peg under each leg drops into the board hole and ends
               inside the board, so nothing reaches below it and the arena sits on the table.
               Top: a tenon on each leg goes up through the flange hole; its head stands above
               the flange and has a narrow neck.
  lock strip   a flat strip on top of the flange with two keyholes. It drops over both tenon
               heads and slides 5.4 mm outward; the narrow ends of the keyholes then sit under
               the heads. Two small bumps in each keyhole hold it there. No tools.

The brace is a prop: the flange rests on its two heads, so the ring's height is set by the brace,
RING_LIFT above the panel top edges. The bottom is located by the pegs and held by weight; it is
not locked to the board.

There is no bottom bar and the X starts X_START above the board: on the P9 side the XT30 power
connector (J5) stands between the two holes and reaches 1.5 mm into the brace's thickness, and
its plug and cable need the opening under the X.

Frame of the brace: u along the line through the two holes, v up, v = 0 at the board's top face.

Run:  python3 side_brace_10_14.py        (needs cadquery)
Writes side_brace_10-14 and lock_strip_10-14 (.step, .stl; flat, print as exported).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("top", os.path.join(HERE, "printed_top_10_14_v3.py"))
top = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top)

PANEL_TOP_H = 98.5            # panel top edge above the board's top face: two 45 mm panels + 8.5 mm header
RING_LIFT = 0.5               # the brace holds the ring this far above the panel top edges
BOARD_T, BOARD_HOLE_D = 1.6, 6.5
T = 4.0                       # brace thickness (print height)
C = top.HOLE_Y                # the holes are at u = -C and +C

PEG_HALF, PEG_L = 2.4, 1.4    # peg in the board hole (shorter than the board is thick)
LEG_HALF = 5.0
FOOT_HALF, FOOT_H = 6.0, 6.0
HEAD_HALF, HEAD_H = 6.0, 8.0  # the head must fit the 13.2 mm seat under the flange hole
BAR_DROP, BAR_H = 3.5, 7.0    # top bar: below the flange ribs
DIAG_W = 5.0
X_START = 36.0                # the X starts this far above the board (opening for the power plug)
TEN_HALF = 2.4                # tenon in the flange hole
NECK_HALF, NECK_H = 1.3, 1.9
CAP_H = 3.5                   # tenon head above the neck

STRIP_T = 1.5
SLIDE = 5.4                   # the strip moves this far to lock
SLOT_W = 3.0                  # narrow end of a keyhole (neck is 2.6)
BUMP = 0.12                   # each side, at the entry of the narrow end
STRIP_HALF_L = C + 6.5
STRIP_B0, STRIP_B1 = -6.0, 11.5            # across the strip, tenon at b = 0 when locked

V_RING0 = PANEL_TOP_H + RING_LIFT          # the ring's z = 0, above the board
V_SEAT = V_RING0 - (top.FLANGE_T - top.PLATE_T) + top.SEAT_DEPTH
V_FTOP = V_RING0 + top.PLATE_T             # top face of the flange


def rect(u0, u1, v0, v1, t=T):
    return cq.Workplane("XY").box(u1 - u0, v1 - v0, t, centered=False).translate((u0, v0, 0))


def poly(pts, t=T):
    return cq.Workplane("XY").polyline(pts).close().extrude(t)


def brace():
    b = rect(-C, C, V_SEAT - BAR_DROP - BAR_H, V_SEAT - BAR_DROP)                      # top bar
    y0, y1 = X_START, V_SEAT - BAR_DROP - BAR_H + 1.0
    ui = C - LEG_HALF + 1.0
    d = DIAG_W / 2 * math.hypot(2 * ui, y1 - y0) / (2 * ui)                            # half-width, along v
    for s in (-1, 1):
        c = s * C
        b = b.union(rect(c - LEG_HALF, c + LEG_HALF, 0, V_SEAT))                       # leg
        b = b.union(rect(c - FOOT_HALF, c + FOOT_HALF, 0, FOOT_H))                     # foot
        b = b.union(rect(c - HEAD_HALF, c + HEAD_HALF, V_SEAT - HEAD_H, V_SEAT))       # head under the flange
        b = b.union(poly([(c - PEG_HALF, 0.01), (c + PEG_HALF, 0.01), (c + PEG_HALF, -PEG_L + 0.5),
                          (c + PEG_HALF - 0.5, -PEG_L), (c - PEG_HALF + 0.5, -PEG_L), (c - PEG_HALF, -PEG_L + 0.5)]))
        b = b.union(rect(c - TEN_HALF, c + TEN_HALF, V_SEAT - 0.01, V_FTOP))           # tenon
        b = b.union(rect(c - NECK_HALF, c + NECK_HALF, V_FTOP - 0.01, V_FTOP + NECK_H + 0.01))
        t0 = V_FTOP + NECK_H
        b = b.union(poly([(c - TEN_HALF, t0), (c + TEN_HALF, t0), (c + TEN_HALF, t0 + CAP_H - 1.2),
                          (c + TEN_HALF - 1.0, t0 + CAP_H), (c - TEN_HALF + 1.0, t0 + CAP_H),
                          (c - TEN_HALF, t0 + CAP_H - 1.2)]))
        b = b.union(poly([(-s * ui, y0 - d), (-s * ui, y0 + d), (s * ui, y1 + d), (s * ui, y1 - d)]))   # diagonal
    return b.clean()


def strip():
    """Strip frame: a along the line of the holes, b across (outward); the tenons are at b = 0 when
    the strip is locked and at b = SLIDE when it is dropped on."""
    s = rect(-STRIP_HALF_L, STRIP_HALF_L, STRIP_B0, STRIP_B1, STRIP_T)
    s = s.edges("|Z").fillet(3.0)
    for sg in (-1, 1):
        c = sg * C
        s = s.cut(rect(c - SLOT_W / 2, c + SLOT_W / 2, -T / 2 - 0.4, SLIDE, STRIP_T))                 # narrow end
        s = s.cut(rect(c - TEN_HALF - 0.3, c + TEN_HALF + 0.3, SLIDE - T / 2 - 0.3, SLIDE + T / 2 + 0.3, STRIP_T))
        for k in (-1, 1):                                                                          # detent bumps
            s = s.union(cq.Workplane("XY").circle(0.6).extrude(STRIP_T)
                        .translate((c + k * (SLOT_W / 2 + 0.6 - (SLOT_W / 2 - NECK_HALF) - BUMP), T / 2 + 0.75, 0)))
            lo, hi = sorted((c + k * (SLOT_W / 2 + 1.2), c + k * (SLOT_W / 2 + 2.0)))              # relief slit
            s = s.cut(rect(lo, hi, -T / 2 - 0.4, SLIDE + 0.5, STRIP_T))
    s = s.cut(cq.Workplane("XY").circle(3.0).extrude(STRIP_T).translate((0, STRIP_B1 - 5.0, 0)))  # finger hole
    return s.clean()


def brace_in_arena(side=1):
    """Standing behind P9 (side = 1) or P2 (side = -1); ring frame (z = 0 at the ring's own zero)."""
    b = brace().translate((0, 0, -T / 2)).rotate((0, 0, 0), (1, 0, 0), 90)       # v -> z, thickness along y
    b = b.rotate((0, 0, 0), (0, 0, 1), 90)                                      # u -> y, thickness along x
    return b.translate((side * top.HOLE_X, 0, -V_RING0))


def strip_in_arena(side=1, slide=0.0, lift=0.0):
    s = strip().rotate((0, 0, 0), (0, 0, 1), -90).mirror("XZ") if False else strip()
    s = s.rotate((0, 0, 0), (0, 0, 1), 90)                                      # a -> y, b -> -x
    s = s.mirror("YZ")                                                          # b -> +x (outward for P9)
    s = s.translate((top.HOLE_X - slide, 0, top.PLATE_T + lift))
    return s if side == 1 else s.mirror("YZ")


def vol(wp):
    return sum(x.Volume() for x in wp.solids().vals())


if __name__ == "__main__":
    b, s = brace(), strip()
    for name, part in (("side brace", b), ("lock strip", s)):
        bb = part.val().BoundingBox()
        print(f"{name}: solids {len(part.solids().vals())}  {vol(part) / 1000:.1f} cm3  "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    rc = math.hypot(TEN_HALF, T / 2)
    print(f"peg / tenon corner radius {rc:.2f}: board hole {BOARD_HOLE_D / 2:.2f}, flange hole {top.HOLE_D / 2:.2f}; "
          f"peg ends {BOARD_T - PEG_L:.1f} mm inside the board; head diagonal {2 * math.hypot(HEAD_HALF, T / 2):.2f} "
          f"in the {top.SEAT_D} mm seat")
    print(f"heights above the board: seat {V_SEAT:.2f}, flange top {V_FTOP:.2f}; the ring stands {RING_LIFT} mm above "
          f"panel top edges at {PANEL_TOP_H}")
    ring = top.build(flanges=True)
    panels = top.panels().translate((0, 0, -RING_LIFT))
    board = (cq.Workplane("XY").rect(280, 120).extrude(BOARD_T).translate((0, 0, -V_RING0 - BOARD_T))
             .cut(cq.Workplane("XY").pushPoints([(sx * top.HOLE_X, sy * C) for sx in (-1, 1) for sy in (-1, 1)])
                  .circle(BOARD_HOLE_D / 2).extrude(10).translate((0, 0, -V_RING0 - 5))))
    # J5 (XT30UPB-F, vertical) at (130.6, 5.73): body 6.2 mm across x, 11.2 mm along y from pin 1; the
    # block covers both possible directions along y and 30 mm of height for the mated plug
    xt30 = cq.Workplane("XY").box(6.2, 16.2, 30, centered=(True, False, False)).translate((130.6, -2.4, -V_RING0))
    for side in (1, -1):
        a = brace_in_arena(side)
        bb = a.val().BoundingBox()
        print(f"brace behind {'P9' if side == 1 else 'P2'}: vs ring {vol(a.intersect(ring)):.4f}, vs panels "
              f"{vol(a.intersect(panels)):.4f}, vs board {vol(a.intersect(board)):.4f}, vs power connector + plug block "
              f"{vol(a.intersect(xt30)):.4f} mm3; lowest point {bb.zmin + V_RING0 + BOARD_T:+.2f} mm from the board underside")
        k = strip_in_arena(side)
        print(f"   strip locked: vs brace {vol(k.intersect(a)):.4f}, vs ring {vol(k.intersect(ring)):.4f}; "
              f"lifted 0.6 mm vs brace {vol(strip_in_arena(side, 0, 0.6).intersect(a)):.3f} (must collide); "
              f"at the drop-on position vs brace {vol(strip_in_arena(side, SLIDE).intersect(a)):.4f}, lifted 3 mm there "
              f"{vol(strip_in_arena(side, SLIDE, 3.0).intersect(a)):.4f} mm3")
        print(f"   ring lifted 0.5 mm with the strip locked: strip vs brace "
              f"{vol(strip_in_arena(side, 0, 0.5).intersect(a)):.3f} mm3 (must collide)")
    a = brace_in_arena(1)
    for dy in (0.5,):
        print(f"brace pushed {dy} mm along the hole line: vs board {vol(a.translate((0, dy, 0)).intersect(board)):.3f} mm3 "
              f"(pegs locate it)")
    print(f"detent: neck {2 * NECK_HALF} mm through a {2 * NECK_HALF - 2 * BUMP:.2f} mm gap")
    kw = dict(tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(b, os.path.join(HERE, "side_brace_10-14.step"))
    cq.exporters.export(b.translate((0, PEG_L, 0)), os.path.join(HERE, "side_brace_10-14.stl"), **kw)
    cq.exporters.export(s, os.path.join(HERE, "lock_strip_10-14.step"))
    cq.exporters.export(s, os.path.join(HERE, "lock_strip_10-14.stl"), **kw)
