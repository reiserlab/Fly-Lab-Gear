"""Printed snoot for the optostimulation lamp (LEDSupply Dynamic housing + Carclo 10193).

A matte-black cone that pushes onto the front of the aluminium lamp housing and
ends in a small exit hole.  It trims the dim skirt around the lens's narrow beam
and keeps stray red light off the panels and the camera.  It adds no intensity.

Print collar-down (wide end on the bed), no supports, black filament.

MEASURE FIRST: HOUSING_OD is an estimate from a photo, not a measured value.
Put calipers on the smooth front sleeve of the housing and set it here.
"""
import math
import cadquery as cq

HOUSING_OD = 25.4    # mm  front sleeve of the lamp housing -- ESTIMATE, measure it
GRIP_L = 12.0        # mm  length of collar on the housing
GRIP_INTERFERENCE = 0.2   # collar bore is this much under HOUSING_OD; slits let it spring
N_SLITS = 6
SLIT_W = 1.0
SLIT_L = 10.0
WALL = 1.6
LENS_CLEAR_D = 20.0  # clear opening just in front of the lens
SNOOT_L = 40.0       # mm  from the housing front face to the exit hole
EXIT_D = 8.0         # mm  exit hole
LEAD_IN = 0.6        # chamfer at the collar mouth


def snoot(length=SNOOT_L, exit_d=EXIT_D):
    rb = (HOUSING_OD - GRIP_INTERFERENCE) / 2      # collar bore radius
    rl = LENS_CLEAR_D / 2
    re = exit_d / 2
    step = rb - rl                                  # 45 deg stop the housing butts against
    z1 = GRIP_L
    z2 = GRIP_L + step
    z3 = GRIP_L + length
    inner = [(rb + LEAD_IN, 0), (rb, LEAD_IN), (rb, z1), (rl, z2), (re, z3)]
    outer = [(re + WALL, z3), (rl + WALL, z2), (rb + WALL, z1), (rb + WALL, 0)]
    body = cq.Workplane("XZ").polyline(inner + outer).close().revolve(360, (0, 0, 0), (0, 1, 0))
    for i in range(N_SLITS):
        cut = (cq.Workplane("XY").box(rb + WALL + 2, SLIT_W, SLIT_L, centered=(False, True, False))
               .rotate((0, 0, 0), (0, 0, 1), 360 / N_SLITS * i))
        body = body.cut(cut)
    return body


if __name__ == "__main__":
    for name, L, d in (("optostim_snoot_40mm_d8", 40.0, 8.0), ("optostim_snoot_25mm_d10", 25.0, 10.0)):
        s = snoot(L, d)
        bb = s.val().BoundingBox()
        print(name, "solids", len(s.solids().vals()), "vol %.1f cm3" % (s.val().Volume() / 1000),
              "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen))
        cq.exporters.export(s, name + ".stl", tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(s, name + ".step")
