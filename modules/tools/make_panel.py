"""Puts the infrared and audio boards on one panel and makes its PCBWay files.
Reads the two finished order folders, so run make_order_files.py for both first.
Usage: python make_panel.py   (needs: pip install shapely)"""
import csv, io, os, re, zipfile
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

MODULES = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(MODULES), "ordering", "ir_audio_panel")
NAME = "ir_audio_panel"
W, H = 60.0, 50.0                  # panel, mm. PCBWay's smallest assembly panel is 50 x 50
SLOT = 2.0                         # routed gap round each board
TAB, HOLE, PITCH, HOLES, OUTSIDE = 5.6, 0.6, 0.95, 6, 0.25   # OUTSIDE: hole centres sit this far off the board edge
# folder, suffix, shift from the module's own coordinates to the panel's, tab centres (panel x)
BOARDS = [("ir_mod", "IR", -140.97, 156.48, 17.63), ("audio", "AU", -113.78, 171.675, 44.7)]
FIDUCIALS = [(10, 6), (50, 6), (10, 44)]
TOOLING = [(4, 4), (56, 4), (4, 46), (56, 46)]
LAYERS = {"F_Cu": "Copper,L1,Top", "B_Cu": "Copper,L2,Bot", "F_Mask": "Soldermask,Top", "B_Mask": "Soldermask,Bot",
          "F_Paste": "Paste,Top", "B_Paste": "Paste,Bot", "F_Silkscreen": "Legend,Top", "B_Silkscreen": "Legend,Bot"}


def um(v): return str(round(v * 1e6))


def shift(text, dx, dy, first, tag):
    """KiCad Gerber text -> (aperture lines, drawing lines), moved, with apertures renumbered from `first`."""
    assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text
    text = re.sub(r"%T[A-Z][^%]*%\n?", "", text)                      # attributes are not needed
    text = re.sub(r"^G04[^\n]*\n", "", text, flags=re.M)
    text = re.sub(r"%AM(\w+)\*", rf"%AM\g<1>{tag}*", text)
    codes = {}
    def new(m):
        codes[m[1]] = first + len(codes)
        name = m[2] + (tag if len(m[2]) > 1 else "")
        return f"%ADD{codes[m[1]]}{name}"
    text = re.sub(r"%ADD(\d+)([A-Za-z_]\w*)", new, text)
    head, body, macro = [], [], False
    for line in text.splitlines():
        if line.startswith("%AM"): macro = True
        if macro or line.startswith("%ADD"):
            head.append(line)
            if line.endswith("%"): macro = False
            continue
        if line in ("%FSLAX46Y46*%", "%MOMM*%", "M02*", ""): continue
        if re.fullmatch(r"D\d+\*", line) and int(line[1:-1]) > 9: line = f"D{codes[line[1:-1]]}*"
        elif re.match(r"[XY]", line):
            line = re.sub(r"X(-?\d+)", lambda m: f"X{int(m[1]) + round(dx * 1e6)}", line)
            line = re.sub(r"Y(-?\d+)", lambda m: f"Y{int(m[1]) + round(dy * 1e6)}", line)
        else: assert re.match(r"(%LP[DC]\*%|G0[123]\*|G3[67]\*|G75\*)$", line), line
        body.append(line)
    return head, body, first + len(codes)


def outline(text, dx, dy):
    seg = re.findall(r"X(-?\d+)Y(-?\d+)D02\*\nX(-?\d+)Y(-?\d+)D01\*", text)
    nxt = {}
    for a, b, c, d in seg: nxt.setdefault((a, b), []).append((c, d)); nxt.setdefault((c, d), []).append((a, b))
    path = [next(iter(nxt))]
    while True:
        go = [p for p in nxt[path[-1]] if len(path) < 2 or p != path[-2]]
        if go[0] == path[0]: break
        path.append(go[0])
    assert len(path) == len(seg)
    return Polygon([(int(x) / 1e6 + dx, int(y) / 1e6 + dy) for x, y in path])


def gerber(function, head, body):
    return "\n".join([f"%TF.FileFunction,{function}*%", "%TF.FilePolarity,Positive*%", "%FSLAX46Y46*%", "%MOMM*%", "%LPD*%", "G01*", *head, *body, "M02*", ""])


def drill(kind, tools):
    s = ["M48", f"; #@! TF.FileFunction,{kind}", "FMAT,2", "METRIC", *[f"T{i}C{d:.3f}" for i, (d, _) in enumerate(tools, 1)], "%", "G90", "G05"]
    for i, (_, pts) in enumerate(tools, 1): s += [f"T{i}", *[f"X{x:.4f}Y{y:.4f}" for x, y in pts]]
    return "\n".join(s + ["M30", ""])


def main():
    zips = {b[0]: zipfile.ZipFile(os.path.join(MODULES, b[0], "pcbway_order", b[0] + "_gerbers.zip")) for b in BOARDS}
    read = lambda m, f: zips[m].read(f"{m}-{f}").decode().replace("\r\n", "\n")
    files = {}
    for layer, function in LAYERS.items():
        head, body, code = [], [], 10
        for m, tag, dx, dy, _ in BOARDS:
            h, b, code = shift(read(m, layer + ".gbr"), dx, dy, code, tag); head += h; body += ["%LPD*%", *b]
        if layer[2:] in ("Cu", "Mask"):
            head.append(f"%ADD{code}C,{1.0 if layer[2:] == 'Cu' else 2.0:.6f}*%")
            body += ["%LPD*%", f"D{code}*", *[f"X{um(x)}Y{um(y)}D03*" for x, y in FIDUCIALS]]
        files[layer + ".gbr"] = gerber(function, head, body)
    slots, bites, vias = [], [], []
    for m, _, dx, dy, tx in BOARDS:
        board = outline(read(m, "Edge_Cuts.gbr"), dx, dy); x0, y0, x1, y1 = board.bounds
        tab = box(tx - TAB / 2, y0 - 9, tx + TAB / 2, y1 + 9)
        s = board.buffer(SLOT, 32).difference(board).difference(tab)
        r = SLOT / 2 - 0.05; s = s.buffer(-r, 32).buffer(r, 32).intersection(s)     # round ends, as a router leaves them
        s = s.simplify(0.002); assert len(s.geoms) == 2; slots += s.geoms
        for y in (y0 - OUTSIDE, y1 + OUTSIDE): bites += [(tx + (i - (HOLES - 1) / 2) * PITCH, y) for i in range(HOLES)]
        assert not re.search(r"^X", read(m, "NPTH.drl"), re.M)
        text = read(m, "PTH.drl"); assert re.findall(r"^T\d+C(.*)$", text, re.M) == ["0.300"]
        vias += [(float(x) + dx, float(y) + dy) for x, y in re.findall(r"^X([-\d.]+)Y([-\d.]+)", text, re.M)]
    rings = [box(0, 0, W, H).exterior, *[s.exterior for s in slots]]
    body = ["D10*"]
    for ring in rings:
        pts = list(ring.coords); body.append(f"X{um(pts[0][0])}Y{um(pts[0][1])}D02*"); body += [f"X{um(x)}Y{um(y)}D01*" for x, y in pts[1:]]
    files["Edge_Cuts.gbr"] = gerber("Profile,NP", ["%ADD10C,0.050000*%"], body)
    files["PTH.drl"] = drill("Plated,1,2,PTH", [(0.3, vias)])
    files["NPTH.drl"] = drill("NonPlated,1,2,NPTH", [(HOLE, bites), (2.0, TOOLING)])
    os.makedirs(OUT, exist_ok=True)
    with zipfile.ZipFile(os.path.join(OUT, NAME + "_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f, t in files.items(): z.writestr(zipfile.ZipInfo(f"{NAME}-{f}", (2026, 12, 30, 0, 0, 0)), t)
    rows, pos = {}, []
    for m, tag, dx, dy, _ in BOARDS:
        d = os.path.join(MODULES, m, "pcbway_order", m)
        for q in csv.DictReader(open(d + "_bom.csv", encoding="utf-8-sig")):
            key = tuple(q[k] for k in list(q)[3:]); rows.setdefault(key[:2], [key, []])
            old = rows[key[:2]][0]; assert old[:6] == key[:6], (old, key)
            if key[6] != old[6]: rows[key[:2]][0] = old[:6] + (old[6] or key[6],) + old[7:]
            rows[key[:2]][1] += [f"{r}_{tag}" for r in q["Designator"].split(", ")]
        for q in csv.DictReader(open(d + "_positions.csv")):
            pos.append([f"{q['Designator']}_{tag}", q["Mfg Part #"], q["Package"], f"{float(q['Mid X']) + dx:.4f}", f"{float(q['Mid Y']) + dy:.4f}", q["Rotation"], q["Layer"]])
    with open(os.path.join(OUT, NAME + "_bom.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Item #", "Designator", "Qty", "Manufacturer", "Mfg Part #", "Distributor Part #", "Description / Value", "Package/Footprint", "Type", "Your Instructions / Notes"])
        for i, (key, refs) in enumerate(rows.values(), 1): w.writerow([i, ", ".join(refs), len(refs), *key])
    with open(os.path.join(OUT, NAME + "_positions.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mfg Part #", "Package", "Mid X", "Mid Y", "Rotation", "Layer"]); w.writerows(pos)
    print(len(vias), "vias,", len(bites), "break holes,", len(rows), "different parts,", len(pos), "parts per panel")


if __name__ == "__main__": main()
