#!/usr/bin/env python3
"""Generate the Optostim LED + heater driver v4.2 schematic (label-style netlist) and project files.

Usage: python3 gen_sch42.py <project dir> <v4.1 project dir>
Symbols already used in v4.1 are taken from the v4.1 schematic; new ones from the KiCad libraries.
Writes <project dir>/.gen_netlist.json for gen_pcb42.py.
"""
import re, sys, json, uuid, os, math

OUT, V41 = sys.argv[1], sys.argv[2]
NAME = "Optostim-Driver-v4.2"
OLD = "Optostim-Driver-v4-bnc"
SYMS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
REV, DATE = "v4.2-draft", "2026-12-22"
os.makedirs(OUT, exist_ok=True)
NS = uuid.UUID("6f1d3c52-1c0a-4a51-9d7b-0b1c5e0d7a42")
def U(tag): return str(uuid.uuid5(NS, tag))
ROOT = U("root")

def block(t, i):
    d = 0; j = i
    while True:
        c = t[j]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return t[i:j + 1]
        j += 1
old_sch = open("%s/%s.kicad_sch" % (V41, OLD)).read()
def from_v41(lid):
    i = old_sch.find('(symbol "%s"\n' % lid); assert i >= 0, lid
    return block(old_sch, i)
def from_lib(libfile, name, lid):
    t = open(SYMS + libfile).read()
    i = t.find('(symbol "%s"\n' % name); assert i >= 0, name
    b = block(t, i); assert "(extends" not in b, name
    return b.replace('(symbol "%s"' % name, '(symbol "%s"' % lid, 1)
def pins(blk):
    out = {}
    for m in re.finditer(r'\(pin (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([\d.]+)\).*?\(name "([^"]*)".*?\(number "([^"]*)"', blk, re.S):
        out[m.group(8)] = (float(m.group(3)), float(m.group(4)), int(m.group(5)), m.group(7))
    return out

LIBS = {l: from_v41(l) for l in (
    "Connector:USB_C_Receptacle_PowerOnly_6P", "Interface_USB:CH224K", "Device:R", "Device:C",
    "optostim-driver:BuckPuck_3021-D-E", "optostim-driver:LM358_Dual", "Connector_Generic:Conn_01x02",
    "Connector:Conn_Coaxial", "Connector:Screw_Terminal_01x02", "Transistor_FET:Q_NMOS_GSD", "Device:D_Schottky",
    "Switch:SW_SPDT", "Mechanical:MountingHole", "power:PWR_FLAG")}
LIBS["Transistor_FET:Q_PMOS_GSD"] = from_lib("Transistor_FET.kicad_sym", "Q_PMOS_GSD", "Transistor_FET:Q_PMOS_GSD")
LIBS["Reference_Voltage:CJ432"] = from_lib("Reference_Voltage.kicad_sym", "CJ432", "Reference_Voltage:CJ432")
LIBS["Connector:TestPoint"] = from_lib("Connector.kicad_sym", "TestPoint", "Connector:TestPoint")
LIBS["Device:C_Polarized"] = from_lib("Device.kicad_sym", "C_Polarized", "Device:C_Polarized")

R = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
C = "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"
SOT = "Package_TO_SOT_SMD:SOT-23"
SW = "Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q"
TP = "TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm"
TPS = "TestPoint:TestPoint_Pad_D1.5mm"
BNC = "optostim-driver:BNC_Molex_73100-0105_Horizontal"
K10, K470, N100 = {"LCSC": "C17414"}, {"LCSC": "C17709"}, {"LCSC": "C49678"}
SWP = {"MPN": "C&K OS102011MA1QN1"}

# rows: (title, y, [(ref, lib_id, value, footprint, width, {pin: net}, extra)])
ROWS = [
 ("USB-C power in, PD sink (9 V)", 75, [
  ("J1", "Connector:USB_C_Receptacle_PowerOnly_6P", "USB-C power in (PD 9 V)", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17", 50,
   {"A5": "CC_A5", "B5": "CC_B5", "A9": "VBUS", "B9": "VBUS", "A12": "GND", "B12": "GND", "SH": "GND"}, {"MPN": "HRO TYPE-C-31-M-17", "LCSC": "C283540"}),
  ("U2", "Interface_USB:CH224K", "CH224A", "Package_SO:SSOP-10-1EP_3.9x4.9mm_P1mm_EP2.1x3.3mm", 60,
   {"1": "VDD", "2": "GND", "3": "GND", "4": "DPDM", "5": "DPDM", "6": "CC_A5", "7": "CC_B5", "8": "VSENSE", "9": "CFG1", "10": None, "11": "GND"},
   {"MPN": "WCH CH224A", "LCSC": "C42459160"}),
  ("R1", "Device:R", "0R", R, 16, {"1": "VBUS", "2": "VDD"}, {"LCSC": "C17477"}),
  ("R2", "Device:R", "0R", R, 16, {"1": "VBUS", "2": "VSENSE"}, {"LCSC": "C17477"}),
  ("R3", "Device:R", "6.8k (9 V)", R, 16, {"1": "CFG1", "2": "GND"}, {"LCSC": "C17772"}),
  ("C1", "Device:C", "10uF 50V", "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder", 16, {"1": "VBUS", "2": "GND"}, {"LCSC": "C13585"}),
  ("C2", "Device:C", "1uF 50V", C, 16, {"1": "VDD", "2": "GND"}, {"LCSC": "C28323"}),
  ("#FLG01", "power:PWR_FLAG", "PWR_FLAG", "", 14, {"1": "VBUS"}, {}),
  ("#FLG02", "power:PWR_FLAG", "PWR_FLAG", "", 14, {"1": "GND"}, {}),
  ("#FLG03", "power:PWR_FLAG", "PWR_FLAG", "", 14, {"1": "VDD"}, {}),
 ]),
 ("Power switch + undervoltage lockout: VSW on above about 7.6 V, off below about 7.3 V", 130, [
  ("SW1", "Switch:SW_SPDT", "POWER", SW, 30, {"1": None, "2": "VBUS", "3": "PWR_SW"}, SWP),
  ("R13", "Device:R", "10k", R, 16, {"1": "PWR_SW", "2": "UVM"}, K10),
  ("R14", "Device:R", "10k", R, 16, {"1": "UVM", "2": "UVREF"}, K10),
  ("R15", "Device:R", "10k", R, 16, {"1": "UVREF", "2": "GND"}, K10),
  ("R16", "Device:R", "470k", R, 16, {"1": "UVREF", "2": "VSW"}, K470),
  ("C5", "Device:C", "100nF 50V", C, 16, {"1": "UVREF", "2": "GND"}, N100),
  ("U4", "Reference_Voltage:CJ432", "CJ431 (SOT-23: 1 REF, 2 K, 3 A)", SOT, 34, {"1": "UVREF", "2": "UVK", "3": "GND"}, {"MPN": "JSCJ CJ431", "LCSC": "C3113"}),
  ("R11", "Device:R", "10k", R, 16, {"1": "VBUS", "2": "UVK"}, K10),
  ("R12", "Device:R", "10k", R, 16, {"1": "UVK", "2": "PG"}, K10),
  ("C4", "Device:C", "100nF 50V", C, 16, {"1": "VBUS", "2": "PG"}, N100),
  ("Q2", "Transistor_FET:Q_PMOS_GSD", "AO3401A", SOT, 30, {"1": "PG", "2": "VBUS", "3": "VSW"}, {"MPN": "AOS AO3401A", "LCSC": "C15127"}),
  ("R17", "Device:R", "10k", R, 16, {"1": "VSW", "2": "GND"}, K10),
  ("C6", "Device:C_Polarized", "220uF 25V (optional)", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", 20, {"1": "VSW", "2": "GND"}, {}),
  ("TP5", "Connector:TestPoint", "VSW", TP, 14, {"1": "VSW"}, {}),
  ("TP1", "Connector:TestPoint", "GND", TP, 14, {"1": "GND"}, {}),
 ]),
 ("LED driver: Ctrl = Ref - (J5 center - J5 shell)", 185, [
  ("J5", "Connector:Conn_Coaxial", "LED in (BNC)", BNC, 30, {"1": "LED_IN", "2": "GND"}, {"MPN": "Molex 0731000105"}),
  ("SW2", "Switch:SW_SPDT", "LED", SW, 30, {"1": None, "2": "LED_SW", "3": "LED_IN"}, SWP),
  ("R8", "Device:R", "10k", R, 16, {"1": "LED_SW", "2": "GND"}, K10),
  ("R6", "Device:R", "470k", R, 16, {"1": "VN", "2": "LED_SW"}, K470),
  ("R7", "Device:R", "470k", R, 16, {"1": "CTRL", "2": "VN"}, K470),
  ("R4", "Device:R", "10k", R, 16, {"1": "VP", "2": "REF"}, K10),
  ("R5", "Device:R", "10k", R, 16, {"1": "VP", "2": "GND"}, K10),
  ("U3", "optostim-driver:LM358_Dual", "LM358", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 56,
   {"1": "CTRL", "2": "VN", "3": "VP", "4": "LED-", "5": "VP", "6": "U3B", "7": "U3B", "8": "VSW"}, {"MPN": "onsemi LM358DR2G", "LCSC": "C7950"}),
  ("C3", "Device:C", "100nF 50V", C, 16, {"1": "VSW", "2": "LED-"}, N100),
  ("U1", "optostim-driver:BuckPuck_3021-D-E", "BuckPuck 03021-D-E-700", "optostim-driver:BuckPuck_3021_SIP7", 56,
   {"1": "LED+", "2": "LED-", "3": "CTRL", "4": "REF", "5": "VSW", "7": "GND"}, {"MPN": "LEDdynamics 03021-D-E-700"}),
  ("J3", "Connector_Generic:Conn_01x02", "LED out (JST PH)", "Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal", 30,
   {"1": "LED+", "2": "LED-"}, {"MPN": "JST S2B-PH-K-S", "LCSC": "C157932"}),
  ("TP2", "Connector:TestPoint", "LED-", TPS, 14, {"1": "LED-"}, {}),
  ("TP3", "Connector:TestPoint", "REF", TPS, 14, {"1": "REF"}, {}),
  ("TP4", "Connector:TestPoint", "CTRL", TPS, 14, {"1": "CTRL"}, {}),
 ]),
 ("Heater switch (low side)", 240, [
  ("J6", "Connector:Conn_Coaxial", "Heater PWM in (BNC)", BNC, 30, {"1": "HEAT_PWM", "2": "GND"}, {"MPN": "Molex 0731000105"}),
  ("SW3", "Switch:SW_SPDT", "HEATER", SW, 30, {"1": None, "2": "HEAT_SW", "3": "HEAT_PWM"}, SWP),
  ("R9", "Device:R", "220R", R, 16, {"1": "HEAT_SW", "2": "HG"}, {"LCSC": "C17557"}),
  ("R10", "Device:R", "10k", R, 16, {"1": "HG", "2": "GND"}, K10),
  ("Q1", "Transistor_FET:Q_NMOS_GSD", "AO3400A", SOT, 30, {"1": "HG", "2": "GND", "3": "HEAT-"}, {"MPN": "AOS AO3400A", "LCSC": "C20917"}),
  ("D1", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", 20, {"1": "VSW", "2": "HEAT-"}, {"MPN": "SS34", "LCSC": "C8678"}),
  ("J4", "Connector:Screw_Terminal_01x02", "Heater out", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal", 30,
   {"1": "VSW", "2": "HEAT-"}, {"MPN": "Phoenix 1984617"}),
  ("TP6", "Connector:TestPoint", "HG", TPS, 14, {"1": "HG"}, {}),
  ("H1", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", 14, {}, {}),
  ("H2", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", 14, {}, {}),
 ]),
]

def snap(v): return round(v / 1.27) * 1.27
def prop(name, val, x, y, hide=False):
    val = val.replace('"', '\\"')
    return ('\t\t(property "%s" "%s"\n\t\t\t(at %.2f %.2f 0)\n%s\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n'
            % (name, val, x, y, "\t\t\t(hide yes)\n" if hide else ""))
def text(t, x, y, size, tag):
    return '\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %.2f %.2f 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n' % (t, x, y, size, size, U(tag))

body, netlist, parts, nc = [], {}, [], {}
for title, y, row in ROWS:
    y = snap(y); x = 30.0
    body.append(text(title, 25.4, y - 27, 2.0, "title" + title))
    for ref, lid, val, fpn, width, pn, extra in row:
        cx = snap(x + width / 2.0); x += width
        pp = pins(LIBS[lid])
        ys = [p[1] for p in pp.values()] or [0]
        top = y - max(ys) - 5.08; bot = y - min(ys) + 5.08
        virt = ref.startswith("#")
        s = '\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %.2f %.2f 0)\n\t\t(unit 1)\n\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom %s)\n\t\t(on_board %s)\n\t\t(in_pos_files yes)\n\t\t(dnp no)\n\t\t(uuid "%s")\n' % (
            lid, cx, y, "no" if ref[0] in "H#T" else "yes", "no" if virt else "yes", U("sym" + ref))
        s += prop("Reference", ref, cx, top - 2.54, virt) + prop("Value", val, cx, top, virt)
        s += prop("Footprint", fpn, cx, bot, True) + prop("Datasheet", "", cx, bot, True) + prop("Description", "", cx, bot, True)
        for k, v in extra.items(): s += prop(k, v, cx, bot, True)
        for num in pp: s += '\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (num, U("pin" + ref + num))
        s += '\t\t(instances\n\t\t\t(project "%s"\n\t\t\t\t(path "/%s"\n\t\t\t\t\t(reference "%s")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n' % (NAME, ROOT, ref)
        body.append(s)
        assert set(pn) == set(pp), (ref, sorted(pp), sorted(pn))
        for num, net in pn.items():
            px, py, a, pname = pp[num]
            ex, ey = cx + px, y - py
            if net is None:
                body.append('\t(no_connect\n\t\t(at %.2f %.2f)\n\t\t(uuid "%s")\n\t)\n' % (ex, ey, U("nc" + ref + num)))
                nc[ref + "." + num] = "unconnected-(%s-%s-Pad%s)" % (ref, pname, num)
                continue
            dx, dy = -round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
            lx, ly = ex + dx * 2.54, ey + dy * 2.54
            body.append('\t(wire\n\t\t(pts\n\t\t\t(xy %.2f %.2f) (xy %.2f %.2f)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                        % (ex, ey, lx, ly, U("w" + ref + num)))
            ang, just = {(-1, 0): (180, "right bottom"), (1, 0): (0, "left bottom"), (0, 1): (270, "right bottom"), (0, -1): (90, "left bottom")}[(dx, dy)]
            body.append('\t(label "%s"\n\t\t(at %.2f %.2f %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                        % (net, lx, ly, ang, just, U("l" + ref + num)))
            netlist.setdefault(net, []).append((ref, num))
        if not virt: parts.append((ref, fpn, val, U("sym" + ref), extra))

NOTES = [
 "Optostim LED + heater driver v4.2. Changes from v4.1: three slide switches (POWER, LED, HEATER); undervoltage lockout with a switched rail (VSW);",
 "BNC shells on GND (supply negative) with a differential LED input; R6/R7 raised to 470 k; test points; optional bulk capacitor C6.",
 "Power: U2 (CH224A) asks the charger for 9 V over USB PD (R3: 6.8 k = 9 V, 24 k = 12 V). U4 + Q2 connect VSW only when VBUS is above about 7.6 V and SW1 is ON; VSW drops out below about 7.3 V.",
 "U4 is a JSCJ CJ431 in SOT-23 (pin 1 REF, pin 2 cathode, pin 3 anode: NOT the TI TL431DBZ order). The symbol used is the KiCad CJ432, which has this pin order.",
 "LED: Ctrl = Ref (5 V) minus the J5 input, measured against the J5 shell. 0 V, open, or SW2 OFF = LED off; about 0.8 V starts to light; about 3.4 V and up = full current. Analog or 5 V PWM.",
 "LED- (BuckPuck control common, U3 negative supply) is NOT GND. Never join them. R5, R8 and both BNC shells return to GND; the U3 stage rejects the LED- to GND difference.",
 "Heater: J6 high (5 V) = on; low, open or SW3 OFF = off. Heater is about 10 ohm (24 V ring) run at 9 V: about 0.9 A, 8 W. Q1 switches the low side; D1 clamps lead inductance.",
 "Each switch uses pins 2 (common) and 3 only. Check with a meter which slider position closes 2-3 before labeling an enclosure.",
 "Unproven until bench tested: V(LED-) - V(GND) on a real BuckPuck, LED dark through power-up and brownout, PWM fidelity. J5/J6 footprint is drawn from Molex drawing SD-73100-0105 rev D and not yet checked against a real jack.",
]
for i, t in enumerate(NOTES): body.append(text(t.replace('"', '\\"'), 25.4, 14 + 4.2 * i, 1.6, "note%d" % i))

sch = '(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "A3")\n' % ROOT
sch += '\t(title_block\n\t\t(title "Optostim LED + Heater Driver BNC")\n\t\t(date "%s")\n\t\t(rev "%s")\n\t\t(company "Reiserlab @ Janelia | HHMI")\n\t\t(comment 1 "https://reiserlab.github.io/Fly-Lab-Gear/")\n\t\t(comment 2 "Draft: not fabricated, not bench tested")\n\t)\n' % (DATE, REV)
sch += '\t(lib_symbols\n' + "".join("\t\t" + b + "\n" for b in LIBS.values()) + '\t)\n'
sch += "".join(body)
sch += '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
open(OUT + "/%s.kicad_sch" % NAME, "w").write(sch)

pro = open("%s/%s.kicad_pro" % (V41, OLD)).read().replace(OLD, NAME)
d = json.loads(pro); d["sheets"] = [[ROOT, "Root"]]
json.dump(d, open(OUT + "/%s.kicad_pro" % NAME, "w"), indent=2)
for f in ("sym-lib-table", "fp-lib-table"): open(OUT + "/" + f, "w").write(open(V41 + "/" + f).read())
json.dump({"root": ROOT, "nets": netlist, "nc": nc, "parts": parts}, open(OUT + "/.gen_netlist.json", "w"), indent=1)
print(len(parts), "parts,", len(netlist), "nets")
for k in sorted(netlist): print("  %-9s" % k, " ".join("%s.%s" % rp for rp in netlist[k]))
