"""Checks a module against the main board: which contacts really touch, and what sits underneath.
Usage: check_mating.py <main board .kicad_pcb>"""
import pcbnew, sys, os, math
mm = lambda v: v/1e6; MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
main = pcbnew.LoadBoard(sys.argv[1])
def box(f, side):      # pads and drawn body together
    bs = [p.GetBoundingBox() for p in f.Pads()]+[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab) and g.GetClass() == "PCB_SHAPE"]
    if not bs: return (9e9, 9e9, -9e9, -9e9)
    return (min(mm(b.GetX()) for b in bs), min(mm(b.GetY()) for b in bs), max(mm(b.GetRight()) for b in bs), max(mm(b.GetBottom()) for b in bs))
for name, sock in (("ir_mod", "J8"), ("audio", "J5"), ("camera_spacer", "J3")):
    b = pcbnew.LoadBoard(os.path.join(MOD, name, name+".kicad_pcb")); j = b.FindFootprintByReference("J1"); s = main.FindFootprintByReference(sock)
    print(f"\n== {name} on {sock}: plug on the {'underside' if j.IsFlipped() else 'TOP - WRONG'}, socket on the {'top' if not s.IsFlipped() else 'BOTTOM - WRONG'}")
    bad = 0
    for p in sorted((p for p in j.Pads() if p.GetNumber().isdigit()), key=lambda p: int(p.GetNumber())):
        q = min((q for q in s.Pads() if q.GetNumber().isdigit()), key=lambda q: (q.GetPosition()-p.GetPosition()).EuclideanNorm())
        d = mm((q.GetPosition()-p.GetPosition()).EuclideanNorm()); bad += q.GetNumber() != p.GetNumber() or d > 0.2
        if "unconnected" not in p.GetNetname(): print(f"  pin {p.GetNumber():>2} {p.GetNetname():10} touches {sock}.{q.GetNumber():<2} {q.GetNetname()}")
    print("  contacts that do not meet the same number:", bad)
    e = b.GetBoardEdgesBoundingBox(); E = (mm(e.GetX()), mm(e.GetY()), mm(e.GetRight()), mm(e.GetBottom())); under = [(f.GetReference(), f.GetValue(), box(f, 0)) for f in main.GetFootprints() if not f.IsFlipped() and f.GetReference() != sock]
    hit = lambda a, c, g=0: a[0] < c[2]+g and a[2] > c[0]-g and a[1] < c[3]+g and a[3] > c[1]-g
    print("  main board parts under the outline:", ", ".join(f"{r} {v}" for r, v, c in under if hit(E, c)) or "none")
    mine = [(f.GetReference(), f.GetValue(), box(f, 1)) for f in b.GetFootprints() if f.IsFlipped() and f.GetReference() != "J1"]+[(f"{f.GetReference()} wire pad {p.GetNumber()}", "", tuple(mm(v) for v in (p.GetBoundingBox().GetX(), p.GetBoundingBox().GetY(), p.GetBoundingBox().GetRight(), p.GetBoundingBox().GetBottom()))) for f in b.GetFootprints() if not f.IsFlipped() for p in f.Pads() if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu)]
    for r, v, c in mine:
        o = [f"{r2} {v2}" for r2, v2, c2 in under if hit(c, c2, 0.1)]+([sock] if hit(c, box(s, 0), 0) else [])
        print(f"  underside {r} {v}: over", ", ".join(o) or "nothing")
