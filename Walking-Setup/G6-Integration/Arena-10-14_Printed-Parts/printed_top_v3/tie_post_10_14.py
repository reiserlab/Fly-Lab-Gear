#!/usr/bin/env python3
"""Snap-in tie post for the flanged 10-14 top ring: connects a flange hole to the arena board's
mounting hole below it (H1..H4). No screws, no inserts. One flat part, 3.6 mm thick.

  bottom   a split pin that snaps through the board's 6.5 mm hole; two legs stand on the board
  middle   a flat spring (zigzag) inside a frame; a T-head on the upper half stops against the
           frame after TRAVEL mm, so the post cannot stretch further
  top      a split pin that snaps through the flange's 6.6 mm hole and hooks over its top face

The post is a tie, not a prop: the ring still rests on the panels. The post is made
NOMINAL_STRETCH shorter than the estimated distance, so the spring pulls the ring down lightly
and takes up the uncertainty in the panel height. To release, pinch the two prongs above the
flange together and lift the ring.

PANEL_TOP_H is an estimate (8.5 mm socket + two 45 mm panel rows + seating); it has not been
measured. The post latches for PANEL_TOP_H from -NOMINAL_STRETCH to TRAVEL - NOMINAL_STRETCH
around that value.

Frame: u across the post, v along it, v = 0 at the top face of the arena board.

Run:  python3 tie_post_10_14.py        (needs cadquery)
Writes tie_post_10-14.step / .stl (flat, print as exported, no supports).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("top", os.path.join(HERE, "printed_top_10_14_v3.py"))
top = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top)

PANEL_TOP_H = 98.75           # panel top edge above the board's top face: ESTIMATE, not measured
BOARD_T = 1.6
BOARD_HOLE_D = 6.5
T = 3.6                       # thickness (print height)
NOMINAL_STRETCH = 1.5         # spring extension at PANEL_TOP_H
TRAVEL = 4.0                  # extension at the hard stop

# split pins (both ends)
PIN_HALF = 2.5                # half-width of the part inside a hole
SLOT = 2.2                    # gap between the two prongs
BARB_HALF = 3.7               # half-width over the barbs
BARB_L = 4.95                 # tapered length beyond the lock face
TIP_HALF = 1.9
LOCK_GAP = 0.25               # lock face to the far side of the board
PRONG_L = 16.0                # slot depth behind the near face

# lower block, frame, spring
LEG_HALF = 6.5
FRAME_HALF, RAIL = 10.0, 2.0
V_BLOCK = 16.0                # prongs / legs end, solid starts
V_WIN0 = 20.0                 # spring window starts
N_BEAMS, PITCH, BEAM_T, BEAM_HALF = 9, 3.0, 1.0, 6.5
HEAD_T, HEAD_HALF = 3.5, 7.4
STEM_HALF, STEM_GAP = 3.0, 0.6
BAR_T = 3.0

V_BEAM0 = V_WIN0 + 2.0
V_HEAD0 = V_BEAM0 + (N_BEAMS - 1) * PITCH + 1.5
V_HEAD1 = V_HEAD0 + HEAD_T
V_BAR0 = V_HEAD1 + TRAVEL
V_BAR1 = V_BAR0 + BAR_T
FLANGE_TOP = PANEL_TOP_H + top.PLATE_T                     # above the board top
V_LOCK = FLANGE_TOP - NOMINAL_STRETCH                      # top lock face, post relaxed
V_TOP_SLOT = V_LOCK - PRONG_L - 0.65
V_NECK = V_TOP_SLOT + 1.0

E_MOD = 2000.0                # MPa, PETG
_I = T * BEAM_T ** 3 / 12
_B = 2 * BEAM_HALF
SPRING_K = 12 * E_MOD * _I / _B ** 3 / N_BEAMS             # N/mm, beams fixed at both ends


def rect(u0, u1, v0, v1):
    return cq.Workplane("XY").box(u1 - u0, v1 - v0, T, centered=False).translate((u0, v0, 0))


def poly(pts):
    return cq.Workplane("XY").polyline(pts).close().extrude(T)


def disc(u, v, r):
    return cq.Workplane("XY").circle(r).extrude(T).translate((u, v, 0))


def lower():
    """Bottom pin, legs, frame and spring."""
    lock = -(BOARD_T + LOCK_GAP)
    p = rect(-LEG_HALF, LEG_HALF, 0, V_BLOCK + 0.01)
    p = p.union(rect(-FRAME_HALF, FRAME_HALF, V_BLOCK, V_BAR1))
    p = p.cut(rect(-FRAME_HALF + RAIL, FRAME_HALF - RAIL, V_WIN0, V_BAR0))                 # window
    p = p.cut(rect(-STEM_HALF - STEM_GAP, STEM_HALF + STEM_GAP, V_BAR0 - 0.01, V_BAR1 + 0.01))
    p = p.union(rect(-PIN_HALF, PIN_HALF, lock, 0.01))
    p = p.union(poly([(-BARB_HALF, lock), (BARB_HALF, lock), (TIP_HALF, lock - BARB_L), (-TIP_HALF, lock - BARB_L)]))
    p = p.cut(rect(-SLOT / 2, SLOT / 2, lock - BARB_L - 1, V_BLOCK)).cut(disc(0, V_BLOCK, SLOT / 2))
    for s in (-1, 1):                                       # free the prongs from the legs
        lo, hi = sorted((s * PIN_HALF, s * (BARB_HALF)))
        p = p.cut(rect(lo, hi, -0.01, V_BLOCK)).cut(disc(s * (PIN_HALF + BARB_HALF) / 2, V_BLOCK, (BARB_HALF - PIN_HALF) / 2))
    return p


def spring():
    h = BEAM_T / 2
    s = rect(-BEAM_HALF - h, -BEAM_HALF + h, V_WIN0 - 0.01, V_BEAM0 + h)                   # first riser
    for k in range(N_BEAMS):
        v = V_BEAM0 + k * PITCH
        s = s.union(rect(-BEAM_HALF - h, BEAM_HALF + h, v - h, v + h))
        side = 1 if k % 2 == 0 else -1
        v1 = v + PITCH if k < N_BEAMS - 1 else V_HEAD0 + 0.01
        s = s.union(rect(side * BEAM_HALF - h, side * BEAM_HALF + h, v - h, v1 + (h if k < N_BEAMS - 1 else 0)))
    return s


def upper():
    """T-head, stem and top pin."""
    p = rect(-HEAD_HALF, HEAD_HALF, V_HEAD0, V_HEAD1)
    p = p.union(rect(-STEM_HALF, STEM_HALF, V_HEAD1 - 0.01, V_NECK))
    p = p.union(rect(-PIN_HALF, PIN_HALF, V_NECK - 0.01, V_LOCK))
    p = p.union(poly([(-BARB_HALF, V_LOCK), (BARB_HALF, V_LOCK), (TIP_HALF, V_LOCK + BARB_L), (-TIP_HALF, V_LOCK + BARB_L)]))
    p = p.cut(rect(-SLOT / 2, SLOT / 2, V_TOP_SLOT, V_LOCK + BARB_L + 1)).cut(disc(0, V_TOP_SLOT, SLOT / 2))
    return p


def post():
    return lower().union(spring()).union(upper()).clean()


def in_arena(part, x, y, stretch=0.0, turn=0.0):
    """Standing in the arena: v -> z, the board's top face at z = -PANEL_TOP_H, post axis at (x, y)."""
    p = part.translate((0, 0, -T / 2)).rotate((0, 0, 0), (1, 0, 0), 90)     # v -> z, thickness along y
    return p.rotate((0, 0, 0), (0, 0, 1), turn).translate((x, y, -PANEL_TOP_H + stretch))


def vol(wp):
    return sum(s.Volume() for s in wp.solids().vals())


if __name__ == "__main__":
    p = post()
    bb = p.val().BoundingBox()
    print(f"post: solids {len(p.solids().vals())}  {vol(p) / 1000:.1f} cm3  {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    rc = math.hypot(PIN_HALF, T / 2)
    print(f"pin in a hole: corner radius {rc:.2f}; board hole {BOARD_HOLE_D / 2:.2f}, flange hole {top.HOLE_D / 2:.2f}")
    for name, r in (("board", BOARD_HOLE_D / 2), ("flange", top.HOLE_D / 2)):
        squeeze = BARB_HALF - math.sqrt(r * r - (T / 2) ** 2)
        print(f"   {name}: each prong moves in {squeeze:.2f} mm to pass (slot allows {SLOT / 2:.2f}); "
              f"strain {1.5 * (PIN_HALF - SLOT / 2) * squeeze / (PRONG_L + BOARD_T) ** 2 * 100:.2f} %; "
              f"barb catch {BARB_HALF - r:.2f} mm at mid-thickness, {math.hypot(BARB_HALF, T / 2) - r:.2f} at the corners")
    print(f"spring: {SPRING_K:.2f} N/mm; at the estimated height {SPRING_K * NOMINAL_STRETCH:.2f} N per post "
          f"(strain {3 * BEAM_T * NOMINAL_STRETCH / N_BEAMS / _B ** 2 * 100:.2f} %); at the stop "
          f"{SPRING_K * TRAVEL:.2f} N (strain {3 * BEAM_T * TRAVEL / N_BEAMS / _B ** 2 * 100:.2f} %)")
    print(f"latches for a panel height of {PANEL_TOP_H - NOMINAL_STRETCH:.2f} .. {PANEL_TOP_H - NOMINAL_STRETCH + TRAVEL:.2f} mm "
          f"above the board (estimate {PANEL_TOP_H}); pin reaches {BOARD_T + LOCK_GAP + BARB_L - BOARD_T:.1f} mm below the board")
    # T-head against the frame: free at rest, stopped at TRAVEL
    lo, up = lower().union(spring()), upper()
    print(f"upper half vs frame at rest {vol(up.intersect(lower())):.4f} mm3; moved {TRAVEL + 0.3} mm "
          f"{vol(up.translate((0, TRAVEL + 0.3, 0)).intersect(lower())):.3f} mm3 (must collide)")
    ring, panels = top.build(flanges=True), top.panels()
    board = cq.Workplane("XY").circle(40).circle(BOARD_HOLE_D / 2).extrude(BOARD_T).translate((0, 0, -PANEL_TOP_H - BOARD_T))
    for x, y in ((127.0, 25.4), (-127.0, -25.4)):
        for turn in (0.0, 90.0):
            a = in_arena(lo, x, y, 0.0, turn)
            b = in_arena(up, x, y, NOMINAL_STRETCH, turn)
            print(f"   at ({x:+.0f}, {y:+.1f}) turned {turn:.0f}: lower vs ring {vol(a.intersect(ring)):.4f}, vs panels "
                  f"{vol(a.intersect(panels)):.4f}, vs board {vol(a.intersect(board.translate((x, y, 0)))):.4f}; "
                  f"upper (stretched {NOMINAL_STRETCH}) vs ring {vol(b.intersect(ring)):.4f} mm3")
        b = in_arena(up, x, y, NOMINAL_STRETCH - 0.5, 0.0)
        print(f"   ring lifted 0.5 mm: upper vs ring {vol(b.intersect(ring)):.3f} mm3 (the barbs must catch)")
    cq.exporters.export(p, os.path.join(HERE, "tie_post_10-14.step"))
    cq.exporters.export(p.translate((0, -bb.ymin, 0)), os.path.join(HERE, "tie_post_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)
