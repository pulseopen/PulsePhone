import pcbnew,sys,numpy as np,math
mm=pcbnew.ToMM;F=pcbnew.FromMM
bfile,net,h,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
# args: src pads "REF.pin,.." ; sinks "A:REF.pin,REF.pin;A:..."
b=pcbnew.LoadBoard(bfile);X0,Y0=101.0,26.0;W,H=int(70.6/h)+1,int(128.6/h)+1;LY=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
def fill(poly,a):
    for i in range(poly.OutlineCount()):
        E=[]
        for c in [poly.Outline(i)]+[poly.Hole(i,k) for k in range(poly.HoleCount(i))]:
            n=c.PointCount();P=np.array([(c.CPoint(k).x,c.CPoint(k).y) for k in range(n)],float)/1e6;E.append(np.hstack([P,np.roll(P,-1,0)]))
        E=np.vstack(E);y0=max(0,int((E[:,1].min()-Y0)/h));y1=min(H-1,int((E[:,1].max()-Y0)/h)+1)
        for j in range(y0,y1+1):
            y=Y0+j*h+1e-5;m=(E[:,1]>y)!=(E[:,3]>y)
            if not m.any():continue
            e=E[m];x=np.sort(e[:,0]+(y-e[:,1])*(e[:,2]-e[:,0])/(e[:,3]-e[:,1]))
            for u,v in zip(x[::2],x[1::2]):a[j,max(0,math.ceil((u-X0)/h)):math.floor((v-X0)/h)+1]=1
M=np.zeros((4,H,W),np.uint8);items=[]
for l,L in enumerate(LY):
    for z in b.Zones():
        if z.GetNetname()==net and z.IsOnLayer(L) and not z.GetIsRuleArea():fill(z.GetFilledPolysList(L),M[l])
    for t in b.GetTracks():
        if t.GetNetname()==net and t.IsOnLayer(L):
            s=pcbnew.SHAPE_POLY_SET();t.TransformShapeToPolygon(s,L,0,F(.005),pcbnew.ERROR_INSIDE);fill(s,M[l])
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()==net and p.IsOnLayer(L):
                s=pcbnew.SHAPE_POLY_SET();p.TransformShapeToPolygon(s,L,0,F(.005),pcbnew.ERROR_INSIDE);fill(s,M[l])
V=[(mm(t.GetPosition().x),mm(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()==net]
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname()==net and p.GetDrillSizeX() and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH:V.append((mm(p.GetPosition().x),mm(p.GetPosition().y)))
def pads(s):
    r=[]
    for q in s.split(','):
        R,n=q.split('.')
        for p in b.FindFootprintByReference(R).Pads():
            if p.GetNumber()==n and p.IsOnLayer(pcbnew.F_Cu):
                if p.GetNetname()!=net:print('WARN',q,p.GetNetname());continue
                r.append((mm(p.GetPosition().x),mm(p.GetPosition().y),q))
    return r
c=lambda x,y:(round((x-X0)/h),round((y-Y0)/h))
with open(out,'wb') as o:
    hd=['%d %d %g'%(W,H,h)];hd.append('V '+' '.join('%d:%d'%c(x,y) for x,y in V))
    hd.append('S '+' '.join('%d:%d'%c(x,y) for x,y,_ in pads(sys.argv[5])))
    for g in sys.argv[6].split(';'):
        a,s=g.split(':');P=pads(s);hd.append('L %s %s '%(a,P[0][2])+' '.join('%d:%d'%c(x,y) for x,y,_ in P))
    o.write(('\n'.join(hd)+'\n#\n').encode());o.write(M.tobytes())
