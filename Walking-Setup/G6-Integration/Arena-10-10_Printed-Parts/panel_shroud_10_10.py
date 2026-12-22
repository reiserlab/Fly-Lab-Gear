#!/usr/bin/env python3
"""Light shroud for one Qwiic / STEMMA QT sensor board on the 10-10 arena's printed top ring
(version 3). It hangs from the ring over one panel column, holds the board on a panel's centre
line facing the panel, and walls that panel off from the others, so the sensor reads one panel
while the others are switched on and off. The funnel slides on two rails and stops in front of
the top row, the bottom row, or two heights in between.

Four parts, all printed without supports (print them in black):

  funnel   a four-sided funnel, the same for every position. Its mouth stands about 1 mm in
           front of the LED tops. It is narrower than the panel (RIM_HALF), so it passes between
           the ring's corner fingers and needs no cut-outs. The board snaps onto four pegs on
           the inside of its back wall (same seat as the sensor wand). A V rib along each side
           runs in the rails.
  rails    a frame: a tab that lies on the ring's plate, two rails that hang down in front of
           the panel column, 5 mm clear of the LEDs, and a bar across the bottom. Each rail has
           a V groove on its inside face and four dimples, STOP_PITCH apart.
  clip     a C that is pushed onto the ring from outside, over the tab and under the ring's
           outside wall. A ridge under its upper jaw drops into a groove in the tab.
  foot clip  holds the bottom of the frame. A post under the frame's bottom bar hangs into the
           round hole of the arena board, 0.3 mm inside its edge. The foot clip is pushed
           outward onto the board's edge, one pair of jaws each side of the post (between the
           panel's two sockets), until its back bar is behind the post. The post is then held
           between the board's edge and the bar; it is free up and down, so the height of the
           board does not matter.

Assembly: off the arena, press the funnel between the rails near the middle of their length
(they spring apart over the V ribs), then slide it to a stop. The mouth reaches under the ring's
plate, so the assembly cannot come straight down: lower it SLIDE further inward than its final
place, push it outward until the frame meets the plate's inner edge, then push the clip on
and the foot clip on.

The rails lean TILT degrees (bottom end toward the arena centre), so the mouth is a little
further from the LEDs at the bottom: slack at the clip lets the frame tip toward the panels.

Frame: the ring's slot frame for the panel at 0 deg (x radial outward, y along the panel,
z up, z = 0 at the panel top edge). s = A_LED - x is the distance in front of the LED tops.

Run:  python3 panel_shroud_10_10.py        (needs cadquery)
Writes panel_shroud_10-10 (the funnel), shroud_rails_10-10, shroud_clip_10-10 and
shroud_foot_clip_10-10
(.step in the arena frame, .stl as printed).
"""
import importlib.util
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("top", os.path.join(HERE, "printed_top_10_10.py"))
top = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(top)
A_LED = top.A_LED

ROW_PITCH = 45.0
ARENA_BOARD_Z = -(2 * ROW_PITCH + 8.5)    # top face of the arena board (two rows + header)

# ---- board and seat (as on the sensor wand) -------------------------------------
BOARD_W, BOARD_H, BOARD_T = 17.78, 25.4, 1.6
HOLE_DX, HOLE_DY = 12.7 / 2, 20.32 / 2
PEG_D, PEG_H, PEG_SPREAD = 2.2, 2.4, 0.2
SENSOR_PROUD = 1.0            # sensor surface in front of the board (about)

# ---- funnel (described at the top stop, before the tilt) ----------------------------
WALL = 1.6
BACK_T = 3.0
S_SEAT = 32.0                 # board seat (inside face of the back wall), in front of the LED tops
RIM = 1.0                     # mouth to the LED tops at the top edge, top stop
RIM_HALF = 17.3               # outside half width of the mouth (the corner fingers start at 17.96)
Z_F0, Z_F1 = -0.3, -45.3      # outside top and bottom of the mouth
Z_C = (Z_F0 + Z_F1) / 2       # sensor height at the top stop
S_COLLAR = 10.0               # straight part of the funnel, from the mouth
IN_BACK = (13.0, Z_C + 15.0, Z_C - 15.0)   # inside at the board seat: half width, top z, bottom z
PLUG = (4.0, 5.4, 1.2)        # cable slot in the top wall: half width, s from seat-5.4 to seat-1.2
POKE_D = 3.2                  # hole behind the board, to push it off the pegs
RIB_S, RIB_H = 6.5, 1.0       # V rib on each side: crest position and height
NUB_R, NUB_H = 0.8, 0.6       # detent nub on each side, behind the rib
SLIDE = 3.0                   # the assembly is lowered this far inward of its final place

# ---- rails ----------------------------------------------------------------------
TILT = 0.5                    # degrees
RAIL_CLEAR = 0.25             # funnel side to rail
RAIL_W = 2.65                 # along the panel
RAIL_S0, RAIL_S1 = 4.5, 8.5   # the corner finger tips reach 3.8
GROOVE_CLEAR = 0.2
STOP_PITCH = 15.0
N_STOPS = 4                   # 0 = top row, 3 = bottom row
DIMPLE_EXTRA = 0.1
BAR_H = 4.0                   # bottom bar
NUB_S = RAIL_S1 - 0.5

# ---- web and tab -----------------------------------------------------------------
WEB_CLEAR = 0.3               # web to the plate's inner edge
TAB_T = 3.0
TAB_LIFT = 0.2                # tab underside above the plate (nominal)
TAB_HALF = 15.0
S_PLATE_IN = top.PLATE_IN                 # plate inner edge, in s
S_WALL_OUT = -(top.A_OUT - A_LED)         # ring's outside face, in s
Z_TAB0 = top.PLATE_T + TAB_LIFT
Z_TAB1 = Z_TAB0 + TAB_T
Z_WEB0 = -0.1                 # underside of the web block; the funnel stops under it
GROOVE_S = 0.0                # groove across the tab top, in s
GROOVE_DEPTH = 0.15

# ---- clip ------------------------------------------------------------------------
CLIP_HALF = top.GUIDE_GAP - 0.25          # fits between the ring's two guide ribs
JAW_T = 1.6
JAW_GAP = 0.2                 # upper jaw above the tab
SPINE_T = 2.5
SPINE_CLEAR = 0.3
HOOK = 1.8                    # lower jaw under the ring's outside wall
HOOK_T = 2.0
HOOK_CLEAR = 0.1
RIDGE = 0.5                   # ridge under the upper jaw (below the jaw's underside)
JAW_REACH_S = 2.0             # the upper jaw ends here
RAIL_U0 = RIM_HALF + RAIL_CLEAR

# ---- post and foot clip (arena board: 1.6 mm, round hole of radius 68) ------------------
HOLE_R = 68.0
BOARD_PCB_T = 1.6
POST_HALF = 3.5
POST_GAP = 0.3                # post to the board's edge
POST_BELOW = 0.5              # the post ends this far below the board
FC_U0, FC_U1 = 4.2, 8.2       # each pair of jaws, along the panel (the sockets start at 8.8)
FC_BAR_GAP = 0.3              # back bar to the post
FC_BAR_T = 2.5
FC_SLOT = 1.75                # between the jaws
FC_BUMP = 0.3                 # under the tip of each upper jaw: grips a 1.6 mm board by 0.15 mm
FC_TOP_T, FC_BOT_T = 0.9, 1.0
FC_REACH = 5.6                # jaws over the board, from its edge
S_EDGE = A_LED - HOLE_R       # the board's edge in s, at the panel's centre line
POST_S0 = S_EDGE + POST_GAP
RAIL_U1 = RAIL_U0 + RAIL_W


def sx(s):
    return A_LED - s


def loft(s0, r0, s1, r1):
    """Ruled solid between two rectangles (half width, z top, z bottom) at s0 and s1."""
    def wire(s, r):
        h, zt, zb = r
        p = [cq.Vector(sx(s), -h, zb), cq.Vector(sx(s), h, zb), cq.Vector(sx(s), h, zt), cq.Vector(sx(s), -h, zt)]
        return cq.Wire.makePolygon(p + [p[0]])
    return cq.Workplane("XY").add(cq.Solid.makeLoft([wire(s0, r0), wire(s1, r1)], True))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def tilt(part, stop=0):
    """Lean a part with the rails and move it down the rails to a stop."""
    return (part.translate((0, 0, -stop * STOP_PITCH))
            .rotate((sx(RAIL_S0), 0, 0), (sx(RAIL_S0), 1, 0), TILT))


def prism_sz(pts, u0, u1):
    return top.prism_xz([(sx(s), z) for s, z in pts], u0, u1)


def funnel():
    """At the top stop, not yet tilted."""
    col_o, col_i = (RIM_HALF, Z_F0, Z_F1), (RIM_HALF - WALL, Z_F0 - WALL, Z_F1 + WALL)
    back_o = (IN_BACK[0] + WALL, IN_BACK[1] + WALL, IN_BACK[2] - WALL)
    f = loft(S_COLLAR, col_o, RIM, col_o).union(loft(S_SEAT + BACK_T, back_o, S_COLLAR, col_o))
    f = f.cut(loft(S_COLLAR + 0.01, col_i, RIM - 1, col_i)).cut(loft(S_SEAT, IN_BACK, S_COLLAR, col_i))
    for sg in (-1, 1):
        rib = (cq.Workplane("XY").polyline([(sx(RIB_S - RIB_H - 0.01), RIM_HALF - 0.01), (sx(RIB_S), RIM_HALF + RIB_H),
                                            (sx(RIB_S + RIB_H + 0.01), RIM_HALF - 0.01)]).close()
               .extrude(Z_F0 - Z_F1 - 5.0).translate((0, 0, Z_F1 + 2.5)))
        nub = (cq.Workplane("XY").sphere(NUB_R).translate((sx(NUB_S), RIM_HALF + NUB_H - NUB_R, Z_C))
               .intersect(top.box(RIM_HALF - 0.01, RIM_HALF + 2, sx(NUB_S + 2), sx(NUB_S - 2), Z_C - 2, Z_C + 2)))
        both = rib.union(nub)
        f = f.union(both if sg == 1 else both.mirror("XZ"))
    for su, sz in ((-1, 1), (1, -1), (1, 1), (-1, -1)):                                         # pegs
        f = f.union(cq.Workplane("YZ").circle(PEG_D / 2).extrude(PEG_H + 0.01)
                    .translate((sx(S_SEAT) - 0.01, su * (HOLE_DX + PEG_SPREAD), Z_C + sz * HOLE_DY)))
    f = f.cut(top.box(-PLUG[0], PLUG[0], sx(S_SEAT - PLUG[2]), sx(S_SEAT - PLUG[1]), Z_C + BOARD_H / 2, 0))   # cable slot
    f = f.cut(cq.Workplane("YZ").circle(POKE_D / 2).extrude(BACK_T + 2).translate((sx(S_SEAT + BACK_T + 1), 0, Z_C - 6)))
    return f.clean()


def rails():
    """In place on the ring (the rails already tilted)."""
    z_bar1 = Z_F1 - (N_STOPS - 1) * STOP_PITCH - 0.3          # the funnel's bottom stop
    r = top.box(-RAIL_U1, RAIL_U1, sx(RAIL_S1), sx(RAIL_S0), z_bar1 - BAR_H, z_bar1)          # bottom bar
    for sg in (-1, 1):
        lo, hi = sorted((sg * RAIL_U0, sg * RAIL_U1))
        rail = top.box(lo, hi, sx(RAIL_S1), sx(RAIL_S0), z_bar1 - BAR_H, 2.0)
        g = RIB_H + GROOVE_CLEAR - RAIL_CLEAR
        v = (cq.Workplane("XY").polyline([(sx(RIB_S - g), RAIL_U0 - 0.01), (sx(RIB_S), RAIL_U0 + g),
                                          (sx(RIB_S + g), RAIL_U0 - 0.01)]).close().extrude(120).translate((0, 0, -110)))
        rail = rail.cut(v if sg == 1 else v.mirror("XZ"))
        for n in range(N_STOPS):                                                             # detent dimples
            d = cq.Workplane("XY").sphere(NUB_R + DIMPLE_EXTRA).translate(
                (sx(NUB_S), sg * (RIM_HALF + NUB_H - NUB_R), Z_C - n * STOP_PITCH))
            rail = rail.cut(d)
        r = r.union(rail)
    # the web block and the post share the rails' flat back (the bed, when printed), so they are
    # added before the tilt; lean = how far the tilt moves a point at height z toward the centre
    lean = lambda z: -z * math.tan(math.radians(TILT))
    s0 = S_PLATE_IN + WEB_CLEAR
    r = r.union(top.box(-RAIL_U1, RAIL_U1, sx(RAIL_S1), sx(s0), Z_WEB0, Z_TAB1 + 0.2))        # web block
    z_post = ARENA_BOARD_Z - BOARD_PCB_T - POST_BELOW
    r = r.union(top.box(-POST_HALF, POST_HALF, sx(RAIL_S1), sx(POST_S0 - lean(ARENA_BOARD_Z)), z_post, z_bar1))   # post
    r = tilt(r)
    r = r.cut(top.box(-40, 40, sx(60), sx(-20), Z_TAB1, 20))
    r = r.union(top.box(-TAB_HALF, TAB_HALF, sx(s0 + 1), sx(S_WALL_OUT), Z_TAB0, Z_TAB1))    # tab
    r = r.cut(cq.Workplane("XZ").circle(RIDGE).extrude(2 * TAB_HALF + 2)                      # groove for the clip
              .translate((sx(GROOVE_S), TAB_HALF + 1, Z_TAB1 + RIDGE - GROOVE_DEPTH)))
    r = r.cut(prism_sz([(S_WALL_OUT - 0.1, Z_TAB1 + 0.1), (S_WALL_OUT + 1.5, Z_TAB1 + 0.1),
                        (S_WALL_OUT - 0.1, Z_TAB1 - 0.8)], -TAB_HALF - 1, TAB_HALF + 1))      # lead-in for the clip
    return r.clean()


def clip():
    s_sp = S_WALL_OUT - SPINE_CLEAR                    # spine's inside face
    zj = Z_TAB1 + JAW_GAP                              # upper jaw underside
    zh = -top.WALL_DEPTH - HOOK_CLEAR                  # lower jaw top
    c = prism_sz([(s_sp - SPINE_T, zh - HOOK_T), (s_sp + HOOK, zh - HOOK_T), (s_sp + HOOK, zh), (s_sp, zh),
                  (s_sp, zj), (JAW_REACH_S, zj), (JAW_REACH_S, zj + JAW_T), (s_sp - SPINE_T, zj + JAW_T)],
                 -CLIP_HALF, CLIP_HALF)
    c = c.union(cq.Workplane("XZ").circle(RIDGE).extrude(2 * CLIP_HALF).translate((sx(GROOVE_S), CLIP_HALF, zj))
                .intersect(top.box(-CLIP_HALF, CLIP_HALF, sx(GROOVE_S + 2), sx(GROOVE_S - 2), zj - RIDGE, zj + 0.5)))
    return c.clean()


def post_back_s():
    z_bar1 = Z_F1 - (N_STOPS - 1) * STOP_PITCH - 0.3
    return RAIL_S1 - z_bar1 * math.tan(math.radians(TILT))


def foot_clip():
    """In place on the arena board's edge."""
    zt, zb = ARENA_BOARD_Z, ARENA_BOARD_Z - BOARD_PCB_T
    z0, z1 = zb - 0.075 - FC_BOT_T, zb - 0.075 + FC_SLOT + FC_TOP_T          # the slot is centred on the board
    s_bar = post_back_s() + FC_BAR_GAP
    c = top.box(-FC_U1, FC_U1, sx(s_bar + FC_BAR_T), sx(s_bar), z0, z1)                       # back bar
    for sg in (-1, 1):
        lo, hi = sorted((sg * FC_U0, sg * FC_U1))
        e = A_LED - math.sqrt(HOLE_R ** 2 - FC_U1 ** 2) + 0.15                                # spine face, clear of the edge
        c = c.union(top.box(lo, hi, sx(s_bar + 0.01), sx(e), z0, z1))                         # arm and spine
        c = c.union(prism_sz([(e + 0.01, z0), (S_EDGE - FC_REACH + 0.6, z0), (S_EDGE - FC_REACH, z0 + 0.6),
                              (S_EDGE - FC_REACH, z0 + FC_BOT_T), (e + 0.01, z0 + FC_BOT_T)], lo, hi))      # lower jaw
        c = c.union(prism_sz([(e + 0.01, z1), (S_EDGE - FC_REACH, z1), (S_EDGE - FC_REACH, z1 - FC_TOP_T + 0.5),
                              (S_EDGE - FC_REACH + 0.5, z1 - FC_TOP_T), (e + 0.01, z1 - FC_TOP_T)], lo, hi))  # upper jaw
        c = c.union(cq.Workplane("XZ").circle(0.8).extrude(hi - lo).translate((sx(S_EDGE - FC_REACH + 1.6), hi, z1 - FC_TOP_T + 0.8 - FC_BUMP))
                    .intersect(top.box(lo, hi, sx(S_EDGE - FC_REACH + 3), sx(S_EDGE - FC_REACH), z1 - FC_TOP_T - 1, z1 - FC_TOP_T + 0.1)))
    return c.clean()


def arena_board():
    """The arena board round this panel and its neighbours, and their sockets (2.54 mm, 8.5 high)."""
    b = (cq.Workplane("XY").circle(HOLE_R + 40).circle(HOLE_R).extrude(BOARD_PCB_T)
         .translate((0, 0, ARENA_BOARD_Z - BOARD_PCB_T)))
    for a in (-36.0, 0.0, 36.0):
        for sg in (-1, 1):
            lo, hi = sorted((sg * (top.REC_CENTER - top.REC_W / 2), sg * top.REC_END))
            b = b.union(top.place(top.box(lo, hi, top.PIN_APOTHEM - 1.27, top.PIN_APOTHEM + 1.27,
                                          ARENA_BOARD_Z, -2 * ROW_PITCH), a))
    return b


def board():
    b = top.box(-BOARD_W / 2, BOARD_W / 2, sx(S_SEAT), sx(S_SEAT - BOARD_T), Z_C - BOARD_H / 2, Z_C + BOARD_H / 2)
    for su in (-1, 1):
        for sz in (-1, 1):
            b = b.cut(cq.Workplane("YZ").circle(1.25).extrude(4).translate((sx(S_SEAT) - 1, su * HOLE_DX, Z_C + sz * HOLE_DY)))
    return b


def this_panel():
    """One panel column: both rows, full height."""
    h = top.BOARD_W / 2
    p = top.panel_top(ROW_PITCH - 0.05)
    p = p.union(top.box(-h, h, top.A_FRONT, top.A_BACK, -2 * ROW_PITCH, -ROW_PITCH - 0.05))
    p = p.union(top.box(-h + top.LED_MARGIN, h - top.LED_MARGIN, A_LED, top.A_FRONT,
                        -2 * ROW_PITCH + top.LED_MARGIN, -ROW_PITCH - top.LED_MARGIN))
    return p


def vol(wp):
    return sum(x.Volume() for x in wp.solids().vals())


if __name__ == "__main__":
    fu, ra, cl, fc = funnel(), rails(), clip(), foot_clip()
    for name, part in (("funnel", fu), ("rails", ra), ("clip", cl), ("foot clip", fc)):
        bb = part.val().BoundingBox()
        print(f"{name}: solids {len(part.solids().vals())}  {vol(part) / 1000:.1f} cm3  "
              f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    ring = top.build()
    pn = this_panel()
    for a in (-36.0, 36.0):
        pn = pn.union(top.place(this_panel(), a))
    ab = arena_board()
    pn = pn.union(ab)
    mv = lambda part, ds=0.0, dz=0.0: part.translate((-ds, 0, dz))
    sens = S_SEAT - BOARD_T - SENSOR_PROUD
    print(f"sensor surface about {sens:.1f} mm in front of the LED tops; mouth inside {2 * (RIM_HALF - WALL):.1f} x "
          f"{Z_F0 - Z_F1 - 2 * WALL:.1f} mm ({2 * int((RIM_HALF - WALL - 0.5 + 1.125) // 2.25)} of 20 LED columns)")
    lean = math.tan(math.radians(TILT))
    for n in range(N_STOPS):
        f = tilt(fu, n)
        g0 = RIM + (n * STOP_PITCH - Z_F0) * lean
        print(f"stop {n}: sensor {-(Z_C - n * STOP_PITCH):.1f} mm below the panel top edge; mouth {g0:.2f} to "
              f"{g0 + (Z_F0 - Z_F1) * lean:.2f} mm from the LED tops; funnel vs ring {vol(f.intersect(ring)):.4f}, vs panels "
              f"{vol(f.intersect(pn)):.4f}, vs rails {vol(f.intersect(ra)):.4f} mm3")
        if n in (0, N_STOPS - 1):
            asm = f.union(ra)
            worst = max(vol(mv(asm, SLIDE, dz).intersect(ring)) + vol(mv(asm, SLIDE, dz).intersect(pn))
                        for dz in (0, 1, 3, 8, 15, 30, 50, 70, 100))
            w2 = max(vol(mv(asm, ds).intersect(ring)) + vol(mv(asm, ds).intersect(pn)) for ds in (0.5, 1.0, 2.0))
            print(f"   lowered {SLIDE} mm inward of its place (0 to 100 mm up): worst overlap with ring and panels {worst:.4f}; "
                  f"pushed outward into place {w2:.4f}; straight down instead {max(vol(mv(asm, 0, dz).intersect(ring)) for dz in (2, 20, 47, 60, 92)):.2f} mm3 "
                  f"(must collide)")
    f = tilt(fu, 0)
    print(f"rails vs ring {vol(ra.intersect(ring)):.4f}, vs panels, arena board and sockets {vol(ra.intersect(pn)):.4f}; pushed 0.5 mm "
          f"further outward vs ring {vol(mv(ra, -0.5).intersect(ring)):.2f} (must collide), vs panels {vol(mv(ra, -0.5).intersect(pn)):.4f}")
    print(f"funnel between stops (7 mm down): vs rails {vol(tilt(fu.translate((0, 0, -7.0))).intersect(ra)):.3f} mm3 (the two "
          f"nubs, {NUB_H - RAIL_CLEAR:.2f} mm each); pushed up 0.5 mm at the top stop {vol(tilt(fu.translate((0, 0, 0.5))).intersect(ra)):.2f}, "
          f"down 0.6 mm at the bottom stop {vol(tilt(fu.translate((0, 0, -0.6)), N_STOPS - 1).intersect(ra)):.2f}, pulled 0.6 mm inward "
          f"{vol(mv(f, 0.6).intersect(ra)):.2f} mm3 (must all collide)")
    print(f"clip vs ring {vol(cl.intersect(ring)):.4f}, vs panels {vol(cl.intersect(pn)):.4f}, vs tab {vol(cl.intersect(ra)):.3f} mm3 "
          f"(ridge in the groove, {RIDGE - JAW_GAP - GROOVE_DEPTH:.2f} mm preload); pushed on from outside vs ring "
          f"{max(vol(mv(cl, -d).intersect(ring)) for d in (1, 2, 4, 8, 14)):.4f}; lifted 0.5 mm {vol(mv(cl, 0, 0.5).intersect(ring)):.2f} mm3 (must collide)")
    path = max(vol(mv(fc, d).intersect(ra)) + vol(mv(fc, d).intersect(pn.cut(ab))) for d in (0, 1, 2, 3.5, 5))
    print(f"foot clip: vs rails and panels, in place and while it is pushed on, {path:.4f}; vs arena board and sockets "
          f"{vol(fc.intersect(ab)):.3f} mm3 (the two grip bumps, {FC_BUMP - (FC_SLOT - BOARD_PCB_T):.2f} mm each); frame pushed 0.5 mm outward "
          f"vs board {vol(mv(ra, -0.5).intersect(ab)):.2f}, pulled 0.5 mm inward vs foot clip {vol(mv(ra, 0.5).intersect(fc)):.2f} mm3 (must both collide)")
    Lj = FC_REACH - 1.6 + 0.65            # spine to the bump
    kj = 3 * 2400.0 * (FC_U1 - FC_U0) * FC_TOP_T ** 3 / 12 / Lj ** 3
    dj = FC_BUMP - (FC_SLOT - BOARD_PCB_T)
    print(f"foot clip jaws: about {kj:.0f} N/mm each, {kj * dj:.1f} N on a 1.6 mm board, strain {150 * FC_TOP_T * dj / Lj ** 2:.2f} %; "
          f"post {POST_GAP} mm from the board edge, {S_EDGE:.2f} mm in front of the LED tops")
    bd = tilt(board())
    plug = tilt(top.box(-3.2, 3.2, sx(S_SEAT - BOARD_T), sx(S_SEAT - BOARD_T - 3.2), Z_C + BOARD_H / 2 - 4.5, 2.0))
    print(f"board on the pegs: overlap {vol(bd.intersect(f)):.3f} mm3 (press fit of the four pegs only); connector and plug "
          f"through the slot {vol(plug.intersect(f)):.4f}, vs rails {vol(plug.intersect(ra)):.4f} mm3")
    I = (RAIL_S1 - RAIL_S0) * RAIL_W ** 3 / 12
    L = -(Z_F1 - (N_STOPS - 1) * STOP_PITCH)
    print(f"rails: pressing the funnel in at mid length spreads each {RIB_H - GROOVE_CLEAR:.1f} mm, about "
          f"{192 * 2400.0 * I / L ** 3 * (RIB_H - GROOVE_CLEAR):.0f} N each")
    kw = dict(tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(f, os.path.join(HERE, "panel_shroud_10-10.step"))
    cq.exporters.export(ra, os.path.join(HERE, "shroud_rails_10-10.step"))
    cq.exporters.export(cl, os.path.join(HERE, "shroud_clip_10-10.step"))
    cq.exporters.export(fc, os.path.join(HERE, "shroud_foot_clip_10-10.step"))
    p = fc.rotate((0, 0, 0), (0, 1, 0), -90)                     # back bar on the bed, jaws up
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "shroud_foot_clip_10-10.stl"), **kw)
    p = fu.rotate((0, 0, 0), (0, 1, 0), -90)                     # back wall on the bed, mouth up
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "panel_shroud_10-10.stl"), **kw)
    p = ra.rotate((sx(RAIL_S0), 0, 0), (sx(RAIL_S0), 1, 0), -TILT).rotate((0, 0, 0), (0, 1, 0), -90)   # rails flat on the bed
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "shroud_rails_10-10.stl"), **kw)
    p = cl.rotate((0, 0, 0), (1, 0, 0), 90)                      # on its side
    cq.exporters.export(p.translate((0, 0, -p.val().BoundingBox().zmin)), os.path.join(HERE, "shroud_clip_10-10.stl"), **kw)
