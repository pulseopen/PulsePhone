"""Makes the PCBWay order files for one module: board files (zip), parts list and part positions.
Usage (KiCad's Python): make_order_files.py <module>"""
import os, sys, csv, subprocess, zipfile, tempfile, glob, re, pcbnew
T = os.path.dirname(os.path.abspath(__file__)); M = sys.argv[1]; D = os.path.join(os.path.dirname(T), M); OUT = os.path.join(D, "pcbway_order"); PCB = os.path.join(D, M+".kicad_pcb")
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
S, U = "Samsung", "UNI-ROYAL"
C10 = (S, "CL10A106MA8NRNC", "LCSC C96446", "Capacitor, 10 uF, 25 V, X5R, 20%", "0603", "")
PLUG = ("Hirose", "DF40C-34DP-0.4V(51)", "Mouser 798-DF40C-34DP-04V51", "Board-to-board plug, 34 pin, 0.4 mm", "DF40C-34DP", "On the BOTTOM side. Exact part only: it must mate with DF40C-34DS-0.4V(51) at 1.5 mm.")
P = {"ir_mod": {"J1": PLUG, "C1": C10, "C2": C10,
        "U1": ("Vishay", "TSOP75338TT", "LCSC C499550 / Newark 99R2084", "Infrared receiver, 38 kHz, top view", "SMD-4P 6.8x3 mm", "Exact part only. The TT version looks up; the TR version looks sideways and will not work."),
        "D1": ("Vishay", "VSMB2020X01", "Digi-Key / Mouser", "Infrared LED, 940 nm, gullwing leads", "2.3x2.3 mm gullwing", "Exact part only. Pad 1, next to the white dot, is the CATHODE."),
        "Q1": ("Diodes Inc.", "DMG2302U-7", "LCSC C96613", "N-channel MOSFET, 20 V", "SOT-23", ""),
        "C3": (S, "CL05B104KO5NNNC", "LCSC C1525", "Capacitor, 100 nF, 16 V, X7R, 10%", "0402", ""),
        "R1": (U, "0402WGF1000TCE", "LCSC C25076", "Resistor, 100 ohm, 1%", "0402", ""), "R2": (U, "0402WGF1000TCE", "LCSC C25076", "Resistor, 100 ohm, 1%", "0402", ""),
        "R3": (U, "0402WGF1003TCE", "LCSC C25741", "Resistor, 100 kohm, 1%", "0402", ""),
        "R4": (U, "1206W4F220JT5E", "LCSC C17958", "Resistor, 22 ohm, 1%, 0.25 W", "1206", "Must be 0.25 W or more.")},
     "audio": {"J1": PLUG, "C3": C10,
        "U1": ("Diodes Inc.", "PAM8302AAYCR", "Newark / Digi-Key", "Class D audio amplifier, mono", "U-DFN3030-8 (3x3 mm)", "Exact part only: the AS and AD versions are other packages."),
        "C4": (S, "CL05A105KA5NQNC", "LCSC C52923", "Capacitor, 1 uF, 25 V, X5R, 10%", "0402", "Do not replace with a taller part."),
        **{c: (S, "CL05B332KB5NNNC", "LCSC C26404", "Capacitor, 3.3 nF, 50 V, X7R, 10%", "0402", "") for c in ("C1", "C2")},
        **{r: (U, "0402WGF2703TCE", "LCSC C25770", "Resistor, 270 kohm, 1%", "0402", "") for r in ("R1", "R2", "R3", "R4")}}}[M]
HAND = {"LS1"}                                     # soldered by hand afterwards
os.makedirs(OUT, exist_ok=True); [os.remove(f) for f in glob.glob(OUT+"/*") if f.endswith((".zip", ".csv"))]
b = pcbnew.LoadBoard(PCB); fps = {f.GetReference(): f for f in b.GetFootprints() if not f.IsExcludedFromBOM()}
assert set(fps)-HAND == set(P), set(fps) ^ set(P)
rows = {}
for r in sorted(P, key=lambda r: (r[0], int(r[1:]))): rows.setdefault(P[r], []).append(r)
with open(os.path.join(OUT, M+"_bom.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["Item #", "Designator", "Qty", "Manufacturer", "Mfg Part #", "Distributor Part #", "Description / Value", "Package/Footprint", "Type", "Your Instructions / Notes"])
    for i, (p, rs) in enumerate(rows.items(), 1): w.writerow([i, ", ".join(rs), len(rs), *p[:5], "SMD", p[5]])
t = tempfile.mkdtemp()
subprocess.run([CLI, "pcb", "export", "gerbers", "-l", "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.SilkS,B.SilkS,Edge.Cuts", "--no-protel-ext", "-o", t+"/", PCB], check=True, stdout=subprocess.DEVNULL)
subprocess.run([CLI, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm", "-o", t+"/", PCB], check=True, stdout=subprocess.DEVNULL)
files = [f for f in sorted(os.listdir(t)) if not f.endswith(".gbrjob")]
with zipfile.ZipFile(os.path.join(OUT, M+"_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z: [z.write(os.path.join(t, f), f) for f in files]
pos = os.path.join(t, "pos.csv"); subprocess.run([CLI, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "-o", pos, PCB], check=True, stdout=subprocess.DEVNULL)
n = 0
with open(os.path.join(OUT, M+"_positions.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mfg Part #", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
    for q in csv.DictReader(open(pos)):
        if q["Ref"] in P: w.writerow([q["Ref"], P[q["Ref"]][1], P[q["Ref"]][4], q["PosX"], q["PosY"], q["Rot"], q["Side"]]); n += 1
assert n == len(P), (n, len(P))
drl = "".join(open(os.path.join(t, f)).read() for f in files if f.endswith(".drl")); hits = len(re.findall(r"^X[-\d.]+Y[-\d.]+", drl, re.M)); vias = sum(isinstance(v, pcbnew.PCB_VIA) for v in b.GetTracks())
assert hits == vias, (hits, vias)
print(M, "files:", files, "\n  holes", hits, "= vias", vias, "; parts placed by PCBWay:", n)
