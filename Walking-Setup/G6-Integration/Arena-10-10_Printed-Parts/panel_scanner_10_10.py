#!/usr/bin/env python3
"""Servo pan-tilt scanner for the G6 10-10 arena: points one Qwiic / STEMMA QT light sensor at each
of the 20 panels in turn. Two 9 g micro servos (MG90S or SG90), 5 kinds of printed part, M3 screws.

  bar      snaps across the printed top ring (same legs as sensor_bar_10-10). Carries the pan servo,
           spline down, and the bearing hole on the arena axis.
  axle     hollow, dropped in from above; its flange rests on the bar and carries the rotor. The sensor
           cable and the tilt servo's lead leave through it.
  pinion   20 teeth, on the pan servo.
  rotor    44-tooth gear and a yoke. 2.2 : 1, so the ten columns (324 deg) take 147 deg of servo travel.
  head     a box with a square horn, tilted directly by the second servo; an M3 screw is the other pivot.
  lid      closes the back of the head; the sensor board snaps onto its four pegs.

The sensor surface sits where the pan and tilt axes cross: on the arena axis, at mid height, where
the fly's head would be. Every column is then seen from the same distance, and the boundary between
the two rows is at 0 deg elevation.

Horn: baffles, not a plain cone. Their edges lie on a square pyramid of half angle FOV, so the sensor sees
the scene and the shadowed undersides of the baffles, not lit walls.

Frame: arena axis = z, z = 0 at the panel top edge, panels at k * 36 deg; the rotor is drawn pointing at +x.

THE SERVO DIMENSIONS BELOW ARE NOMINAL (from memory, not from a drawing or a measured servo): print
scanner_coupon first and measure your servo.

Run:  python3 panel_scanner_10_10.py       (needs cadquery, trimesh, numpy)
"""
import importlib.util
import math
import os

import cadquery as cq
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sb = _load("bar1010", "sensor_bar_10_10.py")
top, cbox = sb.top, sb.cbox

# ---- servo (nominal; see above) -------------------------------------------------------
SV_L, SV_W = 22.8, 12.2       # body
SV_CLEAR = 0.35               # window, each side
SV_SHAFT = 6.0                # shaft to the nearer end of the body
SV_TAB_L, SV_TAB_T = 32.4, 2.5
SV_HOLES = 27.8               # screw hole spacing
SV_CASE = 4.3                 # tab face (spline side) to the top of the case
SV_BOSS_D, SV_BOSS_H = 11.8, 4.0
SV_SPLINE_D, SV_SPLINE_L = 4.8, 3.2
SV_BACK = 18.5                # tab face to the bottom of the body
SV_TIP = SV_CASE + SV_BOSS_H + SV_SPLINE_L
SPLINE_BORE = 4.75            # press fit; choose from the coupon
SCREW_PILOT = 1.6             # for the self-tapping screws supplied with the servo

M3_FREE, M3_TAP = 3.4, 2.7

# ---- gears --------------------------------------------------------------------------
MOD, N_PINION, N_GEAR = 1.0, 20, 44
RATIO = N_GEAR / N_PINION
CENTER = MOD * (N_PINION + N_GEAR) / 2 + 0.1
BACKLASH = 0.12               # taken off each tooth
Z_BAR0, Z_BAR1 = sb.Z_BOTTOM, sb.Z_TOP
GEAR_Z1 = Z_BAR0 - 0.4
GEAR_Z0 = GEAR_Z1 - 6.0
PIN_Z1 = Z_BAR1 - SV_CASE - SV_BOSS_H - 0.3
PIN_Z0 = PIN_Z1 - 5.2

# ---- axle ----------------------------------------------------------------------------
AX_OD, AX_ID = 14.0, 10.0
AX_CLEAR = 0.25               # on the diameter, in the bar
AX_FIT = 0.15                 # on the diameter, in the rotor
AX_FLAT = 6.3                 # flat on the lower part (key)
AX_FLANGE_R, AX_FLANGE_T = 10.5, 2.5
COLLAR_R = 13.0
COLLAR_Z0 = -19.0
SCREW_Z = -15.8

# ---- tilt axis and head ----------------------------------------------------------------
ROW = 45.0
ZA = -ROW                     # tilt axis: between the two rows
ps_BOARD_W, ps_BOARD_H, ps_BOARD_T = 17.78, 25.4, 1.6
HOLE_DX, HOLE_DY = 12.7 / 2, 20.32 / 2
PEG_D, PEG_H, PEG_SPREAD = 2.2, 2.4, 0.2      # as on the sensor wand
SENSOR_PROUD = 1.0
X_SEAT = -SENSOR_PROUD - ps_BOARD_T           # board back; the sensor surface is at x = 0
X_REAR = -5.0                 # back of the box = front of the lid
LID_T = 3.0
WALL = 1.5
BOX_Y, BOX_Z = 11.0, 15.2     # outside half sizes of the box
MOUTH_X = 54.0
FOV = 13.0                    # half angle of the view, deg
EYE = 1.0                     # half size of the sensor allowed for
BAFFLES = (14.0, 28.0, 41.0, MOUTH_X)
LAND = 0.6
EAR = (7.4, 18.6, 3.4)        # y, z, radius of the lid screw ears (+,+) and (-,-)
SLOT_Y = 4.0                  # cable slot in the top wall
BOSS_S, BOSS_P = 13.1, 12.4   # faces of the two pivot bosses (servo side +y, screw side -y)

# ---- yoke ----------------------------------------------------------------------------
Y_TAB = 10.1 + SV_TIP         # outside face of the servo arm; the servo's tabs rest on it
ARM_T = 3.0
ARM_X = 9.8
Y_PIV0, Y_PIV1 = 12.6, 17.6   # the other arm
ARM_BELOW = 13.0
YOKE_R = 24.3
Z_HUB, Z_CONE = GEAR_Z0 - 1.5, GEAR_Z0 - 5.3
PLATE_Z0 = Z_CONE - 1.8

ROW_TILT = math.degrees(math.atan(ROW / top.A_LED)) / 2     # the middle, in angle, of one panel row


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((x, y0, z))


def cyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def gear(n, z0, z1, phase=0.0):
    """Involute spur gear, 20 deg; phase in degrees (0 = a tooth centred on +x)."""
    rp = MOD * n / 2
    rb, ra, rf = rp * math.cos(math.radians(20)), rp + MOD, rp - 1.25 * MOD
    inv = lambda r: math.tan(math.acos(min(1.0, rb / r))) - math.acos(min(1.0, rb / r))
    half = math.pi / (2 * n) - BACKLASH / 2 / rp + inv(rp)
    flank = [(r, half - inv(r)) for r in np.linspace(max(rb, rf + 0.05), ra, 7)]
    pts = []
    for k in range(n):
        c = 2 * math.pi * k / n + math.radians(phase)
        tooth = [(rf, -half)] + [(r, -a) for r, a in flank] + [(r, a) for r, a in flank[::-1]] + [(rf, half)]
        pts += [(r * math.cos(c + a), r * math.sin(c + a)) for r, a in tooth]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))


def frustum(x0, y0, z0, x1, y1, z1):
    """Along x, half sizes (y0, z0) at x0 and (y1, z1) at x1."""
    def wire(x, a, b):
        p = [cq.Vector(x, -a, -b), cq.Vector(x, a, -b), cq.Vector(x, a, b), cq.Vector(x, -a, b)]
        return cq.Wire.makePolygon(p + [p[0]])
    return cq.Workplane("XY").add(cq.Solid.makeLoft([wire(x0, y0, z0), wire(x1, y1, z1)], True))


# ---- parts -----------------------------------------------------------------------------
def bar():
    b = sb.bar().union(cbox(-62, 62, -sb.BAR_W / 2, sb.BAR_W / 2, Z_BAR0, Z_BAR1))   # fills the slot and the grooves
    b = b.union(cyl(15.0, Z_BAR0, Z_BAR1))
    b = b.cut(cyl((AX_OD + AX_CLEAR) / 2, Z_BAR0 - 1, Z_BAR1 + 1))
    b = b.cut(cbox(CENTER - SV_SHAFT - SV_CLEAR, CENTER - SV_SHAFT + SV_L + SV_CLEAR,
                   -SV_W / 2 - SV_CLEAR, SV_W / 2 + SV_CLEAR, Z_BAR0 - 1, Z_BAR1 + 1))
    mid = CENTER - SV_SHAFT + SV_L / 2
    for s in (-1, 1):
        b = b.cut(cyl(SCREW_PILOT / 2, Z_BAR0 - 1, Z_BAR1 + 1, mid + s * SV_HOLES / 2))
    return b.clean()


def axle():
    a = cyl(AX_OD / 2, COLLAR_Z0, Z_BAR1).union(cyl(AX_FLANGE_R, Z_BAR1, Z_BAR1 + AX_FLANGE_T))
    a = a.cut(cbox(-20, -AX_FLAT, -20, 20, COLLAR_Z0 - 1, GEAR_Z1))
    a = a.cut(cyl(AX_ID / 2, COLLAR_Z0 - 1, 20))
    a = a.cut(cyl_x(M3_TAP / 2, 0, 20, 0, SCREW_Z))
    return a.clean()


def pinion():
    p = gear(N_PINION, PIN_Z0, PIN_Z1, 180 + 180.0 / N_PINION)
    return p.cut(cyl(SPLINE_BORE / 2, PIN_Z0 - 1, PIN_Z1 + 1)).translate((CENTER, 0, 0))


def rotor():
    r = gear(N_GEAR, GEAR_Z0, GEAR_Z1).union(cyl(MOD * N_GEAR / 2 - 1.5, Z_HUB, GEAR_Z0))
    r0 = MOD * N_GEAR / 2 - 1.5
    cone = (cq.Workplane("XZ").polyline([(0, Z_HUB), (r0, Z_HUB), (YOKE_R, Z_CONE), (YOKE_R, PLATE_Z0), (0, PLATE_Z0)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    r = r.union(cone.intersect(cbox(-COLLAR_R, COLLAR_R, -30, 30, -40, 0)))
    r = r.union(cyl(COLLAR_R, COLLAR_Z0, PLATE_Z0))
    z0 = ZA - ARM_BELOW
    r = r.union(cbox(-ARM_X, ARM_X, Y_TAB - ARM_T, Y_TAB, z0, PLATE_Z0 + 0.01))               # servo arm
    r = r.union(cbox(-ARM_X, ARM_X, -Y_PIV1, -Y_PIV0, ZA, PLATE_Z0 + 0.01)).union(cyl_y(ARM_X, -Y_PIV1, -Y_PIV0, 0, ZA))
    for ya, yb, yc in ((Y_TAB - ARM_T, Y_TAB - ARM_T - 4, 1), (-Y_PIV0, -Y_PIV0 + 1.5, -1)):  # gussets, arm to plate
        r = r.union(cq.Workplane("YZ").polyline([(ya, PLATE_Z0 + 0.01), (yb, PLATE_Z0 + 0.01), (ya, PLATE_Z0 - abs(ya - yb))])
                    .close().extrude(ARM_X, both=True))
    r = r.cut(cbox(-SV_W / 2 - SV_CLEAR, SV_W / 2 + SV_CLEAR, Y_TAB - 10, Y_TAB + 1,
                   ZA - SV_SHAFT - SV_CLEAR, ZA - SV_SHAFT + SV_L + SV_CLEAR))
    mid = ZA - SV_SHAFT + SV_L / 2
    for s in (-1, 1):
        r = r.cut(cyl_y(SCREW_PILOT / 2, Y_TAB - 5, Y_TAB + 1, 0, mid + s * SV_HOLES / 2))
    r = r.cut(cyl_y(M3_FREE / 2, -Y_PIV1 - 1, -Y_PIV0 + 1, 0, ZA))
    bore = cyl((AX_OD + AX_FIT) / 2, COLLAR_Z0 - 1, GEAR_Z1 + 1)
    bore = bore.cut(cbox(-20, -AX_FLAT - AX_FIT / 2, -20, 20, COLLAR_Z0 - 2, GEAR_Z1 + 2))
    r = r.cut(bore).cut(cyl_x(M3_FREE / 2, 0, 20, 0, SCREW_Z))
    return r.clean()


def half_open(x):
    return EYE + x * math.tan(math.radians(FOV))


OUT = half_open(MOUTH_X) + 1.6       # outside half size of the mouth


def outer(x):
    t = (x - 3.0) / (MOUTH_X - 3.0)
    return BOX_Y + (OUT - BOX_Y) * t, BOX_Z + (OUT - BOX_Z) * t


def head():
    """Drawn at zero tilt with the tilt axis at the origin."""
    h = cbox(X_REAR, 3.0, -BOX_Y, BOX_Y, -BOX_Z, BOX_Z).union(frustum(3.0, BOX_Y, BOX_Z, MOUTH_X, OUT, OUT))
    h = h.cut(cbox(X_REAR - 1, 3.0, -BOX_Y + WALL, BOX_Y - WALL, -BOX_Z + WALL, BOX_Z - WALL))
    h = h.cut(frustum(3.0, BOX_Y - WALL, BOX_Z - WALL, MOUTH_X + 0.01, OUT - WALL, OUT - WALL))
    for x in BAFFLES:                                     # flat side to the mouth, 45 deg side to the sensor
        a, xl = half_open(x), x - LAND
        L = OUT + 2
        slab = frustum(3.0, BOX_Y - 0.3, BOX_Z - 0.3, MOUTH_X, OUT - 0.3, OUT - 0.3)
        slab = slab.intersect(cbox(x - LAND - L, x, -40, 40, -40, 40))
        slab = slab.cut(frustum(xl - L, a + L, a + L, xl, a, a)).cut(cbox(xl - 0.01, x + 1, -a, a, -a, a))
        h = h.union(slab)
    for s in (-1, 1):                                     # ears for the lid screws
        y, z, r = s * EAR[0], s * EAR[1], EAR[2]
        pad = cyl_x(r, X_REAR, 2.0, y, z).union(cbox(X_REAR, 2.0, y - r, y + r, *sorted((s * (BOX_Z - 0.5), z))))
        h = h.union(pad).cut(cyl_x(M3_TAP / 2, X_REAR - 1, 1.0, y, z))
    h = h.union(cyl_y(4.7, BOX_Y - 0.5, BOSS_S)).union(cyl_y(4.7, -BOSS_P, -BOX_Y + 0.5))
    h = h.union(cbox(X_REAR, 0, BOX_Y - 0.5, BOSS_S, -4.7, 4.7)).union(cbox(X_REAR, 0, -BOSS_P, -BOX_Y + 0.5, -4.7, 4.7))
    h = h.cut(cyl_y(SPLINE_BORE / 2, BOX_Y - WALL - 0.5, BOSS_S + 1)).cut(cyl_y(M3_TAP / 2, -BOSS_P - 1, -BOX_Y + WALL + 0.5))
    h = h.cut(cbox(X_REAR - 1, 2.8, -SLOT_Y, SLOT_Y, BOX_Z - WALL - 0.5, BOX_Z + 1))          # cable slot, open to the back
    return h.clean()


def lid():
    c = 0.2
    l = cbox(X_REAR - LID_T, X_REAR, -BOX_Y, BOX_Y, -BOX_Z, BOX_Z)
    for s in (-1, 1):
        y, z, r = s * EAR[0], s * EAR[1], EAR[2]
        l = l.union(cyl_x(r, X_REAR - LID_T, X_REAR, y, z))
        l = l.union(cbox(X_REAR - LID_T, X_REAR, y - r, y + r, *sorted((s * (BOX_Z - 0.5), z))))
        l = l.cut(cyl_x(M3_FREE / 2, X_REAR - LID_T - 1, X_REAR + 1, y, z))
    l = l.union(cbox(X_REAR - 0.01, X_SEAT, -BOX_Y + WALL + c, BOX_Y - WALL - c, -BOX_Z + WALL + c, BOX_Z - WALL - c))
    l = l.union(cbox(X_REAR - 0.01, X_SEAT, -SLOT_Y + c, SLOT_Y - c, 0, BOX_Z))                 # closes the slot behind the cable
    for sy in (-1, 1):
        for sz in (-1, 1):
            l = l.union(cyl_x(PEG_D / 2, X_SEAT - 0.01, X_SEAT + PEG_H, sy * (HOLE_DX + PEG_SPREAD), sz * HOLE_DY))
    return l.cut(cyl_x(1.6, X_REAR - LID_T - 1, 0, 0, -6)).clean()


def coupon():
    """One servo window with its screw holes, and four spline bores: 4.65, 4.75, 4.85, 4.95 (1 to 4 dots)."""
    c = cbox(-10, 30, -11, 11, 0, 5)
    c = c.cut(cbox(-SV_SHAFT - SV_CLEAR, SV_L - SV_SHAFT + SV_CLEAR, -SV_W / 2 - SV_CLEAR, SV_W / 2 + SV_CLEAR, -1, 6))
    for s in (-1, 1):
        c = c.cut(cyl(SCREW_PILOT / 2, -1, 6, SV_L / 2 - SV_SHAFT + s * SV_HOLES / 2))
    c = c.union(cbox(-10, 30, 10.9, 24, 0, 5))
    for i in range(4):
        x = -4 + i * 9.5
        c = c.cut(cyl((4.65 + 0.1 * i) / 2, -1, 6, x, 16.0))
        for k in range(i + 1):
            c = c.cut(cyl(0.6, 4.4, 6, x + (k - i / 2) * 1.8, 21.5))
    return c.clean()


# ---- bought parts, for the checks and the pictures ------------------------------------------
def servo():
    """Shaft on the z axis pointing up, z = 0 at the tab face, long side along +x."""
    x0 = -SV_SHAFT
    s = cbox(x0, x0 + SV_L, -SV_W / 2, SV_W / 2, -SV_BACK, SV_CASE)
    m = x0 + SV_L / 2
    s = s.union(cbox(m - SV_TAB_L / 2, m + SV_TAB_L / 2, -SV_W / 2, SV_W / 2, -SV_TAB_T, 0))
    s = s.union(cyl(SV_BOSS_D / 2, SV_CASE - 0.01, SV_CASE + SV_BOSS_H))
    return s.union(cyl(SV_SPLINE_D / 2 - 0.1, SV_CASE + SV_BOSS_H - 0.01, SV_TIP))


def pan_servo():
    return servo().rotate((0, 0, 0), (1, 0, 0), 180).translate((CENTER, 0, Z_BAR1))


def tilt_servo():
    s = servo().rotate((0, 0, 0), (0, 1, 0), -90)            # shaft along -x, long side up
    return s.rotate((0, 0, 0), (0, 0, 1), 90).translate((0, Y_TAB, ZA))


def board():
    return cbox(X_SEAT, X_SEAT + ps_BOARD_T, -ps_BOARD_W / 2, ps_BOARD_W / 2, -ps_BOARD_H / 2, ps_BOARD_H / 2)


def at_tilt(part, deg):
    """deg > 0 looks up."""
    return part.rotate((0, 0, 0), (0, 1, 0), -deg).translate((0, 0, ZA))


def vol(wp):
    return sum(s.Volume() for s in wp.solids().vals())


def mesh(wp, tol=0.05):
    import trimesh
    v, f = wp.val().tessellate(tol, 0.2)
    return trimesh.Trimesh([p.toTuple() for p in v], f)


def seen(pan_err=0.0, tilt_err=0.0, row=0, n=121, eye=0.0):
    """Fraction of the target panel seen, and the share of all seen directions that miss it.
    Rays start at the sensor's centre, or offset sideways by eye."""
    g = np.linspace(-1, 1, 401)
    ty, tz = np.meshgrid(g, g)                                  # slopes in the head frame
    ok = np.ones_like(ty, bool)
    for x in BAFFLES:
        a = half_open(x)
        ok &= (abs(eye + ty * x) < a) & (abs(tz * x) < a)
    t = math.radians((ROW_TILT if row == 0 else -ROW_TILT) + tilt_err)
    p = math.radians(pan_err)
    dx, dz = math.cos(t) - tz * math.sin(t), math.sin(t) + tz * math.cos(t)
    dx, dy = dx * math.cos(p) - ty * math.sin(p), dx * math.sin(p) + ty * math.cos(p)
    u, z = top.A_LED * dy / dx, top.A_LED * dz / dx
    if row:
        z = -z
    hit = ok & (abs(u) < 22.3) & (z > 0) & (z < ROW)
    cos4 = (1 + ty ** 2 + tz ** 2) ** -2                        # irradiance weight at the sensor
    hu, hz = u[hit], z[hit]
    return ((hu.max() - hu.min()) * (hz.max() - hz.min()) / (44.6 * 45), 1 - (cos4 * hit).sum() / (cos4 * ok).sum())


def export(part, name, turn=None):
    cq.exporters.export(part, os.path.join(HERE, name + ".step"))
    p = turn(part) if turn else part
    bb = p.val().BoundingBox()
    cq.exporters.export(p.translate((0, 0, -bb.zmin)), os.path.join(HERE, name + ".stl"), tolerance=0.01, angularTolerance=0.1)


if __name__ == "__main__":
    B, A, P, R, H, L = bar(), axle(), pinion(), rotor(), head(), lid()
    for n, p in (("bar", B), ("axle", A), ("pinion", P), ("rotor", R), ("head", H), ("lid", L), ("coupon", coupon())):
        bb = p.val().BoundingBox()
        print(f"{n:7s} solids {len(p.solids().vals())} valid {p.val().isValid()}  {vol(p) / 1000:5.1f} cm3  {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    ring = top.build()
    PS, TS = pan_servo(), tilt_servo()
    x = lambda a, b: vol(a.intersect(b))
    print(f"\nstatic: bar-ring {x(B, ring):.4f}  bar-pan servo {x(B, PS):.4f}  bar-axle {x(B, A):.4f}  bar-pinion {x(B, P):.4f}  "
          f"bar-rotor {x(B, R):.4f}  axle-rotor {x(A, R):.4f}  rotor-tilt servo {x(R, TS):.4f}  pinion-pan servo {x(P, PS):.3f} (spline press fit)  "
          f"rotor-ring {x(R, ring):.4f}")
    worst = []
    for k in range(9):                                          # one gear tooth, and the pinion with it
        d = k / 8 * 360.0 / N_GEAR
        worst.append(x(R.rotate((0, 0, 0), (0, 0, 1), d), P.rotate((CENTER, 0, 0), (CENTER, 0, 1), -d * RATIO)))
    print(f"gear mesh over one tooth: worst overlap {max(worst):.4f} mm3; half a tooth out of phase "
          f"{x(R.rotate((0, 0, 0), (0, 0, 1), 180 / N_GEAR), P):.1f} (must collide)")
    for d in range(0, 360, 30):                                 # the yoke and tilt servo passing under the pinion and pan servo
        rr = R.rotate((0, 0, 0), (0, 0, 1), d).intersect(cbox(-60, 60, -60, 60, -60, Z_HUB))
        tt = TS.rotate((0, 0, 0), (0, 0, 1), d)
        v = x(rr, P) + x(rr, PS) + x(tt, P) + x(tt, PS) + x(tt, B)
        assert v < 1e-6, (d, v)
    print("yoke and tilt servo against pinion, pan servo and bar, every 30 deg of pan: 0")
    HL = H.union(L)
    print(f"head: head-lid {x(H, L):.4f}  board-head {x(board(), H):.4f}  board-lid {x(board(), L):.3f} (peg material; the model board has no holes)")
    limits = (-30, -22, -ROW_TILT, 0, ROW_TILT, 22)
    for t in limits:
        h = at_tilt(HL, t)
        m = mesh(h)
        r = np.hypot(m.vertices[:, 0], m.vertices[:, 1])
        z = m.vertices[:, 2]
        ts = x(h, TS)
        print(f"tilt {t:+6.1f}: largest radius {r.max():.1f} (corner fingers from 64.8, LEDs {top.A_LED:.1f}); z {z.min():.1f} to {z.max():.1f}; "
              f"head vs rotor {x(h, R):.4f}, vs tilt servo {ts:.3f} (spline), vs axle {x(h, A):.4f}, pinion clearance "
              f"{PIN_Z0 - z[(r > 20)].max():.1f}")
    print(f"\nrow tilt +/-{ROW_TILT:.2f} deg; view half angle {FOV} deg")
    for pe, te in ((0, 0), (2, 0), (3, 0), (4, 0), (0, 2), (0, 3), (3, 2)):
        f, miss = seen(pe, te)
        print(f"  pointing error pan {pe} tilt {te}: extent seen {100 * f:.0f} % of the panel; {100 * miss:.2f} % of the light comes from beyond it")
    print(f"  from the sensor's edge (0.5 mm off centre): {100 * seen(eye=0.5)[0]:.0f} %, beyond {100 * seen(eye=0.5)[1]:.2f} %")
    flip = lambda p: p.rotate((0, 0, 0), (1, 0, 0), 180)
    up = lambda p: p.rotate((0, 0, 0), (0, 1, 0), -90)
    export(B, "scanner_bar_10-10", flip)
    export(A, "scanner_axle", flip)
    export(P, "scanner_pinion")
    export(R, "scanner_rotor", flip)
    export(H, "scanner_head", up)
    export(L, "scanner_lid", up)
    export(coupon(), "scanner_coupon")
