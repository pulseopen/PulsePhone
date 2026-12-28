"""Adds the PulsePhone silkscreen to a main board file.

    "C:/Program Files/KiCad/10.0/bin/python.exe" silkscreen.py IN.kicad_pcb OUT.kicad_pcb

Only silkscreen is changed: part names are moved, labels and graphics are added.
Everything added sits in one group, so running it again replaces the old set.
Positions are KiCad page coordinates in mm.
"""
import sys, math
import numpy as np
import pcbnew
from pcbnew import VECTOR2I, FromMM

F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
GROUP = "silkscreen-art"
FONT = "Bahnschrift"          # headings are stored as shapes, so nobody else needs the font
STEM = 0.115                  # thinnest stroke of FONT for 1 mm text
LOGO_RIGHT = 115.9            # R42 sits just right of this
MIN_H, MIN_W = 0.8, 0.15      # PCBWay's published minimum text height and line width
X0, Y0, X1, Y1 = 101.0, 26.0, 171.5, 154.5
RES = 0.05
PAD_GAP, EDGE_GAP = 0.15, 0.3

# Areas covered once the phone is assembled. Module outlines: case/modules/README.md
def _o(cx, cy, pts): return [(cx + x, cy + y) for x, y in pts]
MODULES = {
    "CAMERA": _o(137.8, 31.29, [(-5.92, -3.52), (25.17, -3.52), (25.17, 15.69), (-1.33, 15.69), (-1.33, 5.29), (-5.92, 5.29)]),
    "DISPLAY": _o(116.8, 146.54, [(-9.23, -6.26), (19.98, -6.26), (19.98, 1.24), (13.17, 1.24), (13.17, 6.03), (-9.23, 6.03)]),
    "AUDIO": _o(156.8, 151.25, [(-4.42, -12.18), (7.77, -12.18), (7.77, 3.03), (-4.42, 3.03)]),
    "MOD": _o(156.16, 131.9, [(-5.99, -7.32), (15.41, -7.32), (15.41, 6.48), (-5.99, 6.48)]),
}
SOM = (120.3, 47.8, 154.25, 104.76)      # no-part area under the computer module
KEEP_CLEAR = [(156.2, 141.5, 159.2, 147.5)]     # top side: a 3 x 6 mm support pad sits here
WIFI = (114.5, 116.7, 144.5, 138.7)      # 22 x 30 mm card, screw at H5

board = None
group = None
problems = []


class Mask:
    """Bitmap of places where silkscreen may not go."""
    def __init__(s):
        s.a = np.zeros((int((Y1 - Y0) / RES) + 1, int((X1 - X0) / RES) + 1), bool)
        s.sum = None
    def _ix(s, x0, y0, x1, y1):
        h, w = s.a.shape
        c = lambda v, m: max(0, min(m, v))
        return (c(int(math.floor((x0 - X0) / RES)), w), c(int(math.floor((y0 - Y0) / RES)), h),
                c(int(math.ceil((x1 - X0) / RES)), w), c(int(math.ceil((y1 - Y0) / RES)), h))
    def rect(s, x0, y0, x1, y1, g=0.0):
        a, b, c, d = s._ix(x0 - g, y0 - g, x1 + g, y1 + g)
        s.a[b:d, a:c] = True
        s.sum = None
    def disc(s, x, y, r):
        a, b, c, d = s._ix(x - r, y - r, x + r, y + r)
        yy, xx = np.mgrid[b:d, a:c]
        s.a[b:d, a:c] |= ((xx + .5) * RES + X0 - x) ** 2 + ((yy + .5) * RES + Y0 - y) ** 2 <= r * r
        s.sum = None
    def hit(s, x0, y0, x1, y1):
        if s.sum is None:
            s.sum = np.pad(s.a.cumsum(0, dtype=np.int32).cumsum(1), ((1, 0), (1, 0)))
        a, b, c, d = s._ix(x0, y0, x1, y1)
        return int(s.sum[d, c] - s.sum[b, c] - s.sum[d, a] + s.sum[b, a])


def mm(v): return v / 1e6
def box(bb): return mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
def V(x, y): return VECTOR2I(FromMM(float(x)), FromMM(float(y)))
def flip(x): return X0 + X1 - x          # x on the back, as you look at the back


def add(item):
    board.Add(item)
    group.AddItem(item)
    return item


def outside(b):
    return b[0] < X0 + EDGE_GAP or b[1] < Y0 + EDGE_GAP or b[2] > X1 - EDGE_GAP or b[3] > Y1 - EDGE_GAP


def label(s, x, y, h, layer=F, just="c", rot=0, stroke=False, weight=None, check=True, bold=False, margin=0.2):
    """Text centred on y. just: l, c or r. Headings use FONT, small text KiCad's own font."""
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(h), FromMM(h)))
    t.SetTextThickness(FromMM(weight or max(MIN_W, h * 0.16)))
    if not stroke:
        t.SetFontProp(FONT); t.SetBold(bold)
    t.SetHorizJustify({"l": pcbnew.GR_TEXT_H_ALIGN_LEFT, "c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetMirrored(layer == B)
    t.SetTextAngleDegrees(rot)
    t.SetPosition(V(x, y))
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(ps, 0, FromMM(0.005), pcbnew.ERROR_INSIDE)
    b = box(ps.BBox())
    if stroke:
        add(t)
    else:
        for i in range(ps.OutlineCount()):          # one shape per letter part
            one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(i))
            for j in range(ps.HoleCount(i)): one.AddHole(ps.Hole(i, j), 0)
            sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
            sh.SetPolyShape(one); sh.SetFilled(True); sh.SetLayer(layer)
            sh.SetWidth(FromMM(max(0, round(0.165 - STEM * h, 3))))      # thicken small headings to a printable line
            add(sh)
    m = masks[layer]
    if check:
        if outside(b): problems.append(f"{s!r} runs off the board {b}")
        n = m.hit(*b)
        if n: problems.append(f"{s!r} overlaps a part or label at {tuple(round(v, 2) for v in b)} ({n})")
        if vias.hit(*b): notes.append(f"{s!r} crosses a via")
    m.rect(*b, margin)
    return b


def path(pts, w=0.15, layer=F, dash=None, clip=True, close=False, gap=0.12, block=False):
    """Line that breaks where it would touch a pad, part, hole or label."""
    if close: pts = pts + [pts[0]]
    m = masks[layer]; r = w / 2 + gap
    run, runs, dist = [], [], 0.0
    def end():
        if len(run) > 1 and math.dist(run[0], run[-1]) > 0.7 or len(run) > 12: runs.append(list(run))
        run.clear()
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.dist((ax, ay), (bx, by)); n = max(1, int(L / 0.1))
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            on = not dash or (dist + L * i / n) % (dash[0] + dash[1]) < dash[0]
            bad = clip and (outside((x - w / 2, y - w / 2, x + w / 2, y + w / 2)) or m.hit(x - r, y - r, x + r, y + r))
            if on and not bad: run.append((x, y))
            else: end()
        dist += L
    end()
    for q in runs:                       # merge straight samples into single segments
        keep = [q[0]]
        for i in range(1, len(q) - 1):
            (a, b), (c, d), (e, f) = keep[-1], q[i], q[i + 1]
            if abs((c - a) * (f - b) - (d - b) * (e - a)) > 1e-6: keep.append(q[i])
        keep.append(q[-1])
        for p, s in zip(keep, keep[1:]):
            if math.dist(p, s) < 0.01: continue
            l = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
            l.SetStart(V(*p)); l.SetEnd(V(*s)); l.SetWidth(FromMM(w)); l.SetLayer(layer); add(l)
    if block:
        for q in runs:
            for x, y in q: m.rect(x, y, x, y, w / 2 + 0.15)


def poly(pts, layer=F):
    sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
    sh.SetPolyPoints([V(*p) for p in pts]); sh.SetFilled(True); sh.SetWidth(0); sh.SetLayer(layer); add(sh)
    xs, ys = zip(*pts); masks[layer].rect(min(xs), min(ys), max(xs), max(ys), 0.15)


def dot(x, y, r, layer=F):
    poly([(x + r * math.cos(a * math.pi / 12), y + r * math.sin(a * math.pi / 12)) for a in range(24)], layer)


def corners(x0, y0, x1, y1, n=1.6, **k):
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        path([(x + sx * n, y), (x, y), (x, y + sy * n)], **k)


def pulse(x0, x1, y, a, at):
    """Heartbeat line, the motif from the PulsePhone logo."""
    w = a * 0.55; p = [(x0, y)]
    for c in at:
        p += [(c - 2.2 * w, y), (c - 1.7 * w, y - .22 * a), (c - 1.2 * w, y), (c - .75 * w, y), (c - .45 * w, y + .25 * a),
              (c, y - a), (c + .45 * w, y + .6 * a), (c + .8 * w, y), (c + 1.5 * w, y), (c + 2 * w, y - .3 * a), (c + 2.6 * w, y)]
    return p + [(x1, y)]


def logo(src, layer, x, y, scale, mirror):
    """Copy of a logo already on the board, scaled, with its centre at x, y."""
    items = [g for g in src.GraphicalItems() if g.GetLayer() == F]
    bs = [box(g.GetBoundingBox()) for g in items]
    cx, cy = (min(b[0] for b in bs) + max(b[2] for b in bs)) / 2, (min(b[1] for b in bs) + max(b[3] for b in bs)) / 2
    s = -scale if mirror else scale
    for g in items:
        ps = pcbnew.SHAPE_POLY_SET(g.GetPolyShape())
        out = pcbnew.SHAPE_POLY_SET()
        for i in range(ps.OutlineCount()):
            for j in range(-1, ps.HoleCount(i)):
                ch = ps.Outline(i) if j < 0 else ps.Hole(i, j)
                new = pcbnew.SHAPE_LINE_CHAIN()
                for q in range(ch.PointCount()):
                    p = ch.CPoint(q); new.Append(V(x + (mm(p.x) - cx) * s, y + (mm(p.y) - cy) * scale))
                new.SetClosed(True)
                out.AddOutline(new) if j < 0 else out.AddHole(new, i)
        sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
        sh.SetPolyShape(out); sh.SetFilled(True); sh.SetWidth(int(g.GetWidth() * scale)); sh.SetLayer(layer); add(sh)
        b = box(sh.GetBoundingBox())
        n = masks[layer].hit(*b)
        if n and (b[3] - b[1]) < 4 * scale: problems.append(f"logo piece overlaps something at {b}")
    masks[layer].rect(x - 8 * scale, y - 2.65 * scale, x + 8 * scale, y + 2.65 * scale)


# ---------------------------------------------------------------- setup

def body(f):
    """Area hidden by the part itself, pads included."""
    bs = [box(p.GetBoundingBox()) for p in f.Pads()]
    bs += [box(g.GetBoundingBox()) for g in f.GraphicalItems()
           if g.GetLayer() in (pcbnew.F_Fab,) and g.GetClass() == "PCB_SHAPE"]
    if not bs: return None
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


def prepare():
    for g in list(board.Groups()):
        if g.GetName() == GROUP:
            for it in list(g.GetItems()): board.Delete(it)
            board.Delete(g)
    for d in list(board.GetDrawings()):            # old loose labels, replaced below
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() == F: board.Delete(d)
    for f in board.GetFootprints():               # front logo stays left of the parts beside it
        if f.GetReference() != "G***": continue
        items = [g for g in f.GraphicalItems() if g.GetLayer() == F]
        left = min(box(g.GetBoundingBox())[0] for g in items); right = max(box(g.GetBoundingBox())[2] for g in items)
        if right > LOGO_RIGHT + 0.01:
            y = f.GetPosition().y
            for g in items:
                ps = pcbnew.SHAPE_POLY_SET(g.GetPolyShape()); k = (LOGO_RIGHT - left) / (right - left)
                ps.Scale(k, k, VECTOR2I(FromMM(left), y)); g.SetPolyShape(ps)
    for f in board.GetFootprints():
        for g in list(f.GraphicalItems()):
            if g.GetLayer() not in (F, B): continue
            if g.GetClass() == "PCB_TEXT":
                if f.GetReference() == "BT1": f.Delete(g)
            elif 0 < g.GetWidth() < FromMM(MIN_W): g.SetWidth(FromMM(MIN_W))


def obstacles():
    for k in KEEP_CLEAR: masks[F].rect(*k, 0.2)
    for f in board.GetFootprints():
        b = body(f)
        if b: masks[F].rect(*b, 0.1)
        for p in f.Pads():
            c = p.GetPosition(); d = max(p.GetDrillSize().x, p.GetDrillSize().y)
            for l, cu in ((F, pcbnew.F_Cu), (B, pcbnew.B_Cu)):
                if p.IsOnLayer(cu) or p.IsOnLayer(pcbnew.F_Mask if l == F else pcbnew.B_Mask):
                    masks[l].rect(*box(p.GetBoundingBox()), PAD_GAP + 0.05)
                elif d: masks[l].disc(mm(c.x), mm(c.y), mm(d) / 2 + 0.25)
        for g in f.GraphicalItems():
            if g.GetLayer() in (F, B): masks[g.GetLayer()].rect(*box(g.GetBoundingBox()), 0.1)
    for v in board.GetTracks():
        if v.GetClass() == "PCB_VIA": vias.disc(mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrillValue()) / 2)
    # the slanted corners
    for cx, sx in ((X0, 1), (X1, -1)):
        for cy, sy in ((Y0, 1), (Y1, -1)):
            for i in range(0, 87):
                k = i * RES
                a, b = sorted((cx, cx + sx * (4.35 - k)))
                c, d = sorted((cy + sy * k, cy + sy * (k + RES)))
                for l in (F, B): masks[l].rect(a, c, b, d)


# ---------------------------------------------------------------- part names

def covered(x, y):
    if SOM[0] < x < SOM[2] and SOM[1] < y < SOM[3]: return True
    if WIFI[0] < x < WIFI[2] and WIFI[1] < y < WIFI[3]: return True
    for p in MODULES.values():
        ins = False
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
            if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: ins = not ins
        if ins: return True
    return False


HIDE = {"G***", "GND1", "VBAT1", "3.3V1", "5V1", "BT1"}     # these get plain labels instead


def names():
    parts = []
    bodies = {f.GetReference(): body(f) for f in board.GetFootprints() if f.GetReference() != "G***"}
    for f in board.GetFootprints():
        r = f.Reference(); ref = f.GetReference()
        if ref in HIDE:
            r.SetVisible(False); continue
        r.SetVisible(True); r.SetLayer(F); r.SetFont(None); r.SetItalic(False); r.SetBold(False)
        r.SetKeepUpright(False)
        r.SetTextSize(VECTOR2I(FromMM(MIN_H), FromMM(MIN_H))); r.SetTextThickness(FromMM(MIN_W))
        r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        r.SetTextAngleDegrees(0); r.SetPosition(V(0, 0))
        ps = pcbnew.SHAPE_POLY_SET(); r.TransformTextToPolySet(ps, 0, FromMM(0.01), pcbnew.ERROR_INSIDE)
        t = box(ps.BBox())
        cand = []
        b = bodies[ref]; bx, by = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        hid = covered(bx, by)
        close = [o for k, o in bodies.items() if k != ref and o and rdist(o, b) < 7]
        big = max(b[2] - b[0], b[3] - b[1]) > 6
        for rot in (0, 90):
            tb = t if not rot else (t[1], -t[2], t[3], -t[0])
            w, h = tb[2] - tb[0], tb[3] - tb[1]; ox, oy = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
            for gap in np.arange(0.2, 2.9, 0.15):
                hx, hy = (b[2] - b[0]) / 2 + gap + w / 2, (b[3] - b[1]) / 2 + gap + h / 2
                spots = [(bx + s, by + q * hy, abs(s)) for q in (-1, 1) for s in np.arange(-hx, hx + .01, .2)]
                spots += [(bx + q * hx, by + s, abs(s)) for q in (-1, 1) for s in np.arange(-hy, hy + .01, .2)]
                for x, y, off in spots:
                    q = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    if outside(q) or masks[F].hit(*q): continue
                    cost = 1.6 * gap + (0.1 if big else 0.55) * off + (0.5 if rot else 0) + (1.5 if vias.hit(*q) else 0)
                    if covered(x, y) and not hid: cost += 3
                    own = rdist(q, b)
                    near = min((rdist(q, o) for o in close), default=9)
                    if near < own + 0.15: cost += 5 * (own + 0.15 - near) + 4.0     # must read as this part's name
                    cand.append((cost, q, rot, x - ox, y - oy, near < own + 0.15 or own > 1.2, b))
        cand.sort(key=lambda c: c[0])
        parts.append([ref, r, cand[:900]])
    clash = lambda p, q, g=0.35, k=0.18: p[0] < q[2] + g and q[0] < p[2] + g and p[1] < q[3] + k and q[1] < p[3] + k
    chosen = {}
    queue = sorted(range(len(parts)), key=lambda i: len(parts[i][2]))
    tries = [0] * len(parts); steps = 0
    while queue and steps < 6000:                 # place, and push out weaker claims when stuck
        steps += 1; i = queue.pop(0); best = None
        for c in parts[i][2]:
            if best and c[0] >= best[0]: break
            hits = [j for j, o in chosen.items() if clash(c[1], o[1])]
            tot = c[0] + sum(2 + 1.5 * tries[j] for j in hits)
            if best is None or tot < best[0]: best = (tot, c, hits)
        if not best:
            problems.append(f"no room for the name {parts[i][0]}"); parts[i][1].SetVisible(False); continue
        for j in best[2]: del chosen[j]; queue.append(j)
        chosen[i] = best[1]; tries[i] += 1
    for i in queue: problems.append(f"no room for the name {parts[i][0]}"); parts[i][1].SetVisible(False)
    for i, c in chosen.items():
        r = parts[i][1]; r.SetTextAngleDegrees(c[2]); r.SetPosition(V(c[3], c[4])); masks[F].rect(*c[1], 0.12)
    for i, c in chosen.items():                   # a thin pointer where a name could be misread
        if not c[5]: continue
        q, b = c[1], c[6]
        ax, ay = min(max((b[0] + b[2]) / 2, q[0]), q[2]), min(max((b[1] + b[3]) / 2, q[1]), q[3])
        ex, ey = min(max(ax, b[0]), b[2]), min(max(ay, b[1]), b[3])
        L = math.dist((ax, ay), (ex, ey))
        print("pointer for", parts[i][0], round(L, 2), "mm")
        if L > 0.75: path([(ax + (ex - ax) * .25 / L, ay + (ey - ay) * .25 / L), (ex - (ex - ax) * .2 / L, ey - (ey - ay) * .2 / L)], 0.15, clip=False)
    far = [(parts[i][0], round(c[0], 1)) for i, c in chosen.items() if c[0] > 4]
    print("names placed:", len(chosen), "| least tidy:", sorted(far, key=lambda z: -z[1])[:15])


def rdist(p, q):
    return math.hypot(max(p[0] - q[2], q[0] - p[2], 0), max(p[1] - q[3], q[1] - p[3], 0))


exec(open(__file__.replace("silkscreen.py", "design.py"), encoding="utf8").read())

if __name__ == "__main__":
    board = pcbnew.LoadBoard(sys.argv[1])
    masks = {F: Mask(), B: Mask()}; vias = Mask(); notes = []
    prepare()
    group = pcbnew.PCB_GROUP(board); group.SetName(GROUP); board.Add(group)
    obstacles()
    front_labels(); names(); front_lines(); back()
    board.Save(sys.argv[2])
    for n in notes: print("note:", n)
    for p in problems: print("PROBLEM:", p)
    print("problems:", len(problems))
