# What is printed and where. Loaded by silkscreen.py.

PROTOTYPE = "03"         # 01: board ordered April 2026, 02: "Rev2" June 2026, 03: new computer module
CODENAME = "SYSTOLE"     # the beat of the heart that pumps


def tri(x, y, s, d, layer=F):
    v = {"up": [(-s, s * .6), (s, s * .6), (0, -s * .8)], "down": [(-s, -s * .6), (s, -s * .6), (0, s * .8)]}[d]
    poly([(x + a, y + b) for a, b in v], layer)


def front_labels():
    H = 1.3
    # module sockets: named outside the module outline, so the name shows with the module fitted
    label("CAMERA", 147.5, 27.0, 1.1)
    label("DISPLAY", 114.5, 153.55, 1.2)
    label("AUDIO", 168.1, 141.2, H)
    label("MOD", 168.6, 123.5, H)
    label("WI-FI", 121.0, 115.3, H, just="l")
    label("M.2 KEY E", 126.4, 115.35, 0.95, just="l", stroke=True)
    label("COMPUTER", 125.2, 106.3, H, just="l")
    # under the computer module, visible while it is off
    label("COMPUTER MODULE", 137.0, 70.5, 1.5)
    label("DART-MX8M-MINI", 137.0, 73.2, 1.2)
    # subsystems
    label("5V POWER", 107.6, 28.9, H, just="l")
    label("AUDIO DAC", 102.2, 60.0, H, just="l")
    label("SERIAL", 102.0, 83.4, H, just="l")
    label("MICRO SD", 102.0, 96.7, H, just="l")
    label("PCIE CLOCK", 137.0, 114.7, 1.1, just="l")
    label("USB-C", 139.9, 145.6, 1.2)
    label("CHARGER", 148.3, 141.9, 1.2)
    label("PROTECTION", 170.7, 80.4, 1.0, rot=90)
    label("3.3V POWER", 163.0, 99.2, H)
    label("3.8V POWER", 158.6, 105.4, H)
    label("POWER", 166.6, 61.9, H, just="r")
    label("BUTTON", 166.6, 64.0, 1.0, just="r")
    # battery: named right of the solder pads, because the gauge parts sit on their left
    label("BAT+", 170.25, 69.3, 1.3, rot=90, bold=True, margin=0.1)
    label("BAT-", 170.25, 73.7, 1.3, rot=90, bold=True, margin=0.1)
    label("3.7V LI-ION", 163.6, 66.9, 0.8, just="r", stroke=True)
    # boot switch: lever towards pin 1 joins pins 1-2 (SD), towards pin 3 joins 2-3 (eMMC)
    label("BOOT", 108.1, 77.5, H, just="l")
    tri(108.6, 75.5, 0.5, "up"); label("SD", 109.6, 75.5, 1.0, just="l", stroke=True)
    tri(108.6, 79.5, 0.5, "down"); label("eMMC", 109.6, 79.5, 1.0, just="l", stroke=True)
    # serial header, pin 1 is 3V3
    for i, s in enumerate(["GND", "5V", "TX", "RX", "3V3"]):
        label(s, 106.35, 86.9 + i, 0.8, just="l", stroke=True, margin=0)
    # test points and rail lights
    label("TEST POINTS", 166.75, 33.3, 1.0)
    for s, x, y in (("GND", 164.5, 38.45), ("3.8V", 169.0, 38.45), ("3.3V", 164.5, 43.45), ("5V", 169.0, 43.45)):
        label(s, x, y, 0.9, stroke=True)
    label("3.3V ON", 107.6, 55.4, 0.8, just="l", stroke=True)
    label("3.8V ON", 166.35, 117.5, 0.8, stroke=True)
    label("5V ON", 135.4, 35.65, 0.8, just="l", stroke=True)
    # free area on the right
    path(pulse(155.2, 170.6, 52.4, 3.4, [162.6]), 0.3, block=True)
    label("MAIN BOARD", 162.9, 56.6, 1.5)


def front_lines():
    for p in MODULES.values(): path(p, 0.15, dash=(1.2, 0.8), close=True)
    x0, y0, x1, y1 = WIFI
    path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.15, dash=(1.2, 0.8), close=True)
    corners(*SOM, n=4, w=0.2)
    path(pulse(127.6, 146.4, 80.5, 3.2, [137.0]), 0.25)
    for b in ((155.0, 104.4, 171.0, 123.0), (157.9, 86.0, 168.6, 100.6), (157.2, 66.2, 171.2, 84.9),
              (101.8, 58.9, 120.0, 74.1), (101.8, 95.6, 119.9, 114.3), (136.4, 105.0, 148.0, 115.8), (111.6, 27.0, 131.3, 46.8)):
        corners(*b, n=1.8, w=0.15)


def back():
    L = B; f = flip
    def t(s, x, y, h, just="l", **k): return label(s, f(x), y, h, L, just, **k)
    def ln(pts, w=0.2, **k): path([(f(x), y) for x, y in pts], w, L, **k)
    # x below is measured as you look at the back
    lg = [g for g in board.GetFootprints() if g.GetReference() == "G***"]
    lg.sort(key=lambda g: g.GetPosition().y)
    logo(lg[0], L, f(136.25), 38.6, 3.4, True)
    t("MODULAR OPEN-SOURCE PHONE", 136.25, 56.2, 2.0, "c")
    b = t(f"PROTOTYPE {PROTOTYPE}  /  {CODENAME}", 136.25, 60.6, 1.7, "c")
    for q in ((117.0, f(b[2]) - 1.6), (f(b[0]) + 1.6, 155.5)): ln([(q[0], 60.6), (q[1], 60.6)], 0.2)
    # map of the parts side
    s, mx, my = 0.44, 104.6, 65.6
    P = lambda x, y: (mx + (x - X0) * s, my + (y - Y0) * s)
    ln([P(*q) for q in ((105, 26), (167.5, 26), (171.5, 30), (171.5, 150.5), (167.5, 154.5), (105, 154.5), (101, 150.5), (101, 30))], 0.3, close=True)
    for n, p in MODULES.items(): ln([P(*q) for q in p], 0.2, close=True)
    for r in (SOM, WIFI): ln([P(r[0], r[1]), P(r[2], r[1]), P(r[2], r[3]), P(r[0], r[3])], 0.2, close=True)
    for n, x, y, h in (("CAMERA", 148.5, 39.5, 1.3), ("COMPUTER", 137.2, 78, 1.4), ("WI-FI", 129.5, 127.7, 1.4),
                       ("DISPLAY", 119.0, 149.6, 1.2), ("MOD", 160.9, 131.5, 1.3), ("AUDIO", 158.5, 146.7, 1.0)):
        t(n, *P(x, y), h, "c")
    t("PARTS SIDE", mx + 15.5, 124.2, 1.1, "c")
    # quick reference
    x = 141.5
    def head(s, y):
        t(s, x, y, 1.5); ln([(x, y + 1.5), (168.0, y + 1.5)], 0.15)
    def row(a, c, y):
        t(a, x, y, 1.1, stroke=True, margin=0); t(c, x + 8.6, y, 1.1, stroke=True, margin=0)
    head("MOD + AUDIO PINS", 66.6)
    for i, r in enumerate((("1", "3.3V"), ("2", "5V"), ("3", "3.8V (BAT)"), ("4", "GND"))): row(*r, 69.8 + 1.9 * i)
    head("BOOT SWITCH", 80.4)
    row("UP", "SD CARD", 83.6); row("DOWN", "eMMC", 85.5)
    head("SERIAL J2", 89.4)
    for i, r in enumerate((("1", "3.3V"), ("2", "RX"), ("3", "TX"), ("4", "5V"), ("5", "GND"))): row(*r, 92.5 + 1.8 * i)
    head("BATTERY", 107.8)
    row("TYPE", "3.7V LI-ION", 110.9)
    t("CHECK + AND - FIRST", x, 112.8, 1.1, stroke=True)
    t("NO REVERSE PROTECTION", x, 114.7, 1.1, stroke=True)
    # heartbeat across the board
    ln(pulse(101.8, 170.7, 134.0, 7.0, [136.25]), 0.5)
    t("OPEN HARDWARE", 108.6, 145.2, 1.2); t("GPL-3.0", 108.6, 147.4, 1.2)
    logo(lg[1], L, f(160.0), 144.8, 1.35, True)
