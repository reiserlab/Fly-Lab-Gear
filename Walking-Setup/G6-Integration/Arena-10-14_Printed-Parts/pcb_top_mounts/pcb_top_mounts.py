#!/usr/bin/env python3
"""Sensor-mount features proposed for the PCB arena top of the 10-14 (hardware issue 27): a polygon
opening and one M3 hole per panel column. Writes arena_top_10-14_opening_and_holes.dxf and
arena_top_10-14_mounts.png.

DXF: mm, origin at the arena centre, y up. The centre is at (196, 241) in arena_10-14.kicad_pcb.
Layers OPENING (inner edge along the ten columns, ends left open) and HOLES (3.4 mm).

Run:  python3 pcb_top_mounts.py      (needs ezdxf, matplotlib)
"""
import math
import os

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
KX, KY = 196.0, 241.0          # arena centre in arena_10-14.kicad_pcb
PIN, LED = 101.38, 97.92       # panel header pin line, LED faces (distance from the centre)
EDGE = 97.3                    # flats of the opening
HOLE_R, HOLE_D, KEEP_D = 105.0, 3.4, 7.0
OUT = 112.0                    # outer edge in the drawing (illustrative)
STEP = 360.0 / 14
T = math.tan(math.radians(STEP / 2))
COLS = [("P%d" % (10 - i), -STEP + i * STEP) for i in range(10)]       # angle from +x, y up


def turn(pts, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


opening = [turn([(EDGE, -EDGE * T)], COLS[0][1])[0]] + [turn([(EDGE, EDGE * T)], a)[0] for _, a in COLS]
holes = [(n, turn([(HOLE_R, 0)], a)[0]) for n, a in COLS]


def write_dxf(path):
    doc = ezdxf.new("R2010", setup=False)
    doc.units = ezdxf.units.MM
    doc.layers.add("OPENING", color=3)
    doc.layers.add("HOLES", color=1)
    m = doc.modelspace()
    for p, q in zip(opening, opening[1:]):
        m.add_line(p, q, dxfattribs={"layer": "OPENING"})
    for _, p in holes:
        m.add_circle(p, HOLE_D / 2, dxfattribs={"layer": "HOLES"})
    doc.saveas(path)


def draw(path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    pc, pe, orange, red, blue = "#cfe6d6", "#1f6b3f", "#f2b45c", "#c0392b", "#1f4e8c"
    fig = plt.figure(figsize=(16, 13))
    a1, a2, a3 = fig.add_axes([.02, .47, .46, .46]), fig.add_axes([.50, .50, .49, .40]), fig.add_axes([.06, .01, .88, .42])
    # A
    for sg in (0, 180):
        a1.add_patch(Polygon(turn([(108, -31.5), (133, -31.5), (133, 31.5), (108, 31.5)], sg), fc=pc, ec=pe, lw=1.5))
        for y in (-25.4, 25.4):
            a1.add_patch(Circle(turn([(127, y)], sg)[0], 3.25, fc="w", ec=pe, zorder=3))
    outer = []
    for _, a in COLS:
        outer += turn([(OUT, -OUT * T), (OUT, OUT * T)], a)
    a1.add_patch(Polygon(opening + outer[::-1], fc=pc, ec=pe, lw=1.5, zorder=2))
    for (n, a), (_, h) in zip(COLS, holes):
        for sg in (-1, 1):
            u0, u1 = sg * 15.4 - 6.35, sg * 15.4 + 6.35
            a1.add_patch(Polygon(turn([(PIN - 1.27, u0), (PIN + 1.27, u0), (PIN + 1.27, u1), (PIN - 1.27, u1)], a),
                                 fc="#5b6068", ec="none", zorder=3))
        a1.add_patch(Circle(h, 2.3, fc="w", ec=red, lw=2, zorder=6))
        a1.text(*turn([(88, 0)], a)[0], n, ha="center", va="center", zorder=8, bbox=dict(fc="w", ec="none", pad=1))
    a1.add_patch(Rectangle((-110, -8), 220, 16, fc=orange, ec="#a86a10", alpha=.75, zorder=5))
    a1.add_patch(Rectangle((-80, -3), 160, 6, fc="w", ec="#a86a10", zorder=6))
    a1.text(0, 13, "example: printed rail, P2 to P9", ha="center", color="#7a4a05", fontsize=11.5)
    a1.annotate("one hole\nat every column", holes[5][1], (0, 60), ha="center", color=red, arrowprops=dict(arrowstyle="->", color=red, lw=1.5))
    a1.annotate("mounting flange, to the\narena board holes", (127, -28.5), (134, -72), color=pe, ha="center", arrowprops=dict(arrowstyle="-", color=pe))
    a1.set(xlim=(-140, 140), ylim=(-84, 122))
    a1.set_title("A.  Whole board from above", loc="left", fontsize=14, weight="bold")
    # B: along the panel = horizontal, outward = up
    a2.add_patch(Polygon([(-EDGE * T, EDGE), (EDGE * T, EDGE), (OUT * T, OUT), (-OUT * T, OUT)], fc=pc, ec=pe, lw=2))
    for sg in (-1, 1):
        a2.add_patch(Rectangle((sg * 15.4 - 6.35, PIN - 1.27), 12.7, 2.54, fc="#5b6068", ec="none"))
        for k in range(5):
            a2.add_patch(Circle((sg * 15.4 + (k - 2) * 2.54, PIN), .5, fc="#e6c35c", ec="none"))
    a2.text(-15.4, 104, "panel header", ha="center", color="#444")
    a2.add_patch(Rectangle((-22.2, LED), 44.4, .5, fc="none", ec="#8a8f98", ls="--", lw=1.2))
    a2.add_patch(Circle((0, HOLE_R), KEEP_D / 2, fc="none", ec=red, ls="--", lw=1.2))
    a2.add_patch(Circle((0, HOLE_R), HOLE_D / 2, fc="w", ec=red, lw=2.2))
    ar = dict(arrowstyle="->", color=red)
    a2.annotate("M3 hole: 3.4 mm, unplated", (1.3, HOLE_R + 1.2), (6.5, 110.3), color=red, va="center", arrowprops=ar)
    a2.annotate("no copper inside 7 mm", (-3.1, HOLE_R + 1.7), (-7, 110.3), color=red, va="center", ha="right", arrowprops=ar)
    a2.annotate("LED faces of the panel below\n(97.9 from center)", (15, LED + .25), (15.5, 94.6), color="#666", ha="center", va="center",
                arrowprops=dict(arrowstyle="->", color="#666"))
    a2.annotate("straight edge", (-12, EDGE), (-14, 94.8), color=blue, ha="center", va="center", arrowprops=dict(arrowstyle="->", color=blue))
    for y, x0 in ((EDGE, 22.5), (PIN, 22.5), (HOLE_R, 3.5)):
        a2.plot([x0, 28], [y, y], color=blue, lw=.8, ls=":")
        a2.text(28.3, y, "%.1f" % y, color=blue, va="center")
    a2.text(28.3, 107.3, "mm from\narena center", color=blue, va="bottom", fontsize=10)
    a2.text(0, 92.2, "inside of the arena", ha="center", style="italic", color="#555")
    a2.set(xlim=(-26.5, 35), ylim=(90.5, 113.5))
    a2.set_title("B.  One column, enlarged", loc="left", fontsize=14, weight="bold")
    # C: outward = right, up = up; z = 0 at the panel top edge
    z0, t = 2.5, 1.6
    zt = z0 + t
    p = a3.add_patch
    p(Polygon([(80, z0), (EDGE - .2, z0), (EDGE - .2, zt), (110, zt), (110, zt + 5), (80, zt + 5)], fc=orange, ec="#a86a10", lw=1.5, zorder=3))
    p(Rectangle((EDGE, z0), OUT - EDGE, t, fc="#7fc398", ec=pe, lw=1.5, zorder=4))
    for z, h, e in ((z0, t, pe), (zt, 5, "#a86a10")):
        p(Rectangle((HOLE_R - 1.7, z), 3.4, h, fc="w", ec=e, zorder=5))
    p(Rectangle((HOLE_R - 1.5, zt - 5), 3, 10, fc="#c4c9d1", ec="#555", zorder=6))
    p(Rectangle((HOLE_R - 2.75, zt + 5), 5.5, 3, fc="#c4c9d1", ec="#555", zorder=6))
    p(Rectangle((HOLE_R - 2.75, z0 - 2.4), 5.5, 2.4, fc="#aeb4bd", ec="#555", zorder=7))
    p(Rectangle((PIN - 1.27, 0), 2.54, z0, fc="none", ec="#5b6068", ls="--", lw=1.3, zorder=2))
    p(Rectangle((LED + .5, -9), 1.6, 9, fc="#3b3f46", ec="k"))
    p(Rectangle((LED, -9), .5, 8.4, fc="#8be08f", ec="none"))
    a3.text(88.5, zt + 1.9, "rail or arm (3D printed)", ha="center", va="center", zorder=9, fontsize=12.5)

    def note(s, at, to, c="#333", ha="left"):
        a3.annotate(s, at, to, color=c, ha=ha, va="center", zorder=10, arrowprops=dict(arrowstyle="->", color=c))
    note("M3 screw", (107.2, zt + 6.6), (113.5, zt + 6.6))
    note("top board, 1.6 mm", (110.8, z0 + .8), (113.5, z0 + .8), pe)
    note("M3 nut, or a nut soldered to the board", (107.6, z0 - 1.4), (113.5, z0 - 1.4))
    note("panel header (behind this section)", (102.6, .9), (113.5, -3.6), "#5b6068")
    note("panel, seen edge-on", (100, -6), (113.5, -6))
    note("LEDs", (98, -7.3), (94, -7.3), "#2c7a31", "right")
    note("step on the rail sits against the\nstraight edge: stops it turning", (EDGE - .3, z0 + .6), (94, -3.2), red, "right")
    a3.annotate("", (91, z0), (91, 0), arrowprops=dict(arrowstyle="<->", color=blue))
    a3.plot([90, 98.4], [0, 0], color=blue, lw=.8, ls=":")
    a3.text(90.4, z0 / 2, "about 2.5 mm\n(depends on the header)", color=blue, ha="right", va="center")
    a3.text(80, -8.6, "arena center  \u2190", color="#555", style="italic")
    a3.set(xlim=(79, 130), ylim=(-9.5, 13.5))
    a3.set_title("C.  Cut through a hole, from the side", loc="left", fontsize=14, weight="bold")
    for a in (a1, a2, a3):
        a.set_aspect("equal")
        a.axis("off")
    fig.suptitle("Sensor mounts on the 10-14 PCB arena top: proposal, dimensions in mm (outer outline is illustrative)", fontsize=15, y=.975)
    fig.savefig(path, dpi=110)


if __name__ == "__main__":
    write_dxf(os.path.join(HERE, "arena_top_10-14_opening_and_holes.dxf"))
    draw(os.path.join(HERE, "arena_top_10-14_mounts.png"))
    for n, (x, y) in sorted(holes, key=lambda h: int(h[0][1:])):
        print(f"| {n} | {x:.2f}, {y:.2f} | {KX + x:.2f}, {KY - y:.2f} |")
