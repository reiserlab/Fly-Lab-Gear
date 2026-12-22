"""Section diagram of the lamp with the focusing-lens tube (to scale; housing size is an estimate)."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import optostim_snoot as S
import optostim_focus_tube as F

HOUS_L = 36.0
fig, ax = plt.subplots(figsize=(13, 6), dpi=160)
R = S.HOUSING_OD / 2
x0 = -HOUS_L
off = -F.Z_STOP            # model z -> drawing x (housing front face at x = 0)

def sym(pts, **kw):
    for sgn in (1, -1):
        ax.add_patch(Polygon([(x, sgn * y) for x, y in pts], closed=True, **kw))

ax.add_patch(Rectangle((x0 - 20, -5.15), 23, 10.3, fc="#c9a227", ec="k", zorder=3))
ax.add_patch(Rectangle((x0 - 11, -7.5), 5, 15, fc="#d8b83a", ec="k", zorder=4))
sym([(x0, R), (0, R), (0, R - 2.2), (x0 + 5, R - 2.2), (x0 + 5, 5.2), (x0, 5.2)], fc="#b9bec4", ec="k", zorder=2)
ax.add_patch(Rectangle((x0 + 5, -10), 1.6, 20, fc="#e8e8e8", ec="k", zorder=3))
ax.add_patch(Rectangle((x0 + 6.6, -1.7), 2.0, 3.4, fc="#d22", ec="k", zorder=4))
ax.add_patch(Polygon([(x0 + 7.5, -4), (x0 + 7.5, 4), (-1, 10), (-1, -10)], closed=True, fc="#cfe8ff", ec="#27a", alpha=.8, zorder=3))
ro = max(F.rb, F.rp) + F.WALL
sym([(off, F.rb), (F.Z_STOP + off, F.rb), (F.Z_RIB0 + off, F.ra), (F.Z_RIB1 + off, F.ra), (F.Z_POCKET + off, F.rp),
     (F.Z_TOP + off, F.rp), (F.Z_TOP + off, ro), (off, ro)], fc="#111", ec="k", zorder=5)
# lens
r = np.linspace(-F.LENS_D / 2, F.LENS_D / 2, 60)
xs = F.Z_VERTEX + off + F.LENS_R_CURV - np.sqrt(F.LENS_R_CURV ** 2 - r ** 2)
ax.add_patch(Polygon(list(zip(xs, r)) + [(F.Z_FLAT + off, F.LENS_D / 2), (F.Z_FLAT + off, -F.LENS_D / 2)],
                     closed=True, fc="#9fd0ff", ec="#136", zorder=6))
# ring
sym([(F.Z_FLAT + off, F.rp - F.RING_T), (F.Z_FLAT + off + F.RING_H, F.rp - F.RING_T),
     (F.Z_FLAT + off + F.RING_H, F.rp), (F.Z_FLAT + off, F.rp)], fc="#e07b00", ec="k", zorder=7)
# beam
xl = F.Z_FLAT + off; xf = xl + F.LENS_BFL; w = 2.5
ax.add_patch(Polygon([(0, 10), (xl, 10), (xf, w), (xf + 25, w + 25 * (10 - w) / F.LENS_BFL * 1.0),
                      (xf + 25, -w - 25 * (10 - w) / F.LENS_BFL), (xf, -w), (xl, -10), (0, -10)],
                     closed=True, fc="#ff3030", ec="none", alpha=.35, zorder=1))
ax.plot([xf, xf], [-22, 22], color="#888", lw=.8, ls="--")
ax.add_patch(Circle((xf, 0), 1.25, fc="k", zorder=8))

def lab(txt, xy, xt):
    ax.annotate(txt, xy, xt, fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", lw=.7), zorder=9)
lab("aluminium lamp housing\n(existing; Ø25.4 × 36 assumed)", (x0 + 14, R), (x0 + 8, 30))
lab("Carclo 10193 lens\n(existing)", (-10, -6), (-22, -30))
lab("NEW: printed focus tube\nsprung collar on the housing", (4, ro), (2, 32))
lab("plano-convex lens\nØ25.4, f = 35 mm\ncurved side to the lamp", (xl - 3, -8), (xl + 2, -43))
lab("NEW: split lens ring", (xl + 1.5, F.rp - 0.8), (xl + 24, 26))
lab("fly at the focus\nspot about 5 mm", (xf, 1.5), (xf + 14, 20))
for a, b, y, t in ((F.Z_TOP + off, xf, -17, "%.0f mm" % F.FOCUS_FROM_TUBE_END), (0, xf, -24, "%.0f mm from housing face" % F.FOCUS_FROM_HOUSING)):
    ax.annotate("", (a, y), (b, y), arrowprops=dict(arrowstyle="<->", lw=.8)); ax.text((a + b) / 2, y - 3, t, ha="center", fontsize=8.5)
ax.plot([x0, x0 + 20], [-36, -36], "k", lw=2); ax.text(x0 + 10, -39.5, "20 mm", ha="center", fontsize=8)
ax.set_xlim(x0 - 28, xf + 40); ax.set_ylim(-50, 40); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Optostimulation lamp with focusing-lens tube — section along the beam axis (to scale)", fontsize=11)
fig.tight_layout(); fig.savefig("focus_tube_assembly.png")
