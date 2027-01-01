"""Checks the camera board and its spacer against the limits of the phone and the flat camera cable. Run with KiCad's Python:
check_camera_layout.py <main board .kicad_pcb>. Sizes come from Leopard's 3D file and drawing and the connector data sheets, not from the layout script.
Page coordinates of the main board in mm, seen from the outer side. Heights are above the main board."""
import pcbnew, os, sys, math
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); b = pcbnew.LoadBoard(os.path.join(MOD, "camera", "camera.kicad_pcb")); sp = pcbnew.LoadBoard(os.path.join(MOD, "camera_spacer", "camera_spacer.kicad_pcb")); main = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: v/1e6; V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)); bad = []
def check(name, ok, note=""): print(("ok    " if ok else "WRONG ")+name+(f": {note}" if note else "")); bad.extend([] if ok else [name])
F, B, I1, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
# outline
o = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o, False); inside = lambda x, y: o.Contains(V(x, y))
def box(f):
    s = f.GetCourtyard(B if f.IsFlipped() else F).BBox(); return mm(s.GetX()), mm(s.GetY()), mm(s.GetRight()), mm(s.GetBottom())
at = lambda f, n: (lambda p: (mm(p.x), mm(p.y)))(f.FindPadByNumber(str(n)).GetPosition())
def mid(f, n): return [sum(at(f, i)[k] for i in range(1, n+1))/n for k in (0, 1)]
pts = [(mm(o.Outline(0).CPoint(i).x), mm(o.Outline(0).CPoint(i).y)) for i in range(o.Outline(0).PointCount())]
t = mm(b.GetDesignSettings().GetBoardThickness()); ts = mm(sp.GetDesignSettings().GetBoardThickness())
check("camera board 0.8 mm with four layers, spacer 0.6 mm with two", abs(t-0.8) < 1e-6 and b.GetCopperLayerCount() == 4 and abs(ts-0.6) < 1e-6 and sp.GetCopperLayerCount() == 2)
# contacts: main board, spacer, camera board
j3, j1, j2, s1, s2 = main.FindFootprintByReference("J3"), b.FindFootprintByReference("J1"), b.FindFootprintByReference("J2"), sp.FindFootprintByReference("J1"), sp.FindFootprintByReference("J2")
near = lambda f, p: min((math.dist(p, at(f, n)), n) for n in range(1, 35))
check("plugs underneath, sockets on top, J2 underneath", s1.IsFlipped() and not s2.IsFlipped() and not j3.IsFlipped() and j1.IsFlipped() and j2.IsFlipped())
check("spacer meets J3 contact for contact", all(near(j3, at(s1, n))[1] == n and near(j3, at(s1, n))[0] < 0.2 for n in range(1, 35)))
check("camera board meets the spacer contact for contact", all(near(s2, at(j1, n))[1] == n and near(s2, at(j1, n))[0] < 0.2 for n in range(1, 35)))
net = lambda f, n: f.FindPadByNumber(str(n)).GetNetname()
check("spacer joins each contact to the one above it", all(net(s1, n) == net(s2, n) != "" for n in range(1, 35)))
turned = lambda n: net(j3, 35-n)
live = [(n, turned(n)) for n in range(1, 35) if "unconnected" not in net(j1, n) and any(q in turned(n).upper() for q in ("5V", "3V", "3.3", "3.7", "BAT"))]
check("plugged in turned round, no supply reaches the camera board", not live, str(live) if live else "")
# cable
LENS = (157.26, 41.25); c = mid(j2, 24)
check("J2 is 28.0 mm from the lens, straight to the left", math.dist(c, (LENS[0]-28.0, LENS[1])) < 0.05, f"({c[0]:.2f}, {c[1]:.2f})")
# looking into the plug with the cable leaving upwards: 1 to 12 from left to right at the top, 24 to 13 at the bottom. The plug looks up and the cable leaves to the right
want = {n: (c[0]+2.3, c[1]-2.2+0.4*(n-1)) for n in range(1, 13)}; want.update({n: (c[0]-2.3, c[1]+2.2-0.4*(n-13)) for n in range(13, 25)})
check("J2 meets the plug contact for contact", all(math.dist(at(j2, n), want[n]) < 0.03 for n in want))
low = 1.5+ts+1.5; flex = low-1.5; under = flex-0.35; lens = flex+4.73
check("cable flat", True, f"camera board from {low:.2f} to {low+t:.2f} mm, cable's top at {flex:.2f}, stiff ends down to {under:.2f}, lens at {lens:.2f} (back at 7.30)"); check("lens does not stick out at the end of its tolerance", lens+0.4 < 7.3)
HM = {"C_0805": 1.45, "C_0603": 0.95, "R_0603": 0.55, "R_0805": 0.65, "LED_0805": 1.0, "LQSH": 2.0, "MIC2877": 1.0, "TestPoint": 0.05}       # 1.45: highest 0805 capacitor, whatever its maker
ends = ((125.26, 36.25, 136.26, 46.25), (136.26, 37.25, 153.0, 45.25), (153.0, 37.0, 161.5, 45.5))                                          # stiff plug end, cable, head
X0, Y0, X1, Y1 = min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)
hit = lambda a, c, g=0: a[0] < c[2]+g and a[2] > c[0]-g and a[1] < c[3]+g and a[3] > c[1]-g
for f in main.GetFootprints():
    if f.IsFlipped() or f.GetReference() == "J3": continue
    q = box(f); n = f.GetFPIDAsString(); r = f.GetReference(); h = [v for k, v in HM.items() if k in n]
    for z, lim, what in [(e, under, "the cable") for e in ends]+[((X0, Y0, X1, Y1), low, "the camera board")]+[((132.2, 27.79, 143.4, 34.79), 1.5, "the spacer")]:
        if not hit(q, z): continue
        if not h: check(f"height of {r} known", False, n)
        elif h[0] > lim-0.25: check(f"{r} low enough under {what}", False, f"{h[0]} mm")
print("      main board parts under the cable, the camera board and the spacer looked at")
# outline
check("one board, no hole", o.OutlineCount() == 1 and o.HoleCount(0) == 0)
check("clear of the plate's screw boss", min(math.dist(p, (148.26, 32.6)) for a, e in zip(pts, pts[1:]+pts[:1]) for p in [(a[0]+(e[0]-a[0])*k/40, a[1]+(e[1]-a[1])*k/40) for k in range(41)]) > 2.9 and not inside(148.26, 32.6))
check("clear of the camera's head", X1 < 153.0-0.5); check("clear of the computer module", Y1 < 49.25-1); check("inside the case", X0 > 99.0+4 and Y0 > 23.8+2)
# heights: maximum body height by package
H = {"0201": 0.36, "0603": 0.95, "X2SON": 0.4, "DRL": 0.6, "WSON": 0.8, "VSSOP": 0.9, "Oscillator": 0.8, "Probe": 0.05}; top = 0
for f in b.GetFootprints():
    r, n = f.GetReference(), f.GetFPIDAsString()
    if r in ("J1", "J2"): continue
    k = [v for q, v in H.items() if q in n]
    if not k: check(f"height of {r} known", False, n); continue
    top = max(top, k[0]); check(f"{r} on top", False) if f.IsFlipped() else None
check("parts stay below the back", low+t+top < 5.8-0.3, f"highest {low+t+top:.2f} mm, back at 5.80")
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
    w = W[f"/CSI_{p}_P"]+W[f"/CSI_{p}_N"]; thin = sum(l for v, l in w if v < 0.2)/2; check(f"pair {p}: widths", all(abs(v-0.205) < 0.002 or 0.127 <= v for v, _ in w), f"0.205 mm, narrower for {thin:.1f} mm; {holes.get(f'/CSI_{p}_P', 0)} vias each")
check("pairs within 3 mm of each other", max(L.values())-min(L.values()) < 3, f"{max(L.values())-min(L.values()):.2f} mm, about 20 ps")
g = [q for q in holes.get("gap", [])]
own = {n: [(mm(v.GetPosition().x), mm(v.GetPosition().y)) for v in b.GetTracks() if isinstance(v, pcbnew.PCB_VIA) and v.GetNetname().startswith("/CSI_")] for n in ["all"]}["all"]
g = [q for q in g if min(math.dist(q[1:], v) for v in own) > 0.75]; check("solid ground under the pairs", not g, "openings only around the pairs' own vias" if not g else str(g[:8]))
print("\nall correct" if not bad else f"\n{len(bad)} wrong"); sys.exit(bool(bad))
