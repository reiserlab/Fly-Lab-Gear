#!/usr/bin/env python3
"""Draw the tie post (outline, to scale) and the flanged plate with four posts inside the ring."""
import importlib.util
import os
import re
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import PolyCollection

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tp", os.path.join(HERE, "tie_post_10_14.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)

fig, (b, a) = plt.subplots(1, 2, figsize=(15, 6.2), dpi=140, gridspec_kw=dict(width_ratios=[1.75, 1]))
m = trimesh.load(os.path.join(HERE, "tie_post_10-14.stl"))
s = m.section(plane_origin=[0, 0, tp.T / 2], plane_normal=[0, 0, 1])
loops = [np.array(d) for d in s.discrete]
area = [abs(np.dot(l[:, 0], np.roll(l[:, 1], 1)) - np.dot(l[:, 1], np.roll(l[:, 0], 1))) / 2 for l in loops]
shift = tp.BOARD_T + tp.LOCK_GAP + tp.BARB_L                 # STL y = v + shift
for l, ar in sorted(zip(loops, area), key=lambda t: -t[1]):
    b.fill(l[:, 1] - shift, l[:, 0], fc="#2b6cb0" if ar == max(area) else "white", ec="k", lw=0.5)
b.axvspan(-tp.BOARD_T, 0, color="#3a7d44", alpha=0.45)
f1 = tp.FLANGE_TOP - tp.NOMINAL_STRETCH
b.axvspan(f1 - (tp.top.FLANGE_T - tp.top.SEAT_DEPTH), f1, color="#f0a030", alpha=0.45)
kw = dict(fontsize=8.5, arrowprops=dict(arrowstyle="-", lw=0.6))
b.annotate("arena board", (-0.8, -9), (-7, -21), **kw)
b.annotate("split pin snaps through\nthe 6.5 mm board hole", (-4.5, 2.8), (-7, 17), **kw)
b.annotate("legs stand\non the board", (7, 5.5), (16, 17), **kw)
b.annotate(f"zigzag spring, {tp.SPRING_K:.2f} N/mm", (34, -2), (22, -21), **kw)
b.annotate(f"T-head stops against the\nframe after {tp.TRAVEL:.0f} mm", (53, 6.5), (40, 17), **kw)
b.annotate(f"flange, drawn where it sits with\nthe spring stretched {tp.NOMINAL_STRETCH} mm", (f1 - 2, -6), (66, -21), **kw)
b.annotate("barbs hook over the flange;\npinch the prongs to release", (f1 + 1.5, 3.2), (78, 17), **kw)
b.set_aspect("equal"); b.set_xlim(-9, 108); b.set_ylim(-25, 23)
b.set_xlabel("height above the arena board's top face (mm)")
b.set_title(f"tie post, flat, {tp.T} mm thick (to scale)", fontsize=10)

x = zipfile.ZipFile(os.path.join(HERE, "plate_ring_10-14_v3_flanged.3mf")).read("3D/3dmodel.model").decode()
for i, o in enumerate(re.findall(r"<object.*?</object>", x, flags=re.S)):
    V = np.array([[float(p), float(q)] for p, q in re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)"', o)])
    F = np.array([[int(p), int(q), int(r)] for p, q, r in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', o)])
    a.add_collection(PolyCollection(V[F], facecolors="#e0a040" if i == 0 else "#2b6cb0", edgecolors="none"))
a.plot([0, 256, 256, 0, 0], [0, 0, 256, 256, 0], "k-", lw=0.8)
a.set_aspect("equal"); a.set_xlim(-5, 261); a.set_ylim(-5, 261)
a.set_title("plate_ring_10-14_v3_flanged.3mf on a 256 mm bed", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "tie_post.png"))
