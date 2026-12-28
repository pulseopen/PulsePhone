# every hole-to-hole distance on the board, slots included. usage: holes.py board [limit mm]
import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]);lim=float(sys.argv[2]) if len(sys.argv)>2 else .25;H=[];mm=1e6
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':p=t.GetPosition();H.append(((p.x/mm,p.y/mm),(p.x/mm,p.y/mm),t.GetDrillValue()/2/mm,'via '+t.GetNetname()))
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSizeX():
            s=p.GetEffectiveHoleShape().GetSeg();H.append(((s.A.x/mm,s.A.y/mm),(s.B.x/mm,s.B.y/mm),p.GetEffectiveHoleShape().GetWidth()/2/mm,f.GetReference()+'.'+(p.GetNumber() or 'hole')))
def ps(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l)) if l else 0
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
R=[]
for i,x in enumerate(H):
    for y in H[i+1:]:
        if abs(x[0][0]-y[0][0])>6 or abs(x[0][1]-y[0][1])>6:continue
        R.append((min(ps(x[0],y[0],y[1]),ps(x[1],y[0],y[1]),ps(y[0],x[0],x[1]),ps(y[1],x[0],x[1]))-x[2]-y[2],x,y))
R.sort(key=lambda r:r[0]);print('holes',len(H),'closer than',lim,sum(r[0]<lim for r in R))
for r in R[:max(6,sum(r[0]<lim for r in R))]:print(' %.3f'%r[0],*[(q[3],tuple(round(v,3) for v in q[0])) for q in r[1:]])
