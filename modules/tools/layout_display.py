"""Lays out the two display boards: display_er (behind the screen) and display_plug (on J4).
Run with KiCad's Python: layout_display.py [display_er|display_plug]. Page coordinates of the main board, seen from the back."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_lib as L
from layout_lib import *
IN = (pcbnew.In1_Cu, pcbnew.In2_Cu); W, S = 0.205, 0.2       # 100 ohm pair on PCBWay's 1.0 mm 4-layer board
def offset(pts, d):                                           # parallel line at distance d, to the left when walking down the page
    out = []
    for i, p in enumerate(pts):
        n = []
        for a, b in ([(pts[i-1], p)] if i else [])+([(p, pts[i+1])] if i+1 < len(pts) else []):
            l = math.dist(a, b); n.append((-(b[1]-a[1])/l, (b[0]-a[0])/l))
        x, y = sum(v[0] for v in n), sum(v[1] for v in n); k = d*2/(x*x+y*y) if len(n) == 2 else d
        out.append((p[0]+x*k, p[1]+y*k))
    return out
def track(layer, pts, w=W): return [(layer, *a, *b, w) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-4]
def via(x, y): return [(2, x, y, x, y, VIA)]
def pad(m, ref, net):
    p = [q.GetPosition() for q in m.fps[ref].Pads() if q.GetNetname() == net]; assert len(p) == 1; return mm(p[0].x), mm(p[0].y)
def report(m, fixed):
    for n in ("CLK", "0", "1", "2", "3"):
        l = [sum(math.dist(i[1:3], i[3:5]) for i in fixed[f"/DSI_{n}_{s}"]) for s in "PN"]; print("  pair", n, "P %.2f N %.2f mm" % tuple(l))
def inner(m):
    for l in IN:
        z = pcbnew.ZONE(m.b); z.SetLayer(l); z.SetNet(m.nets[m.gnd]); o = z.Outline(); o.NewOutline()
        for p in m.outline: o.Append(V(*p))
        z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); m.b.Add(z)
POWER = {n: 0.2 for n in ("+5V", "+BATT", "+3V3", "/PANEL_3V0", "/LCD_VDD", "/LCD_IO", "/LEDA", "/LEDK")}; POWER.update({"GND": 0.25, "/SW": 0.4})
def widen(m, nets):                                           # the router uses thin tracks to leave the fine pads; widen them wherever there is room
    tr = list(m.b.GetTracks()); n = 0; rim = [d.GetEffectiveShape() for d in m.b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    for t in tr:
        if t.GetNetname() not in nets or isinstance(t, pcbnew.PCB_VIA): continue
        for w in (0.6, 0.5, 0.4, 0.3):
            if w <= mm(t.GetWidth()): break
            s = pcbnew.SHAPE_SEGMENT(t.GetStart(), t.GetEnd(), MM(w)); g = MM(CLR+0.005); lay = t.GetLayer()
            if any(e.Collide(s, MM(0.305)) for e in rim): continue
            if any(o.GetNetCode() != t.GetNetCode() and o.IsOnLayer(lay) and o.GetEffectiveShape(lay).Collide(s, g) for o in tr): continue
            if any(p.GetNetCode() != t.GetNetCode() and p.IsOnLayer(lay) and p.GetEffectiveShape(lay).Collide(s, g) for f in m.fps.values() for p in f.Pads()): continue
            t.SetWidth(MM(w)); n += 1; break
    print("  widened", n, "power tracks")
CX = 119.7                                                    # middle of the flat cable on both boards

def driver():
    X0, Y0, X1, Y1 = 112.2, 118.5, 163.2, 154.5
    m = Module("display_er", [(110.8, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, 145), (110.8, 145)], layers=4)
    m.place("J1", CX, 128.0); m.place("J2", 136.2, 146.5, 180); m.place("J3", 153.4, 122.8, 180)
    for r, x, y, a in [("U3", 153.4, 131.5, -90), ("C7", 157.6, 127.9, 0), ("C6", 157.6, 135.2, 0), ("C8", 148.6, 124.6, 180),
        ("U1", 136.6, 123.5, 0), ("C1", 132.9, 123.5, -90), ("C2", 140.3, 123.5, -90),
        ("R1", 133.4, 150.2, 180), ("C3", 133.4, 152.4, 0), ("R2", 129.2, 150.2, 0), ("C4", 129.2, 152.4, 180), ("U2", 138.3, 151.7, 0), ("C5", 142.0, 152.4, 0),
        ("U4", 150.0, 144.6, 0), ("C10", 147.0, 144.9, -90), ("R3", 147.2, 148.6, 0), ("C9", 151.0, 141.6, 0), ("L1", 157.0, 144.0, 0), ("D1", 154.6, 149.4, 0), ("C11", 149.6, 151.6, 180)]:
        m.place(r, x, y, a)
    fx = {}
    for n in "0123":
        (px, py), (qx, qy) = pad(m, "J1", f"/DSI_{n}_P"), pad(m, "J1", f"/DSI_{n}_N"); (ax, ay), (bx, by) = pad(m, "J2", f"/DSI_{n}_P"), pad(m, "J2", f"/DSI_{n}_N")
        c, e = (px+qx)/2, (ax+bx)/2; y = py+0.8; mid = [(c, y), (c, y+0.25), (e, y+0.25+e-c), (e, ay-0.75)]
        for s, d, a, b in (("P", 1, (px, py), (ax, ay)), ("N", -1, (qx, qy), (bx, by))):
            fx[f"/DSI_{n}_{s}"] = track(0, [a, (a[0], a[1]+0.7)]+offset(mid, d*(W+S)/2)+[(b[0], b[1]-0.65), b])
    (px, py), (qx, qy) = pad(m, "J1", "/DSI_CLK_P"), pad(m, "J1", "/DSI_CLK_N"); (ax, ay), (bx, by) = pad(m, "J2", "/DSI_CLK_P"), pad(m, "J2", "/DSI_CLK_N")
    c, e = (px+qx)/2, (ax+bx)/2; v0, v1 = 129.4, 146.6; yh = v0+1.9; ye = v1-0.8
    mid = [(c, v0+0.6), (c, v0+0.9), (c+1, yh), (e-(ye-yh), yh), (e, ye), (e, v1-0.6)]
    for s, d, a, b in (("P", 1, (px, py), (ax, ay)), ("N", -1, (qx, qy), (bx, by))):
        u, w = (c-0.4*d, v0), (e-0.4*d, v1)
        fx[f"/DSI_CLK_{s}"] = track(0, [a, (a[0], v0-0.4), u])+via(*u)+track(1, [u]+offset(mid, d*(W+S)/2)+[w])+via(*w)+track(0, [w, (b[0], v1+0.4), b])
    report(m, fx)
    L.G = 0.1; m.fast = True; ok = m.route(["/SW", "/LEDK", "/LEDA"], POWER, stubs=True, fixed=fx)
    if ok: m.ground(stitch=4, apart=3, layers=())
    inner(m); widen(m, ("+5V", "+BATT", "+3V3", "/PANEL_3V0", "/LCD_VDD", "/LEDA", "/SW"))
    m.text("PulsePhone display driver v0.1", 148.5, 138.8, 0.8); m.text("for ER-TFT050-10 touch", 148.5, 140.0, 0.7)
    m.text("CABLE TO J4", 119.7, 131.2, 0.8); m.text("SCREEN", 136.2, 143.6, 0.8); m.text("TOUCH", 158.8, 122.8, 0.8)
    m.text("this side to the screen", 137, 136, 1.0, pcbnew.B_SilkS)
    m.b.BuildConnectivity(); pcbnew.ZONE_FILLER(m.b).Fill(m.b.Zones()); m.save()

def plug():
    X, Y = 116.8, 146.54; o = [(-9.13, -6.16), (19.88, -6.16), (19.88, 1.14), (13.07, 1.14), (13.07, 5.93), (-9.13, 5.93)]
    m = Module("display_plug", [(X+a, Y+b) for a, b in o], layers=4)
    m.place("J1", X, Y, 0, True); m.match("J1", {"1": (113.6, 148.08), "2": (113.6, 145.0), "33": (120.0, 148.08), "34": (120.0, 145.0)})
    m.place("J2", CX, 143.6)
    fx = {}; add = lambda n, *q: fx.setdefault(n if n[0] == "+" or n == "GND" else "/"+n, []).extend(sum(q, []))
    F, B = 0, 1; at = lambda ref, k: (lambda p: (mm(p.x), mm(p.y)))(m.fps[ref].FindPadByNumber(str(k)).GetPosition())
    lead = lambda p: at("J2", 31-p)                           # p: place on the flat cable, from the left
    # odd pins leave the plug downward, change to the front and reach the cable connector from below
    for n, pin, p, v in (("DSI_CLK_P", 1, 2, None), ("DSI_0_P", 5, 5, None), ("DSI_1_P", 9, 8, None), ("DSI_2_P", 13, 14, None), ("DSI_3_P", 17, 17, None),
                         ("I2C3_SDA", 21, 20, None), ("DISP_BL_PWM", 27, 24, (119.15, 149.1)), ("TOUCH_RST", 29, 26, (120.2, 149.3))):
        a, b = at("J1", pin), lead(p); v = v or (a[0], 149.1); d = v[0]-a[0]; k = abs(b[0]-v[0])
        add(n, track(B, [a, (a[0], v[1]-d), v], 0.2), via(*v), track(F, [v, (v[0], v[1]-0.3), (b[0], v[1]-0.3-k), b], 0.2))
    # even pins leave upward in nested steps and reach it from above
    for n, pin, p, vx, y in (("DSI_CLK_N", 2, 3, 113.4, None), ("DSI_0_N", 6, 6, 115.0, None), ("DSI_1_N", 10, 9, 116.6, 141.7), ("DSI_2_N", 14, 15, 119.3, 142.08), ("DSI_3_N", 18, 18, 120.9, 142.46),
                             ("I2C3_SCL", 22, 21, 122.5, 142.84), ("+3V3", 24, 22, 123.3, 143.22), ("+BATT", 26, 23, 124.1, 143.6), ("RST", 28, 25, 124.9, 143.98), ("TOUCH_INT", 30, 27, 125.7, 144.36)):
        a, b = at("J1", pin), lead(p); yt = 141.05; c = 0.2; d = vx-a[0]
        w = [a, (a[0], yt+abs(d)), (vx, yt)] if y is None else [a, (a[0], y+c), (a[0]+c, y), (vx-c, y), (vx, y-c), (vx, yt)]
        add(n, track(B, w, 0.2), via(vx, yt), track(F, [(vx, yt), (b[0], yt+abs(b[0]-vx)), b], 0.2))
    # +5V: three pins joined between the rows
    y = 146.54; V5 = (126.2, 145.3)
    for k in (23, 31, 32): add("+5V", track(B, [at("J1", k), (at("J1", k)[0], y)], 0.2))
    add("+5V", track(B, [(118.0, y), (119.6, y)], 0.3), track(B, [(119.6, y), (V5[0]-1.24, y), V5], 0.5), via(*V5), via(V5[0], V5[1]-0.9), track(B, [V5, (V5[0], V5[1]-0.9)], 0.5),
        track(F, [V5, (V5[0], 143.4)], 0.5), *[track(F, [(V5[0], 143.4), (lead(p)[0], 143.4-0.25), lead(p)], 0.2) for p in (28, 29)])
    # ground: a bus between the rows on the left, then one via for each group of pads
    for k in (3, 4, 7, 8, 11, 12, 15, 16, 19, 20): add("GND", track(B, [at("J1", k), (at("J1", k)[0], y)], 0.2))
    mp = sorted((mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in m.fps["J1"].Pads() if p.GetNumber() == "MP"); mq = sorted((mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in m.fps["J2"].Pads() if p.GetNumber() == "MP")
    add("GND", track(B, [mp[0], (mp[0][0], y), (117.2, y)], 0.25), track(B, [mp[1], (mp[0][0], y)], 0.25), *[via(x, y) for x in (113.7, 115.2, 117.1)])
    add("GND", track(B, [at("J1", 25), (118.4, 150.0)], 0.2), via(118.4, 150.0), track(B, [mp[3], (122.6, mp[3][1])], 0.25), via(122.6, mp[3][1]), track(B, [mp[2], (124.9, mp[2][1])], 0.25), via(124.9, mp[2][1]))
    add("GND", track(F, [mq[0], (110.7, mq[0][1])], 0.25), via(110.7, mq[0][1]), track(F, [mq[1], (128.8, mq[1][1])], 0.25), via(128.8, mq[1][1]))
    for p, x in ((1, 112.45), (4, 114.2), (7, 115.8), (11, 117.45), (13, 118.45), (16, 120.1), (19, 121.7), (30, 126.95)):
        b = lead(p); add("GND", track(F, [b, (b[0], 141.05+abs(x-b[0])), (x, 141.05)], 0.2), via(x, 141.05))
    add("GND", track(F, [lead(10), lead(13)], 0.2))
    for x, yy in ((130.5, 141.2), (133.2, 141.2), (136.0, 141.2), (136.0, 144.0), (130.5, 144.2), (129.2, 151.8), (125, 151.8), (121, 151.8), (115, 151.8), (111, 151.8), (108.3, 151.8), (108.3, 148.2), (108.3, 144.6), (108.3, 141.1), (110.6, 141.1), (111, 148.2)): add("GND", via(x, yy))
    for n, it in fx.items():
        for l, ax, ay, bx, by, w in it:
            if l == 2: m.via(ax, ay, n); continue
            q = pcbnew.PCB_TRACK(m.b); q.SetStart(V(ax, ay)); q.SetEnd(V(bx, by)); q.SetWidth(MM(w)); q.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[l]); q.SetNet(m.nets[n]); m.b.Add(q)
    report(m, fx)
    inner(m); widen(m, ("+5V", "+BATT", "+3V3"))
    m.text("PulsePhone", 132.4, 145.2, 0.8); m.text("display plug v0.1", 131.2, 146.6, 0.8); m.text("CABLE", 124.5, 150.0, 0.8)
    m.text("J4  DISPLAY", 131.5, 142.5, 0.8, pcbnew.B_SilkS); m.text("1", 112.3, 149.0, 0.8, pcbnew.B_SilkS)
    m.b.BuildConnectivity(); pcbnew.ZONE_FILLER(m.b).Fill(m.b.Zones()); m.save()
if __name__ == "__main__":
    for a in sys.argv[1:] or ["display_er", "display_plug"]: {"display_er": driver, "display_plug": plug}[a]()
