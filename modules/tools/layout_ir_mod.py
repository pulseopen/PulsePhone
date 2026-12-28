import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout_lib import *
X0, Y0, X1, Y1 = 150.17, 124.58, 171.57, 138.38
m = Module("ir_mod", [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
m.place("J1", 156.16, 131.9, 0, True)
m.match("J1", {"1": (154.62, 128.7), "2": (157.7, 128.7), "33": (154.62, 135.1), "34": (157.7, 135.1)})
m.place("D1", 158.76, 127.5); m.place("U1", 158.76, 133.9)          # both look out through the plate's window
m.place("Q1", 153.9, 127.6); m.place("R2", 153.2, 130.6, 180); m.place("R3", 153.2, 131.8)
m.place("R4", 164.0, 127.5, 180); m.place("C2", 164.0, 125.6); m.place("C3", 164.0, 129.3)
m.place("R1", 163.6, 135.9, 180); m.place("C1", 164.2, 134.3, 0)
for i in range(7): m.place(f"TP{i+1}", 170.3, 125.78+1.9*i)
if m.route(["IR_TX"], {"+3V3": 0.25, "+5V": 0.25, "/LED_A": 0.4, "/LED_K": 0.4, "GND": 0.25}): m.ground(avoid=[(166.9, 124.5, 169.6, 138.4), (155.5, 124.5, 162, 126), (155.5, 136.5, 162, 138.4)])
for i, t in enumerate(["3V3", "5V", "GND", "SDA", "SCL", "TX", "RX"]): m.text(t, 168.35, 125.78+1.9*i, 0.7)
m.text("SEND", 158.76, 125.4, 0.8); m.text("RECEIVE", 158.76, 137.1, 0.8)
m.text("PulsePhone IR mod v0.1", 163, 126.2, 0.8, pcbnew.B_SilkS); m.text("plugs into J8", 164.5, 127.6, 0.8, pcbnew.B_SilkS); m.text("1", 153.0, 128.3, 0.9, pcbnew.B_SilkS)
m.save()
