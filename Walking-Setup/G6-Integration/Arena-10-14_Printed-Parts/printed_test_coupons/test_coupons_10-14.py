#!/usr/bin/env python3
"""Small test prints cut from the full 10-14 printed parts, to check the fits
before printing the full-size parts. Each coupon is the real geometry, cut down.

Run:  python3 test_coupons_10-14.py     (needs cadquery)
Then python3 make_plate_3mf.py arranges them on one plate (test_coupons_plate.3mf).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "holder", os.path.join(HERE, "..", "printed_sensor_holder", "printed_sensor_holder_10-14.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)
top = h.top


def sector(a0, a1, r=140.0):
    pts = [(0, 0)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
                      for a in (a0, (a0 + a1) / 2, a1)]
    return cq.Workplane("XY").polyline(pts).close().extrude(60).translate((0, 0, -30))


def save(name, part, flip_z=None):
    if flip_z is not None:                       # ring pieces print plate-down
        part = part.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, flip_z))
    bb = part.val().BoundingBox()
    part = part.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    vol = sum(s.Volume() for s in part.solids().vals()) / 1000
    print(f"{name}: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, {vol:.1f} cm3")
    cq.exporters.export(part, os.path.join(HERE, name + ".stl"), tolerance=0.01,
                        angularTolerance=0.1)


if __name__ == "__main__":
    pitch = 360.0 / top.N_SLOTS
    ring, sp, wd, fw = top.build(), h.spider(), h.wand(), h.fiber_wand()
    # top ring over P5 + P6: two full panels and the seam between them
    save("coupon_ring_2panels", ring.intersect(sector(90 - pitch, 90 + pitch)), top.PLATE_T)
    # hub with short arm stubs, and a post stub with two pin holes from each wand
    save("coupon_hub", sp.intersect(cq.Workplane("XY").circle(15).extrude(60)
                                    .translate((0, 0, -10))))
    y0, y1 = h.HOLE0_Y - 8, h.HOLE0_Y + h.HOLE_STEP + 8
    save("coupon_post_sensor_wand", wd.intersect(h.cbox(-20, 20, y0, y1, -1, 30)))
    save("coupon_post_fiber_wand", fw.intersect(h.cbox(-20, 20, y0, y1, -1, 30)))
    # one board position of the sensor plate (with its two clamp screws), and the cosine-corrector clamp
    save("coupon_board_seat", wd.intersect(h.cbox(-60, 60, -40, h.NECK_Y0, -1, 30)))
    save("coupon_cc_clamp", fw.intersect(h.cbox(-20, 20, -40, h.CLAMP_TOP + 6, -1, 30)))
