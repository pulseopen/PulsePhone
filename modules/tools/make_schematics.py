"""Draws the module schematics from the tables below.
Run with KiCad 10 installed: python modules/tools/make_schematics.py
It overwrites the .kicad_sch files, so stop using it once a schematic is edited by hand."""
import re, uuid, os, sys, json
LIB = r"C:/Program Files/KiCad/10.0/share/kicad/symbols"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NS = uuid.UUID("6f0a3c5e-0d1b-4c8e-9a53-5b1f6f0e7a10")

IRRX = '''(symbol "TSOP75338" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
 (property "Reference" "U" (at -7.62 8.89 0) (effects (font (size 1.27 1.27)) (justify left)))
 (property "Value" "TSOP75338" (at -7.62 6.35 0) (effects (font (size 1.27 1.27)) (justify left)))
 (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (property "Datasheet" "https://www.vishay.com/docs/82495/tsop753.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (property "Description" "38 kHz infrared receiver, 2.0 to 5.5 V, SMD" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
 (symbol "TSOP75338_0_1" (rectangle (start -7.62 5.08) (end 5.08 -5.08) (stroke (width 0.254) (type default)) (fill (type background))))
 (symbol "TSOP75338_1_1"
  (pin power_in line (at 7.62 2.54 180) (length 2.54) (name "VS" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
  (pin output line (at 7.62 0 180) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
  (pin power_in line (at 7.62 -2.54 180) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
  (pin power_in line (at -2.54 -7.62 90) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))))'''

def libsym(lib, name):
    if lib == "PulseModules" and name == "TSOP75338": return IRRX
    if lib == "PulseModules":   # KiCad's PAM8302AAY plus the metal pad underneath (pad 9)
        t = libsym("Amplifier_Audio", name); i = t.rindex("(pin ")
        return t[:i] + '(pin passive line (at 0 -10.16 90) (length 2.54) (hide yes) (name "GND" (effects (font (size 1.27 1.27)))) (number "9" (effects (font (size 1.27 1.27)))))\n' + t[i:]
    s = open(f"{LIB}/{lib}.kicad_sym", encoding="utf8").read()
    i = s.index(f'\n\t(symbol "{name}"') + 2
    d = 0; q = False
    for j in range(i, len(s)):
        c = s[j]
        if c == '"' and s[j-1] != "\\": q = not q
        if not q:
            d += (c == "(") - (c == ")")
            if d == 0: return s[i:j+1]

def pins(sym):
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)(.*?)\(number "([^"]+)"', sym, re.S):
        out[m[5]] = (float(m[1]), float(m[2]), int(m[3]))
    return out

EFF = "(effects (font (size 1.27 1.27))%s)"
f = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") or "0"

class Sheet:
    def __init__(s, name, title, notes):
        s.name, s.title, s.notes = name, title, notes
        s.libs, s.items, s.n = {}, [], 0
        s.root = s.u("root")
    def u(s, k="x"):
        s.n += 1; return str(uuid.uuid5(NS, f"{s.name}/{k}/{s.n}"))
    def text(s, x, y, t, size=1.27):
        t = t.replace("\n", "\\n")
        s.items.append(f'(text "{t}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size})) (justify left top)) (uuid "{s.u()}"))')
    def sym(s, lib, name, ref, value, x, y, rot=0, fp="", extra=None, rp=None, vp=None, hide=False, bom=True):
        key = f"{lib}:{name}"
        if key not in s.libs: s.libs[key] = libsym(lib, name)
        P = pins(s.libs[key])
        small = len(P) <= 3
        rp = rp or ((x+2.54, y-1.27) if small else (x-5.08, y-13.97))
        vp = vp or ((x+2.54, y+1.27) if small else (x-5.08, y-11.43))
        if rot in (90, 270) and lib != "power":   # KiCad draws rotated text right-aligned
            rp, vp = (rp[0]+1.25*len(ref), rp[1]), (vp[0]+1.25*len(value), vp[1])
        b = "yes" if bom else "no"
        a = 90 if rot in (90, 270) else 0
        o = [f'(symbol (lib_id "{key}") (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom {b}) (on_board yes) (dnp no) (uuid "{s.u()}")']
        def prop(k, v, px, py, h): o.append(f'(property "{k}" "{v}" (at {f(px)} {f(py)} {a}) {EFF % (" (justify left)" + (" (hide yes)" if h else ""))})')
        prop("Reference", ref, *rp, ref.startswith("#")); prop("Value", value, *vp, hide)
        prop("Footprint", fp, x, y, True); prop("Datasheet", "", x, y, True)
        for k, v in (extra or {}).items(): prop(k, v, x, y, True)
        for n in P: o.append(f'(pin "{n}" (uuid "{s.u()}"))')
        o.append(f'(instances (project "{s.name}" (path "/{s.root}" (reference "{ref}") (unit 1)))))')
        s.items.append("\n".join(o))
        out = {}
        for n, (px, py, pa) in P.items():
            t = {0: (px, py), 90: (-py, px), 180: (-px, -py), 270: (py, -px)}[rot]
            d = (pa + rot + 180) % 360           # direction away from the body
            out[n] = (round(x+t[0], 4), round(y-t[1], 4), {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[d])
        return out
    def wire(s, a, b):
        s.items.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{s.u()}"))')
    PWR = {"+3V3": "+3V3", "+5V": "+5V", "+BATT": "+BATT", "GND": "GND"}
    def net(s, p, net, L=2.54):
        x, y, d = p
        if net is None:
            s.items.append(f'(no_connect (at {f(x)} {f(y)}) (uuid "{s.u()}"))'); return
        e = (x+d[0]*L, y+d[1]*L); s.wire((x, y), e)
        if net in s.PWR:
            up = {(0,-1): 0, (1,0): 270, (0,1): 180, (-1,0): 90}[d]
            rot = (up + 180) % 360 if net == "GND" else up
            k = 5.08 if d[0] else 3.81
            vx, vy = (e[0]+2.8+1.25*len(net) if d[0] > 0 else e[0]-2.8, e[1]) if d[0] else (e[0]-2.2, e[1]+d[1]*k)
            s.n += 1
            s.sym("power", net, f"#PWR{s.n:04d}", net, e[0], e[1], rot, rp=e, vp=(vx, vy), hide=False)
            # keep value text horizontal
            s.items[-1] = re.sub(r'(\(property "Value" "[^"]*" \(at \S+ \S+) \d+\)', lambda m: m[1] + f" {rot if rot in (90,270) else 0})", s.items[-1])
        else:
            a, j = {(1,0): (0,"left"), (-1,0): (180,"right"), (0,-1): (90,"left"), (0,1): (270,"right")}[d]
            s.items.append(f'(label "{net}" (at {f(e[0])} {f(e[1])} {a}) {EFF % f" (justify {j} bottom)"} (uuid "{s.u()}"))')
    def part(s, lib, name, ref, value, x, y, nets, rot=0, fp="", **k):
        P = s.sym(lib, name, ref, value, x, y, rot, fp, **k)
        assert set(nets) == set(P), (ref, set(P) ^ set(nets))
        for n, v in nets.items():
            if v != "stacked": s.net(P[n], v)
    def flag(s, net, x, y):
        s.n += 1
        P = s.sym("power", "PWR_FLAG", f"#FLG{s.n:04d}", "PWR_FLAG", x, y, 0, rp=(x, y), vp=(x-5, y-5.08))
        s.net((x, y, (0, 1)), net)
    def plug(s, nets):
        n = {str(i): None for i in range(1, 35)}; n.update({str(k): v for k, v in nets.items()}); n["MP"] = "GND"
        s.part("Connector_Generic_MountingPin", "Conn_02x17_Odd_Even_MountingPin", "J1", "DF40C-34DP-0.4V(51)", 63.5, 88.9, n,
               fp="Connector_Hirose_DF40:Hirose_DF40C-34DP-0.4V_2x17-1MP_P0.4mm", extra={"MPN": "DF40C-34DP-0.4V(51)"},
               rp=(58.42, 60.96), vp=(58.42, 63.5))
    def save(s):
        d = os.path.join(ROOT, s.name); os.makedirs(d, exist_ok=True)
        s.text(20, 20, s.title, 2.54)
        for x, y, t in s.notes: s.text(x, y, t)
        libs = "\n".join(v.replace(f'(symbol "{k.split(":")[1]}"', f'(symbol "{k}"', 1) for k, v in s.libs.items())
        open(os.path.join(d, s.name + ".kicad_sch"), "w", encoding="utf8", newline="\n").write(
            f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{s.root}") (paper "A4")\n'
            f'(title_block (title "{s.title}") (date "2026-12-27") (rev "0.1") (company "PulsePhone"))\n(lib_symbols\n{libs})\n'
            + "\n".join(s.items) + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n')
        pro = os.path.join(d, s.name + ".kicad_pro")
        if not os.path.exists(pro): json.dump({"meta": {"filename": s.name + ".kicad_pro", "version": 3}}, open(pro, "w"), indent=2)
        own = [v for k, v in s.libs.items() if k.startswith("PulseModules")]
        if own:
            open(os.path.join(d, "PulseModules.kicad_sym"), "w", newline="\n").write('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n' + "\n".join(own) + "\n)\n")
            open(os.path.join(d, "sym-lib-table"), "w", newline="\n").write('(sym_lib_table\n  (version 7)\n  (lib (name "PulseModules")(type "KiCad")(uri "${KIPRJMOD}/PulseModules.kicad_sym")(options "")(descr ""))\n)\n')
        open(os.path.join(d, "fp-lib-table"), "w", newline="\n").write('(fp_lib_table\n  (version 7)\n  (lib (name "PulseModules")(type "KiCad")(uri "${KIPRJMOD}/../PulseModules.pretty")(options "")(descr ""))\n)\n')

R = lambda s, ref, v, x, y, a, b, fp="0402_1005", rot=0, **e: s.part("Device", "R", ref, v, x, y, {"1": a, "2": b}, rot, f"Resistor_SMD:R_{fp}Metric", extra=e)
C = lambda s, ref, v, x, y, a, b, fp="0402_1005", **e: s.part("Device", "C", ref, v, x, y, {"1": a, "2": b}, 0, f"Capacitor_SMD:C_{fp}Metric", extra=e)

def ir_mod():
    s = Sheet("ir_mod", "PulsePhone infrared mod module", [
        (20, 27, "Plugs into J8 on the main board. Also the template for other mods."),
        (25, 132, "Plug rules:\n- Pins 14 to 34 stay unconnected. If the module is turned by 180 degrees, they meet the main board's signals and supplies.\n- Pins 9 and 10 share the touch screen's I2C bus. No strong pull-ups here, and never hold the bus low.\n- 3V3, 5V and BAT are each limited to 0.2 A by fuses on the main board."),
        (120, 34, "Receiver: OUT is low while a 38 kHz signal arrives. It has its own 30k pull-up."),
        (120, 88, "Sender: PWM1 on GPIO1_IO01 makes the 38 kHz carrier. R3 keeps the LED off during start-up.\nR4 limits the LED to about 90 mA, below its 100 mA continuous limit, so a software fault can't burn it."),
        (120, 142, "Spare solder pads for other mods")])
    s.plug({1: "+3V3", 2: "+5V", 4: "GND", 5: "MOD_TX", 6: "MOD_RX", 7: "GND", 8: "GND", 9: "I2C_SDA", 10: "I2C_SCL", 11: "IR_TX", 12: "GND", 13: "IR_RX"})
    s.part("PulseModules", "TSOP75338", "U1", "TSOP75338TT", 134.62, 60.96, {"2": "IR_VS", "3": "IR_RX", "1": "GND", "4": "GND"}, fp="PulseModules:Vishay_TSOP75xxxTT_TopView", extra={"MPN": "TSOP75338TT"}, rp=(127, 52.07), vp=(127, 54.61))
    R(s, "R1", "100", 170.18, 55.88, "+3V3", "IR_VS"); C(s, "C1", "10uF", 193.04, 55.88, "IR_VS", "GND", "0603_1608", Voltage="10V X5R")
    R(s, "R2", "100", 134.62, 114.3, "IR_TX", "IR_GATE"); R(s, "R3", "100k", 154.94, 114.3, "IR_GATE", "GND")
    s.part("Transistor_FET", "Q_NMOS_GSD", "Q1", "DMG2302U", 187.96, 129.54, {"1": "IR_GATE", "2": "GND", "3": "LED_K"}, fp="Package_TO_SOT_SMD:SOT-23", extra={"MPN": "DMG2302U-7"}, rp=(194.31, 128.27), vp=(194.31, 130.81))
    s.part("Device", "LED", "D1", "VSMB2020X01", 220.98, 114.3, {"1": "LED_K", "2": "LED_A"}, 90, fp="PulseModules:Vishay_VSMB2020X01", extra={"MPN": "VSMB2020X01"}, rp=(224.79, 113.03), vp=(224.79, 115.57))
    R(s, "R4", "22", 246.38, 114.3, "+3V3", "LED_A", "1206_3216", Power="0.25W")
    C(s, "C2", "10uF", 170.18, 114.3, "+3V3", "GND", "0603_1608", Voltage="10V X5R"); C(s, "C3", "100nF", 266.7, 114.3, "+3V3", "GND")
    for i, n in enumerate(["+3V3", "+5V", "GND", "I2C_SDA", "I2C_SCL", "MOD_TX", "MOD_RX"]):
        s.part("Connector", "TestPoint", f"TP{i+1}", n.strip("+"), 124.46+i*20.32, 152.4, {"1": n}, fp="PulseModules:SolderPad_1.5x1.5mm", bom=False)
    for i, n in enumerate(["+3V3", "+5V", "GND", "IR_VS"]): s.flag(n, 30.48+i*15.24, 165.1)
    s.save()

def audio():
    s = Sheet("audio", "PulsePhone audio module", [
        (20, 27, "Plugs into J5 on the main board. One speaker, no microphone in this version."),
        (25, 132, "Plug rules:\n- Pins 13 and 14 are reserved for a microphone (clock and data). Leave them open.\n- 3V3 and 5V are not used. The amplifier runs from the regulated 3.8 V rail (BAT).\n- J1 pin 11 is pulled to ground on the main board (R41), so the amplifier starts switched off."),
        (120, 34, "Left and right are mixed by R1 and R2. The line output reaches 2.1 Vrms, so 270k keeps the\nspeaker near 0.6 W, below its 0.7 W rating."),
        (120, 88, "C1 and C2 cut sound below about 330 Hz, which this small speaker can't play and which would strain it.\nR3 and R4 match the input on the other side."),
        (120, 152, "Keep the speaker tracks short and side by side. Do not connect either one to ground.\nCut the speaker's two wires short and solder them to the pads on the underside: red to plus (pin 1), black to minus (pin 2).")])
    s.plug({3: "+BATT", 4: "GND", 5: "GND", 6: "GND", 7: "GND", 8: "AUD_L", 9: "AUD_R", 10: "GND", 11: "AMP_EN", 12: "GND"})
    R(s, "R1", "270k", 124.46, 60.96, "AUD_L", "MIX"); R(s, "R2", "270k", 144.78, 60.96, "AUD_R", "MIX")
    C(s, "C1", "3.3nF", 165.1, 60.96, "MIX", "IN_P", Voltage="50V X7R")
    R(s, "R3", "270k", 187.96, 60.96, "GND", "REF"); R(s, "R4", "270k", 205.74, 60.96, "GND", "REF")
    C(s, "C2", "3.3nF", 226.06, 60.96, "REF", "IN_N", Voltage="50V X7R")
    s.part("PulseModules", "PAM8302AAY", "U1", "PAM8302AAY", 144.78, 124.46, {"1": "AMP_EN", "2": None, "3": "IN_P", "4": "IN_N", "5": "SPK_P", "6": "+BATT", "7": "GND", "8": "SPK_N", "9": "stacked"},
           fp="PulseModules:Diodes_U-DFN3030-8_TypeE", extra={"MPN": "PAM8302AAYCR"}, rp=(149.86, 111.76), vp=(149.86, 114.3))
    C(s, "C3", "10uF", 187.96, 124.46, "+BATT", "GND", "0603_1608", Voltage="10V X5R"); C(s, "C4", "1uF", 205.74, 124.46, "+BATT", "GND", Voltage="10V X5R")
    s.part("Device", "Speaker", "LS1", "CMS-15113-078L100", 241.3, 121.92, {"1": "SPK_P", "2": "SPK_N"}, fp="PulseModules:Speaker_SameSky_CMS-15113-078L100_WiresUnderneath", extra={"MPN": "CMS-15113-078L100"}, rp=(246.38, 121.92), vp=(246.38, 124.46))
    for i, n in enumerate(["+BATT", "GND"]): s.flag(n, 30.48+i*15.24, 165.1)
    s.save()

def display_adapter():
    s = Sheet("display_adapter", "PulsePhone display adapter", [
        (20, 27, "Plugs into J4 on the main board. Carries the screen signals to Khadas's own TS050 driver board, for testing on the desk."),
        (20, 34, "DANGER: turned by 180 degrees, this module shorts 5V and 3.3V to ground. Its outline must keep it from being plugged in that way."),
        (120, 41, "J2 and J3 copy J11 and J13 of the Khadas VIM3 (schematic V1.2), pin by pin.\nUse the one-piece VIM3 cable from the screen's box (TS050_FPC_V11). It joins pin 1 to pin 1."),
        (25, 132, "Plug rules:\n- BAT (pin 26) is not used.\n- 5V uses three contacts, because each one\n  carries only 0.3 A.\n- The main board has the I2C pull-ups."),
        (120, 147, "R1 keeps the driver board switched on. The backlight is dimmed and turned off with DISP_BL_PWM.")])
    g = {n: "GND" for n in (3, 4, 7, 8, 11, 12, 15, 16, 19, 20, 25)}
    s.plug({**g, 1: "DSI_CLK_P", 2: "DSI_CLK_N", 5: "DSI_0_P", 6: "DSI_0_N", 9: "DSI_1_P", 10: "DSI_1_N", 13: "DSI_2_P", 14: "DSI_2_N", 17: "DSI_3_P", 18: "DSI_3_N",
            21: "TP_SDA", 22: "TP_SCL", 23: "+5V", 24: "+3V3", 27: "DISP_BL_PWM", 28: "LCD_RST", 29: "TP_RST", 30: "TP_INT", 31: "+5V", 32: "+5V"})
    j2 = ["GND", "DSI_3_N", "DSI_3_P", "GND", "DSI_2_N", "DSI_2_P", "GND", "DSI_CLK_N", "DSI_CLK_P", "GND", "DSI_1_N", "DSI_1_P", "GND", "DSI_0_N", "DSI_0_P", "GND",
          "+3V3", "+3V3", "LCD_EN", "LCD_RST", "DISP_BL_PWM"] + ["GND"]*4 + ["+5V"]*5
    s.part("Connector_Generic_MountingPin", "Conn_01x30_MountingPin", "J2", "FH34SRJ-30S-0.5SH(50)", 157.48, 93.98, {**{str(i+1): n for i, n in enumerate(j2)}, "MP": "GND"},
           fp="PulseModules:Hirose_FH34SRJ-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal", extra={"MPN": "FH34SRJ-30S-0.5SH(50)"}, rp=(161.29, 91.44), vp=(161.29, 93.98))
    j3 = ["+3V3", "+3V3", "TP_SDA", "TP_SCL", "GND", "TP_INT", "TP_RST", None, None, "GND"]
    s.part("Connector_Generic_MountingPin", "Conn_01x10_MountingPin", "J3", "FH34SRJ-10S-0.5SH(50)", 233.68, 71.12, {**{str(i+1): n for i, n in enumerate(j3)}, "MP": "GND"},
           fp="PulseModules:Hirose_FH34SRJ-10S-0.5SH_1x10-1MP_P0.50mm_Horizontal", extra={"MPN": "FH34SRJ-10S-0.5SH(50)"}, rp=(237.49, 69.85), vp=(237.49, 72.39))
    s.text(212, 98, "Pin 9 is 1.8 V on the VIM3. Khadas's\nscreen board does not fit the part that\nwould use it, so it stays open here.")
    for i, (ref, v, n, fp, vt) in enumerate([("C1", "10uF", "+5V", "0805_2012", "16V X5R"), ("C2", "100nF", "+5V", "0402_1005", "16V X7R"), ("C3", "10uF", "+3V3", "0603_1608", "10V X5R"), ("C4", "100nF", "+3V3", "0402_1005", "16V X7R")]):
        C(s, ref, v, 208.28+i*17.78, 114.3, n, "GND", fp, Voltage=vt)
    R(s, "R1", "10k", 129.54, 160.02, "+3V3", "LCD_EN")
    for i, n in enumerate(["+3V3", "+5V", "GND"]): s.flag(n, 30.48+i*15.24, 165.1)
    s.save()

if __name__ == "__main__":
    ir_mod(); audio(); display_adapter()
