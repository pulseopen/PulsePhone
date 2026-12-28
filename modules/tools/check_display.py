"""Follows every display signal by position, not by pad number: main board J4, plug board, flat cable, driver board, screen tails.
Run with KiCad's Python: check_display.py <main board .kicad_pcb>"""
import sys, os, pcbnew
MOD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
main, plug, drv = (pcbnew.LoadBoard(p) for p in (sys.argv[1], os.path.join(MOD, "display_plug", "display_plug.kicad_pcb"), os.path.join(MOD, "display_er", "display_er.kicad_pcb")))
mm = lambda v: v/1e6; bad = 0
pads = lambda b, r: [(mm(p.GetPosition().x), mm(p.GetPosition().y), p.GetNetname().lstrip("/"), p.GetNumber()) for p in b.FindFootprintByReference(r).Pads() if p.GetNumber().isdigit()]
def check(ok, *a):
    global bad
    if not ok: bad += 1; print("WRONG", *a)
# 1 main board socket to plug, pad over pad
P = pads(plug, "J1")
for x, y, n, k in pads(main, "J4"):
    q = min(P, key=lambda p: (p[0]-x)**2+(p[1]-y)**2)
    check(abs(q[0]-x) < 0.1 and abs(q[1]-y) < 0.3, "J4 pin", k, "has no plug pin over it")
    a, b = n.lstrip("/"), q[2]
    if a.startswith("unconnected") or b.startswith("unconnected"): check(a.startswith("unconnected") or k in ("33", "34"), "J4 pin", k, a, b); continue
    check(a == b or (a, b) in (("+3.7VBAT", "+BATT"), ("+3.3V", "+3V3")), "J4 pin", k, "main board has", a, "plug has", b)
# 2 flat cable: it turns round the bottom edge of the main board, so each conductor keeps its left-right place
A, B = sorted(pads(plug, "J2")), sorted(pads(drv, "J1"))
for a, b in zip(A, B): check(abs(a[0]-b[0]) < 0.02 and a[2] == b[2], "cable at x", a[0], a[2], b[2])
for b, r in ((plug, "J2"), (drv, "J1")):
    f = b.FindFootprintByReference(r); check(max(mm(p.GetPosition().y) for p in f.Pads() if p.GetNumber() == "MP") > mm(f.Pads()[0].GetPosition().y), r, "does not open downward")
# 3 screen tails: ER-TFT050-10 data sheet pages 7 and 8. Seen from the back, pin 1 of both tails is on the right, and folding up and down keeps left and right
LCD = "LEDK LEDK LEDK LEDA LEDA LEDA GND GND D3N D3P GND D2N D2P GND CLKN CLKP GND D1N D1P GND D0N D0P GND GND VDD VDD GND IODD RST GND".split()
CTP = "GND SCL SDA RST INT VDD".split()
same = {"VDD": "LCD_VDD", "IODD": "LCD_IO", "RST": "LCD_RST", "CLKN": "DSI_CLK_N", "CLKP": "DSI_CLK_P", **{f"D{i}{s}": f"DSI_{i}_{s}" for i in range(4) for s in "PN"}}
touch = {"SCL": "TP_SCL", "SDA": "TP_SDA", "RST": "TP_RST", "INT": "TP_INT", "VDD": "PANEL_3V0"}
for r, names, m, mid in (("J2", LCD, same, 136.2), ("J3", CTP, touch, 153.4)):
    f = drv.FindFootprintByReference(r); check(max(mm(p.GetPosition().y) for p in f.Pads() if p.GetNumber() == "MP") < mm(f.Pads()[0].GetPosition().y), r, "does not open upward")
    row = sorted(pads(drv, r), reverse=True); check(abs(sum(p[0] for p in row)/len(row)-mid) < 0.05, r, "is not under its tail")
    for i, (p, n) in enumerate(zip(row, names), 1): check(p[2] == m.get(n, n), r, "screen pin", i, "should be", n, "board has", p[2])
# 4 level shifter pairs and outlines
U = {k: n for *_, n, k in pads(drv, "U3")}
for a, b, n in (("2", "13", "SCL"), ("3", "12", "SDA"), ("4", "11", "RST"), ("5", "10", "INT")): check(U[a].endswith(n) and U[b].endswith(n), "U3", n, U[a], U[b])
X = lambda x: x-136.25; Y = lambda y: 90.255-y
def inside(x, y): return -24.6 <= x <= 27.6 and -67.5 <= y <= -25.7 or -28.1 <= x <= -22.1 and -55.75 <= y <= -25.75
for d in drv.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        for q in (d.GetStart(), d.GetEnd()): check(inside(X(mm(q.x)), Y(mm(q.y))), "driver outline leaves the space in the tray at", mm(q.x), mm(q.y))
for b in (plug, drv):
    for f in b.GetFootprints(): check(f.IsFlipped() == (b is plug and f.GetReference() == "J1"), f.GetReference(), "is on the wrong side")
# 5 pair lengths over both boards
for n in ("CLK", "0", "1", "2", "3"):
    l = [sum(mm(t.GetLength()) for b in (plug, drv) for t in b.GetTracks() if t.GetNetname() == f"/DSI_{n}_{s}" and not isinstance(t, pcbnew.PCB_VIA)) for s in "PN"]
    print(f"  pair {n}: P {l[0]:.2f}, N {l[1]:.2f} mm, difference {abs(l[0]-l[1]):.2f}"); check(abs(l[0]-l[1]) < 3, "pair", n, "is uneven")
print("display check:", "all correct" if not bad else f"{bad} wrong"); sys.exit(bool(bad))
