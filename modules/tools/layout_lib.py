"""Builds a module board from its netlist: parts at fixed places, then a small two-layer router.
Run with KiCad's own Python. Coordinates are the main board's page coordinates in mm."""
import pcbnew, os, re, heapq, math, subprocess, tempfile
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
    def __init__(s, name, outline, thickness=1.0):
        s.name, s.outline = name, outline; s.dir = os.path.join(MOD, name)
        net = os.path.join(tempfile.mkdtemp(), "n.net")
        subprocess.run([CLI, "sch", "export", "netlist", "-o", net, os.path.join(s.dir, name+".kicad_sch")], check=True, stdout=subprocess.DEVNULL)
        t = sexp(open(net, encoding="utf8").read())
        s.parts = {get(c, "ref")[0][1]: c for c in get(get(t, "components")[0], "comp")}
        s.pin = {(get(n, "ref")[0][1], get(n, "pin")[0][1]): get(e, "name")[0][1] for e in get(get(t, "nets")[0], "net") for n in get(e, "node")}
        out = os.environ.get("LAYOUT_OUT")          # trial runs go to their own folder
        s.path = os.path.join(out or s.dir, name+".kicad_pcb")
        if out: import shutil; [shutil.copy(os.path.join(s.dir, name+e), out) for e in (".kicad_pro", ".kicad_sch")]
        s.b = b = pcbnew.BOARD(); ds = b.GetDesignSettings(); ds.SetBoardThickness(MM(thickness)); b.SetCopperLayerCount(2)
        ds.m_TrackMinWidth = MM(0.153); ds.m_MinClearance = MM(0.153); ds.m_ViasMinSize = MM(0.6); ds.m_MinThroughDrill = MM(0.3); ds.m_CopperEdgeClearance = MM(0.3)
        nc = ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(MM(0.153)); nc.SetTrackWidth(MM(0.16)); nc.SetViaDiameter(MM(VIA)); nc.SetViaDrill(MM(HOLE))
        s.nets = {}
        for n in sorted(set(s.pin.values())):
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); s.nets[n] = ni
        c = 0.4; pts = []
        for i, p in enumerate(outline):       # small chamfer on each corner
            for q in (outline[i-1], outline[(i+1) % len(outline)]):
                d = math.dist(p, q); pts.append((p[0]+(q[0]-p[0])*c/d, p[1]+(q[1]-p[1])*c/d))
        for i, p in enumerate(pts):
            l = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); l.SetStart(V(*p)); l.SetEnd(V(*pts[(i+1) % len(pts)])); l.SetLayer(pcbnew.Edge_Cuts); l.SetWidth(MM(0.05)); b.Add(l)
        s.fps = {}; s.lines = []; s.vias = []

    def place(s, ref, x, y, rot=0, bottom=False, ref_at=None):
        c = s.parts[ref]; lib, name = get(c, "footprint")[0][1].split(":")
        d = os.path.join(MOD, "PulseModules.pretty") if lib == "PulseModules" else os.path.join(FPS, lib+".pretty")
        f = pcbnew.FootprintLoad(d, name); assert f, (d, name)
        f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(ref); f.SetValue(get(c, "value")[0][1])
        f.SetPath(pcbnew.KIID_PATH("/"+get(c, "tstamps")[-1][1])); s.b.Add(f)
        for e in get(get(c, "fields")[0], "field") if get(c, "fields") else []:
            k = get(e, "name")[0][1]
            if k not in ("Footprint", "Datasheet", "Description", "Reference", "Value"): f.SetField(k, e[-1] if isinstance(e[-1], str) else ""); [q.SetVisible(False) for q in f.GetFields() if q.GetName() == k]
        pr = [get(p, "name")[0][1] for p in get(c, "property")]
        if "exclude_from_bom" in pr: f.SetExcludedFromBOM(True)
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
    def route(s, order=(), width={}, keep=(), rounds=150, stubs=False):
        """stubs: join each ground pad to the ground areas with its own via, instead of one ground track tree"""
        xs = [p[0] for p in s.outline]; ys = [p[1] for p in s.outline]; s.x0, s.y0 = min(xs), min(ys)
        j = s.fps["J1"].FindPadByNumber("1").GetPosition(); s.x0 += (mm(j.x)-s.x0) % G - G; s.y0 += (mm(j.y)-s.y0) % G - G    # line the grid up with the plug
        W, H = int(round((max(xs)-s.x0)/G))+2, int(round((max(ys)-s.y0)/G))+2
        X = s.x0+np.arange(W)*G; Y = s.y0+np.arange(H)*G; s.XX, s.YY = np.meshgrid(X, Y, indexing="ij")
        pads = []
        for r, f in s.fps.items():
            for p in f.Pads():
                if not p.IsOnCopperLayer(): continue
                L = [l for l, k in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu)) if p.IsOnLayer(k)]
                bb = p.GetBoundingBox(); pads.append((p.GetNetname() or f"~{r}.{p.GetNumber()}", L, mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), mm(p.GetPosition().x), mm(p.GetPosition().y)))
        s.pads = pads
        def rect(x0, y0, x1, y1, d): return np.hypot(np.maximum(np.maximum(x0-s.XX, s.XX-x1), 0), np.maximum(np.maximum(y0-s.YY, s.YY-y1), 0)) < d-1e-6
        def seg(ax, ay, bx, by, d):
            vx, vy = bx-ax, by-ay; q = vx*vx+vy*vy; t = np.clip(((s.XX-ax)*vx+(s.YY-ay)*vy)/q, 0, 1) if q else 0
            return np.hypot(s.XX-ax-t*vx, s.YY-ay-t*vy) < d-1e-6
        edge = np.full((W, H), 9.0)
        for i, a in enumerate(s.outline):
            c = s.outline[i-1]; vx, vy = c[0]-a[0], c[1]-a[1]; t = np.clip(((s.XX-a[0])*vx+(s.YY-a[1])*vy)/(vx*vx+vy*vy), 0, 1); edge = np.minimum(edge, np.hypot(s.XX-a[0]-t*vx, s.YY-a[1]-t*vy))
        inside = np.zeros((W, H), bool)
        for i, a in enumerate(s.outline):
            c = s.outline[i-1]; cr = (a[1] > s.YY) != (c[1] > s.YY)
            if a[1] != c[1]: inside ^= cr & (s.XX < (c[0]-a[0])*(s.YY-a[1])/(c[1]-a[1])+a[0])
        gr = lambda x, y: (int(round((x-s.x0)/G)), int(round((y-s.y0)/G)))
        done = {}                                  # net -> list of (layer|2, ax, ay, bx, by, w)
        nets = [n for n in s.nets if sum(p[0] == n for p in pads) > 1]
        todo = [n for n in order if n in nets] + [n for n in nets if n not in order]
        # LAYOUT_SEED shuffles the order the nets are tried in; tools/try_orders.sh keeps the best result
        seed = os.environ.get("LAYOUT_SEED", SEEDS.get(s.name))
        if seed: import random; random.Random(int(seed)).shuffle(todo)
        hist = np.zeros((2, W, H)); it = 0
        def attempt(net, soft):
            w = width.get(net, 0.16); hw = w/2
            hard = np.zeros((2, W, H), bool); vh = np.zeros((W, H), bool); cost = np.zeros((2, W, H)); vc = np.zeros((W, H))
            out = ~inside | (edge < 0.3+hw); hard[0] |= out; hard[1] |= out; vh |= ~inside | (edge < 0.3+VIA/2)
            for x0, y0, x1, y1, L in keep:
                k = rect(x0, y0, x1, y1, 0.01)
                for l in L: hard[l] |= k
                vh |= k
            for n, L, x0, y0, x1, y1, *_ in pads:
                vh |= rect(x0, y0, x1, y1, VIA/2+(CLR if n != net else 0.05))     # no via in a pad, solder would run into it
                if n != net:
                    for l in L: hard[l] |= rect(x0, y0, x1, y1, CLR+hw)
            for n, items in done.items():
                if n == net: continue
                for l, ax, ay, bx, by, ww in items:
                    m = seg(ax, ay, bx, by, CLR+hw+ww/2); mv = seg(ax, ay, bx, by, CLR+VIA/2+ww/2)
                    for k in ((0, 1) if l == 2 else (l,)):
                        if soft: cost[k][m] += soft
                        else: hard[k] |= m
                    if soft: vc[mv] += soft
                    else: vh |= mv
            if soft: cost += hist
            tree = None; mine = [p for p in pads if p[0] == net]; res = []; left = mine[1:]
            tree = set()
            def add_pad(p):
                g = rect(p[2], p[3], p[4], p[5], 0.001) if min(p[4]-p[2], p[5]-p[3]) < 0.3 else rect(p[2]+0.1, p[3]+0.1, p[4]-0.1, p[5]-0.1, 0.001)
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
                dist = {q: 0.0 for q in tree}; prev = {}; pq = [(0.0, q) for q in tree]; heapq.heapify(pq); end = None
                while pq:
                    d, q = heapq.heappop(pq)
                    if d > dist[q]: continue
                    if q in goals: end = q; break
                    l, i, j = q
                    for di, dj, c in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)):
                        a, e = i+di, j+dj
                        if 0 <= a < W and 0 <= e < H and not hard[l, a, e]:
                            nd = d+c+cost[l, a, e]; r = (l, a, e)
                            if nd < dist.get(r, 1e9): dist[r] = nd; prev[r] = q; heapq.heappush(pq, (nd, r))
                    if not vh[i, j]:
                        nd = d+40+vc[i, j]; r = (1-l, i, j)
                        if not hard[r] and nd < dist.get(r, 1e9): dist[r] = nd; prev[r] = q; heapq.heappush(pq, (nd, r))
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
            if r is None:
                r = attempt(net, 30)
                if r is None: print("  no path at all for", net); s.failed = net; return False
                hit = {n for n, items in done.items() if n != net for p in r for q in items if (p[0] == q[0] or 2 in (p[0], q[0])) and min_dist(p, q) < CLR-0.011}
                for n in sorted(hit):
                    for l, ax, ay, bx, by, w in done.pop(n):
                        for k in ((0, 1) if l == 2 else (l,)): hist[k][seg(ax, ay, bx, by, 0.3)] += 4
                    todo.append(n)
            done[net] = r
        if todo: print("  not finished:", todo); return False
        size = lambda r: sum(math.dist(i[1:3], i[3:5]) for i in r)+2*sum(i[0] == 2 for i in r)
        for _ in range(2):                         # tidy up: lay each net again now that the others have settled
            for net in sorted(done):
                old = done.pop(net); new = attempt(net, 0); done[net] = new if new is not None and size(new) < size(old)-0.01 else old
        for n, items in done.items():
            for l, ax, ay, bx, by, w in items:
                if l == 2: s.via(ax, ay, n)
                else:
                    t = pcbnew.PCB_TRACK(s.b); t.SetStart(V(ax, ay)); t.SetEnd(V(bx, by)); t.SetWidth(MM(w)); t.SetLayer((pcbnew.F_Cu, pcbnew.B_Cu)[l]); t.SetNet(s.nets[n]); s.b.Add(t)
        s.done = done; s.vh = lambda x, y: all(min_dist((2, x, y, x, y, VIA), q) > CLR for n, i in done.items() if n != "GND" for q in i) and all(min_dist((2, x, y, x, y, VIA), q) > 0.2 for q in done.get("GND", []) if q[0] == 2) and all(math.hypot(max(p[2]-x, x-p[4], 0), max(p[3]-y, y-p[5], 0)) > CLR+VIA/2 for p in pads) and edge[gr(x, y)] > 0.3+VIA/2 and inside[gr(x, y)]
        L = {n: sum(math.dist(i[1:3], i[3:5]) for i in v) for n, v in done.items()}; nv = {n: sum(i[0] == 2 for i in v) for n, v in done.items()}
        print("  routed in", it, "steps,", sum(nv.values()), "vias, score", round(sum(L.values())+3*sum(nv.values())+2*sum(L.get(n, 0)+3*nv.get(n, 0) for n in order), 1)); return True

    def via(s, x, y, n):
        v = pcbnew.PCB_VIA(s.b); v.SetPosition(V(x, y)); v.SetWidth(MM(VIA)); v.SetDrill(MM(HOLE)); v.SetNet(s.nets[n]); s.b.Add(v)

    def ground(s, stitch=2.5, avoid=(), apart=1.4):
        n = 0; x0, y0, x1, y1 = min(p[0] for p in s.outline), min(p[1] for p in s.outline), max(p[0] for p in s.outline), max(p[1] for p in s.outline)
        x = x0+0.8
        while x < x1:
            y = y0+0.8
            while y < y1:
                if s.vh(x, y) and all(math.dist((x, y), q[1:3]) > apart for q in s.done["GND"] if q[0] == 2) and not any(a <= x <= c and b <= y <= d for a, b, c, d in avoid): s.via(x, y, "GND"); s.done["GND"].append((2, x, y, x, y, VIA)); n += 1
                y += stitch
            x += stitch
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            z = pcbnew.ZONE(s.b); z.SetLayer(l); z.SetNet(s.nets["GND"]); o = z.Outline(); o.NewOutline()
            for p in s.outline: o.Append(V(*p))
            z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2)); z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); s.b.Add(z)
        s.b.BuildConnectivity(); pcbnew.ZONE_FILLER(s.b).Fill(s.b.Zones()); print("  ground areas filled,", n, "extra vias")

    def save(s):
        import json; q = s.path.replace("_pcb", "_pro"); j = json.load(open(q, encoding="utf8"))
        d = j.setdefault("board", {}).setdefault("design_settings", {}); d.setdefault("rules", {}).update({"min_clearance": 0.153, "min_track_width": 0.153, "min_copper_edge_clearance": 0.3, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3, "min_via_annular_width": 0.13, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.2, "min_text_height": 0.7, "min_text_thickness": 0.1, "min_silk_clearance": 0.0, "min_resolved_spokes": 1})
        c = j.setdefault("net_settings", {}).setdefault("classes", [{"name": "Default"}])[0]; c.update({"name": "Default", "clearance": 0.153, "track_width": 0.16, "via_diameter": 0.6, "via_drill": 0.3})
        pcbnew.SaveBoard(s.path, s.b); json.dump(j, open(q, "w", encoding="utf8", newline="\n"), indent=2); print("  saved", s.path)
