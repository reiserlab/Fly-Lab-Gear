#!/usr/bin/env python3
"""Minimal 3D-printed top ring for the G6 10-14 arena (10 columns on a 14-slot ring).

The ring drops onto the top edge of the top row of panels and ties the ten
columns together. Per panel it has:
  - a pocket around each of the two female receptacles (SMH-105-02) on the back
    of the panel: a back wall behind them and a rib beside each outer end,
  - a shallow front lip against the LED-free margin of the board, and
  - a short clip at each panel seam that reaches over the front of the panels
    (it covers the corner LED of the top row; set CLIP_DEPTH = 0 to drop it).

Geometry sources (all in mm):
  arena_10-14.kicad_pcb     pin line of the panel sockets: apothem 101.38,
                            14 slots, P1..P10 populated (01_place_panels.py)
  panel STEP (v0.3.1/v0.5.2) board 45 x 45 x 1.6, receptacles 13.2 wide at
                            +/-15.4 from the panel center, flush with the top
                            edge, 2.29 proud of the back; LEDs 0.5 tall,
                            starting 0.595 below the top edge

Run:  python3 printed_top_10-14.py          (needs cadquery)
Writes printed_top_10-14.step / .stl (STL is flipped: print it as exported,
plate on the bed, no supports).
"""
import math

import cadquery as cq

# ---- arena -----------------------------------------------------------------
N_SLOTS = 14
PIN_APOTHEM = 101.38          # panel pin line to arena center
SLOT_ANGLES = [-154.285714 - k * 360.0 / N_SLOTS for k in range(10)]  # P1..P10, top view

# ---- panel (top edge, seen from above) --------------------------------------
PIN_TO_BACK = 1.355           # pin axis behind the board's back face
BOARD_T = 1.6
BOARD_W = 45.0
LED_H = 0.5
LED_MARGIN = 0.595            # LED-free strip below the top edge
REC_CENTER = 15.4             # receptacle center from panel center
REC_W = 13.2
REC_H = 2.292                 # proud of the board back
BACK_PARTS_H = 1.635          # tallest other part near the top edge

# ---- top ring (tune these) --------------------------------------------------
PLATE_T = 2.4                 # plate on top of the panels
CLEAR = 0.3                   # clearance to the panel, each face
RIB_CLEAR = 0.4               # clearance beside each receptacle end (measured gap ~2 mm)
WALL_T = 2.0                  # back wall thickness
WALL_DEPTH = 6.0              # how far the back wall / ribs reach down
LIP_T = 1.6                   # seam clip thickness (front lip is this + LED_H)
LIP_DEPTH = 0.5               # front lip depth (must stay < LED_MARGIN)
CLIP_HALF_W = 1.8             # seam clip, width on each panel
CLIP_DEPTH = 2.2              # seam clip depth; 0 = no clip
END_RIB_W = 2.0               # rib beside the free end of P1 and P10

A_BACK = PIN_APOTHEM - PIN_TO_BACK        # board back face
A_FRONT = A_BACK - BOARD_T                # board front face
A_LED = A_FRONT - LED_H                   # top of the LEDs
A_REC = A_BACK + REC_H                    # back of the receptacles
A_WALL = A_REC + CLEAR                    # inner face of the back wall
A_OUT = A_WALL + WALL_T                   # outside of the ring
A_LIP = A_FRONT - CLEAR                   # panel side of the front lip
A_CLIP = A_LED - CLEAR                    # panel side of the seam clip
A_IN = A_CLIP - LIP_T                     # inside of the ring
REC_END = REC_CENTER + REC_W / 2          # outer end of a receptacle (22.0)
TAN = math.tan(math.pi / N_SLOTS)


def box(u0, u1, r0, r1, z0, z1):
    """Box in the slot frame: x = radial (outward), y = tangential (CCW), z = up.
    z = 0 is the top edge of the panels."""
    return (cq.Workplane("XY").box(r1 - r0, u1 - u0, z1 - z0, centered=False)
            .translate((r0, u0, z0)))


def wedge(z0, z1):
    """One slot's 1/14 sector, as a prism."""
    r = A_OUT + 20
    return (cq.Workplane("XY").polyline([(0, 0), (r, -r * TAN), (r, r * TAN)]).close()
            .extrude(z1 - z0).translate((0, 0, z0)))


def slot_body():
    """The ring segment over one panel, in the slot frame."""
    big = 40
    s = box(-big, big, A_IN, A_OUT, 0, PLATE_T)                      # plate
    s = s.union(box(-big, big, A_WALL, A_OUT, -WALL_DEPTH, 0))       # back wall
    s = s.union(box(-big, big, A_IN, A_LIP, -LIP_DEPTH, 0))           # front lip
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * (REC_END + RIB_CLEAR), sgn * big))
        s = s.union(box(lo, hi, A_BACK + CLEAR, A_WALL, -WALL_DEPTH, 0))  # seam rib
        if CLIP_DEPTH > 0:
            edge = A_CLIP * TAN
            lo, hi = sorted((sgn * (edge - CLIP_HALF_W), sgn * big))
            s = s.union(box(lo, hi, A_IN, A_CLIP, -CLIP_DEPTH, 0))   # seam clip
    return s.intersect(wedge(-WALL_DEPTH - 1, PLATE_T + 1))


def end_cap(sgn):
    """Plate extension + rib past the free end of the first / last panel."""
    u0 = REC_END + RIB_CLEAR
    u1 = u0 + END_RIB_W
    lo, hi = sorted((sgn * u0, sgn * u1))
    rib = box(lo, hi, A_BACK + CLEAR, A_OUT, -WALL_DEPTH, PLATE_T)
    lo, hi = sorted((sgn * (A_IN * TAN - 1), sgn * u1))
    return rib.union(box(lo, hi, A_IN, A_OUT, 0, PLATE_T))


def panel_top(depth=12.0):
    """Stand-in for the top of one panel (board, receptacles, LED field,
    other back-side parts), slot frame. Used for the fit check and the preview."""
    h = BOARD_W / 2
    p = box(-h, h, A_FRONT, A_BACK, -depth, 0)
    p = p.union(box(-h + LED_MARGIN, h - LED_MARGIN, A_LED, A_FRONT, -depth, -LED_MARGIN))
    for sgn in (-1, 1):
        lo, hi = sorted((sgn * (REC_CENTER - REC_W / 2), sgn * REC_END))
        p = p.union(box(lo, hi, A_BACK, A_REC, -11.94, 0))
    p = p.union(box(-8.0, 8.0, A_BACK, A_BACK + BACK_PARTS_H, -depth, -0.9))
    return p


def place(solid, angle):
    return solid.rotate((0, 0, 0), (0, 0, 1), angle)


def build():
    seg = slot_body()
    ring = None
    for a in SLOT_ANGLES:
        part = place(seg, a)
        ring = part if ring is None else ring.union(part)
    ring = ring.union(place(end_cap(+1), SLOT_ANGLES[0]))    # P1: free side is CCW
    ring = ring.union(place(end_cap(-1), SLOT_ANGLES[-1]))   # P10: free side is CW
    return ring.clean()


def panels():
    p = panel_top()
    out = None
    for a in SLOT_ANGLES:
        q = place(p, a)
        out = q if out is None else out.union(q)
    return out


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    ring = build()
    solid = ring.val()
    bb = solid.BoundingBox()
    print(f"apothems: LED {A_LED:.3f}  front {A_FRONT:.3f}  back {A_BACK:.3f}  "
          f"receptacle {A_REC:.3f}  ring {A_IN:.3f}..{A_OUT:.3f}")
    print(f"solids {len(ring.solids().vals())}  volume {solid.Volume() / 1000:.1f} cm3  "
          f"size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    clash = ring.intersect(panels())
    vol = sum(s.Volume() for s in clash.solids().vals())
    print(f"interference with the ten panel tops: {vol:.4f} mm3")
    cq.exporters.export(ring, os.path.join(here, "printed_top_10-14.step"))
    flipped = ring.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, PLATE_T))
    cq.exporters.export(flipped, os.path.join(here, "printed_top_10-14.stl"),
                        tolerance=0.01, angularTolerance=0.1)
