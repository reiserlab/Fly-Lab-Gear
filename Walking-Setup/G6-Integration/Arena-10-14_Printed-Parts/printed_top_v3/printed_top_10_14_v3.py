#!/usr/bin/env python3
"""3D-printed top ring for the G6 10-14 arena (ten panels on a 14-slot ring), version 3,
and a variant with two flanges for support posts.

Same idea as the 10-10 ring that was printed in PETG and holds well: a loose cap that
steers the panel tops into place instead of fitting them closely.

  - Front: two thin fingers at every seam, one per panel, 14 mm long, with a slit between
    them. The lower 5 mm slants 2.5 mm inward and catches a panel top that leans inward.
    Seated, the finger land is 0.5 mm clear of the LEDs. P1 and P10 have one finger at
    their free end.
  - Back: the outside wall stands 3.2 mm behind the receptacles. A rigid ramp behind each
    receptacle narrows that to 0.5 mm over the last 5 mm of travel and catches a panel top
    that leans outward. The ramps touch the receptacle housing backs only.
  - The plate rests on the board top edges and is relieved above the receptacles.
  - Ends: past the free edge of P1 and of P10 the ring carries a cap, a wall that comes
    down beside the board's side edge. Its inner face is tapered: 2.5 mm clear of the board
    edge at the bottom, 0.5 mm when seated. It pushes an end panel that has drifted outward
    back towards its neighbour, so the row of ten panels stays closed up.

Flanged variant: a flange behind P2 and one behind P9, each with two holes straight above
the arena board's mounting holes H1/H2 (x = -127, y = +/-25.4) and H3/H4 (x = +127,
y = +/-25.4), 6.5 mm holes on the board. The flange underside is flat, 1.6 mm below the
panel top edges.

Geometry sources (mm): arena_10-14.kicad_pcb (panel pin line apothem 101.38, 14 slots,
P1..P10; mounting holes), panel v0.3 / v0.5 boards.

Run:  python3 printed_top_10_14_v3.py        (needs cadquery)
Writes printed_top_10-14_v3, printed_top_10-14_v3_flanged and test_coupon_10-14_v3
(.step, .stl). The STLs are flipped: print as exported, plate on the bed, fingers up,
no supports.
"""
import math
import os

import cadquery as cq

N_SLOTS = 14
PIN_APOTHEM = 101.38
SLOT_ANGLES = [-154.285714 - k * 360.0 / N_SLOTS for k in range(10)]   # P1..P10, top view
P2_ANGLE, P9_ANGLE = SLOT_ANGLES[1], SLOT_ANGLES[8]                   # -180 and 0 deg

# ---- panel (top edge) ---------------------------------------------------------
PIN_TO_BACK = 1.355
BOARD_T = 1.6
BOARD_W = 45.0
LED_H = 0.5
LED_MARGIN = 0.595
REC_CENTER = 15.4
REC_W = 13.2
REC_H = 2.292
BACK_PARTS_H = 1.635
BACK_BARE = 0.9

# ---- ring ---------------------------------------------------------------------
PLATE_T = 2.4
PLATE_IN = 2.4                # plate inner edge, inside the LED face
REC_CLEAR = 3.2               # outside wall to the receptacle backs
REC_RELIEF = 0.4              # plate lifted off the receptacle tops
WALL_T = 2.0
WALL_DEPTH = 8.0
WALL_CHAMFER = 0.8

# ---- corner fingers (two per seam, one per panel) --------------------------------
FINGER_W = 4.5                # covered width at each panel corner, measured from the seam
FINGER_T = 0.8                # radial thickness
SEAM_SLIT = 0.5               # slit between the two fingers of one seam
ROOT_CLEAR = 1.5              # finger to the LED tops near the plate (lets the finger flex)
LAND_CLEAR = 0.5              # land to the LED tops
Z_RELIEF = -4.0               # end of the root relief
Z_LAND0, Z_LAND1 = -5.5, -9.0
Z_TIP = -14.0
FUNNEL = 2.5                  # the tip stands this much further inward than the land

# ---- back ramps (one behind each receptacle, on the outside wall) -----------------
RAMP_W = 3.0
RAMP_U = 19.9                 # centre, along the panel (receptacles span 8.8 .. 22.0)
RAMP_CLEAR = 0.5              # ramp to the receptacle back when seated
RAMP_Z = -2.0                 # the ramp ends here; above it the face is straight

# ---- end caps (free edge of P1 and of P10) ---------------------------------------
CAP_CLEAR = 0.5               # cap face to the nominal board side edge, seated
CAP_ENTRY = 2.0               # extra clearance at the bottom of the cap (the taper)
CAP_T = 1.6                   # cap thickness at the bottom
CAP_Z = -3.0                  # the taper ends here; above it the face is straight
CAP_FRONT = 1.0               # the cap starts this far inside the LED face

# ---- flanges for support posts (behind P2 and P9) ---------------------------------
HOLE_X = 127.0                # arena board mounting holes H1..H4, from the arena centre
HOLE_Y = 25.4
HOLE_D = 6.6                  # clearance for 1/4-20 or M6 (the board holes are 6.5)
FLANGE_T = 4.0                # thickness; top is flush with the plate
FLANGE_EDGE = 7.0             # material around a hole
FLANGE_WAIST = 22.0           # half-width of the flange where it meets the ring
SEAT_D = 13.2                 # shallow seat for a 12.7 mm (1/2 in) post under each hole
SEAT_DEPTH = 0.6
GUSSET_T = 2.4                # ribs under the flange, wall to flange edge

A_BACK = PIN_APOTHEM - PIN_TO_BACK
A_FRONT = A_BACK - BOARD_T
A_LED = A_FRONT - LED_H
A_REC = A_BACK + REC_H
A_WALL = A_REC + REC_CLEAR
A_OUT = A_WALL + WALL_T
A_IN = A_LED - PLATE_IN
REC_END = REC_CENTER + REC_W / 2
TAN = math.tan(math.pi / N_SLOTS)
SEAM_U = A_FRONT * TAN        # the seam, along the panel, at the board front

E_MOD = 2400.0                # MPa, PLA
_L = -(Z_LAND0 + Z_LAND1) / 2
FINGER_NET_W = (A_LED - LAND_CLEAR - FINGER_T / 2) * TAN - SEAM_SLIT / 2 - (SEAM_U - FINGER_W)
FINGER_K = 3 * E_MOD * FINGER_NET_W * FINGER_T ** 3 / 12 / _L ** 3    # N/mm at the land


def box(u0, u1, r0, r1, z0, z1):
    """Slot frame: x radial (outward), y along the panel, z up; z = 0 at the panel top edge."""
    return (cq.Workplane("XY").box(r1 - r0, u1 - u0, z1 - z0, centered=False)
            .translate((r0, u0, z0)))


def prism_xz(pts, u0, u1):
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(u1 - u0)).translate((0, u0, 0))


def wedge(z0, z1, a0=-180.0 / N_SLOTS, a1=180.0 / N_SLOTS):
    r = (A_OUT + 30) / math.cos(math.radians((a1 - a0) / 2))
    pts = [(0, 0), (r * math.cos(math.radians(a0)), r * math.sin(math.radians(a0))),
           (r * math.cos(math.radians(a1)), r * math.sin(math.radians(a1)))]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))


def finger(sgn):
    """One corner finger, on the sgn side of the panel."""
    f0 = A_LED - ROOT_CLEAR                   # panel-side face, near the plate
    f1 = A_LED - LAND_CLEAR                   # land
    f2 = f1 - FUNNEL                          # tip
    t = FINGER_T
    prof = [(f0, 0.01), (f0, Z_RELIEF), (f1, Z_LAND0), (f1, Z_LAND1), (f2, Z_TIP),
            (f2 - t, Z_TIP), (f1 - t, Z_LAND1), (f1 - t, Z_LAND0), (f0 - t, Z_RELIEF), (f0 - t, 0.01)]
    lo, hi = sorted((sgn * (SEAM_U - FINGER_W), sgn * (SEAM_U + 1.0)))
    f = prism_xz(prof, lo, hi)
    slit = box(-SEAM_SLIT / 2, SEAM_SLIT / 2, 50, 75, Z_TIP - 1, -0.01)   # along the seam
    return f.cut(slit.rotate((0, 0, 0), (0, 0, 1), sgn * 180.0 / N_SLOTS))


def slot_body():
    big = 40
    s = box(-big, big, A_IN, A_OUT, 0, PLATE_T)                               # plate
    wall = box(-big, big, A_WALL, A_OUT, -WALL_DEPTH, 0)                      # outside wall
    c = WALL_CHAMFER
    wall = wall.cut(prism_xz([(A_WALL - 0.01, -WALL_DEPTH - 0.01), (A_WALL + c, -WALL_DEPTH - 0.01),
                              (A_WALL - 0.01, -WALL_DEPTH + c)], -big, big))
    wall = wall.cut(prism_xz([(A_OUT + 0.01, -WALL_DEPTH - 0.01), (A_OUT - c, -WALL_DEPTH - 0.01),
                              (A_OUT + 0.01, -WALL_DEPTH + c)], -big, big))
    s = s.union(wall)
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * (REC_CENTER - REC_W / 2 - 0.5), sgn * big))
        s = s.cut(box(lo, hi, A_BACK - 0.1, A_WALL, -0.01, REC_RELIEF))        # off the receptacles
        s = s.union(finger(sgn))
        lo, hi = sorted((sgn * (RAMP_U - RAMP_W / 2), sgn * (RAMP_U + RAMP_W / 2)))
        s = s.union(prism_xz([(A_WALL + 0.01, -WALL_DEPTH + WALL_CHAMFER), (A_REC + RAMP_CLEAR, RAMP_Z),
                              (A_REC + RAMP_CLEAR, REC_RELIEF + 0.01), (A_WALL + 0.01, REC_RELIEF + 0.01)],
                             lo, hi))
    return s.intersect(wedge(-WALL_DEPTH - 10, PLATE_T + 1))


def panel_top(depth=20.0):
    h = BOARD_W / 2
    p = box(-h, h, A_FRONT, A_BACK, -depth, 0)
    p = p.union(box(-h + LED_MARGIN, h - LED_MARGIN, A_LED, A_FRONT, -depth, -LED_MARGIN))
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * (REC_CENTER - REC_W / 2), sgn * REC_END))
        p = p.union(box(lo, hi, A_BACK, A_REC, -11.94, 0))
    p = p.union(box(-8.0, 8.0, A_BACK, A_BACK + BACK_PARTS_H, -depth, -BACK_BARE))
    return p


def place(solid, angle):
    return solid.rotate((0, 0, 0), (0, 0, 1), angle)


def end_cap(sgn):
    """Plate, outside wall and cap past the free edge of an end panel (sgn = +1: the CCW side)."""
    e = BOARD_W / 2 + CAP_CLEAR
    u1 = e + CAP_ENTRY + CAP_T
    def span(a, b):
        return sorted((sgn * a, sgn * b))
    lo, hi = span(A_IN * TAN - 1.0, u1)
    c = box(lo, hi, A_IN, A_OUT, 0, PLATE_T)
    lo, hi = span(A_WALL * TAN - 1.0, u1)
    c = c.union(box(lo, hi, A_WALL, A_OUT, -WALL_DEPTH + WALL_CHAMFER, 0))
    pts = [(e, 0.01), (e, CAP_Z), (e + CAP_ENTRY, -WALL_DEPTH + WALL_CHAMFER), (u1, -WALL_DEPTH + WALL_CHAMFER),
           (u1, 0.01)]
    cap = (cq.Workplane("YZ").polyline([(sgn * u, z) for u, z in pts]).close()
           .extrude(A_OUT - (A_LED - CAP_FRONT)).translate((A_LED - CAP_FRONT, 0, 0)))
    return c.union(cap)


def flange():
    """One flange, in the slot frame of P2 or P9 (the holes are at x = HOLE_X, y = +/-HOLE_Y)."""
    z0 = PLATE_T - FLANGE_T
    half = HOLE_Y + FLANGE_EDGE
    f = box(-half, half, A_WALL, HOLE_X + FLANGE_EDGE, z0, PLATE_T)
    f = f.edges("|Z").edges(">X").fillet(FLANGE_EDGE - 0.5)
    for sgn in (-1, 1):            # cut back towards the ring, so the sensor ring mount fits the next panel
        f = f.cut(cq.Workplane("XY").polyline([(A_WALL - 1, sgn * FLANGE_WAIST), (HOLE_X - FLANGE_EDGE, sgn * (half + 1)),
                                               (A_WALL - 1, sgn * (half + 1))]).close()
                  .extrude(FLANGE_T + 2).translate((0, 0, z0 - 1)))
    for u in (-(HOLE_Y - HOLE_D / 2 - GUSSET_T - 4.0), 0.0, HOLE_Y - HOLE_D / 2 - GUSSET_T - 4.0):
        f = f.union(prism_xz([(A_OUT - 0.01, -WALL_DEPTH + WALL_CHAMFER), (A_OUT - 0.01, z0 + 0.01),
                              (HOLE_X + FLANGE_EDGE - 1.0, z0 + 0.01), (HOLE_X + FLANGE_EDGE - 1.0, z0 - 1.0)],
                             u - GUSSET_T / 2, u + GUSSET_T / 2))
    for sgn in (-1, 1):
        f = f.cut(cq.Workplane("XY").circle(HOLE_D / 2).extrude(FLANGE_T + 2)
                  .translate((HOLE_X, sgn * HOLE_Y, z0 - 1)))
        f = f.cut(cq.Workplane("XY").circle(SEAT_D / 2).extrude(SEAT_DEPTH + 1)
                  .translate((HOLE_X, sgn * HOLE_Y, z0 - 1)))
    return f


def build(angles=SLOT_ANGLES, flanges=False, caps=True):
    seg = slot_body()
    ring = None
    for a in angles:
        part = place(seg, a)
        ring = part if ring is None else ring.union(part)
    if caps and len(angles) == len(SLOT_ANGLES):
        ring = ring.union(place(end_cap(+1), SLOT_ANGLES[0]))     # P1: free side is CCW
        ring = ring.union(place(end_cap(-1), SLOT_ANGLES[-1]))    # P10: free side is CW
    if flanges:
        for a in (P2_ANGLE, P9_ANGLE):
            ring = ring.union(place(flange(), a))
    return ring.clean()


def panels(angles=SLOT_ANGLES):
    p = panel_top()
    out = None
    for a in angles:
        q = place(p, a)
        out = q if out is None else out.union(q)
    return out


def vol(wp):
    return sum(s.Volume() for s in wp.solids().vals())


def export(part, name):
    here = os.path.dirname(os.path.abspath(__file__))
    cq.exporters.export(part, os.path.join(here, name + ".step"))
    flipped = part.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, PLATE_T))
    cq.exporters.export(flipped, os.path.join(here, name + ".stl"), tolerance=0.01, angularTolerance=0.1)


if __name__ == "__main__":
    pn = panels()
    for name, fl in (("printed_top_10-14_v3", False), ("printed_top_10-14_v3_flanged", True)):
        ring = build(flanges=fl)
        bb = ring.val().BoundingBox()
        print(f"{name}: solids {len(ring.solids().vals())}  {vol(ring) / 1000:.1f} cm3  "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  "
              f"overlap with the ten panel tops {vol(ring.intersect(pn)):.4f} mm3")
        export(ring, name)
    print(f"apothems: LED {A_LED:.3f}  front {A_FRONT:.3f}  back {A_BACK:.3f}  receptacle {A_REC:.3f}  "
          f"ring {A_IN:.3f}..{A_OUT:.3f}")
    for lean in (-1.0, -0.4, 0.4, 1.0):
        v = vol(slot_body().intersect(panel_top().translate((lean, 0, 0))))
        print(f"   one panel top moved {lean:+.1f} mm radially: overlap {v:.2f} mm3")
    p1, p10 = place(panel_top(), SLOT_ANGLES[0]), place(panel_top(), SLOT_ANGLES[-1])
    for d in (0.4, 1.0):          # an end panel moved along its own face, away from its neighbour
        t = math.radians(SLOT_ANGLES[0] + 90)
        v1 = vol(ring.intersect(p1.translate((d * math.cos(t), d * math.sin(t), 0))))
        t = math.radians(SLOT_ANGLES[-1] - 90)
        v10 = vol(ring.intersect(p10.translate((d * math.cos(t), d * math.sin(t), 0))))
        print(f"   end panel moved {d} mm outward along the ring: P1 {v1:.2f}, P10 {v10:.2f} mm3 "
              f"(caps; must be > 0 only past {CAP_CLEAR} mm)")
    print(f"end caps: entry {CAP_CLEAR + CAP_ENTRY:.1f} mm, seated {CAP_CLEAR} mm from the nominal board edge, "
          f"{math.degrees(math.atan(CAP_ENTRY / (WALL_DEPTH - WALL_CHAMFER + CAP_Z))):.0f} deg from vertical")
    print(f"finger: {FINGER_NET_W:.1f} mm wide, {FINGER_K:.1f} N/mm at the land; entry {FUNNEL + LAND_CLEAR:.1f} mm "
          f"inward, {REC_CLEAR:.1f} mm outward; seated play {LAND_CLEAR + RAMP_CLEAR:.1f} mm")
    # flange holes against the board's mounting holes (global frame)
    fl = build(flanges=True)
    for x, y in ((-127.0, 25.4), (-127.0, -25.4), (127.0, 25.4), (127.0, -25.4)):
        pin = cq.Workplane("XY").circle(3.25).extrude(40).translate((x, y, -20))
        ringd = cq.Workplane("XY").circle(SEAT_D / 2 + 1.5).circle(HOLE_D / 2 + 0.01).extrude(FLANGE_T) \
            .translate((x, y, PLATE_T - FLANGE_T))
        print(f"   hole at ({x:+.1f}, {y:+.1f}): 6.5 mm pin vs flange {vol(fl.intersect(pin)):.4f} mm3; "
              f"material around the hole {vol(fl.intersect(ringd)) / vol(ringd) * 100:.0f} % of a full annulus")
    print(f"flange: underside {FLANGE_T - PLATE_T:.1f} mm below the panel top edges, post seats {SEAT_DEPTH} mm deep; "
          f"12.7 mm post edge is {HOLE_X - 6.35 - A_OUT:.1f} mm outside the ring wall")
    coupon = build(SLOT_ANGLES[1:3]).clean()
    bb = coupon.val().BoundingBox()
    print(f"coupon (P2 and P3, one seam): solids {len(coupon.solids().vals())}  {vol(coupon) / 1000:.1f} cm3")
    export(coupon.rotate((0, 0, 0), (0, 0, 1), -SLOT_ANGLES[1] + 180.0 / N_SLOTS), "test_coupon_10-14_v3")
