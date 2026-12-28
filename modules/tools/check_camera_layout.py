"""Checks the camera board against the limits of the phone and the camera cable. Run with KiCad's Python.
The numbers come from the brief (codex_jobs/briefs/08), not from the layout script. Page coordinates in mm, seen from the outer side."""
import pcbnew, os, sys, math
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else os.path.join(MOD, "camera", "camera.kicad_pcb"))
mm = lambda v: v/1e6; V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)); bad = []
def check(name, ok, note=""): print(("ok    " if ok else "WRONG ")+name+(f": {note}" if note else "")); bad.extend([] if ok else [name])
F, B, I1, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
# outline
o = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o, False); inside = lambda x, y: o.Contains(V(x, y))
LIMIT = [(131.88, 27.77), (162.97, 27.77), (162.97, 46.98), (136.47, 46.98), (136.47, 36.58), (131.88, 36.58)]
def within(x, y, t=0.03):
    return 131.88-t <= x <= 162.97+t and 27.77-t <= y <= 46.98+t and (y <= 36.58+t or x >= 136.47-t)
pts = [(mm(o.Outline(0).CPoint(i).x), mm(o.Outline(0).CPoint(i).y)) for i in range(o.Outline(0).PointCount())]
check("one board, one hole", o.OutlineCount() == 1 and o.HoleCount(0) == 1); check("outline inside the largest allowed", all(within(*p) for p in pts))
check("thickness 1.0, four layers", abs(mm(b.GetDesignSettings().GetBoardThickness())-1) < 1e-6 and b.GetCopperLayerCount() == 4)
check("long top edge kept", all(inside(x/10, 27.9) for x in range(1325, 1625)))
h = o.Hole(0, 0); hx = [mm(h.CPoint(i).x) for i in range(h.PointCount())]; hy = [mm(h.CPoint(i).y) for i in range(h.PointCount())]
check("lens hole 9.2 x 9.2 at (157.26, 41.25)", max(abs(min(hx)-152.66), abs(max(hx)-161.86), abs(min(hy)-36.65), abs(max(hy)-45.85)) < 0.02)
grid = lambda x0, y0, x1, y1, s=0.1: [(x0+i*s, y0+j*s) for i in range(int((x1-x0)/s)+1) for j in range(int((y1-y0)/s)+1)]
check("open for the cable turn", not any(inside(x, y) for x, y in grid(136.6, 35.75, 141.95, 46.9)))
# connectors
j1, j2 = b.FindFootprintByReference("J1"), b.FindFootprintByReference("J2"); at = lambda f, n: (lambda p: (mm(p.x), mm(p.y)))(f.FindPadByNumber(str(n)).GetPosition())
c = [sum(at(j1, n)[k] for n in range(1, 35))/34 for k in (0, 1)]; check("J1 on the underside at (137.80, 31.29)", j1.IsFlipped() and math.dist(c, (137.80, 31.29)) < 0.02)
c = [sum(at(j2, n)[k] for n in range(1, 25))/24 for k in (0, 1)]; check("J2 on top at (148.76, 41.25), pins 1 to 12 away from the lens", not j2.IsFlipped() and math.dist(c, (148.76, 41.25)) < 0.05 and all(at(j2, n)[0] < 148 for n in range(1, 13)) and all(at(j2, n)[0] > 149 for n in range(13, 25)))
check("only J1 on the underside", [f.GetReference() for f in b.GetFootprints() if f.IsFlipped()] == ["J1"])
# heights: maximum body height by package
H = {"0201": 0.36, "0603": 0.95, "X2SON": 0.4, "DRL": 0.6, "WSON": 0.8, "VSSOP": 0.9, "Oscillator": 0.8, "Probe": 0.05}
for f in b.GetFootprints():
    r, n = f.GetReference(), f.GetFPIDAsString()
    if r in ("J1", "J2"): continue
    k = [v for q, v in H.items() if q in n]
    if not k: check(f"height of {r} known", False, n); continue
    s = f.GetCourtyard(F).BBox(); x0, y0, x1, y1 = mm(s.GetX()), mm(s.GetY()), mm(s.GetRight()), mm(s.GetBottom())
    if k[0] > 0.6 and x0 < 153.3 and x1 > 142 and y0 < 46.8 and y1 > 35.7: check(f"{r} low enough under the cable", False, f"{k[0]} mm")
    if k[0] > 0.7 and math.hypot(max(x0-148.26, 148.26-x1, 0), max(y0-32.6, 32.6-y1, 0)) < 2.7: check(f"{r} clear of the screw boss", False, f"{k[0]} mm")
print("      heights under the cable and by the screw boss looked at")
via_open = [v for v in b.GetTracks() if isinstance(v, pcbnew.PCB_VIA) and not v.IsTented(pcbnew.B_Mask)]; check("vias covered on the underside", not via_open, f"{len(via_open)} open" if via_open else "")
# camera pairs
L = {}; W = {}; holes = {}
zone = {l: [z for z in b.Zones() if z.IsOnLayer(l) and z.GetNetname() == "/GND"] for l in (I1, I2)}
for t in b.GetTracks():
    n = t.GetNetname()
    if not n.startswith("/CSI_"): continue
    if isinstance(t, pcbnew.PCB_VIA): holes[n] = holes.get(n, 0)+1; continue
    l = mm(t.GetLength()); L[n] = L.get(n, 0)+l; W.setdefault(n, []).append((mm(t.GetWidth()), l)); check("pair on an outer layer", t.GetLayer() in (F, B)) if t.GetLayer() not in (F, B) else None
    ref = I1 if t.GetLayer() == F else I2; a, e = t.GetStart(), t.GetEnd(); k = max(1, int(l/0.1))
    for i in range(k+1):
        x, y = mm(a.x+(e.x-a.x)*i/k), mm(a.y+(e.y-a.y)*i/k)
        if not any(z.HitTestFilledArea(ref, V(x, y), 0) for z in zone[ref]): holes.setdefault("gap", []).append((n, round(x, 1), round(y, 1)))
for p in ("CLK", "0", "1"):
    a, e = L[f"/CSI_{p}_P"], L[f"/CSI_{p}_N"]; check(f"pair {p}: P and N within 0.15 mm", abs(a-e) < 0.15, f"{a:.3f} and {e:.3f} mm")
    w = W[f"/CSI_{p}_P"]+W[f"/CSI_{p}_N"]; thin = sum(l for v, l in w if v < 0.2)/2; check(f"pair {p}: widths", all(abs(v-0.205) < 0.002 or 0.127 <= v for v, _ in w), f"0.205 mm, narrower for {thin:.1f} mm between the pads of J1; {holes[f'/CSI_{p}_P']} via each")
check("pairs within 1 mm of each other", max(L.values())-min(L.values()) < 1, f"{max(L.values())-min(L.values()):.2f} mm")
g = [q for q in holes.get("gap", [])]
own = {n: [(mm(v.GetPosition().x), mm(v.GetPosition().y)) for v in b.GetTracks() if isinstance(v, pcbnew.PCB_VIA) and v.GetNetname().startswith("/CSI_")] for n in ["all"]}["all"]
g = [q for q in g if min(math.dist(q[1:], v) for v in own) > 0.75]; check("solid ground under the pairs", not g, "openings only around the pairs' own vias" if not g else str(g[:8]))
print("\nall correct" if not bad else f"\n{len(bad)} wrong"); sys.exit(bool(bad))
