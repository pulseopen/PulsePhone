# hole edge to copper of another net, slots included, all layers
import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]);F=pcbnew.FromMM;D=float(sys.argv[2]);bad=set();LY=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
H=[(t.GetPosition(),t.GetPosition(),t.GetDrillValue()/2,t.GetNetname(),'via') for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
P=[(f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads()]
for r,p in P:
    if p.GetDrillSizeX():s=p.GetEffectiveHoleShape();q=s.GetSeg();H.append((q.A,q.B,s.GetWidth()/2,p.GetNetname(),r+'.'+p.GetNumber()))
T=list(b.GetTracks());Z=[(z,l) for z in b.Zones() if not z.GetIsRuleArea() for l in LY if z.IsOnLayer(l)]
for A,B,r,n,w in H:
    pts=[pcbnew.VECTOR2I(int(A.x+(B.x-A.x)*k/4+(r+F(D))*math.cos(a*math.pi/12)),int(A.y+(B.y-A.y)*k/4+(r+F(D))*math.sin(a*math.pi/12))) for k in range(5 if (A.x,A.y)!=(B.x,B.y) else 1) for a in range(24)]
    nt=[t for t in T if t.GetNetname()!=n and t.GetBoundingBox().GetInflated(F(3)).Contains(A)];np=[(q,p) for q,p in P if p.GetNetname()!=n and p.GetNumber() and p.GetBoundingBox().GetInflated(F(3)).Contains(A)]
    for v in pts:
        for t in nt:
            if t.HitTest(v,0):bad.add((w,n,round(A.x/1e6,2),round(A.y/1e6,2),t.GetNetname()))
        for q,p in np:
            if p.HitTest(v,0):bad.add((w,n,round(A.x/1e6,2),round(A.y/1e6,2),'pad '+q+'.'+p.GetNumber()))
        for z,l in Z:
            if z.GetNetname()!=n and z.HitTestFilledArea(l,v,0):bad.add((w,n,round(A.x/1e6,2),round(A.y/1e6,2),z.GetNetname()+' zone'))
print('holes',len(H),'closer than',D,'to other copper:',sorted(bad))
