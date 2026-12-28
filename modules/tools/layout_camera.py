"""Lays out the camera board. Run with KiCad's Python. Page coordinates of the main board, seen from the top (outer) side.
Parts sit where place_camera.txt says; the three camera pairs are laid by hand below. The other tracks come from
camera_routes.txt. Delete that file to route again: SEED=0 CORE=1 SECS=90 found it."""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_lib as L
from layout_lib import *
from layout_display import offset, track, via, inner, widen, W, S
OUT = [(131.88, 27.77), (162.97, 27.77), (162.97, 46.98), (142.04, 46.98), (142.04, 34.9), (138.9, 34.9), (138.15, 35.65), (131.88, 35.65)]
OUT_R = [.4, .4, .4, .8, .8, .28, .28, .4]
HOLE_AT = (152.66, 36.65, 161.86, 45.85)
F, B = 0, 1; NB = 0.17                                     # narrow width between the pads of J1
def length(items): return sum(math.dist(i[1:3], i[3:5]) for i in items)
def solve(f, lo, hi, want=0.0):                              # f rises with its argument
    for _ in range(60):
        c = (lo+hi)/2
        if f(c) < want: lo = c
        else: hi = c
    return (lo+hi)/2
def pairs():
    """All three pairs leave J1 through the channel between its pad rows. Lane 1 stays on the back and rises inside J2.
    Lane 0 and the clock change to the front just right of J1, the clock passing to the left of lane 0."""
    ch = lambda k: 31.29+(k-2.5)*0.317                       # six tracks: CLK_P D0_N D1_N D1_P D0_P CLK_N
    P1, P2 = 29.935, 32.645; d = (W+S)/2; fx = {}
    # lane 1, back
    c = [(142.65, 31.29), (143.9, 31.29), (148.76, 36.15), (148.76, 42.3)]
    n, p = offset(c, -d), offset(c, d)
    def lane1(j):                                            # j: small detour that evens out the two lengths
        a = track(B, [(139.4, P1), (139.4, ch(2)), (142.5, ch(2)), n[0]], NB)+track(B, n+[(149.55, 42.3+0.59), (149.55, 43.05)])+via(149.55, 43.05)+track(F, [(149.55, 43.05), (151.06, 43.05)])
        b = track(B, [(139.4, P2), (139.4, ch(3)), (142.5, ch(3)), p[0]], NB)+track(B, p+[(147.95, 42.3+0.61), (147.95, 43.45)])+via(147.95, 43.45)+track(F, [(147.95, 43.45), (147.95-0.4, 43.45), (147.95-0.4, 43.45+j), (147.95-0.8, 43.45+j), (147.95-0.8, 43.45), (146.46, 43.45)] if j > 0.01 else [(147.95, 43.45), (146.46, 43.45)])
        return a, b
    a = length(lane1(0)[0]); fx["CSI_1_N"], fx["CSI_1_P"] = lane1(solve(lambda j: length(lane1(j)[1]), 0, 1, a)); goal = a-0.4
    # lane 0, front from x 143
    # lane 0 and the clock run level first, just far enough to be as long as lane 1
    def lane0(xq, yn=30.4, yp=32.16):
        c = [(143.55, 31.55), (143.8, 31.8), (144.6, 31.8), (145.6, 30.8), (146.6, 30.8), (147.6, 31.8), (xq, 31.8), (149.75, 31.8+149.75-xq), (149.75, 39.2)]; n, p = offset(c, -d), offset(c, d)
        return (track(B, [(140.2, P1), (140.2, ch(1)), (142.3, ch(1)), (142.5, ch(1)-0.2)], NB)+track(B, [(142.5, ch(1)-0.2), (142.3+ch(1)-yn, yn), (143.0, yn)])+via(143.0, yn)
                +track(F, [(143.0, yn), (n[0][0], yn+n[0][0]-143.0)]+n+[(n[-1][0], 39.45), (n[-1][0]+0.4, 39.85), (151.06, 39.85)]),
                track(B, [(140.2, P2), (140.2, ch(4)), (142.3, ch(4)), (142.5, ch(4)+0.2)], NB)+track(B, [(142.5, ch(4)+0.2), (142.5+yp-ch(4)-0.2, yp), (143.05, yp)])+via(143.05, yp)
                +track(F, [(143.05, yp), (p[0][0]-0.1, yp-0.35)]+p+[(p[-1][0], 40.25), (p[-1][0]+0.4, 40.65), (151.06, 40.65)]))
    xq = solve(lambda q: length(lane0(q)[1]), 147.8, 149.3, goal); y = -solve(lambda q: length(lane0(xq, -q)[0]), -30.5, -30.12, goal)
    fx["CSI_0_N"], fx["CSI_0_P"] = lane0(xq, y)
    v = (142.72, 32.9); u = (142.1, 29.4)
    def clock(xq, q=0):                                      # q: depth of the detour that makes N as long as P
        c = [(143.4, 33.65), (xq, 33.65), (148.85, 33.65+148.85-xq), (148.85, 40.6)]; n, p = offset(c, -d), offset(c, d)
        return (track(B, [(141.0, P1), (141.0, ch(0)), (141.8, ch(0)), (u[0], ch(0)-0.3)], NB)+track(B, [(u[0], ch(0)-0.3), u])+via(*u)
                +track(F, [u, (u[0], p[0][1]-0.7), (u[0]+0.7, p[0][1])]+p+[(p[-1][0], 41.85), (p[-1][0]+0.4, 42.25), (151.06, 42.25)]),
                track(B, [(141.0, P2), (141.0, ch(5)), (141.8, ch(5)), (142.05, ch(5)+0.25)], NB)+track(B, [(142.05, ch(5)+0.25), (142.05, 33.0+q), (142.3, 33.25+q), (143.4, 33.25+q), (143.65, 33.0+q), (143.65, 33.15), (143.4, 32.9), v])+via(*v)
                +track(F, [v, (v[0]+n[0][1]-v[1], n[0][1])]+n[1:]+[(n[-1][0], 41.05), (n[-1][0]+0.4, 41.45), (151.06, 41.45)]))
    xq = solve(lambda q: length(clock(q)[0]), 143.6, 148.5, goal)
    fx["CSI_CLK_P"], fx["CSI_CLK_N"] = clock(xq, solve(lambda q: length(clock(xq, q)[1]), 0, 4, goal))
    # ground pads of J1 beside the pairs: a bus on each side, with ground vias close to the pairs' own vias
    a, b = 29.25, 33.33; g = []
    for x in (138.2, 139.0, 139.8, 140.6, 141.475): g += track(B, [(x, P1), (x, a)], 0.2)
    for x in (139.0, 139.8, 140.6, 141.475): g += track(B, [(x, P2), (x, b)], 0.2)
    g += track(B, [(138.2, a), (141.475, a)], 0.25)+track(B, [(139.0, b), (141.475, b)], 0.25)
    for x, y, z in ((138.6, 29.1, a), (141.25, 29.1, a), (141.3, 33.45, b)): g += track(B, [(x, z), (x, y)], 0.25)+via(x, y)
    fx["GND"] = g
    return {"/"+k: v for k, v in fx.items()}
# inner layer 2 stays ground under every pair on the back; clear of them it also carries slow signals and supplies
GUARD = [(139.1, 29.55, 141.5, 33.4), (141.5, 29.8, 144.4, 33.4), (141.7, 33.3, 144.1, 34.5)]+[(143.9+k*0.4-0.9, 31.29+k*0.4-0.9, 143.9+k*0.4+0.9, 31.29+k*0.4+0.9) for k in range(13)]+[(147.6, 36.0, 149.9, 43.8)]
PLACED = os.path.join(HERE, "place_camera.txt")
def board(spots, f):
    m = Module("camera", OUT, layers=4, radii=OUT_R); m.rule = 0.127
    ds = m.b.GetDesignSettings(); ds.m_TrackMinWidth = ds.m_MinClearance = MM(0.127); m.b.GetDesignSettings().m_NetSettings.GetDefaultNetclass().SetClearance(MM(0.127))
    x0, y0, x1, y1 = HOLE_AT; m.rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [.55]*4)
    m.place("J1", 137.80, 31.29, 180, True); m.fps["J1"].SetOrientationDegrees(180); m.place("J2", 148.76, 41.25, 90)
    for r, (x, y, a) in spots.items(): m.place(r, x, y, a)
    fx = pairs()
    for n in ("CLK", "0", "1"): print("  pair", n, *["%s %.3f" % (s, length(fx[f"/CSI_{n}_{s}"])) for s in "PN"], "mm")
    L.CLR = 0.135; L.G = float(os.environ.get("GRID", 0.05)); m.core = int(os.environ.get("CORE", 4)); m.seed = int(os.environ.get("SEED", 0)); m.routes = os.path.join(HERE, "camera_routes.txt") if f == PLACED else None; m.secs = float(os.environ.get("SECS", 45)); m.gnd = "/GND"; e = 0.6; hole = (x0-e, y0-e, x1+e, y1+e, (0, 1, 2)); guard = [(*q, (2,)) for q in GUARD]
    P = {n: 0.2 for n in ("/3V3", "/BAT", "/DOVDD", "/AVDD", "/DVDD", "/AF_RAW", "/AF_VCC", "/GND")}
    m.skip = {("J1", p.GetNumber(), round(mm(p.GetPosition().x), 1)) for p in m.fps["J1"].Pads() if p.GetNetname() == m.gnd and mm(p.GetPosition().x) > 138}
    if not m.route(["/XO", "/CLK_OUT", "/XCLK"], P, keep=[hole]+guard, stubs=True, fixed=fx, rounds=400): return None
    inner(m)
    return m
if __name__ == "__main__":
    if sys.argv[1:] == ["pairs"]: json.dump(pairs(), open(".scratch/campairs.json", "w")); sys.exit()
    f = sys.argv[1] if len(sys.argv) > 1 else PLACED
    spots = {q[0]: tuple(round(float(v), 1 if i < 2 else 0) for i, v in enumerate(q[1:])) for q in (l.split() for l in open(f)) if q}
    m = board(spots, f)
    if not m: sys.exit("not routed")
    widen(m, ("/3V3", "/BAT", "/DOVDD", "/AVDD", "/AF_RAW", "/AF_VCC"))
    m.text("PulsePhone camera", 157.3, 46.42, 0.7); m.text("THIS SIDE OUT", 162.42, 41.25, 0.7, rot=90)
    m.text("PulsePhone camera v0.1", 153.5, 29.6, 0.8, pcbnew.B_SilkS); m.text("J3  CAMERA", 153.5, 31.0, 0.8, pcbnew.B_SilkS); m.text("1", 142.6, 29.0, 0.8, pcbnew.B_SilkS)
    m.b.BuildConnectivity(); pcbnew.ZONE_FILLER(m.b).Fill(m.b.Zones()); m.save()
