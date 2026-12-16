#!/usr/bin/env python3
"""Section through the ring at the middle of one panel (through the spring pad and a snap leg)."""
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


fig, axes = plt.subplots(1, 2, figsize=(13, 6.4), dpi=160)
ring, panel, bar = top.build([0.0]), top.panel_top(), b.bar()
for ax, y, title in ((axes[0], top.REC_CENTER, "through a receptacle and its spring pad"),
                     (axes[1], 0.0, "through the middle of the panel (blade root, snap leg of the cross-member)")):
    for wp, fc, ec, z in ((panel, "#2f6b3a", "k", 1), (ring, "#f0a030", "k", 2), (bar, "#7fc79a", "k", 3)):
        if wp is bar and y != 0.0:
            continue
        for poly in section(wp, y):
            ax.fill(poly[:, 0], poly[:, 1], fc=fc, ec=ec, lw=0.6, zorder=z, alpha=0.95)
    ax.set_xlim(64.0, 82.0); ax.set_ylim(-14.5, 8.5); ax.set_aspect("equal")
    ax.set_title(title, fontsize=9.5); ax.set_xlabel("distance from the arena axis (mm)")
    ax.axhline(0, color="#888", lw=0.5, ls=":")
kw = dict(fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.6), zorder=9)
a = axes[0]
a.annotate(f"spring pad on the back of the\nreceptacle housing (drawn at rest,\n{top.PRELOAD} mm into it = the setback)", (top.A_REC - top.PRELOAD + 0.2, -2.8), (73.6, -12.6), **kw)
a.annotate("front lip, 0.5 mm clear", (top.A_LIP - 0.5, -0.3), (64.3, 5.5), **kw)
a.annotate("board (LEDs on the left)", (top.A_FRONT + 0.8, -9), (64.3, -13.5), **kw)
a.annotate("receptacle", (top.A_BACK + 1.1, -7.5), (64.3, -11.5), **kw)
a.annotate("0.4 mm relief above it", (top.A_BACK + 1.0, 0.2), (64.3, 7.3), **kw)
a.annotate("spring blade", (top.B0 + 0.45, 1.2), (75.5, 6.5), **kw)
a.annotate("outside wall:\nstiffener and\nblade stop", (top.A_WALL + 1, -3), (78.3, 1.0), **kw)
a.set_ylabel("height above the panel top edge (mm)")
a2 = axes[1]
a2.annotate("cross-member", (70, 4.5), (64.3, 7.6), **kw)
a2.annotate("snap leg: 45° bump\nclicks under the wall", (b.X_OUT - 0.3, b.Z_BARB - b.BARB), (72.5, -13.3), **kw)
a2.annotate("blade root", (top.B0 + 0.45, -2.5), (64.3, -5), **kw)
a2.annotate("parts on the board back", (top.A_BACK + 0.8, -6), (64.3, -9), **kw)
fig.suptitle("G6 10-10 printed top ring — sections at one panel (to scale)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "section.png"))
