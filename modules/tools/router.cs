// Two-layer router for the module boards, called by layout_camera.py through router.ps1.
// Each net grows as a tree. A blocked net may push others out, which are then routed again.
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq;
public static class Router {
  struct Seg { public int l; public double ax, ay, bx, by, w; }           // l: 0 front, 1 back, 2 inner, T via. In the files 2 is a via and 3 the inner layer
  class Pad { public string net; public int layers; public double x0, y0, x1, y1; }
  class Job { public string id, net; public double w; public List<Pad> pads = new List<Pad>(); public bool via, plane; public HashSet<Job> use = new HashSet<Job>(); public List<Seg> done; }
  const int NL = 3, T = 9; static double G, CLR, VIA, X0, Y0; static int W, H, N; static float[] edge; static List<Pad> shapes = new List<Pad>(), keeps = new List<Pad>();
  static List<KeyValuePair<string, Seg>> fixd = new List<KeyValuePair<string, Seg>>(); static List<KeyValuePair<string, double[]>> planes = new List<KeyValuePair<string, double[]>>(); static List<Job> jobs = new List<Job>();
  static byte[] hard, vh; static float[] cost, vc, hist, dist; static int[] prev, stamp; static int epoch; static string Lost = ""; static List<string> Spots;
  static double D(string s) { return double.Parse(s, CultureInfo.InvariantCulture); }
  static int In(int l) { return l == 2 ? T : l == 3 ? 2 : l; }
  delegate void Hit(int k);
  static int Cl(double v, int n) { return Math.Max(0, Math.Min(n, (int)Math.Floor(v))); }
  static void Rect(double x0, double y0, double x1, double y1, double d, Hit h) {
    int i1 = Cl((x1+d-X0)/G+2, W), j1 = Cl((y1+d-Y0)/G+2, H);
    for (int i = Cl((x0-d-X0)/G-1, W); i < i1; i++) for (int j = Cl((y0-d-Y0)/G-1, H); j < j1; j++) {
      double x = X0+i*G, y = Y0+j*G, a = Math.Max(Math.Max(x0-x, x-x1), 0), b = Math.Max(Math.Max(y0-y, y-y1), 0); if (a*a+b*b < (d-1e-6)*(d-1e-6)) h(i*H+j); } }
  static double Pd(double x, double y, Seg s) { double vx = s.bx-s.ax, vy = s.by-s.ay, q = vx*vx+vy*vy, t = q > 0 ? Math.Max(0, Math.Min(1, ((x-s.ax)*vx+(y-s.ay)*vy)/q)) : 0; x -= s.ax+t*vx; y -= s.ay+t*vy; return Math.Sqrt(x*x+y*y); }
  static void Line(Seg s, double d, Hit h) {
    int i1 = Cl((Math.Max(s.ax, s.bx)+d-X0)/G+2, W), j1 = Cl((Math.Max(s.ay, s.by)+d-Y0)/G+2, H);
    for (int i = Cl((Math.Min(s.ax, s.bx)-d-X0)/G-1, W); i < i1; i++) for (int j = Cl((Math.Min(s.ay, s.by)-d-Y0)/G-1, H); j < j1; j++) if (Pd(X0+i*G, Y0+j*G, s) < d-1e-6) h(i*H+j); }
  static double Gap(Seg p, Seg q) { double b = 9; for (int z = 0; z < 2; z++) { var u = z == 0 ? p : q; var o = z == 0 ? q : p; int n = Math.Max(1, (int)(Math.Sqrt((u.ax-u.bx)*(u.ax-u.bx)+(u.ay-u.by)*(u.ay-u.by))/0.04)); for (int k = 0; k <= n; k++) b = Math.Min(b, Pd(u.ax+(u.bx-u.ax)*k/n, u.ay+(u.by-u.ay)*k/n, o)); } return b-p.w/2-q.w/2; }
  // binary heap
  static float[] hk = new float[1<<22]; static int[] hv = new int[1<<22]; static int hn;
  static void Push(float k, int v) { int i = hn++; while (i > 0) { int p = (i-1)>>1; if (hk[p] <= k) break; hk[i] = hk[p]; hv[i] = hv[p]; i = p; } hk[i] = k; hv[i] = v; }
  static int Pop(out float k) { k = hk[0]; int r = hv[0]; hn--; float x = hk[hn]; int v = hv[hn]; int i = 0; while (true) { int c = 2*i+1; if (c >= hn) break; if (c+1 < hn && hk[c+1] < hk[c]) c++; if (hk[c] >= x) break; hk[i] = hk[c]; hv[i] = hv[c]; i = c; } hk[i] = x; hv[i] = v; return r; }
  static float Get(int q) { return stamp[q] == epoch ? dist[q] : 1e9f; }
  static void Set(int q, float d, int p) { stamp[q] = epoch; dist[q] = d; prev[q] = p; }
  static List<int> Cells(Pad p) { double b = Math.Min(p.x1-p.x0, p.y1-p.y0) < 0.3 ? 0 : 0.1; var r = new List<int>(); for (int l = 0; l < NL; l++) if ((p.layers>>l&1) == 1) { int o = l*N; Rect(p.x0+b, p.y0+b, p.x1-b, p.y1-b, 0.002, k => { if (hard[o+k] == 0) r.Add(o+k); }); } return r; }
  static readonly int[] DI = { 1, -1, 0, 0, 1, 1, -1, -1 }, DJ = { 0, 0, 1, -1, 1, -1, 1, -1 };
  static List<Seg> Attempt(Job J, float soft) {
    double hw = J.w/2; Array.Clear(hard, 0, NL*N); Array.Clear(vh, 0, N); Array.Clear(vc, 0, N); if (soft > 0) Array.Copy(hist, cost, NL*N); else Array.Clear(cost, 0, NL*N);
    for (int k = 0; k < N; k++) { if (edge[k] < 0.3+hw) for (int l = 0; l < NL; l++) hard[l*N+k] = 1; if (edge[k] < 0.3+VIA/2) vh[k] = 1; }
    foreach (var p in keeps) { var q = p; Rect(p.x0, p.y0, p.x1, p.y1, 0.01, k => { for (int l = 0; l < NL; l++) if ((q.layers>>l&1) == 1) hard[l*N+k] = 1; if ((q.layers&3) == 3) vh[k] = 1; }); }
    foreach (var p in shapes) { bool own = p.net == J.net; Rect(p.x0, p.y0, p.x1, p.y1, VIA/2+(own ? 0.05 : CLR), k => vh[k] = 1); if (!own) for (int l = 0; l < NL; l++) if ((p.layers>>l&1) == 1) { int o = l*N; Rect(p.x0, p.y0, p.x1, p.y1, CLR+hw, k => hard[o+k] = 1); } }
    foreach (var f in fixd) { var s = f.Value; if (f.Key == J.net) { if (s.l == T) Line(s, VIA+0.1, k => vh[k] = 1); continue; } Line(s, CLR+VIA/2+s.w/2, k => vh[k] = 1); for (int l = 0; l < NL; l++) if (s.l == T || s.l == l) { int o = l*N; Line(s, CLR+hw+s.w/2, k => hard[o+k] = 1); } }
    foreach (var j in jobs) if (j != J && j.done != null) foreach (var s in j.done) {
      if (j.net == J.net) { if (s.l == T) Line(s, VIA+0.1, k => vh[k] = 1); continue; }
      if (soft > 0) { Line(s, CLR+VIA/2+s.w/2, k => vc[k] += soft); for (int l = 0; l < NL; l++) if (s.l == T || s.l == l) { int o = l*N; Line(s, CLR+hw+s.w/2, k => cost[o+k] += soft); } }
      else { Line(s, CLR+VIA/2+s.w/2, k => vh[k] = 1); for (int l = 0; l < NL; l++) if (s.l == T || s.l == l) { int o = l*N; Line(s, CLR+hw+s.w/2, k => hard[o+k] = 1); } } }
    var res = new List<Seg>(); var tree = new List<int>(Cells(J.pads[0])); var left = J.pads.Skip(1).Select(p => Cells(p)).ToList(); bool wantVia = J.via; var intree = new HashSet<int>(tree);
    var area = J.plane ? planes.Where(z => z.Key == J.net).Select(z => z.Value).ToList() : null; List<List<int>> rest = null; HashSet<int> joined = new HashSet<int>();
    var owner = new Dictionary<int, Job>(); J.use = new HashSet<Job>();
    if (J.via) { foreach (var j in jobs) if (j != J && j.via && j.done != null && !Leans(j, J)) foreach (var s in j.done) if (s.l == T) for (int l = 0; l < NL; l++) { int o = l*N; var jj = j; Line(s, 0.12, k => owner[o+k] = jj); }
      foreach (var f in fixd) if (f.Key == J.net) { var s = f.Value; for (int l = 0; l < NL; l++) if (s.l == T || s.l == l) { int o = l*N; Line(s, 0.08, k => owner[o+k] = null); } } foreach (var q in owner.Keys) if (hard[q] == 0) joined.Add(q); }
    if (J.plane) { rest = left; left = new List<List<int>>(); wantVia = true; }
    while (left.Count > 0 || wantVia || (rest != null && rest.Count > 0)) {
      if (J.plane && !wantVia) { foreach (var q in tree) joined.Add(q); tree = rest[0]; rest.RemoveAt(0); intree = new HashSet<int>(tree); wantVia = true; if (tree.Any(q => joined.Contains(q))) { wantVia = false; continue; } }
      bool toVia = left.Count == 0; var goal = new Dictionary<int, int>(); int i0 = 1<<20, i1 = -1, j0 = 1<<20, j1 = -1;
      if (!toVia) { for (int g = 0; g < left.Count; g++) foreach (var q in left[g]) { goal[q] = g; int i = q%N/H, j = q%N%H; i0 = Math.Min(i0, i); i1 = Math.Max(i1, i); j0 = Math.Min(j0, j); j1 = Math.Max(j1, j); } if (goal.Count == 0) { Lost = "pad closed near "+string.Join(" ", J.pads.Where(p => Cells(p).Count == 0).Select(p => ((p.x0+p.x1)/2).ToString("0.0")+","+((p.y0+p.y1)/2).ToString("0.0"))); return null; } }
      if (tree.Count == 0) { Lost = "pad closed near "+string.Join(" ", J.pads.Where(p => Cells(p).Count == 0).Select(p => ((p.x0+p.x1)/2).ToString("0.0")+","+((p.y0+p.y1)/2).ToString("0.0"))); return null; }
      if (++epoch == int.MaxValue) epoch = 1; hn = 0; int end = -1; Func<int, float> far = q => { if (toVia) return 0; int i = q%N/H, j = q%N%H, a = Math.Max(Math.Max(i0-i, i-i1), 0), b = Math.Max(Math.Max(j0-j, j-j1), 0); return Math.Max(a, b)+0.4142f*Math.Min(a, b); };
      foreach (var q in tree) { Set(q, 0, -1); Push(far(q), q); }
      while (hn > 0) { float d; int q = Pop(out d); if (d > dist[q]+far(q)+1e-2f) continue; d = dist[q];
        if (q >= NL*N || joined.Contains(q)) { end = q; break; }
        int c = q%N, l = q/N, i = c/H, j = c%H;
        if (toVia) { if (vh[c] == 0 && (area == null || area.Any(z => X0+i*G > z[0] && Y0+j*G > z[1] && X0+i*G < z[2] && Y0+j*G < z[3])) && !res.Any(s => s.l == T && Math.Abs(s.ax-X0-i*G) < VIA+0.1 && Math.Abs(s.ay-Y0-j*G) < VIA+0.1)) { float nd = d+vc[c]+(J.plane ? 10 : 12); int r = NL*N+q; if (nd < Get(r)) { Set(r, nd, q); Push(nd, r); } } }
        else if (goal.ContainsKey(q)) { end = q; break; }
        for (int k = 0; k < 8; k++) { int a = i+DI[k], b = j+DJ[k]; if (a < 0 || b < 0 || a >= W || b >= H) continue; int r = l*N+a*H+b; if (hard[r] != 0) continue; float nd = d+(k < 4 ? 1f : 1.4142f)+cost[r]; if (nd < Get(r)) { Set(r, nd, q); Push(nd+far(r), r); } }
        if ((!toVia || J.plane) && vh[c] == 0) for (int m = 0; m < NL; m++) if (m != l) { int r = m*N+c; if (hard[r] == 0) { float nd = d+30+vc[c]; if (nd < Get(r)) { Set(r, nd, q); Push(nd+far(r), r); } } } }
      if (end < 0) { Lost = string.Join(" ", left.Where(c => c.Count > 0).Select(c => (X0+c[0]%N/H*G).ToString("0.0")+","+(Y0+c[0]%N%H*G).ToString("0.0")))+" tree "+(X0+tree[0]%N/H*G).ToString("0.0")+","+(Y0+tree[0]%N%H*G).ToString("0.0"); return null; }
      if (toVia && end < NL*N) { wantVia = false; Job u; if (owner.TryGetValue(end, out u) && u != null) J.use.Add(u); }
      else if (end >= NL*N) { int c = (end-NL*N)%N; double x = X0+c/H*G, y = Y0+c%H*G; res.Add(new Seg { l = T, ax = x, ay = y, bx = x, by = y, w = VIA }); wantVia = false; end -= NL*N; }
      else { int g = goal[end]; foreach (var q in left[g]) if (intree.Add(q)) tree.Add(q); left.RemoveAt(g); }
      var path = new List<int>(); for (int q = end; q >= 0; q = prev[q]) path.Add(q);
      foreach (var q in path) if (intree.Add(q)) tree.Add(q);
      int s0 = 0; for (int z = 1; z < path.Count; z++) { Func<int, double> px = q => X0+q%N/H*G, py = q => Y0+q%N%H*G;
        if (path[z]/N != path[z-1]/N) { if (z-1 > s0) res.Add(new Seg { l = path[s0]/N, ax = px(path[s0]), ay = py(path[s0]), bx = px(path[z-1]), by = py(path[z-1]), w = J.w }); res.Add(new Seg { l = T, ax = px(path[z]), ay = py(path[z]), bx = px(path[z]), by = py(path[z]), w = VIA }); s0 = z; }
        else if (z+1 == path.Count || path[z+1]/N != path[z]/N || path[z+1]-path[z] != path[z]-path[z-1]) { res.Add(new Seg { l = path[s0]/N, ax = px(path[s0]), ay = py(path[s0]), bx = px(path[z]), by = py(path[z]), w = J.w }); s0 = z; } }
    }
    return res; }
  static void Drop(Job b, List<Job> todo) { foreach (var j in jobs) if (j.done != null && j.use.Contains(b)) { j.done = null; j.use.Clear(); if (!todo.Contains(j)) todo.Add(j); Drop(j, todo); } }
  static bool Near(Seg p, Seg q) { double m = p.w/2+q.w/2+CLR; return Math.Min(p.ax, p.bx)-m < Math.Max(q.ax, q.bx) && Math.Min(q.ax, q.bx)-m < Math.Max(p.ax, p.bx) && Math.Min(p.ay, p.by)-m < Math.Max(q.ay, q.by) && Math.Min(q.ay, q.by)-m < Math.Max(p.ay, p.by); }
  static IEnumerable<string> Lines() { return jobs.Where(j => j.done != null).SelectMany(j => j.done.Select(s => string.Join("\t", new[] { j.net, (s.l == T ? 2 : s.l == 2 ? 3 : s.l).ToString() }.Concat(new[] { s.ax, s.ay, s.bx, s.by, s.w }.Select(v => v.ToString("0.0000", CultureInfo.InvariantCulture)))))); }
  static bool Leans(Job a, Job b) { return a.use.Any(u => u == b || Leans(u, b)); }
  static double Size(List<Seg> r) { return r.Sum(s => s.l == T ? 1.5 : Math.Sqrt((s.ax-s.bx)*(s.ax-s.bx)+(s.ay-s.by)*(s.ay-s.by))); }
  public static int Run(string inp, string outp, int seed, double secs) {
    foreach (var line in File.ReadAllLines(inp)) { var f = line.Split('\t');
      if (f[0] == "G") { G = D(f[1]); CLR = D(f[2]); VIA = D(f[3]); W = int.Parse(f[4]); H = int.Parse(f[5]); X0 = D(f[6]); Y0 = D(f[7]); N = W*H; }
      else if (f[0] == "S" || f[0] == "K") (f[0] == "S" ? shapes : keeps).Add(new Pad { net = f[1], layers = int.Parse(f[2]), x0 = D(f[3]), y0 = D(f[4]), x1 = D(f[5]), y1 = D(f[6]) });
      else if (f[0] == "J") jobs.Add(new Job { id = f[1], net = f[2], w = D(f[3]), via = f[4] == "1", plane = f[4] == "2" });
      else if (f[0] == "R") planes.Add(new KeyValuePair<string, double[]>(f[1], new[] { D(f[2]), D(f[3]), D(f[4]), D(f[5]) }));
      else if (f[0] == "P") jobs[jobs.Count-1].pads.Add(new Pad { net = f[1], layers = int.Parse(f[2]), x0 = D(f[3]), y0 = D(f[4]), x1 = D(f[5]), y1 = D(f[6]) });
      else if (f[0] == "W") { var w = jobs.First(j => j.id == f[1]); if (w.done == null) w.done = new List<Seg>(); w.done.Add(new Seg { l = In(int.Parse(f[2])), ax = D(f[3]), ay = D(f[4]), bx = D(f[5]), by = D(f[6]), w = D(f[7]) }); }   // start from an earlier result
      else if (f[0] == "X") fixd.Add(new KeyValuePair<string, Seg>(f[1], new Seg { l = In(int.Parse(f[2])), ax = D(f[3]), ay = D(f[4]), bx = D(f[5]), by = D(f[6]), w = D(f[7]) })); }
    var raw = File.ReadAllBytes(inp+".edge"); edge = new float[N]; Buffer.BlockCopy(raw, 0, edge, 0, 4*N);
    hard = new byte[NL*N]; vh = new byte[N]; cost = new float[NL*N]; vc = new float[N]; hist = new float[NL*N]; dist = new float[2*NL*N]; prev = new int[2*NL*N]; stamp = new int[2*NL*N];
    var R = new Random(seed); var todo = jobs.OrderBy(j => 0).ThenBy(j => seed == 0 ? 0 : R.Next()).ToList(); var t0 = DateTime.Now; int it; int best = 999;
    // every net may first cross others at a price; the price rises each round until no two nets want the same place
    var order = todo; float price = 1.5f; List<Job> bad = null;
    for (it = 1; ; it++) {
      if ((DateTime.Now-t0).TotalSeconds > secs) { Console.WriteLine("seed "+seed+" not finished after "+it+" rounds, fewest clashes "+best+": "+string.Join(" ", bad.Select(j => j.id))); File.WriteAllLines(outp+".part", Lines().Concat(Spots.Select(q => "#"+q))); return 1; }
      foreach (var j in it == 1 ? order.Where(j => j.done == null).ToList() : bad.OrderBy(j => R.Next()).ToList()) { var deps = new List<Job>(); Drop(j, deps); j.done = null; deps.Insert(0, j);
        foreach (var k in deps) { k.done = Attempt(k, price); if (k.done == null) { Console.WriteLine("seed "+seed+" no path at all for "+k.id+" "+Lost); return 2; } } }
      Spots = new List<string>(); var hit = new HashSet<Job>(); int n = 0;
      for (int a = 0; a < jobs.Count; a++) for (int b = a+1; b < jobs.Count; b++) { if (jobs[a].net == jobs[b].net) continue; bool any = false;
        foreach (var p in jobs[a].done) foreach (var q in jobs[b].done) if ((p.l == q.l || p.l == T || q.l == T) && Near(p, q) && Gap(p, q) < CLR-0.004) { any = true; if (Spots != null) Spots.Add(((p.ax+p.bx+q.ax+q.bx)/4).ToString("0.0")+","+((p.ay+p.by+q.ay+q.by)/4).ToString("0.0")+" "+jobs[a].id+" "+jobs[b].id+" "+p.l+q.l); for (int l = 0; l < NL; l++) if ((p.l == T || p.l == l) && (q.l == T || q.l == l)) { int o = l*N; var pp = p; var qq = q; Line(p, p.w/2+CLR, k => { if (Pd(X0+k/H*G, Y0+k%H*G, qq) < qq.w/2+CLR+0.1) hist[o+k] += 0.7f; }); } }
        if (any) { n++; hit.Add(jobs[a]); hit.Add(jobs[b]); } }
      best = Math.Min(best, n); bad = hit.ToList(); if (n == 0) break; price *= 1.12f;
      if (price > 40) { price = 2+R.Next(6); for (int k = 0; k < NL*N; k++) hist[k] *= 0.4f; if (R.Next(3) == 0) bad = jobs.ToList(); } }      // stuck: loosen everything a little and settle again
    for (int z = 0; z < 3; z++) foreach (var j in jobs) { if (jobs.Any(k => k.use.Contains(j))) continue; var old = j.done; var ou = j.use; j.done = null; var n = Attempt(j, 0); if (n != null && Size(n) < Size(old)-0.01) j.done = n; else { j.done = old; j.use = ou; } }
    Console.WriteLine("seed "+seed+" routed in "+it+" rounds, size "+jobs.Sum(j => Size(j.done)).ToString("0")+", vias "+jobs.Sum(j => j.done.Count(s => s.l == T)));
    File.WriteAllLines(outp, Lines());
    return 0; }
}
