#!/usr/bin/env python3
"""3D-printed top ring for the G6 10-10 arena (ten panels, closed cylinder): a loose fit,
held by two light spring blades per panel.

What changed from the 10-14 ring, which was too tight (panels had to be levered, pins bent):

  - Every rigid part is loose. Nothing rigid touches the receptacles: the ribs beside them
    are gone, the plate is relieved above them so the ring rests on the board edge only,
    and the front lip stands 0.5 mm clear of the board, the corner keepers 0.8 mm clear
    of the LEDs, all with tapered entries.
  - Two spring blades per panel, cut into the plate, each press squarely on the back of one
    receptacle housing (towards the board; the script prints the forces). They push the panel top inward
    until the boards meet at their front corners, which is the regular ten-sided shape.
    The back of the board has no free area for a pad (parts start 0.9 mm below the edge),
    so the housings are the only flat surface there. The pads have a 45 deg lead-in, so
    the ring goes on and comes off by a straight push or pull, with no levering.
  - The outside wall is only a stiffener. Guide ribs and a chamfered bottom edge on it
    take the snap legs of the sensor cross-member (sensor_bar_10_10.py), at every panel.

Geometry sources (mm): arena_10-10_v2r1.kicad_pcb, panel sockets on a pin line of apothem
72.094, panels at k * 36 deg; panel v0.3 / v0.5 boards.

Run:  python3 printed_top_10_10.py        (needs cadquery)
Writes printed_top_10-10 and test_coupon_10-10 (.step, .stl). The STLs are flipped: print
as exported, plate on the bed, no supports.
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
BACK_BARE = 0.9               # bare strip at the top of the back face, between the receptacles

# ---- ring ---------------------------------------------------------------------
PLATE_T = 2.4
FRONT_CLEAR = 0.5             # front lip to the board front
LED_CLEAR = 0.8               # corner keeper to the LED tops
REC_RELIEF = 0.4              # plate lifted off the receptacle tops
WALL_T = 2.0
WALL_DEPTH = 8.0
WALL_CHAMFER = 0.8            # both bottom edges of the wall (entry / snap-leg seat)
LIP_T = 1.6
LIP_DEPTH = 0.5
CLIP_HALF_W = 1.8
CLIP_DEPTH = 2.0
CLIP_TAPER = 0.6

# ---- spring blades (two per panel; thin walls that bend radially) ----------------
SPRING_T = 0.8                # radial thickness
LEVEL_1 = dict(spring_t=0.9, preload=1.3, lead_deg=45.0, stagger=0.0)   # test piece, soft panel
LEVEL_2 = dict(spring_t=1.05, preload=1.3, lead_deg=45.0, stagger=0.0)  # test piece, stiff panel;
                              # the first full ring used this and needed far too much push (v1)
LEAD_DEG = 25.0               # pad lead-in, from vertical (45 on the first ring)
STAGGER = 2.5                 # one pad per panel hangs this much lower, so the twenty pads
                              # open in two groups of ten instead of all at once
MU = 0.3                      # friction, for the push-on estimate
BLADE_ZONE = 3.0              # radial room for the blade and its travel, receptacle side to wall
SPRING_ANCHOR_U = 2.0         # root, each side of the panel centre
SPRING_TIP_U = REC_CENTER + 2.0
BLADE_DEPTH = 5.5             # blade reaches this far below the panel top edge
PAD_W = 4.0                   # contact pad, centred on the receptacle
PAD_TOP = -0.2
PRELOAD = 0.9                 # pad stands this far into the receptacle's nominal position.
                              # On an open test piece the front lip takes up FRONT_CLEAR of it.
SPRING_GAP = 0.2              # blade to the receptacle back, at rest
SLIT_IN, SLIT_TIP = 0.8, 0.8

# ---- guide ribs for the cross-member's snap legs --------------------------------
GUIDE_GAP = 3.9               # rib inner faces at +/- this (leg half width 3.5)
GUIDE_W = 2.0
GUIDE_H = 1.2

A_BACK = PIN_APOTHEM - PIN_TO_BACK
A_FRONT = A_BACK - BOARD_T
A_LED = A_FRONT - LED_H
A_REC = A_BACK + REC_H
B0 = A_REC + SPRING_GAP      # spring blade, radial extent
A_WALL = B0 + BLADE_ZONE       # the wall is the blade's outer stop
A_OUT = A_WALL + WALL_T
A_LIP = A_FRONT - FRONT_CLEAR
A_CLIP = A_LED - LED_CLEAR
A_IN = A_CLIP - LIP_T
REC_END = REC_CENTER + REC_W / 2
TAN = math.tan(math.pi / N_SLOTS)

E_MOD = 2400.0                # MPa, PLA (PETG is about 2000)
_L = REC_CENTER - SPRING_ANCHOR_U


def spring_k(spring_t=SPRING_T):
    """N/mm per blade."""
    return 3 * E_MOD * (PLATE_T + BLADE_DEPTH) * spring_t ** 3 / 12 / _L ** 3


def spring_strain(spring_t=SPRING_T):
    """Peak strain per mm of deflection."""
    return 1.5 * spring_t / _L ** 2


def box(u0, u1, r0, r1, z0, z1):
    """Slot frame: x radial (outward), y along the panel, z up; z = 0 at the panel top edge."""
    return (cq.Workplane("XY").box(r1 - r0, u1 - u0, z1 - z0, centered=False)
            .translate((r0, u0, z0)))


def prism_xz(pts, u0, u1):
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(u1 - u0)).translate((0, u0, 0))


def wedge(z0, z1, a0=-180.0 / N_SLOTS, a1=180.0 / N_SLOTS):
    r = A_OUT + 30
    pts = [(0, 0), (r / math.cos(math.radians((a1 - a0) / 2)) * math.cos(math.radians(a0)),
                    r / math.cos(math.radians((a1 - a0) / 2)) * math.sin(math.radians(a0))),
           (r / math.cos(math.radians((a1 - a0) / 2)) * math.cos(math.radians(a1)),
            r / math.cos(math.radians((a1 - a0) / 2)) * math.sin(math.radians(a1)))]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))


def slot_body(spring_t=SPRING_T, preload=PRELOAD, lead_deg=LEAD_DEG, stagger=STAGGER, springs=True):
    big = 40
    b1, pad_face = B0 + spring_t, A_REC - preload
    s = box(-big, big, A_IN, A_OUT, 0, PLATE_T)                               # plate
    wall = box(-big, big, A_WALL, A_OUT, -WALL_DEPTH, 0)                      # back wall
    c = WALL_CHAMFER
    wall = wall.cut(prism_xz([(A_WALL - 0.01, -WALL_DEPTH - 0.01), (A_WALL + c, -WALL_DEPTH - 0.01),
                              (A_WALL - 0.01, -WALL_DEPTH + c)], -big, big))
    wall = wall.cut(prism_xz([(A_OUT + 0.01, -WALL_DEPTH - 0.01), (A_OUT - c, -WALL_DEPTH - 0.01),
                              (A_OUT + 0.01, -WALL_DEPTH + c)], -big, big))
    s = s.union(wall)
    s = s.union(box(-big, big, A_IN, A_LIP, -LIP_DEPTH, 0))                    # front lip
    for sgn in (-1, 1):
        edge = A_CLIP * TAN
        lo, hi = sorted((sgn * (edge - CLIP_HALF_W), sgn * big))
        clip = box(lo, hi, A_IN, A_CLIP, -CLIP_DEPTH, 0)                      # corner keeper
        clip = clip.cut(prism_xz([(A_CLIP + 0.01, -CLIP_DEPTH - 0.01),
                                  (A_CLIP - CLIP_TAPER, -CLIP_DEPTH - 0.01),
                                  (A_CLIP + 0.01, -CLIP_DEPTH + CLIP_TAPER)], lo, hi))
        s = s.union(clip)
        lo, hi = sorted((sgn * (REC_CENTER - REC_W / 2 - 0.5), sgn * big))
        s = s.cut(box(lo, hi, A_BACK - 0.1, B0 - SLIT_IN + 0.01, -0.01, REC_RELIEF))   # off the receptacles
        lo, hi = sorted((sgn * GUIDE_GAP, sgn * (GUIDE_GAP + GUIDE_W)))
        s = s.union(box(lo, hi, A_OUT - 0.01, A_OUT + GUIDE_H, -WALL_DEPTH + WALL_CHAMFER, PLATE_T))
    if not springs:                       # plain loose cap: no blades, nothing touches the panels
        return s.intersect(wedge(-WALL_DEPTH - 1, PLATE_T + 1))
    # spring blades: one wall behind both receptacles, rooted at the panel centre
    z0, z1 = -1, PLATE_T + 1
    blade = box(-SPRING_TIP_U, SPRING_TIP_U, B0, b1, -BLADE_DEPTH, 0.01)
    blade = blade.cut(prism_xz([(B0 - 0.01, -BLADE_DEPTH - 0.01), (B0 + 0.5, -BLADE_DEPTH - 0.01),
                                (B0 - 0.01, -BLADE_DEPTH + 0.5)], -big, big))
    s = s.union(blade)
    step = B0 - pad_face
    lead = step / math.tan(math.radians(lead_deg))        # height of the lead-in ramp
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * SPRING_ANCHOR_U, sgn * (SPRING_TIP_U + SLIT_TIP)))
        s = s.cut(box(lo, hi, B0 - SLIT_IN, B0, z0, z1))
        s = s.cut(box(lo, hi, b1, A_WALL, z0, z1))
        lo, hi = sorted((sgn * SPRING_TIP_U, sgn * (SPRING_TIP_U + SLIT_TIP)))
        s = s.cut(box(lo, hi, B0 - SLIT_IN, A_WALL, -BLADE_DEPTH - 1, z1))
        lo, hi = sorted((sgn * (REC_CENTER - PAD_W / 2), sgn * (REC_CENTER + PAD_W / 2)))
        zb = -BLADE_DEPTH - (stagger if sgn > 0 else 0.0)
        if zb < -BLADE_DEPTH:                              # tab that carries the lower pad
            s = s.union(box(lo, hi, B0, b1, zb, -BLADE_DEPTH + 0.01))
        s = s.union(prism_xz([(B0 + 0.01, PAD_TOP), (pad_face, PAD_TOP - step),
                              (pad_face, zb + lead), (B0 + 0.01, zb)], lo, hi))
    return s.intersect(wedge(-WALL_DEPTH - 1, PLATE_T + 1))


def panel_top(depth=14.0):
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


def build(angles=SLOT_ANGLES, levels=None, **kw):
    """levels: optional list of slot_body keyword dicts, one per angle (for the test piece)."""
    seg = slot_body(**kw)
    ring = None
    for i, a in enumerate(angles):
        part = place(slot_body(**levels[i]) if levels and levels[i] else seg, a)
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
    clash = vol(ring.intersect(pn))
    print(f"overlap with the ten panel tops: {clash:.1f} mm3 (the twenty spring pads, drawn at rest)")
    cam = lambda deg: math.tan(math.radians(deg) + math.atan(MU))
    for name, t, pre, deg, groups in (("first ring (v1, too tight)", LEVEL_2["spring_t"], LEVEL_2["preload"], 45.0, 1),
                                      ("this ring", SPRING_T, PRELOAD, LEAD_DEG, 2 if STAGGER else 1)):
        f = spring_k(t) * pre
        n = 2 * N_SLOTS
        push = n / groups * f * cam(deg) + (n - n / groups) * f * MU
        print(f"{name}: blade {t} mm, setback {pre} mm, up to {f:.1f} N per pad, strain up to "
              f"{100 * spring_strain(t) * pre:.2f} %; push-on about {push:.0f} N "
              f"(lead-in {deg:.0f} deg, {groups} group(s)); pull-off about {n * f * MU:.0f} N")
    export(ring, "printed_top_10-10")
    plain = build(springs=False)
    print(f"plain ring (no springs): solids {len(plain.solids().vals())}  {vol(plain) / 1000:.1f} cm3; "
          f"overlap with panels {vol(plain.intersect(pn)):.4f} mm3")
    export(plain, "printed_top_10-10_plain")
    coupon = build(SLOT_ANGLES[:2], [LEVEL_1, LEVEL_2]).intersect(
        wedge(-WALL_DEPTH - 1, PLATE_T + 1, -18.0, 54.0))
    for k, a in enumerate(SLOT_ANGLES[:2]):              # level marks: 1 or 2 notches in the inner edge
        for j in range(k + 1):
            coupon = coupon.cut(place(box(-9 + 3 * j, -7.5 + 3 * j, A_IN - 1, A_IN + 1.0, -1, PLATE_T + 1), a))
    coupon = coupon.clean()
    bb = coupon.val().BoundingBox()
    print(f"coupon (two panels, one seam): solids {len(coupon.solids().vals())}  "
          f"{vol(coupon) / 1000:.1f} cm3  {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    export(coupon.rotate((0, 0, 0), (0, 0, 1), -18), "test_coupon_10-10")
