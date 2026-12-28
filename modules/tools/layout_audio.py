import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout_lib import *
X0, Y0, X1, Y1 = 152.38, 139.07, 164.57, 154.28
m = Module("audio", [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
m.place("J1", 156.8, 151.25, 0, True)
m.match("J1", {"1": (153.6, 152.79), "2": (153.6, 149.71), "33": (160.0, 152.79), "34": (160.0, 149.71)})
m.place("LS1", 158.36, 146.7)                              # covers the whole top, so every other part is underneath
# Underneath, parts stay clear of the main board's tall capacitors (C2, C3, C6, C13), of J5 and of the
# support pad at x 156.2 to 159.2, y 141.5 to 147.5.
m.place("U1", 154.4, 146.4, 90, True); m.place("C3", 153.4, 142.0, 90, True); m.place("C4", 154.3, 144.0, 0, True)
m.place("C1", 160.4, 147.25, 0, True); m.place("C2", 160.4, 148.25, 0, True)
m.place("R1", 162.5, 147.25, 0, True); m.place("R2", 162.5, 148.25, 0, True)
m.place("R3", 160.4, 144.28, 0, True); m.place("R4", 162.32, 144.28, 0, True)
if m.route(["/SPK_P", "/SPK_N", "+BATT"], {"/SPK_P": 0.35, "/SPK_N": 0.35, "+BATT": 0.25, "GND": 0.25}, stubs=True): m.ground(0.7)
for i, t in enumerate(["PulsePhone", "audio v0.1", "plugs into J5", "speaker goes", "on this side"]): m.text(t, 158.36, 141.5+1.4*i, 0.8)
m.text("wires here", 158.36, 152, 0.8)
m.text("+", 164.1, 152.9, 0.8, pcbnew.B_SilkS); m.text("-", 162.2, 150.2, 0.8, pcbnew.B_SilkS); m.text("1", 152.95, 153.6, 0.8, pcbnew.B_SilkS)
m.save()
