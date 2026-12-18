#!/usr/bin/env python3
"""Sections through the ring: through a corner finger, and at the middle of a panel."""
import importlib.util
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(HERE, "sensor_bar_10_10.py"))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
top = b.top


def section(wp, y):
    v, f = wp.val().tessellate(0.02, 0.1)
    m = trimesh.Trimesh(np.array([[p.x, p.y, p.z] for p in v]), np.array(f))
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    return [] if s is None else [np.array(d)[:, [0, 2]] for d in s.discrete]


U_F = top.SEAM_U - 2.6
fig, axes = plt.subplots(1, 2, figsize=(13, 7.4), dpi=160)
ring, panel, bar = top.build([0.0]), top.panel_top(), b.bar()
for ax, y, title in ((axes[0], U_F, "through a corner finger and a back ramp (2.6 mm from the seam)"),
                     (axes[1], 0.0, "through the middle of the panel (snap leg of the cross-member)")):
    for wp, fc, ec, z in ((panel, "#2f6b3a", "k", 1), (ring, "#f0a030", "k", 2), (bar, "#7fc79a", "k", 3)):
        if wp is bar and y != 0.0:
            continue
        for poly in section(wp, y):
            ax.fill(poly[:, 0], poly[:, 1], fc=fc, ec=ec, lw=0.6, zorder=z, alpha=0.95)
    ax.set_xlim(62.0, 82.0); ax.set_ylim(-17.0, 8.5); ax.set_aspect("equal")
    ax.set_title(title, fontsize=9.5); ax.set_xlabel("distance from the arena axis (mm)")
    ax.axhline(0, color="#888", lw=0.5, ls=":")
kw = dict(fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.6), zorder=9)
a = axes[0]
f1 = top.A_LED - top.LAND_CLEAR
a.annotate(f"relief: {top.ROOT_CLEAR} mm clear,\nlets the finger flex", (top.A_LED - 1.6, -2), (62.3, 5.5), **kw)
a.annotate(f"land: {top.LAND_CLEAR} mm clear of the LEDs", (f1 - 0.4, -7.2), (62.3, -3.0), ha="left", **kw)
a.annotate(f"slanted tip: catches a panel\nleaning up to {top.FUNNEL + top.LAND_CLEAR:.0f} mm inward",
           (f1 - 1.6, -12), (62.3, -16.3), **kw)
a.annotate("board (LEDs on the left)", (top.A_FRONT + 0.8, -11), (72.5, -15.5), **kw)
a.annotate(f"back ramp: {top.REC_CLEAR} mm clear at the\nentry, {top.RAMP_CLEAR} mm when seated", (top.A_REC + 1.6, -4.5), (72.5, -11.5), **kw)
a.annotate("plate rests on the board edge", (top.A_FRONT + 0.8, 0.1), (71.0, 6.5), **kw)
a.set_ylabel("height above the panel top edge (mm)")
a2 = axes[1]
a2.annotate("cross-member", (70, 4.5), (62.3, 7.6), **kw)
a2.annotate("snap leg: 45° bump\nclicks under the wall", (b.X_OUT - 0.3, b.Z_BARB - b.BARB), (72.5, -14.5), **kw)
a2.annotate("no ring feature in front of\nthe panel away from the corners", (top.A_LED - 0.3, -4), (62.3, -9), **kw)
a2.annotate("parts on the board back", (top.A_BACK + 0.8, -6), (72.5, -9.5), **kw)
fig.suptitle("G6 10-10 printed top ring, version 3 — sections at one panel (to scale)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "section.png"))
