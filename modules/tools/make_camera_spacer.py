"""Draws and lays out the spacer between J3 and the camera board. Run with KiCad's Python.
Every contact of the main board goes straight up to the same contact of an identical socket, so the spacer works either way round."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_schematics as S
NETS = "CSI_CLK_P CSI_CLK_N GND GND CSI_0_N CSI_0_P GND GND CSI_1_N CSI_1_P GND GND 5V 3V3 GND BAT CAM_I2C_SDA CAM_I2C_SCL NC19 CAM_GPIO".split()+[f"NC{n}" for n in range(21, 35)]
def sheet():
    s = S.Sheet("camera_spacer", "PulsePhone camera spacer", [
        (20, 27, "Plugs into J3 on the main board and lifts the camera board by 2.1 mm, so that the camera's cable stays flat."),
        (20, 31, "Pin n below is joined to pin n above. Nothing else is on the board.")]); s.PWR = {}
    n = {str(i): v for i, v in enumerate(NETS, 1)}
    s.plug(n)
    s.part("Connector_Generic", "Conn_02x17_Odd_Even", "J2", "DF40C-34DS-0.4V(51)", 165.1, 88.9, n, fp="Connector_Hirose_DF40:Hirose_DF40C-34DS-0.4V_2x17_P0.4mm", extra={"MPN": "DF40C-34DS-0.4V(51)"}, rp=(160.02, 60.96), vp=(160.02, 63.5))
    s.text(58, 56, "To J3 on the main board"); s.text(160, 56, "To J1 on the camera board")
    s.save()
    with open(os.path.join(S.ROOT, "camera_spacer", "camera_spacer-parts.csv"), "w", newline="\n") as f:
        f.write('"Ref","Qty","Value","Part number","Footprint"\n"J1","1","Plug, underside","DF40C-34DP-0.4V(51)","Connector_Hirose_DF40:Hirose_DF40C-34DP-0.4V_2x17-1MP_P0.4mm"\n"J2","1","Socket, top","DF40C-34DS-0.4V(51)","Connector_Hirose_DF40:Hirose_DF40C-34DS-0.4V_2x17_P0.4mm"\n')
def board():
    import layout_lib as L; from layout_lib import Module, pcbnew, mm, MM, V
    X, Y = 137.8, 31.29; F, B = 0, 1; w, h = 5.6, 3.5
    m = Module("camera_spacer", [(X-w, Y-h), (X+w, Y-h), (X+w, Y+h), (X-w, Y+h)], thickness=0.6, radii=[.5]*4)
    m.place("J1", X, Y, 180, True); m.match("J1", {"1": (141.0, 29.75), "2": (141.0, 32.83), "33": (134.6, 29.75), "34": (134.6, 32.83)}); m.place("J2", X, Y, 180)
    at = lambda r, n: (lambda p: (mm(p.x), mm(p.y)))(m.fps[r].FindPadByNumber(str(n)).GetPosition())
    def tr(l, a, b, n, w=0.2):
        t = pcbnew.PCB_TRACK(m.b); t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(w)); t.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[l]); t.SetNet(m.nets[n]); m.b.Add(t)
    for n in range(1, 35):
        (x, y), (x2, y2) = at("J1", n), at("J2", n); assert abs(x-x2) < .01 and abs(y-y2) < .2, n
        s = 1 if y > Y else -1; v = (x, Y+s*(2.4 if (n+1)//2 % 2 else 0.45)); net = "/"+NETS[n-1]          # every other hole lies between the rows
        m.via(*v, net); tr(B, (x, y), v, net); tr(F, (x2, y2), v, net)
    for l in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(m.b); z.SetLayer(l); z.SetNet(m.nets["/GND"]); o = z.Outline(); o.NewOutline()
        for p in m.outline: o.Append(V(*p))
        z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2)); z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); m.b.Add(z)
    m.b.BuildConnectivity(); pcbnew.ZONE_FILLER(m.b).Fill(m.b.Zones()); m.save()
if __name__ == "__main__": sheet(); board()
