"""Section diagram of the lamp with the snoot (to scale; housing size is an estimate)."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import optostim_snoot as S

FLY_DIST = 90.0   # mm lens front to fly -- ASSUMED, not measured
HOUS_L = 36.0     # mm housing length -- estimate from photo
FWHM = 8.2        # deg, Carclo 10193 on XP-E

fig, ax = plt.subplots(figsize=(13, 6.2), dpi=160)
R = S.HOUSING_OD / 2
x0 = -HOUS_L           # housing rear; housing front (lens face) at x = 0

def sym(pts, **kw):
    for sgn in (1, -1):
        ax.add_patch(Polygon([(x, sgn * y) for x, y in pts], closed=True, **kw))

# printed light guide (elbow): OD 15.875, bore 10.16; lamp end on the axis, arm leaves at 45 deg
ro, ri = 15.875 / 2, 10.16 / 2
xe = x0 - 12.0         # elbow end face (nipple + nut span 12 mm)
ax.add_patch(Rectangle((xe - 14, -ro), 14, 2 * ro, fc="#3a3a3a", ec="k"))
c, s = math.cos(math.radians(135)), math.sin(math.radians(135))
bx, by = xe - 14, 0.0
arm = [(bx + ro * s + 0 * c, by - ro * c), (bx - ro * s, by + ro * c),
       (bx - ro * s + 48 * c, by + ro * c + 48 * s), (bx + ro * s + 48 * c, by - ro * c + 48 * s)]
ax.add_patch(Polygon(arm, closed=True, fc="#3a3a3a", ec="k"))
ax.add_patch(Circle((bx, by), ro, fc="#3a3a3a", ec="k"))
# nipple + nut
ax.add_patch(Rectangle((xe - 6, -5.15), x0 - xe + 9, 10.3, fc="#c9a227", ec="k", zorder=3))
ax.add_patch(Rectangle((xe + 1, -7.5), 5, 15, fc="#d8b83a", ec="k", zorder=4))
# housing (section), star, lens
sym([(x0, R), (0, R), (0, R - 2.2), (x0 + 5, R - 2.2), (x0 + 5, 5.2), (x0, 5.2)], fc="#b9bec4", ec="k", zorder=2)
ax.add_patch(Rectangle((x0 + 5, -10), 1.6, 20, fc="#e8e8e8", ec="k", zorder=3))
ax.add_patch(Rectangle((x0 + 6.6, -1.7), 2.0, 3.4, fc="#d22", ec="k", zorder=4))
ax.add_patch(Polygon([(x0 + 7.5, -4), (x0 + 7.5, 4), (-1, 10), (-1, -10)], closed=True, fc="#cfe8ff", ec="#27a", alpha=.8, zorder=3))
# snoot section (same numbers as the model)
rb = (S.HOUSING_OD - S.GRIP_INTERFERENCE) / 2; rl = S.LENS_CLEAR_D / 2; re = S.EXIT_D / 2
z1 = -S.GRIP_L; z2 = (rb - rl); z3 = S.SNOOT_L
sym([(z1, rb), (0, rb), (z2, rl), (z3, re), (z3, re + S.WALL), (z2, rl + S.WALL), (0, rb + S.WALL), (z1, rb + S.WALL)],
    fc="#111", ec="k", zorder=5)
# beams
t = math.tan(math.radians(FWHM / 2))
xf = FLY_DIST
ax.add_patch(Polygon([(0, 10), (xf, 10 + 0 * t + xf * t), (xf, -10 - xf * t), (0, -10)], closed=True, fc="#ff9a9a", ec="none", alpha=.25, zorder=1))
ax.add_patch(Polygon([(z3, re), (xf, re + (xf - z3) * t), (xf, -re - (xf - z3) * t), (z3, -re)], closed=True, fc="#ff3030", ec="none", alpha=.45, zorder=1))
ax.plot([xf, xf], [-30, 30], color="#888", lw=.8, ls="--")
ax.add_patch(Circle((xf, 0), 1.25, fc="k", zorder=6))
w0 = 2 * (10 + xf * t); w1 = 2 * (re + (xf - z3) * t)

def lab(txt, xy, xt, **kw):
    ax.annotate(txt, xy, xt, fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", lw=.7), zorder=9, **kw)
lab("printed light guide\n(existing elbow, 5/8\" tube)", (bx - 18, 22), (bx - 30, -22))
lab("nipple + nut\n(existing)", (xe + 3, 7.5), (xe + 3, 30))
lab("aluminium lamp housing\n(existing; Ø25.4 × 36 assumed)", (x0 + 18, R), (x0 + 18, 38))
lab("LED star", (x0 + 6, -8), (x0 + 2, -30))
lab("Carclo 10193 lens", (-8, -6), (-6, -38))
lab("NEW: printed snoot\ncollar grips housing 12 mm, 6 spring slits\n%.0f mm long, Ø%.0f mm exit" % (S.SNOOT_L, S.EXIT_D), (20, 9.5), (24, 30))
lab("fly\n(%.0f mm from lens, assumed)" % xf, (xf, 1.5), (xf + 4, 36))
ax.text(xf + 3, -w0 / 2 + 1, "no snoot: ~%.0f mm wide\n(core + skirt beyond)" % w0, fontsize=8.5, color="#b55", va="center")
ax.text(xf + 3, 0, "with snoot:\n~%.0f mm" % w1, fontsize=8.5, color="#c00", va="center")
ax.plot([0, 20], [-27, -27], "k", lw=2); ax.text(10, -30.5, "20 mm", ha="center", fontsize=8)
ax.set_xlim(bx - 50, xf + 42); ax.set_ylim(-44, 46); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Optostimulation lamp with printed snoot — section along the beam axis (to scale)", fontsize=11)
fig.tight_layout(); fig.savefig("snoot_assembly.png")
print("spot no snoot %.1f, with %.1f" % (w0, w1))
