#!/usr/bin/env python3
"""Cross-member for the light-sensor holder on the G6 10-10 arena.

A two-rail bar that spans the printed 10-10 top ring across a diameter (panel centre to
panel centre). The existing panel carriage ("turret") from the 10-14 set sits on the rails
and carries the existing sensor wand or fiber wand, so nothing else needs reprinting.

  - Hard centre stop: the slot runs from the arena axis to one end only, so the wand post
    stops against the round slot end exactly on the axis. A notch on each side marks it.
  - Index grooves at the axis and 15 / 25 / 35 / 45 / 55 mm from the LED face of the panel
    at the slotted end. Turn the bar end for end to reach the opposite panel.
  - A snap leg at each end clicks under the ring's outside wall and holds the bar down
    (no weight needed). The legs sit between the ring's guide ribs, which centre the bar
    on the panel. Lift a leg's tab outward to release.
  - The ring has guide ribs at every panel, so the bar fits across any of the five
    diameters.

Run:  python3 sensor_bar_10_10.py       (needs cadquery; reads ../Arena-10-14_Printed-Parts)
Writes sensor_bar_10-10 (.step, .stl). The STL is upside down: print as exported, rail
tops on the bed, legs up, no supports.
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


top = _load("top1010", os.path.join(HERE, "printed_top_10_10.py"))
h14 = _load("holder1014", os.path.join(HERE, "..", "Arena-10-14_Printed-Parts",
                                       "printed_sensor_holder", "printed_sensor_holder_10-14.py"))

CLEAR = 0.3
BAR_W = h14.BAR_W             # 22: two rails and the slot, as on the 10-14 spider
SLOT_W = h14.SLOT_W
Z_TOP = h14.Z_TOP             # rail tops (same as the 10-14 set, so the height table holds)
Z_BOTTOM = h14.Z_BOTTOM
SLOT_END_WALL = 4.0
INDEX_D = (15, 25, 35, 45, 55)        # stops, post axis to the LED face (plus the arena axis)
INDEX_DEPTH = h14.INDEX_DEPTH
CENTER_STOP_R = h14.POST_D / 2 + 0.1   # round slot end on the arena axis: the hard centre stop

LEG_W = 7.0
LEG_T = 1.0
BARB = 0.9                    # 45 deg bump on the leg; 0.6 of it reaches under the wall
LEG_TAB = 3.0                 # leg continues below the barb, as a finger tab
ROOT_FILLET = 1.5

assert abs(top.PLATE_T - h14.top.PLATE_T) < 1e-9
X_OUT = top.A_OUT + CLEAR             # leg inner face
X_IN = top.A_IN - CLEAR               # shoulder inside the ring
Z_BARB = -top.WALL_DEPTH + 0.9        # top of the barb (0.2 under the wall's chamfer)
Z_LEG = Z_BARB - 2 * BARB - LEG_TAB
ENGAGE = BARB - CLEAR
_L = top.PLATE_T - (Z_BARB - BARB)
LEG_K = 3 * top.E_MOD * LEG_W * LEG_T ** 3 / 12 / _L ** 3
LEG_STRAIN = 1.5 * LEG_T * ENGAGE / _L ** 2


def cbox(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def bar():
    """Arena frame: along x (panel at 0 deg to the panel at 180 deg), z = 0 at the panel top."""
    x_end = X_OUT + LEG_T
    s = cbox(-x_end, x_end, -BAR_W / 2, BAR_W / 2, top.PLATE_T, Z_TOP)          # over the ring
    s = s.union(cbox(-X_IN, X_IN, -BAR_W / 2, BAR_W / 2, Z_BOTTOM, top.PLATE_T))
    xs = X_IN - SLOT_END_WALL
    # the slot runs from the arena axis to one end only: the wand post stops against the
    # round slot end exactly on the axis (a hard stop), and the other half of the bar is solid
    s = s.cut(cbox(0, xs, -SLOT_W / 2, SLOT_W / 2, Z_BOTTOM - 1, Z_TOP + 1))
    s = s.cut(cq.Workplane("XY").circle(CENTER_STOP_R).extrude(Z_TOP - Z_BOTTOM + 2)
              .translate((0, 0, Z_BOTTOM - 1)))
    for x in [0.0] + [top.A_LED - d for d in INDEX_D]:
        s = s.cut(h14.index_key(INDEX_DEPTH).translate((x, 0, Z_TOP)))
    for sy in (-1, 1):                                   # centre mark on both side faces
        s = s.cut(cq.Workplane("XY").polyline([(-1.5, sy * (BAR_W / 2 + 0.01)), (1.5, sy * (BAR_W / 2 + 0.01)),
                                               (0, sy * (BAR_W / 2 - 1.5))]).close()
                  .extrude(Z_TOP - top.PLATE_T + 1).translate((0, 0, top.PLATE_T)))
    for sg in (-1, 1):
        leg = cbox(X_OUT, x_end, -LEG_W / 2, LEG_W / 2, Z_LEG, top.PLATE_T + 0.01)
        barb = (cq.Workplane("XZ").polyline([(X_OUT + 0.01, Z_BARB), (X_OUT - BARB, Z_BARB - BARB),
                                             (X_OUT + 0.01, Z_BARB - 2 * BARB)]).close()
                .extrude(LEG_W / 2, both=True))
        f = ROOT_FILLET                                  # gusset where the leg meets the bar
        gus = (cq.Workplane("XZ").polyline([(x_end - 0.01, top.PLATE_T + 0.01), (x_end + f, top.PLATE_T + 0.01),
                                            (x_end - 0.01, top.PLATE_T - f)]).close()
               .extrude(LEG_W / 2, both=True))
        ext = cbox(x_end - 0.01, x_end + f, -LEG_W / 2, LEG_W / 2, top.PLATE_T, Z_TOP)
        part = leg.union(barb).union(gus).union(ext)
        if sg < 0:
            part = part.mirror("YZ")
        s = s.union(part)
    return s.clean()


def vol(wp):
    return sum(v.Volume() for v in wp.solids().vals())


if __name__ == "__main__":
    b, ring, pn = bar(), top.build(), top.panels()
    bb = b.val().BoundingBox()
    print(f"bar: solids {len(b.solids().vals())}  {vol(b) / 1000:.1f} cm3  "
          f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    print(f"bar vs ring {vol(b.intersect(ring)):.4f} mm3, vs panels {vol(b.intersect(pn)):.4f} mm3")
    up = b.translate((0, 0, 0.5))
    print(f"lifted 0.5 mm: vs ring {vol(up.intersect(ring)):.3f} mm3 (the two barbs catch the wall)")
    for dy in (-0.6, 0.6):
        print(f"shifted {dy:+.1f} mm sideways: vs ring {vol(b.translate((0, dy, 0)).intersect(ring)):.3f} mm3")
    print(f"snap leg: {LEG_K:.1f} N/mm, {LEG_K * ENGAGE:.1f} N to clear the wall, "
          f"strain {100 * LEG_STRAIN:.2f} %")
    car, wd, fw = h14.carriage(), h14.wand(), h14.fiber_wand()
    post = cq.Workplane("XY").circle(h14.POST_D / 2).extrude(40).translate((0, 0, -20))
    print(f"centre stop: post on the axis vs bar {vol(post.intersect(b)):.4f} mm3; pushed 0.3 mm past "
          f"the axis {vol(post.translate((-0.3, 0, 0)).intersect(b)):.3f} mm3 (must collide)")
    for x in [0.0] + [top.A_LED - d for d in (INDEX_D[0], INDEX_D[-1])]:
        cp = car.translate((x, 0, Z_TOP))
        ws = h14.wand_in_arena(wd, 0, 0.0, x=x)
        wf = h14.wand_in_arena(fw, 0, 0.0, h14.FIBER_POST_Z, flip=True, x=x)
        print(f"carriage at x = {x:.1f}: vs bar {vol(cp.intersect(b)):.4f}, vs ring {vol(cp.intersect(ring)):.4f}; "
              f"sensor wand vs bar {vol(ws.intersect(b)):.4f}, vs panels {vol(ws.intersect(pn)):.4f}, "
              f"vs ring {vol(ws.intersect(ring)):.4f}; fiber wand vs bar {vol(wf.intersect(b)):.4f}, "
              f"vs panels {vol(wf.intersect(pn)):.4f} mm3; wand front x = {ws.val().BoundingBox().xmax:.1f} "
              f"(LED face {top.A_LED:.1f})")
    low = h14.wand_in_arena(wd, h14.N_HOLES - 1, 0.0)
    print(f"lowest hole: wand z {low.val().BoundingBox().zmin:.1f}")
    cq.exporters.export(b, os.path.join(HERE, "sensor_bar_10-10.step"))
    cq.exporters.export(b.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP)),
                        os.path.join(HERE, "sensor_bar_10-10.stl"), tolerance=0.01, angularTolerance=0.1)
