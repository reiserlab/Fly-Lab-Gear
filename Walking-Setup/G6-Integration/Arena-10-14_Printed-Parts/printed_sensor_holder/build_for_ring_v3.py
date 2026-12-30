#!/usr/bin/env python3
"""Spider and ring mount cut for the version 3 top ring (../printed_top_v3), plain or flanged.

Runs printed_sensor_holder_10-14.py with G6_TOP_RING=v3 and writes sensor_spider_10-14_v3 and
ring_mount_10-14_v3 (.step, .stl, print orientation). The carriage and the wands are unchanged.

Run:  python3 build_for_ring_v3.py     (needs cadquery)
"""
import importlib.util
import os

import cadquery as cq

os.environ["G6_TOP_RING"] = "v3"
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("holder", os.path.join(HERE, "printed_sensor_holder_10-14.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)
top, vol = h.top, h.vol

sp, rm, car = h.spider(), h.ring_mount(), h.carriage()
wd, fw = h.wand(), h.fiber_wand()
panels = top.panels()
rings = {"plain ring": top.build(), "flanged ring": top.build(flanges=True)}
P8 = top.SLOT_ANGLES[7] - top.SLOT_ANGLES[8]                       # one panel over from P9
for name, part in (("spider", sp), ("ring mount", rm)):
    bb = part.val().BoundingBox()
    print(f"{name}: solids {len(part.solids().vals())}  {vol(part) / 1000:.1f} cm3  "
          f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
print(f"spider vs panels {vol(sp.intersect(panels)):.4f} mm3")
for rn, ring in rings.items():
    print(f"{rn}: spider {vol(sp.intersect(ring)):.4f} mm3")
    for dx, dy in ((0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)):      # must collide: the spider is located
        print(f"   spider shifted ({dx:+.1f}, {dy:+.1f}): {vol(sp.translate((dx, dy, 0)).intersect(ring)):.3f} mm3")
    for d in (h.INDEX_D[0], h.INDEX_D[-1]):
        x = top.A_LED - d
        ws = h.wand_in_arena(wd, 0, 0.0, x=x)
        wf = h.wand_in_arena(fw, 0, 0.0, h.FIBER_POST_Z, flip=True, x=x)
        print(f"   carriage {d} mm from the LEDs: vs ring {vol(h.carriage_in_arena(d).intersect(ring)):.4f}, "
              f"sensor wand vs ring {vol(ws.intersect(ring)):.4f}, fiber wand vs ring {vol(wf.intersect(ring)):.4f}, "
              f"wands vs panels {vol(ws.intersect(panels)) + vol(wf.intersect(panels)):.4f} mm3")
    for label, ang in (("P9", 0.0), ("P8", P8)):
        m = rm.rotate((0, 0, 0), (0, 0, 1), ang)
        print(f"   ring mount on {label}: vs ring {vol(m.intersect(ring)):.4f}, vs panels {vol(m.intersect(panels)):.4f} mm3")
m8 = rm.rotate((0, 0, 0), (0, 0, 1), P8)
ring = rings["plain ring"]
for dy in (-0.5, 0.5):
    print(f"ring mount shifted {dy:+.1f} mm along the ring: {vol(rm.translate((0, dy, 0)).intersect(ring)):.3f} mm3")
print(f"ring mount lifted 0.5 mm at the leg: {vol(rm.translate((0, 0, 0.5)).intersect(ring)):.3f} mm3 (the hook must catch)")
ws = h.wand_in_arena(wd, 0, 0.0, x=top.A_LED - h.RM_D)
wf = h.wand_in_arena(fw, 0, 0.0, h.FIBER_POST_Z, flip=True, x=top.A_LED - h.RM_D)
print(f"ring mount vs sensor wand {vol(rm.intersect(ws)):.4f}, fiber wand {vol(rm.intersect(wf)):.4f}; "
      f"wands vs ring {vol(ws.intersect(ring)) + vol(wf.intersect(ring)):.4f} mm3")

kw = dict(tolerance=0.01, angularTolerance=0.1)
cq.exporters.export(sp, os.path.join(HERE, "sensor_spider_10-14_v3.step"))
cq.exporters.export(sp.translate((0, 0, -h.Z_BOTTOM)), os.path.join(HERE, "sensor_spider_10-14_v3.stl"), **kw)
cq.exporters.export(rm, os.path.join(HERE, "ring_mount_10-14_v3.step"))
cq.exporters.export(rm.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, h.RM_HALF)),
                    os.path.join(HERE, "ring_mount_10-14_v3.stl"), **kw)
