"""Lays out the camera board. Run with KiCad's Python. Page coordinates of the main board, seen from the top (outer) side.
Parts sit where place_camera.txt says; the three camera pairs are laid by hand below. The other tracks come from
camera_routes.txt. Delete that file to route again: SEED=1 CORE=1 SECS=35 found it."""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_lib as L
from layout_lib import *
from layout_display import offset, track, via, inner, widen, W, S
OUT = [(124.9, 27.77), (145.2, 27.77), (145.2, 35.6), (151.4, 35.6), (151.4, 46.98), (124.9, 46.98)]   # the corner at the top right leaves room for the plate's screw boss
OUT_R = [.8, .8, .8, .8, .8, .8]
J1_AT, J2_AT = (137.80, 31.29), (129.26, 41.25)            # J2 sits 28.0 mm from the middle of the lens, on the underside
F, B = 0, 1
def length(items): return sum(math.dist(i[1:3], i[3:5]) for i in items)
def solve(f, lo, hi, want=0.0):                              # f rises with its argument
    for _ in range(60):
        c = (lo+hi)/2
        if f(c) < want: lo = c
        else: hi = c
    return (lo+hi)/2
def pairs():
    """Lane 1 stays on the back: out of J1 to the left between its pad rows, then down into J2 between its pad columns.
    Lane 0 and the clock change to the front at J1, run down and left above the ground layer, and come back beside J2's left column."""
    P1, P2 = J1_AT[1]-1.355, J1_AT[1]+1.355; d = (W+S)/2; fx = {}; x0, y0 = J2_AT; L_, R_ = x0-2.3, x0+2.3
    def lane1(x):                                            # x: middle of the pair inside J2, evens out the two lengths
        c = [(139.1, J1_AT[1]), (133.9, J1_AT[1]), (x, J1_AT[1]+133.9-x), (x, 42.3)]; p, n = offset(c, d), offset(c, -d)
        if n[0][1] > p[0][1]: p, n = n, p
        return (track(B, [(139.4, P1), (139.4, n[0][1])]+n+[(n[-1][0], y0+1.8-0.3), (n[-1][0]-0.3, y0+1.8), (L_, y0+1.8)]),
                track(B, [(139.4, P2), (139.4, p[0][1])]+p+[(p[-1][0], y0+2.2-0.3), (p[-1][0]+0.3, y0+2.2), (R_, y0+2.2)]))
    x = solve(lambda q: length(lane1(q)[0])-length(lane1(q)[1]), 128.7, 129.8); fx["CSI_1_N"], fx["CSI_1_P"] = lane1(x)
    def front(x, yj, cut, ym, side, e=0.0):                  # side: -1 if the contact in the top row passes left of its partner's via. e: detour of the shorter track
        c = [(x+side*0.36, 32.4), (x+side*0.36, ym-cut), (x+side*0.36-cut, ym), (x0-0.3, ym)]; a, b = offset(c, d), offset(c, -d); left, right = (a, b) if a[0][0] < b[0][0] else (b, a)
        top, low = (left, right) if side < 0 else (right, left); v1, v2 = (x, yj), (x, 31.77); z = x0-1.16
        end = lambda q, s: [q, (q[0]-0.2, ym+s*0.4), (z, ym+s*0.4)]
        def tail(q, s, e):
            if e < 1e-4: return q[:-1]+end(q[-1], s)
            g = q[-1]; o = []                                # two small square bumps away from the partner, 4 e longer
            for k in (x0+4.2, x0+3.1): o += [(k, g[1]), (k, g[1]+s*e), (k-0.55, g[1]+s*e), (k-0.55, g[1])]
            return q[:-1]+o+end(g, s)
        sl, sr = -1, 1                                       # the left track becomes the upper one
        st, sb = (sl, sr) if side < 0 else (sr, sl); k = top[0][0]
        A = track(B, [(x, P1), v1])+via(*v1)+track(F, [v1, (k, yj+abs(k-x))]+tail(top, st, max(-e, 0)))+via(z, ym+st*0.4)+track(B, [(z, ym+st*0.4), (L_, ym+st*0.4)])
        C = track(B, [(x, P2), v2])+via(*v2)+track(F, [v2, (v2[0], v2[1]+0.25), (low[0][0], v2[1]+0.25+abs(low[0][0]-x))]+tail(low, sb, max(e, 0)))+via(z, ym+sb*0.4)+track(B, [(z, ym+sb*0.4), (L_, ym+sb*0.4)])
        return A, C
    for pos, neg, x, ym, side, first, cut in (("CSI_0_P", "CSI_0_N", 140.2, y0-1.0, -1, "N", 4.5), ("CSI_CLK_P", "CSI_CLK_N", 141.0, y0+0.6, 1, "P", 6.3)):
        a, c = front(x, 30.85, cut, ym, side); a, c = front(x, 30.85, cut, ym, side, (length(a)-length(c))/4)
        fx[neg if first == "N" else pos], fx[pos if first == "N" else neg] = a, c
    a, y = 29.25, 33.38; g = []                              # ground contacts beside the pairs
    for x in (138.2, 139.0, 139.8, 140.6, 141.475): g += track(B, [(x, P1), (x, a)], 0.2)
    for x in (139.0, 139.8, 140.6, 141.475): g += track(B, [(x, P2), (x, y)], 0.2)
    g += track(B, [(138.2, a), (141.475, a)], 0.25)+track(B, [(139.0, y), (139.8, y)], 0.25)+track(B, [(140.6, y), (141.475, y)], 0.25)
    for x, z, q in ((138.6, a, a-0.35), (140.6, a, a-0.35), (139.0, y, y+0.15), (140.6, y, y+0.15)): g += track(B, [(x, z), (x, q)], 0.25)+via(x, q)
    fx["GND"] = g
    return {"/"+k: v for k, v in fx.items()}
# inner layer 2 stays ground under lane 1 on the back; clear of it, it also carries slow signals and supplies
GUARD = [(133.2, 30.3, 139.9, 32.3), (139.0, 29.5, 141.4, 33.1)]+[(133.9-k*0.4-0.9, 31.29+k*0.4-0.9, 133.9-k*0.4+0.9, 31.29+k*0.4+0.9) for k in range(13)]+[(128.2, 35.6, 130.2, 44.0), (126.3, 42.4, 132.3, 44.1)]
PLACED = os.path.join(HERE, "place_camera.txt")
def board(spots, f):
    m = Module("camera", OUT, thickness=0.8, layers=4, radii=OUT_R); m.rule = 0.127
    ds = m.b.GetDesignSettings(); ds.m_TrackMinWidth = ds.m_MinClearance = MM(0.127); m.b.GetDesignSettings().m_NetSettings.GetDefaultNetclass().SetClearance(MM(0.127))
    m.place("J1", *J1_AT, 180, True); m.fps["J1"].SetOrientationDegrees(180); m.place("J2", *J2_AT, 0, True)
    for r in (0, 90, 180, 270):                              # tail to the right, seen through the board: contact 1 at the top right
        m.fps["J2"].SetOrientationDegrees(r); p = m.fps["J2"].FindPadByNumber("1").GetPosition()
        if math.dist((mm(p.x), mm(p.y)), (J2_AT[0]+2.3, J2_AT[1]-2.2)) < 0.02: break
    else: raise SystemExit("J2 does not turn the right way")
    for r, (x, y, a) in spots.items(): m.place(r, x, y, a)
    fx = pairs()
    for n in ("CLK", "0", "1"): print("  pair", n, *["%s %.3f" % (s, length(fx[f"/CSI_{n}_{s}"])) for s in "PN"], "mm")
    L.CLR = 0.135; L.G = float(os.environ.get("GRID", 0.05)); m.core = int(os.environ.get("CORE", 4)); m.seed = int(os.environ.get("SEED", 0)); m.routes = os.path.join(HERE, "camera_routes.txt") if f == PLACED else None; m.secs = float(os.environ.get("SECS", 45)); m.gnd = "/GND"; guard = [(*q, (2,)) for q in GUARD]
    P = {n: 0.2 for n in ("/3V3", "/BAT", "/DOVDD", "/AVDD", "/DVDD", "/AF_RAW", "/AF_VCC", "/GND")}
    m.skip = {("J1", p.GetNumber(), round(mm(p.GetPosition().x), 1)) for p in m.fps["J1"].Pads() if p.GetNetname() == m.gnd and mm(p.GetPosition().x) > 138}
    if not m.route(["/XO", "/CLK_OUT", "/XCLK"], P, keep=guard, stubs=True, fixed=fx, rounds=400): return None
    inner(m)
    return m
if __name__ == "__main__":
    if sys.argv[1:] == ["pairs"]: json.dump(pairs(), open(".scratch/campairs.json", "w")); sys.exit()
    f = sys.argv[1] if len(sys.argv) > 1 else PLACED
    spots = {q[0]: tuple(round(float(v), 1 if i < 2 else 0) for i, v in enumerate(q[1:])) for q in (l.split() for l in open(f)) if q}
    m = board(spots, f)
    if not m: sys.exit("not routed")
    widen(m, ("/3V3", "/BAT", "/DOVDD", "/AVDD", "/AF_RAW", "/AF_VCC"))
    m.text("PulsePhone camera v0.2", 136.2, 28.5, 0.7); m.text("THIS SIDE OUT", 149.6, 41.3, 0.8, rot=90)
    m.text("to the spacer on J3", 137.8, 34.9, 0.7, pcbnew.B_SilkS); m.text("camera cable, flat", 130.6, 45.6, 0.7, pcbnew.B_SilkS); m.text("PulsePhone camera v0.2", 143.5, 44.0, 0.8, pcbnew.B_SilkS)
    m.b.BuildConnectivity(); pcbnew.ZONE_FILLER(m.b).Fill(m.b.Zones()); m.save()
