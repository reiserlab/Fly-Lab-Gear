"""Printed tube that holds a focusing lens in front of the optostimulation lamp.

The Carclo 10193 leaves a roughly collimated beam (8.2 deg full width at half maximum).
A plano-convex lens of focal length f in front of it focuses that beam to a spot of
about f * 2 * tan(4.1 deg) = 0.143 f at its focal plane: f = 35 mm -> about 5 mm.

Lens: 25.4 mm (1 inch) diameter, f = 35 mm plano-convex, e.g. Thorlabs LA1027
(convex radius 18 mm, centre 7.2 mm, edge 2.0 mm, back focal length 30.1 mm).
The curved side faces the lamp, the flat side faces the fly.

Two printed parts, no hardware:
  focus_tube   pushes onto the lamp housing (same sprung collar as the snoot)
  lens_ring    split ring pressed in on top of the lens

Print the tube collar-down and the ring flat, black filament, no supports.

MEASURE FIRST: HOUSING_OD is an estimate from a photo (see optostim_snoot.py).
"""
import math
import cadquery as cq
import optostim_snoot as S

LENS_D = 25.4
LENS_R_CURV = 18.0
LENS_CT = 7.2
LENS_ET = 2.0
LENS_BFL = 30.1
LENS_CLEAR = 0.3          # diametral clearance of the lens pocket
APERTURE_D = 22.0         # clear opening between housing and lens
SPACER = 3.0              # straight length of the internal rib
RING_H = 3.0
RING_T = 1.6
RING_GAP = 2.0
RING_INTERFERENCE = 0.3   # ring is this much over the pocket diameter before it is squeezed in
HOOD = 2.0                # tube wall beyond the ring
WALL = S.WALL

rb = (S.HOUSING_OD - S.GRIP_INTERFERENCE) / 2
ra = APERTURE_D / 2
rp = (LENS_D + LENS_CLEAR) / 2
Z_STOP = S.GRIP_L                         # housing front face
Z_RIB0 = Z_STOP + (rb - ra)
Z_RIB1 = Z_RIB0 + SPACER
Z_POCKET = Z_RIB1 + (rp - ra)             # top of the 45 deg lens seat
Z_RIM = Z_RIB1 + (LENS_D / 2 - ra)        # lens rim rests here on the seat
SAG = LENS_R_CURV - math.sqrt(LENS_R_CURV ** 2 - (LENS_D / 2) ** 2)
Z_VERTEX = Z_RIM - SAG                    # curved face nearest the lamp
Z_FLAT = Z_RIM + LENS_ET                  # flat face, towards the fly
Z_TOP = Z_FLAT + RING_H + HOOD
FOCUS_FROM_TUBE_END = LENS_BFL - (Z_TOP - Z_FLAT)
FOCUS_FROM_HOUSING = Z_FLAT + LENS_BFL - Z_STOP


def focus_tube():
    ro = max(rb, rp) + WALL
    inner = [(rb + S.LEAD_IN, 0), (rb, S.LEAD_IN), (rb, Z_STOP), (ra, Z_RIB0), (ra, Z_RIB1),
             (rp, Z_POCKET), (rp, Z_TOP)]
    body = (cq.Workplane("XZ").polyline(inner + [(ro, Z_TOP), (ro, 0)]).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))
    for i in range(S.N_SLITS):
        body = body.cut(cq.Workplane("XY").box(ro + 2, S.SLIT_W, S.SLIT_L, centered=(False, True, False))
                        .rotate((0, 0, 0), (0, 0, 1), 360 / S.N_SLITS * i))
    return body


def lens_ring():
    r = rp + RING_INTERFERENCE / 2
    ring = cq.Workplane("XY").circle(r).circle(r - RING_T).extrude(RING_H)
    return ring.cut(cq.Workplane("XY").box(r + 2, RING_GAP, RING_H, centered=(False, True, False)))


def lens():
    sph = cq.Workplane("XY").sphere(LENS_R_CURV).translate((0, 0, Z_VERTEX + LENS_R_CURV))
    cyl = cq.Workplane("XY").circle(LENS_D / 2).extrude(Z_FLAT)
    return sph.intersect(cyl)


if __name__ == "__main__":
    t, r, l = focus_tube(), lens_ring(), lens()
    for name, p in (("optostim_focus_tube", t), ("optostim_lens_ring", r)):
        bb = p.val().BoundingBox()
        print(name, "solids", len(p.solids().vals()), "vol %.1f cm3" % (p.val().Volume() / 1000),
              "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen))
        cq.exporters.export(p, name + ".stl", tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(p, name + ".step")
    print("lens vs tube overlap mm3 %.3f" % t.intersect(l).val().Volume())
    print("lens centre thickness in model %.2f (catalogue %.1f)" % (Z_FLAT - Z_VERTEX, LENS_CT))
    print("lens vertex is %.2f mm in front of the housing face" % (Z_VERTEX - Z_STOP))
    print("focus: %.1f mm beyond the tube end, %.1f mm from the housing face; spot ~%.1f mm"
          % (FOCUS_FROM_TUBE_END, FOCUS_FROM_HOUSING, 35.0 * 2 * math.tan(math.radians(4.1))))
