"""Builds a module board from its netlist: parts at fixed places, then a small two-layer router.
Run with KiCad's own Python. Coordinates are the main board's page coordinates in mm."""
import pcbnew, os, re, time, heapq, math, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
KI = os.path.dirname(os.path.dirname(os.path.abspath(pcbnew.__file__)))
while not os.path.isdir(os.path.join(KI, "share", "kicad")): KI = os.path.dirname(KI)
FPS = os.path.join(KI, "share", "kicad", "footprints"); CLI = os.path.join(KI, "bin", "kicad-cli.exe")
MM = pcbnew.FromMM; mm = lambda v: v/1e6; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
G, CLR = 0.05, 0.16          # routing grid and copper gap. PCBWay's cheapest class is 6 mil = 0.1524 mm
VIA, HOLE = 0.6, 0.3
SEEDS = {"ir_mod": 6, "audio": 12}                   # best routing order found for each board

def sexp(t):
    out, st = [], []; cur = out
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m[2] == "(": n = []; cur.append(n); st.append(cur); cur = n
        elif m[2] == ")": cur = st.pop()
        else: cur.append(m[1] if m[1] is not None else m[3])
    return out[0]
get = lambda e, k: [x for x in e if isinstance(x, list) and x and x[0] == k]

class Module:
    def __init__(s, name, outline, thickness=1.0, layers=2, radii=None):
        s.name, s.outline = name, outline; s.dir = os.path.join(MOD, name)
        net = os.path.join(tempfile.mkdtemp(), "n.net")
        subprocess.run([CLI, "sch", "export", "netlist", "-o", net, os.path.join(s.dir, name+".kicad_sch")], check=True, stdout=subprocess.DEVNULL)
        t = sexp(open(net, encoding="utf8").read())
        s.parts = {get(c, "ref")[0][1]: c for c in get(get(t, "components")[0], "comp")}
        s.pin = {(get(n, "ref")[0][1], get(n, "pin")[0][1]): get(e, "name")[0][1] for e in get(get(t, "nets")[0], "net") for n in get(e, "node")}
        out = os.environ.get("LAYOUT_OUT")          # trial runs go to their own folder
        s.path = os.path.join(out or s.dir, name+".kicad_pcb")
        if out: import shutil; [shutil.copy(os.path.join(s.dir, name+e), out) for e in (".kicad_pro", ".kicad_sch")]
        s.b = b = pcbnew.BOARD(); ds = b.GetDesignSettings(); ds.SetBoardThickness(MM(thickness)); b.SetCopperLayerCount(layers)
        ds.m_TrackMinWidth = MM(0.153); ds.m_MinClearance = MM(0.153); ds.m_ViasMinSize = MM(0.6); ds.m_MinThroughDrill = MM(0.3); ds.m_CopperEdgeClearance = MM(0.3)
        nc = ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(MM(0.153)); nc.SetTrackWidth(MM(0.16)); nc.SetViaDiameter(MM(VIA)); nc.SetViaDrill(MM(HOLE))
        s.nets = {}
        for n in sorted(set(s.pin.values())):
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); s.nets[n] = ni
        c = 0.4; pts = []
        if radii: s.rounded(outline, radii)
        for i, p in enumerate(outline if not radii else []):       # small chamfer on each corner
            for q in (outline[i-1], outline[(i+1) % len(outline)]):
                d = math.dist(p, q); pts.append((p[0]+(q[0]-p[0])*c/d, p[1]+(q[1]-p[1])*c/d))
        for i, p in enumerate(pts):
            l = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); l.SetStart(V(*p)); l.SetEnd(V(*pts[(i+1) % len(pts)])); l.SetLayer(pcbnew.Edge_Cuts); l.SetWidth(MM(0.05)); b.Add(l)
        s.fps = {}; s.lines = []; s.vias = []; s.fast = False; s.rule = 0.153; s.core = 0; s.gnd = "GND"; s.planes = {}; s.skip = set(); s.secs = 45; s.seed = 0; s.routes = None   # fast: search toward the goal first

    def rounded(s, pts, radii):
        """Board edge with a true arc on every corner."""
        ends = []
        def edge(a, z, m=None):
            l = pcbnew.PCB_SHAPE(s.b, pcbnew.SHAPE_T_ARC if m else pcbnew.SHAPE_T_SEGMENT); l.SetLayer(pcbnew.Edge_Cuts); l.SetWidth(MM(0.05)); s.b.Add(l)
            if m: l.SetArcGeometry(V(*a), V(*m), V(*z))
            else: l.SetStart(V(*a)); l.SetEnd(V(*z))
        for i, ((x, y), r) in enumerate(zip(pts, radii)):
            u, w = [((q[0]-x)*r/math.dist(q, (x, y)), (q[1]-y)*r/math.dist(q, (x, y))) for q in (pts[i-1], pts[(i+1) % len(pts)])]
            a, z = (x+u[0], y+u[1]), (x+w[0], y+w[1]); ends.append((a, z))
            t = math.acos(max(-1, min(1, (u[0]*w[0]+u[1]*w[1])/r/r)))/2
            q = r*math.tan(t); g = r/math.cos(t)-q; n = math.hypot(u[0]+w[0], u[1]+w[1])      # arc touching both sides at r from the corner
            edge(a, z, (x+(u[0]+w[0])/n*g, y+(u[1]+w[1])/n*g))
        for i, (a, z) in enumerate(ends): edge(ends[i-1][1], a)

    def place(s, ref, x, y, rot=0, bottom=False, ref_at=None):
        c = s.parts[ref]; lib, name = get(c, "footprint")[0][1].split(":")
        d = os.path.join(MOD, "PulseModules.pretty") if lib == "PulseModules" else os.path.join(s.dir, lib+".pretty") if os.path.isdir(os.path.join(s.dir, lib+".pretty")) else os.path.join(FPS, lib+".pretty")
        f = pcbnew.FootprintLoad(d, name); assert f, (d, name)
        f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(ref); f.SetValue(get(c, "value")[0][1])
        f.SetPath(pcbnew.KIID_PATH("/"+get(c, "tstamps")[-1][1])); s.b.Add(f)
        for e in get(get(c, "fields")[0], "field") if get(c, "fields") else []:
            k = get(e, "name")[0][1]
            if k not in ("Footprint", "Datasheet", "Description", "Reference", "Value"): f.SetField(k, e[-1] if isinstance(e[-1], str) else ""); [q.SetVisible(False) for q in f.GetFields() if q.GetName() == k]
        pr = [get(p, "name")[0][1] for p in get(c, "property")]
        if "exclude_from_bom" in pr: f.SetExcludedFromBOM(True)
        if "dnp" in pr: f.SetDNP(True)
        f.SetPosition(V(x, y))
        if bottom: f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(rot)
        for p in f.Pads():
            n = s.pin.get((ref, p.GetNumber()))
            if n: p.SetNet(s.nets[n])
        r = f.Reference(); f.Value().SetVisible(False); r.SetTextSize(V(0.8, 0.8)); r.SetTextThickness(MM(0.12))
        if ref_at is None: r.SetVisible(False)
        else: r.SetPosition(V(*ref_at)); r.SetTextAngleDegrees(0); r.SetKeepUpright(True)
        s.fps[ref] = f; return f

    def match(s, ref, main):
        """The plug must sit pin on pin on the main board's socket. main = {pin: (x, y)}"""
        f = s.fps[ref]
        for rot in (0, 90, 180, 270):
            f.SetOrientationDegrees(rot)
            p = {q.GetNumber(): q.GetPosition() for q in f.Pads()}
            e = max(math.hypot(mm(p[k].x)-x, mm(p[k].y)-y) for k, (x, y) in main.items())
            if e < 0.3: print(s.name, ref, "pins over the main board's pins, worst offset", round(e, 3), "mm, turn", rot); return
        raise SystemExit("plug does not match the main board")

    def text(s, t, x, y, size=0.8, layer=pcbnew.F_SilkS, rot=0):
        o = pcbnew.PCB_TEXT(s.b); o.SetText(t); o.SetPosition(V(x, y)); o.SetLayer(layer); o.SetTextSize(V(size, size)); o.SetTextThickness(MM(max(0.1, size*0.15))); o.SetTextAngleDegrees(rot)
        if layer == pcbnew.B_SilkS: o.SetMirrored(True)
        s.b.Add(o)

    # ---- router: every net grows as a tree; a blocked net may push others out, which are then routed again
    def route(s, order=(), width={}, keep=(), rounds=150, stubs=False, fixed={}):
        """stubs: join each ground pad to the ground areas with its own via, instead of one ground track tree.
        fixed: tracks laid by hand, {net: [(layer, or 2 for a via, x0, y0, x1, y1, width)]}. Nothing may cross them"""
        xs = [p[0] for p in s.outline]; ys = [p[1] for p in s.outline]; s.x0, s.y0 = min(xs), min(ys)
        j = s.fps["J1"].FindPadByNumber("1").GetPosition(); s.x0 += (mm(j.x)-s.x0) % G - G; s.y0 += (mm(j.y)-s.y0) % G - G    # line the grid up with the plug
        W, H = int(round((max(xs)-s.x0)/G))+2, int(round((max(ys)-s.y0)/G))+2
        X = s.x0+np.arange(W)*G; Y = s.y0+np.arange(H)*G; s.XX, s.YY = np.meshgrid(X, Y, indexing="ij")
        pads = []; shapes = []                     # shapes: what other nets must avoid. Slanted pads are cut into thin strips
        for r, f in s.fps.items():
            for p in f.Pads():
                if not p.IsOnCopperLayer(): continue
                L = [l for l, k in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu)) if p.IsOnLayer(k)]
                bb = p.GetBoundingBox(); n = p.GetNetname() or f"~{r}.{p.GetNumber()}"
                if p.GetShape() == pcbnew.PAD_SHAPE_CUSTOM or p.GetOrientationDegrees() % 90 > 0.1:
                    q = p.GetEffectivePolygon(p.GetLayer()).Outline(0); q = [(mm(q.CPoint(i).x), mm(q.CPoint(i).y)) for i in range(q.PointCount())]; c = p.GetPosition(); y = min(v[1] for v in q); y1 = max(v[1] for v in q)
                    while y < y1:
                        xs_ = [a[0]+(b[0]-a[0])*(v-a[1])/(b[1]-a[1]) for v in (y+0.001, min(y+0.04, y1)-0.001) for a, b in zip(q, q[1:]+q[:1]) if (a[1] > v) != (b[1] > v)]
                        if xs_: shapes.append((n, L, min(xs_), y, max(xs_), min(y+0.04, y1)))
                        y += 0.04
                    k = 74000; pads.append((n, L, mm(c.x-k), mm(c.y-k), mm(c.x+k), mm(c.y+k), mm(c.x), mm(c.y))); continue
                shapes.append((n, L, mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()))); pads.append((p.GetNetname() or f"~{r}.{p.GetNumber()}", L, mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), mm(p.GetPosition().x), mm(p.GetPosition().y)))
        s.pads = pads
        def win(x0, y0, x1, y1, d):               # the part of the grid that a shape can touch
            c = lambda v, n: max(0, min(n, v)); return (slice(c(int((x0-d-s.x0)/G)-1, W), c(int((x1+d-s.x0)/G)+3, W)), slice(c(int((y0-d-s.y0)/G)-1, H), c(int((y1+d-s.y0)/G)+3, H)))
        def rect(x0, y0, x1, y1, d, on, add=None):
            w = win(x0, y0, x1, y1, d); XX, YY = s.XX[w], s.YY[w]; m = np.hypot(np.maximum(np.maximum(x0-XX, XX-x1), 0), np.maximum(np.maximum(y0-YY, YY-y1), 0)) < d-1e-6
            for o in on:
                if add is None: o[w] |= m
                else: o[w][m] += add
        def seg(ax, ay, bx, by, d, on, add=None):
            w = win(min(ax, bx), min(ay, by), max(ax, bx), max(ay, by), d); XX, YY = s.XX[w], s.YY[w]
            vx, vy = bx-ax, by-ay; q = vx*vx+vy*vy; t = np.clip(((XX-ax)*vx+(YY-ay)*vy)/q, 0, 1) if q else 0
            m = np.hypot(XX-ax-t*vx, YY-ay-t*vy) < d-1e-6
            for o in on:
                if add is None: o[w] |= m
                else: o[w][m] += add
        edge = np.full((W, H), 9.0)
        for i, a in enumerate(s.outline):
            c = s.outline[i-1]; vx, vy = c[0]-a[0], c[1]-a[1]; t = np.clip(((s.XX-a[0])*vx+(s.YY-a[1])*vy)/(vx*vx+vy*vy), 0, 1); edge = np.minimum(edge, np.hypot(s.XX-a[0]-t*vx, s.YY-a[1]-t*vy))
        inside = np.zeros((W, H), bool)
        for i, a in enumerate(s.outline):
            c = s.outline[i-1]; cr = (a[1] > s.YY) != (c[1] > s.YY)
            if a[1] != c[1]: inside ^= cr & (s.XX < (c[0]-a[0])*(s.YY-a[1])/(c[1]-a[1])+a[0])
        gr = lambda x, y: (int(round((x-s.x0)/G)), int(round((y-s.y0)/G)))
        if s.core: return s.route_core(shapes, pads, keep, fixed, width, np.where(inside, edge, -1.0), W, H)
        done = {}                                  # net -> list of (layer|2, ax, ay, bx, by, w)
        nets = [n for n in s.nets if n not in fixed and sum(p[0] == n for p in pads) > 1]
        todo = [n for n in order if n in nets] + [n for n in nets if n not in order]
        # LAYOUT_SEED shuffles the order the nets are tried in; tools/try_orders.sh keeps the best result
        t0 = time.time(); seed = os.environ.get("LAYOUT_SEED", SEEDS.get(s.name))
        if seed: import random; random.Random(int(seed)).shuffle(todo)
        hist = np.zeros((2, W, H)); it = 0
        def attempt(net, soft):
            w = width.get(net, 0.16); hw = w/2
            hard = np.zeros((2, W, H), bool); vh = np.zeros((W, H), bool); cost = np.zeros((2, W, H)); vc = np.zeros((W, H))
            out = ~inside | (edge < 0.3+hw); hard[0] |= out; hard[1] |= out; vh |= ~inside | (edge < 0.3+VIA/2)
            for x0, y0, x1, y1, L in keep:
                rect(x0, y0, x1, y1, 0.01, [hard[l] for l in L]+[vh])
            for n, L, x0, y0, x1, y1 in shapes:
                rect(x0, y0, x1, y1, VIA/2+(CLR if n != net else 0.05), [vh])     # no via in a pad, solder would run into it
                if n != net:
                    rect(x0, y0, x1, y1, CLR+hw, [hard[l] for l in L])
            for n, items in fixed.items():
                for l, ax, ay, bx, by, ww in items:
                    seg(ax, ay, bx, by, CLR+hw+ww/2, [hard[k] for k in ((0, 1) if l == 2 else (l,))]); seg(ax, ay, bx, by, CLR+VIA/2+ww/2, [vh])
            for n, items in done.items():
                if n == net: continue
                for l, ax, ay, bx, by, ww in items:
                    k = (0, 1) if l == 2 else (l,)
                    seg(ax, ay, bx, by, CLR+hw+ww/2, [(cost if soft else hard)[q] for q in k], soft or None)
                    seg(ax, ay, bx, by, CLR+VIA/2+ww/2, [vc if soft else vh], soft or None)
            if soft: cost += hist
            tree = None; mine = [p for p in pads if p[0] == net]; res = []; left = mine[1:]
            tree = set()
            def add_pad(p):
                g = np.zeros((W, H), bool); b = 0 if min(p[4]-p[2], p[5]-p[3]) < 0.3 else 0.1; rect(p[2]+b, p[3]+b, p[4]-b, p[5]-b, 0.001, [g])
                pts = [(l, int(i), int(j)) for l in p[1] for i, j in zip(*np.nonzero(g))]
                return [q for q in pts if not hard[q]]
            if stubs and net == "GND":
                ok = lambda q: not vh[q[1], q[2]] and not hard[1-q[0]][q[1], q[2]] and all(math.hypot(q[1]-i, q[2]-j)*G > VIA+0.2 for i, j in own); own = []; got = set()
                for p in mine:
                    src = add_pad(p)
                    dist = {q: 0.0 for q in src}; prev = {}; pq = [(0.0, q) for q in src]; heapq.heapify(pq); end = None; joined = any(q in got for q in src)
                    while pq and not joined:
                        d, q = heapq.heappop(pq)
                        if d > dist[q]: continue
                        if q in got: end = q; break
                        if ok(q) and d+vc[q[1], q[2]] < 1e8:
                            end = q; own.append(q[1:]); break
                        l, i, j = q
                        for di, dj, c in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)):
                            a, e = i+di, j+dj
                            if 0 <= a < W and 0 <= e < H and not hard[l, a, e]:
                                nd = d+c+cost[l, a, e]; r = (l, a, e)
                                if nd < dist.get(r, 1e9): dist[r] = nd; prev[r] = q; heapq.heappush(pq, (nd, r))
                    if joined: got.update(src); continue
                    if end is None: return None
                    path = [end]
                    while path[-1] in prev: path.append(prev[path[-1]])
                    xy = lambda q: (s.x0+q[1]*G, s.y0+q[2]*G); a = 0
                    for z in range(1, len(path)):
                        if z+1 == len(path) or (path[z+1][1]-path[z][1], path[z+1][2]-path[z][2]) != (path[z][1]-path[z-1][1], path[z][2]-path[z-1][2]): res.append((path[0][0], *xy(path[a]), *xy(path[z]), w)); a = z
                    if end not in got: res.append((2, *xy(end), *xy(end), VIA))
                    got.update(src); got.update(path)
                return res
            start = add_pad(mine[0]); tree.update(start)
            while left:
                goals = {}; 
                for k, p in enumerate(left):
                    for q in add_pad(p): goals[q] = k
                if not tree or not goals: return None
                hits = [k for q, k in goals.items() if q in tree]
                if hits: tree.update(add_pad(left.pop(hits[0]))); continue
                gi = [q[1] for q in goals]; gj = [q[2] for q in goals]; i0, i1, j0, j1 = min(gi), max(gi), min(gj), max(gj)
                def far(q):
                    if not s.fast: return 0.0
                    a, b = max(i0-q[1], q[1]-i1, 0), max(j0-q[2], q[2]-j1, 0); return max(a, b)+0.4142*min(a, b)
                dist = {q: 0.0 for q in tree}; prev = {}; pq = [(far(q), q) for q in tree]; heapq.heapify(pq); end = None
                while pq:
                    d, q = heapq.heappop(pq); d -= far(q)
                    if d > dist[q]+1e-6: continue
                    d = dist[q]
                    if q in goals: end = q; break
                    l, i, j = q
                    for di, dj, c in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)):
                        a, e = i+di, j+dj
                        if 0 <= a < W and 0 <= e < H and not hard[l, a, e]:
                            nd = d+c+cost[l, a, e]; r = (l, a, e)
                            if nd < dist.get(r, 1e9): dist[r] = nd; prev[r] = q; heapq.heappush(pq, (nd+far(r), r))
                    if not vh[i, j]:
                        nd = d+40+vc[i, j]; r = (1-l, i, j)
                        if not hard[r] and nd < dist.get(r, 1e9): dist[r] = nd; prev[r] = q; heapq.heappush(pq, (nd+far(r), r))
                if end is None: return None
                path = [end]
                while path[-1] in prev: path.append(prev[path[-1]])
                tree.update(path); k = goals[end]; tree.update(add_pad(left[k])); left.pop(k)
                P = lambda q: (s.x0+q[1]*G, s.y0+q[2]*G); a = 0
                for z in range(1, len(path)):
                    if path[z][0] != path[z-1][0]:
                        if z-1 > a: res.append((path[a][0], *P(path[a]), *P(path[z-1]), w))
                        res.append((2, *P(path[z]), *P(path[z]), VIA)); a = z
                    elif z+1 == len(path) or path[z+1][0] != path[z][0] or (path[z+1][1]-path[z][1], path[z+1][2]-path[z][2]) != (path[z][1]-path[z-1][1], path[z][2]-path[z-1][2]):
                        res.append((path[a][0], *P(path[a]), *P(path[z]), w)); a = z
            return res
        gap = lambda p, q: min_dist(p, q)
        def min_dist(p, q):
            best = 9
            for u, o in ((p, q), (q, p)):
                n = max(1, int(math.dist(u[1:3], u[3:5])/0.05))
                for k in range(n+1):
                    x, y = u[1]+(u[3]-u[1])*k/n, u[2]+(u[4]-u[2])*k/n; vx, vy = o[3]-o[1], o[4]-o[2]; qq = vx*vx+vy*vy
                    t = max(0, min(1, ((x-o[1])*vx+(y-o[2])*vy)/qq)) if qq else 0; best = min(best, math.hypot(x-o[1]-t*vx, y-o[2]-t*vy))
            return best-p[5]/2-q[5]/2
        while todo and it < rounds:
            it += 1; net = todo.pop(0); r = attempt(net, 0)
            if os.environ.get("LAYOUT_TRACE"): print("   ", it, net, "ok" if r is not None else "blocked", round(time.time()-t0, 1), flush=True)
            if r is None:
                r = attempt(net, 30)
                if r is None: print("  no path at all for", net); s.failed = net; return False
                hit = {n for n, items in done.items() if n != net for p in r for q in items if (p[0] == q[0] or 2 in (p[0], q[0])) and min_dist(p, q) < CLR-0.011}
                for n in sorted(hit):
                    for l, ax, ay, bx, by, w in done.pop(n):
                        for k in ((0, 1) if l == 2 else (l,)): seg(ax, ay, bx, by, 0.3, [hist[k]], 4)
                    todo.append(n)
            done[net] = r
        if todo: print("  not finished:", todo); return False
        size = lambda r: sum(math.dist(i[1:3], i[3:5]) for i in r)+2*sum(i[0] == 2 for i in r)
        for _ in range(2):                         # tidy up: lay each net again now that the others have settled
            for net in sorted(done):
                old = done.pop(net); new = attempt(net, 0); done[net] = new if new is not None and size(new) < size(old)-0.01 else old
        done.update(fixed)
        for n, items in done.items():
            for l, ax, ay, bx, by, w in items:
                if l == 2: s.via(ax, ay, n)
                else:
                    t = pcbnew.PCB_TRACK(s.b); t.SetStart(V(ax, ay)); t.SetEnd(V(bx, by)); t.SetWidth(MM(w)); t.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[l]); t.SetNet(s.nets[n]); s.b.Add(t)
        s.done = done; s.vh = lambda x, y: all(min_dist((2, x, y, x, y, VIA), q) > CLR for n, i in done.items() if n != "GND" for q in i) and all(min_dist((2, x, y, x, y, VIA), q) > 0.2 for q in done.get("GND", []) if q[0] == 2) and all(math.hypot(max(p[2]-x, x-p[4], 0), max(p[3]-y, y-p[5], 0)) > CLR+VIA/2 for p in shapes) and edge[gr(x, y)] > 0.3+VIA/2 and inside[gr(x, y)]
        L = {n: sum(math.dist(i[1:3], i[3:5]) for i in v) for n, v in done.items()}; nv = {n: sum(i[0] == 2 for i in v) for n, v in done.items()}
        print("  routed in", it, "steps,", sum(nv.values()), "vias, score", round(sum(L.values())+3*sum(nv.values())+2*sum(L.get(n, 0)+3*nv.get(n, 0) for n in order), 1)); return True

    def route_core(s, shapes, pads, keep, fixed, width, edge, W, H):
        """The same method in router.cs, about a hundred times faster. s.core seeds run side by side and the shortest result wins.
        Ground pads of one part that sit close together are joined and get one via to the ground layers."""
        d = tempfile.mkdtemp(); f = os.path.join(d, "in.txt"); bits = lambda L: sum(1<<l for l in L); o = ["\t".join(map(str, ("G", G, CLR, VIA, W, H, s.x0, s.y0)))]
        o += ["\t".join(map(str, ("S", n, bits(L), *b))) for n, L, *b in shapes]+["\t".join(map(str, ("K", "-", bits(L), *b))) for *b, L in keep]+["\t".join(map(str, ("X", n, *i))) for n, v in fixed.items() for i in v]
        o += ["\t".join(map(str, ("R", n, *b))) for n, v in s.planes.items() for b in v]; nets = {}; own = iter(pads)
        for r, fp in s.fps.items():
            for p in fp.Pads():
                if p.IsOnCopperLayer(): q = next(own)
                else: continue
                if (r, p.GetNumber(), round(mm(p.GetPosition().x), 1)) not in s.skip: nets.setdefault(q[0], []).append((r, q))
        for n, v in nets.items():
            if n in fixed and n != s.gnd or n[0] == "~": continue
            if n == s.gnd:
                left = list(v)
                while left:
                    g = [left.pop(0)]
                    for u in list(left):
                        if u[0] == g[0][0] and u[0][0] != "J" and any(math.dist(u[1][6:8], k[1][6:8]) < 1.3 for k in g): g.append(u); left.remove(u)
                    o += ["\t".join(("J", f"GND.{g[0][0]}", n, str(width.get(n, 0.16)), "1"))]+["\t".join(map(str, ("P", n, bits(q[1]), *q[2:6]))) for _, q in g]
            elif len(v) > 1: o += ["\t".join(("J", n, n, str(width.get(n, 0.16)), "2" if n in s.planes else "0"))]+["\t".join(map(str, ("P", n, bits(q[1]), *q[2:6]))) for _, q in v]
        if os.environ.get("LAYOUT_WARM"):           # keep an earlier result except for the nets named in LAYOUT_REDO
            redo = os.environ.get("LAYOUT_REDO", "").split(",")+[s.gnd]
            o += ["W\t"+l.strip() for l in open(os.environ["LAYOUT_WARM"]) if l.split("\t")[0].lstrip("/") not in redo and l.split("\t")[0] not in redo]
        open(f, "w").write("\n".join(o)); edge.astype(np.float32).tofile(f+".edge")
        if s.routes and os.path.exists(s.routes): return s.lay(s.routes, fixed)
        run = [subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERE, "router.ps1"), "-in", f, "-out", f"{f}.{k}", "-seed", str(k), "-secs", str(s.secs)], stdout=subprocess.PIPE, text=True) for k in range(s.seed, s.seed+s.core)]
        out = [(p.communicate()[0].strip(), p.returncode, k) for k, p in enumerate(run, s.seed)]; print("  "+"\n  ".join(t[0] for t in out)); ok = [(float(re.search(r"size (\d+)", t)[1]), k) for t, c, k in out if c == 0]
        if not ok:
            if os.environ.get("LAYOUT_PART") and os.path.exists(f"{f}.{s.seed}.part"): import shutil; [shutil.copy(f"{f}.{k}.part", os.environ["LAYOUT_PART"]+(f".{k}" if k > s.seed else "")) for k in range(s.seed, s.seed+s.core) if os.path.exists(f"{f}.{k}.part")]
            return False
        best = f"{f}.{min(ok)[1]}"
        if s.routes: import shutil; shutil.copy(best, s.routes)
        if os.environ.get("LAYOUT_KEEP"): import shutil; shutil.copy(best, os.environ["LAYOUT_KEEP"])
        return s.lay(best, fixed)

    def lay(s, path, fixed):
        s.done = {}
        for l in open(path):
            n, l, *q = l.split("\t"); q = (int(l), *map(float, q))
            if l == "2" and q in s.done.get(n, []): continue        # the same via twice
            s.done.setdefault(n, []).append(q)
        for n, v in fixed.items(): s.done.setdefault(n, []).extend(v)
        for n, v in s.done.items():
            for l, ax, ay, bx, by, w in v:
                if l == 2: s.via(ax, ay, n)
                else:
                    t = pcbnew.PCB_TRACK(s.b); t.SetStart(V(ax, ay)); t.SetEnd(V(bx, by)); t.SetWidth(MM(w)); t.SetLayer({0: pcbnew.F_Cu, 1: pcbnew.B_Cu, 3: pcbnew.In2_Cu}[l]); t.SetNet(s.nets[n]); s.b.Add(t)
        return True

    def via(s, x, y, n):
        v = pcbnew.PCB_VIA(s.b); v.SetPosition(V(x, y)); v.SetWidth(MM(VIA)); v.SetDrill(MM(HOLE)); v.SetNet(s.nets[n]); s.b.Add(v)

    def ground(s, stitch=2.5, avoid=(), apart=1.4, layers=(pcbnew.F_Cu, pcbnew.B_Cu)):
        n = 0; x0, y0, x1, y1 = min(p[0] for p in s.outline), min(p[1] for p in s.outline), max(p[0] for p in s.outline), max(p[1] for p in s.outline)
        x = x0+0.8
        while x < x1:
            y = y0+0.8
            while y < y1:
                if s.vh(x, y) and all(math.dist((x, y), q[1:3]) > apart for q in s.done["GND"] if q[0] == 2) and not any(a <= x <= c and b <= y <= d for a, b, c, d in avoid): s.via(x, y, "GND"); s.done["GND"].append((2, x, y, x, y, VIA)); n += 1
                y += stitch
            x += stitch
        for l in layers:
            z = pcbnew.ZONE(s.b); z.SetLayer(l); z.SetNet(s.nets["GND"]); o = z.Outline(); o.NewOutline()
            for p in s.outline: o.Append(V(*p))
            z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2)); z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); s.b.Add(z)
        s.b.BuildConnectivity(); pcbnew.ZONE_FILLER(s.b).Fill(s.b.Zones()); print("  ground areas filled,", n, "extra vias")

    def save(s):
        import json; q = s.path.replace("_pcb", "_pro"); j = json.load(open(q, encoding="utf8"))
        d = j.setdefault("board", {}).setdefault("design_settings", {}); d.setdefault("rules", {}).update({"min_clearance": s.rule, "min_track_width": s.rule, "min_copper_edge_clearance": 0.3, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3, "min_via_annular_width": 0.13, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.2, "min_text_height": 0.7, "min_text_thickness": 0.1, "min_silk_clearance": 0.0, "min_resolved_spokes": 1})
        c = j.setdefault("net_settings", {}).setdefault("classes", [{"name": "Default"}])[0]; c.update({"name": "Default", "clearance": s.rule, "track_width": 0.16, "via_diameter": 0.6, "via_drill": 0.3})
        pcbnew.SaveBoard(s.path, s.b); json.dump(j, open(q, "w", encoding="utf8", newline="\n"), indent=2); print("  saved", s.path)
