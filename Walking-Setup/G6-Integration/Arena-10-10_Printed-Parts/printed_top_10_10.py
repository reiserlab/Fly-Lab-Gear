#!/usr/bin/env python3
"""3D-printed top ring for the G6 10-10 arena (ten panels, closed cylinder), version 3:
a loose cap guided by light corner fingers in front of the panels.

History: the 10-14 ring was a close fit and bent connector pins. Versions 1 and 2 of this
ring used spring blades on the receptacle backs; v1 needed about 110 N to push on and never
seated. The panel tops are never perfectly aligned, so anything that must fit all ten panels
at once has to be loose and has to steer them. Version 3 therefore has:

  - No springs. The outside wall stands 3.2 mm behind the receptacles, stiffens the ring
    and takes the cross-member's snap legs. Behind each receptacle a rigid ramp on the
    wall narrows that 3.2 mm to 0.5 mm over the last 5 mm of travel, so a panel top that
    leans outward is steered inward. The ramps touch the receptacle housing backs only.
  - Two thin fingers at every seam, one per panel, hanging 14 mm down in front of the
    panel corners, with a 0.5 mm slit between the two so each flexes on its own. The lower
    5 mm of each finger slants 2.5 mm inward, so a panel top that leans inward is steered
    outward as the ring comes down. Above the slant, a flat land stands 0.5 mm clear of
    the LEDs. The fingers flex (about 3.1 N/mm at the land), so a panel that is out of
    line is nudged, not forced. A panel that leans in more than 0.5 mm is touched on the
    tops of its outer two LED columns (rows 3 and 4); the bare side margin is too narrow
    (0.6 mm) to carry a separate contact strip next to the slit.
  - The plate rests on the board top edges and is relieved above the receptacles.

Each finger covers about 4.5 mm x 14 mm at a panel's top corner (two LED columns, six rows).

Geometry sources (mm): arena_10-10_v2r1.kicad_pcb, panel sockets on a pin line of apothem
72.094, panels at k * 36 deg; panel v0.3 / v0.5 boards.

Run:  python3 printed_top_10_10.py        (needs cadquery)
Writes printed_top_10-10 and test_coupon_10-10 (.step, .stl). The STLs are flipped: print
as exported, plate on the bed, fingers up, no supports.
"""
import math
import os

import cadquery as cq

N_SLOTS = 10
PIN_APOTHEM = 72.094
SLOT_ANGLES = [k * 360.0 / N_SLOTS for k in range(N_SLOTS)]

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

# ---- guide ribs for the cross-member's snap legs --------------------------------
GUIDE_GAP = 3.9
GUIDE_W = 2.0
GUIDE_H = 1.2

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
        lo, hi = sorted((sgn * GUIDE_GAP, sgn * (GUIDE_GAP + GUIDE_W)))
        s = s.union(box(lo, hi, A_OUT - 0.01, A_OUT + GUIDE_H, -WALL_DEPTH + WALL_CHAMFER, PLATE_T))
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


def build(angles=SLOT_ANGLES):
    seg = slot_body()
    ring = None
    for a in angles:
        part = place(seg, a)
        ring = part if ring is None else ring.union(part)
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
    ring = build()
    bb = ring.val().BoundingBox()
    print(f"apothems: LED {A_LED:.3f}  front {A_FRONT:.3f}  back {A_BACK:.3f}  receptacle {A_REC:.3f}  "
          f"ring {A_IN:.3f}..{A_OUT:.3f}")
    print(f"ring: solids {len(ring.solids().vals())}  {vol(ring) / 1000:.1f} cm3  "
          f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    pn = panels()
    print(f"overlap with the ten panel tops (nominal position): {vol(ring.intersect(pn)):.4f} mm3")
    for lean in (0.4, 1.0):       # one panel top leaning inward: what the fingers must take up
        p = panel_top().translate((-lean, 0, 0))
        v = vol(slot_body().intersect(p))
        print(f"   panel leaning {lean} mm inward: overlap {v:.2f} mm3 "
              f"(finger pushed back {max(0.0, lean - LAND_CLEAR):.1f} mm, "
              f"about {FINGER_K * max(0.0, lean - LAND_CLEAR):.1f} N each)")
    for lean in (0.4, 1.0):
        v = vol(slot_body().intersect(panel_top().translate((lean, 0, 0))))
        print(f"   panel leaning {lean} mm outward: overlap {v:.2f} mm3 (rigid ramps; must be > 0 only past "
              f"{RAMP_CLEAR} mm)")
    print(f"back ramps: catch a panel top leaning up to {REC_CLEAR:.1f} mm outward, "
          f"{math.degrees(math.atan((REC_CLEAR - RAMP_CLEAR) / (WALL_DEPTH - WALL_CHAMFER + RAMP_Z))):.0f} deg "
          f"from vertical; seated play of a panel top {LAND_CLEAR + RAMP_CLEAR:.1f} mm")
    print(f"finger: {FINGER_NET_W:.1f} mm wide, {FINGER_K:.1f} N/mm at the land; catches a panel top leaning up to "
          f"{FUNNEL + LAND_CLEAR:.1f} mm inward; covers {FINGER_W} x {-Z_TIP:.0f} mm at each panel corner")
    export(ring, "printed_top_10-10")
    coupon = build(SLOT_ANGLES[:2]).intersect(wedge(-WALL_DEPTH - 10, PLATE_T + 1, -18.0, 54.0)).clean()
    bb = coupon.val().BoundingBox()
    print(f"coupon (two panels, one seam): solids {len(coupon.solids().vals())}  "
          f"{vol(coupon) / 1000:.1f} cm3  {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    export(coupon.rotate((0, 0, 0), (0, 0, 1), -18), "test_coupon_10-10")
