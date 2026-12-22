"""Place and route the Optostim LED + heater driver v4.2 board with KiCad's pcbnew module.

Usage: <KiCad python> gen_pcb42.py <project dir> <libraries dir> <v4.1 .kicad_pcb>
Unchanged parts and tracks are copied from the v4.1 board; changes are listed below.
Coordinates are in mm from the board's top-left corner (same frame as v4.1).
"""
import pcbnew, json, sys
from pcbnew import VECTOR2I, FromMM, ToMM

OUT, LIBDIR, V41 = sys.argv[1:4]
NAME = "Optostim-Driver-v4.2"; REV = "v4.2-draft"
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
info = json.load(open(OUT + "/.gen_netlist.json"))
OX, OY = 100.0, 80.0
W, H = 46.0, 53.5
def P(x, y): return VECTOR2I(FromMM(OX + x), FromMM(OY + y))
def XY(v): return (round(ToMM(v.x) - OX, 3), round(ToMM(v.y) - OY, 3))
F, B = pcbnew.F_Cu, pcbnew.B_Cu

old = pcbnew.LoadBoard(V41)
oldfp = {f.GetReference(): f for f in old.GetFootprints()}
board = pcbnew.BOARD()
nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); nets[n] = ni
    return nets[n]
pin2net = {(r, p): "/" + n for n, lst in info["nets"].items() for r, p in lst}
for k, v in info["nc"].items():
    r, p = k.split("."); pin2net[(r, p)] = v

def flip(fp):
    try: fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    except Exception: fp.Flip(fp.GetPosition(), False)

# new or moved parts: ref: (center, side, rotation) or (center, side, (pad, target position))
NEW = {
    "H1": ((3.0, 45.0), "F", 0), "H2": ((22.0, 44.5), "F", 0),
    "J6": ((33.6, 24.5), "F", -90), "J5": ((33.6, 40.4), "F", -90),
    "SW1": ((3.8, 51.2), "F", 0), "SW3": ((15.4, 51.2), "F", 0), "SW2": ((27.0, 51.2), "F", 0),
    "C6": ((20.6, 7.2), "F", 0),
    "TP1": ((4.0, 30.5), "B", 0), "TP2": ((21.88, 31.3), "B", 0), "TP3": ((17.2, 32.7), "B", 0),
    "TP4": ((19.42, 17.5), "B", 0), "TP5": ((14.34, 33.9), "B", 0), "TP6": ((34.3, 16.7), "B", 0),
    "Q2": ((15.5, 7.6), "B", ("3", (16.44, 7.6))),
    "C4": ((12.3, 7.5), "B", ("1", (12.3, 6.46))),
    "R12": ((12.8, 10.6), "B", ("1", (11.8, 10.6))),
    "R17": ((18.7, 5.2), "B", ("1", (18.7, 6.2))),
    "R11": ((11.3, 32.6), "B", ("2", (10.3, 32.6))),
    "U4": ((11.0, 35.6), "B", ("3", (11.94, 35.6))),
    "R14": ((8.0, 38.9), "B", ("2", (9.0, 38.9))),
    "R13": ((8.0, 41.3), "B", ("1", (9.0, 41.3))),
    "C1": ((11.1, 15.3), "B", ("1", (12.66, 15.3))),
    "R15": ((11.9, 38.9), "B", ("1", (10.9, 38.9))),
    "C5": ((11.9, 41.3), "B", ("1", (10.86, 41.3))),
    "R16": ((11.9, 43.7), "B", ("1", (10.9, 43.7))),
    "R8": ((28.0, 34.0), "B", ("1", (29.0, 34.0))),
}
fps = {}
def padpos(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == num: return XY(p.GetPosition())
for ref, fpid, val, uid, extra in info["parts"]:
    lib, name = fpid.split(":")
    fp = pcbnew.FootprintLoad((LIBDIR + "/" if lib == "optostim-driver" else STD) + lib + ".pretty", name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(val)
    fp.SetPath(pcbnew.KIID_PATH("/" + uid))
    board.Add(fp)
    if ref in NEW:
        (x, y), side, rot = NEW[ref]
        fp.SetPosition(P(x, y))
        if side == "B": flip(fp)
        if isinstance(rot, tuple):
            num, target = rot; best = None
            for r in (0, 90, 180, 270):
                fp.SetOrientationDegrees(r); q = padpos(fp, num)
                e = abs(q[0] - target[0]) + abs(q[1] - target[1])
                if best is None or e < best[0]: best = (e, r)
            assert best[0] < 0.15, (ref, best)
            fp.SetOrientationDegrees(best[1])
        else: fp.SetOrientationDegrees(rot)
    else:
        o = oldfp[ref]
        fp.SetPosition(o.GetPosition())
        if o.IsFlipped(): flip(fp)
        fp.SetOrientationDegrees(o.GetOrientationDegrees())
        a = sorted((p.GetNumber(),) + XY(p.GetPosition()) for p in fp.Pads())
        b = sorted((p.GetNumber(),) + XY(p.GetPosition()) for p in o.Pads())
        assert all(x[0] == y[0] and abs(x[1] - y[1]) < 0.02 and abs(x[2] - y[2]) < 0.02 for x, y in zip(a, b)), (ref, a, b)
    for pad in fp.Pads():
        k = (ref, pad.GetNumber())
        if k in pin2net: pad.SetNet(net(pin2net[k]))
        elif pad.GetNumber(): raise SystemExit("no net for %s.%s" % k)
    fp.Value().SetVisible(False)
    fp.Reference().SetVisible(False)
    for k, v in extra.items():
        fp.SetField(k, v); fp.GetField(k).SetVisible(False)
    fps[ref] = fp
def pad(ref, num): return padpos(fps[ref], num)
if "-v" in sys.argv:
    for ref in sorted(NEW): print(ref, {p.GetNumber(): XY(p.GetPosition()) for p in fps[ref].Pads() if p.GetNumber()})

def track(n, pts, layer, width):
    for a, b in zip(pts, pts[1:]):
        if a == b: continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(FromMM(width)); t.SetLayer(layer); t.SetNet(net("/" + n))
        board.Add(t)
def via(n, pos, dia=0.6, drill=0.3):
    v = pcbnew.PCB_VIA(board); v.SetPosition(P(*pos)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(F, B); v.SetDrill(FromMM(drill))
    try: v.SetWidth(F, FromMM(dia))
    except Exception: v.SetWidth(FromMM(dia))
    v.SetNet(net("/" + n)); board.Add(v)

# ---------------- copy v4.1 copper, dropping or renaming what changed
def key(netname, a, b): return (netname,) + tuple(sorted([a, b]))
DROP = {key(*k) for k in [
    ("/VBUS", (12.6, 9.0), (12.6, 11.76)), ("/VBUS", (12.6, 11.76), (14.34, 13.5)), ("/VBUS", (12.6, 9.0), (12.6, 2.6)),
    ("/VBUS", (7.42, 9.0), (12.6, 9.0)), ("/VBUS", (12.6, 2.6), (42.0, 2.6)), ("/VBUS", (16.92, 23.09), (12.9, 23.09)),
    ("/VBUS", (14.34, 13.5), (13.36, 15.3)),
    ("/LED-", (30.6, 37.86), (33.3, 37.86)), ("/LED-", (30.6, 38.13), (30.6, 37.86)), ("/LED-", (21.96, 13.5), (21.96, 19.42)),
    ("/LED-", (21.96, 19.42), (38.38, 19.42)), ("/LED-", (21.88, 26.91), (21.88, 30.6)), ("/LED-", (21.88, 30.6), (19.3, 30.6)),
    ("/HEAT_PWM", (33.3, 24.5), (31.0, 24.5)),
    ("/LED-", (33.3, 21.96), (38.38, 21.96)), ("/LED-", (33.3, 37.86), (38.38, 37.86)), ("/LED-", (38.38, 19.42), (38.38, 45.48)), ("/HEAT_PWM", (31.0, 24.5), (31.0, 15.5)),
]}
RENAME = {key(*k[:3]): k[3] for k in [
    ("/VBUS", (42.0, 2.6), (42.0, 5.6), "VSW"), ("/VBUS", (15.56, 20.9), (15.56, 23.09), "VSW"), ("/VBUS", (42.0, 5.6), (42.0, 9.4), "VSW"),
    ("/HEAT_PWM", (31.0, 15.5), (33.0, 13.5), "HEAT_SW"), ("/HEAT_PWM", (33.0, 13.5), (33.0, 8.6), "HEAT_SW"),
    ("/HEAT_PWM", (33.0, 8.6), (33.0, 8.6), "HEAT_SW"), ("/HEAT_PWM", (33.0, 8.6), (33.0, 10.4), "HEAT_SW"),
]}
used = set()
def find(table, k):
    for q in table:
        if q[0] == k[0] and all(abs(u - v) < 0.03 for pa, pb in zip(q[1:], k[1:]) for u, v in zip(pa, pb)): return q
for t in old.GetTracks():
    n = t.GetNetname(); a, b = XY(t.GetStart()), XY(t.GetEnd()); k = key(n, a, b)
    d = find(DROP, k)
    if n == "/LED_IN" or d: used.add(d); continue
    r = find(RENAME, k); used.add(r)
    nn = RENAME[r] if r else n[1:]
    if t.Type() == pcbnew.PCB_VIA_T: via(nn, a, ToMM(t.GetWidth(F)), ToMM(t.GetDrill()))
    else: track(nn, [a, b], t.GetLayer(), ToMM(t.GetWidth()))
missing = (DROP | set(RENAME)) - used
assert not missing, missing

# ---------------- new copper
q2, c4, r12, r17, u4 = (lambda r: {p.GetNumber(): XY(p.GetPosition()) for p in fps[r].Pads()})("Q2"), None, None, None, None
def pp(ref): return {p.GetNumber(): XY(p.GetPosition()) for p in fps[ref].Pads() if p.GetNumber()}
c4, r12, r17, u4, r11, r13, r14, r15, r16, c5, r8 = [pp(r) for r in ("C4", "R12", "R17", "U4", "R11", "R13", "R14", "R15", "R16", "C5", "R8")]
assert q2["2"][1] < q2["1"][1], q2            # source pad above gate pad
assert u4["2"][1] < u4["1"][1], u4            # cathode pad above reference pad

# VBUS: USB-C -> Q2 source, input capacitor, CH224A feed, power switch
track("VBUS", [(7.42, 9.0), (11.6, 9.0)], F, 1.2)
track("VBUS", [(11.6, 9.0), (11.6, 4.9)], F, 1.0); via("VBUS", (11.6, 4.9), 1.0, 0.5)
track("VBUS", [(11.6, 4.9), (12.3, 5.9), c4["1"]], B, 0.8)
track("VBUS", [c4["1"], (q2["2"][0], c4["1"][1]), q2["2"]], B, 0.8)
track("VBUS", [(11.6, 9.0), (11.6, 12.7), (11.8, 13.0)], F, 0.6); via("VBUS", (11.8, 13.0), 0.8, 0.4)
track("VBUS", [(11.8, 13.0), (12.4, 14.2), (12.66, 15.3), (13.36, 15.3)], B, 0.5)
track("GND", [(10.24, 15.3), (9.54, 15.3)], B, 0.5)
track("VBUS", [(11.4, 30.0), (11.4, 31.35), (12.3, 32.25), r11["1"]], B, 0.4)
track("VBUS", [(11.4, 31.35), (7.1, 31.35), (5.8, 32.65), pad("SW1", "2")], B, 0.4)
# gate drive
track("PG", [c4["2"], (q2["1"][0], c4["2"][1]), q2["1"]], B, 0.3)
track("PG", [r12["2"], (r12["2"][0], 9.6), (q2["1"][0], 8.85), q2["1"]], B, 0.3)
track("UVK", [(12.85, 12.0), (11.8, 10.95), r12["1"]], B, 0.25); via("UVK", (12.85, 12.0))
track("UVK", [(12.85, 12.0), (12.85, 34.0)], F, 0.25); via("UVK", (12.85, 34.0))
track("UVK", [(12.85, 34.0), (12.6, 33.75), (10.6, 33.75), (u4["2"][0], 34.3), u4["2"]], B, 0.25)
track("UVK", [r11["2"], (r11["2"][0], 33.75)], B, 0.25)
# VSW: switched rail
vd = (18.4, 7.6)
track("VSW", [q2["3"], vd], B, 0.8); via("VSW", vd, 1.0, 0.5)
track("VSW", [vd, (18.4, 2.6)], F, 1.2); track("VSW", [(18.4, 2.6), (42.0, 2.6)], F, 1.5)
track("VSW", [vd, (r17["1"][0], 6.7), r17["1"]], B, 0.5)
track("VSW", [pad("C6", "1"), (18.4, 7.2)], F, 0.8)
track("VSW", [q2["3"], (16.44, 10.4), (14.34, 12.5), (14.34, 13.5)], B, 0.8)
track("VSW", [(14.34, 13.5), (14.9, 14.5), (14.9, 17.5), (15.56, 18.2), (15.56, 20.9)], B, 0.4)
track("VSW", [(15.56, 23.09), (16.92, 23.09)], B, 0.4)
track("VSW", [(14.34, 13.5), (14.34, 33.9)], F, 0.5)
track("VSW", [(14.34, 33.9), (14.6, 34.5), (14.6, 42.6), (13.5, 43.7), r16["2"]], B, 0.3)
# GND
track("GND", [r17["2"], (r17["2"][0], 3.0)], B, 0.5)
track("GND", [pad("C6", "2"), (pad("C6", "2")[0], 3.0)], B, 0.8)
via("GND", (36.2, 14.3), 0.8, 0.4); track("GND", [(36.2, 14.3), (36.2, 19.0), (37.9, 20.7), (41.4, 20.7)], F, 0.6)
track("GND", [(41.4, 20.7), (41.4, 44.2)], B, 0.6)
track("GND", [(4.0, 26.6), (4.0, 30.5)], B, 0.5)
vg = (13.6, 37.6)
track("GND", [(4.0, 30.5), (4.0, 37.0), (4.6, 37.6), vg], F, 0.4); via("GND", vg)
track("GND", [vg, (13.6, 36.2), (13.0, 35.6), u4["3"]], B, 0.3)
track("GND", [vg, (12.9, 38.3), r15["2"], c5["2"]], B, 0.3)
# lockout divider
track("UVREF", [u4["1"], (u4["1"][0], 37.8), (10.9, 38.6), r15["1"], c5["1"], r16["1"]], B, 0.3)
track("UVREF", [r14["2"], r15["1"]], B, 0.3)
track("UVM", [r14["1"], r13["2"]], B, 0.3)
track("PWR_SW", [r13["1"], (9.0, 42.6), (7.8, 43.8), pad("SW1", "3")], B, 0.3)
# LED input stage
track("LED-", [(21.88, 26.91), (21.88, 29.2)], B, 0.4)
track("LED-", [(21.88, 29.2), (21.88, 31.3)], B, 0.4)
track("REF", [(16.92, 30.6), (16.92, 32.0), (17.2, 32.7)], B, 0.4)
va = (27.0, 38.9)
track("GND", [(41.4, 36.6), (39.6, 38.4), (27.5, 38.4), va], F, 0.4); via("GND", va)
track("GND", [va, (27.0, 33.6), (26.4, 33.0), (20.1, 33.0), (19.3, 32.2), (19.3, 30.6)], B, 0.3)
track("LED_SW", [pad("SW2", "2"), (29.0, 31.0), (26.8, 28.8), (24.4, 28.8)], B, 0.3)
track("LED_IN", [(33.6, 40.4), (32.5, 40.4), (31.0, 41.9), pad("SW2", "3")], B, 0.3)
# heater input
track("HEAT_SW", [(31.0, 15.5), (31.0, 21.0), (29.8, 22.2), (29.8, 34.0), (28.0, 35.8), (17.4, 35.8), pad("SW3", "2")], F, 0.3)
track("HEAT_PWM", [(33.6, 24.5), (33.6, 26.0), (31.6, 28.0), (31.6, 35.0), (29.5, 37.1), (19.4, 37.1), pad("SW3", "3")], F, 0.3)
track("HG", [(34.3, 16.0), (34.3, 16.7)], B, 0.3)

# ---------------- outline, text
def line(a, b, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(layer); s.SetWidth(FromMM(w)); board.Add(s)
for a, b in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]: line(a, b, pcbnew.Edge_Cuts)
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
def text(s, x, y, size=0.9, layer=FS, rot=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size))); t.SetTextThickness(FromMM(size * 0.15))
    if rot: t.SetTextAngleDegrees(rot)
    if layer == BS: t.SetMirrored(True)
    board.Add(t)
for item in [
    ("- LED +", 30.5, 9.75, 0.8), ("-  HEATER  +", 40.25, 10.4, 0.9),
    ("USB-C PD 9V", 1.7, 20.0, 0.9, FS, 90), ("BNC shells = GND", 4.0, 19.5, 0.85, FS, 90),
    ("HEATER PWM", 29.0, 24.5, 0.8, FS, 90), ("LED IN", 33.3, 43.4, 0.8),
    ("POWER  on >", 5.8, 48.3, 0.8), ("HEATER  on >", 17.4, 48.3, 0.8), ("LED on >", 27.6, 48.3, 0.8),
    ("HEATER PWM: 5V = on", 9.5, 39.4, 0.8), ("LED IN: 0V = off,", 9.5, 41.0, 0.8), ("3.4V and up = full", 9.5, 42.4, 0.8),
    ("C6 optional", 22.5, 1.0, 0.8), ("LOCKOUT", 9.0, 46.0, 0.8, BS), ("Q2", 15.5, 10.3, 0.8, BS),
    ("Optostim LED +", 40.0, 49.6, 0.8, BS), ("Heater " + REV, 40.0, 50.9, 0.8, BS), ("Reiserlab Janelia", 40.0, 52.2, 0.8, BS),
    ("R3: 6k8 = 9V", 22.0, 39.5, 0.8, BS), ("24k = 12V", 22.0, 40.8, 0.8, BS),
    ("GND", 4.0, 32.4, 0.8, BS), ("LED-", 24.6, 32.1, 0.8, BS), ("REF", 19.3, 34.3, 0.8, BS),
    ("CTRL", 19.42, 15.9, 0.8, BS), ("VSW", 16.3, 34.9, 0.8, BS), ("HG", 32.4, 17.4, 0.8, BS),
]: text(*item)
tb = board.GetTitleBlock()
tb.SetTitle("Optostim LED + Heater Driver BNC"); tb.SetDate("2026-12-22"); tb.SetRevision(REV); tb.SetCompany("Reiserlab @ Janelia | HHMI")
pcbnew.SaveBoard(OUT + "/%s.kicad_pcb" % NAME, board)
print("saved")
