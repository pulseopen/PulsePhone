import pcbnew,math,itertools
exec(open('dx.py').read())
LY=sys.argv[3]
q=[(p[1],p[2],p[3]>p[4]) for p in pads if p[0]==LY and sorted((round(p[3],1),round(p[4],1)))==[.2,.7]]
T=[t for t in txt if t[3] in('1','2','89','90') and (LY[-3:] in t[0] or LY[-6:] in t[0])]
# group pads into rows of 45 at 0.4 pitch
rows=[]
for hor in(True,False):
    s=[p for p in q if p[2]==hor];g=collections.defaultdict(list)
    for p in s:g[round(p[0] if hor else p[1],1)].append(p)
    ks=sorted(g)
    for k in ks:
        r=sorted(g[k],key=lambda p:p[1] if hor else p[0]);run=[r[0]]
        for p in r[1:]:
            d=(p[1]-run[-1][1]) if hor else (p[0]-run[-1][0])
            if abs(d-.4)<.03:run.append(p)
            else:
                if len(run)==45:rows.append((hor,run))
                run=[p]
        if len(run)==45:rows.append((hor,run))
print('rows',[(h,round(r[0][0],3),round(r[0][1],3),round(r[-1][0],3),round(r[-1][1],3)) for h,r in rows])
C=[]
for a,b in itertools.combinations(rows,2):
    if a[0]==b[0] and math.dist(a[1][0][:2],b[1][0][:2])<4:C.append((a[1],b[1]))
D={}
for a,b in C:
    ends={}
    for row in(a,b):
        for e in(0,-1):ends[(id(row),e)]=(row[e],row,e)
    def near(n):
        return min((math.dist(t[1:3],v[0][:2]),k) for t in T if t[3]==n for k,v in ends.items())
    d1,k1=near('1');d2,k2=near('2');d89,k89=near('89');d90,k90=near('90')
    ok=k1[0]==k89[0] and k2[0]==k90[0] and k1[0]!=k2[0] and k1[1]==k2[1] and k89[1]==k90[1]
    o=ends[k1][1];ev=ends[k2][1]
    if k1[1]==-1:o=o[::-1];ev=ev[::-1]
    pins={};[pins.update({2*i+1:o[i][:2],2*i+2:ev[i][:2]}) for i in range(45)]
    c=(sum(p[0] for p in pins.values())/90,sum(p[1] for p in pins.values())/90);D[c]=pins;print('socket centre (%.3f, %.3f) labels consistent %s label distances %.1f %.1f %.1f %.1f'%(*c,ok,d1,d2,d89,d90))
b=pcbnew.LoadBoard('route/ord/fix/pulsephone_main_board.kicad_pcb');M={}
for r in('A1','A2','A3'):M[r]={int(p.GetNumber()):(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in b.FindFootprintByReference(r).Pads() if p.GetNumber().isdigit() and int(p.GetNumber())<=90}
SM=[(r,b.FindFootprintByReference(r).GetPosition().x/1e6,b.FindFootprintByReference(r).GetPosition().y/1e6) for r in('SM1','SM2','SM3','SM4')]
def fit(X,Y):
    n=len(X);ax=sum(p[0] for p in X)/n;ay=sum(p[1] for p in X)/n;bx=sum(p[0] for p in Y)/n;by=sum(p[1] for p in Y)/n
    s=c=0
    for(x,y),(u,v) in zip(X,Y):x-=ax;y-=ay;u-=bx;v-=by;c+=x*u+y*v;s+=x*v-y*u
    t=math.atan2(s,c);f=lambda p:(bx+(p[0]-ax)*math.cos(t)-(p[1]-ay)*math.sin(t),by+(p[0]-ax)*math.sin(t)+(p[1]-ay)*math.cos(t));return f,math.degrees(t)
fl=(lambda p:(p[0],-p[1]))   # drawing y up -> KiCad y down, seen from the top
best=[]
for perm in itertools.permutations(D,3):
    X=[];Y=[]
    for r,k in zip(M,perm):
        for n in range(1,91):X.append(fl(D[k][n]));Y.append(M[r][n])
    f,a=fit(X,Y);e=max(math.dist(f(x),y) for x,y in zip(X,Y));best.append((e,a,perm,f))
best.sort(key=lambda z:z[0]);print('fits',[(round(e,3),round(a,2)) for e,a,_,_ in best[:4]])
e,a,perm,f=best[0]
for r,k in zip(M,perm):
    cx=fl(k);g=f(cx);mc=(sum(p[0] for p in M[r].values())/90,sum(p[1] for p in M[r].values())/90)
    print(r,'drawing centre',tuple(round(v,2) for v in k),'-> board',tuple(round(v,3) for v in g),'ours',tuple(round(v,3) for v in mc),'off by',(round(mc[0]-g[0],3),round(mc[1]-g[1],3)),'worst pin %.3f'%max(math.dist(f(fl(D[k][n])),M[r][n]) for n in M[r]),'row gap drawing %.3f ours %.3f'%(math.dist(D[k][1],D[k][2]),math.dist(M[r][1],M[r][2])))
cc=collections.defaultdict(list)
for l,x,y,r in circ:cc[(round(x,2),round(y,2))].append((l,round(r,3)))
sq=[(p[1],p[2],p[0],round(p[3],2)) for p in pads if max(p[3],p[4])>1.8 and abs(p[3]-p[4])<.05]
for n,x,y in SM:
    o=[(round(math.dist(f(fl(k)),(x,y)),3),v[:3]) for k,v in cc.items()]+[(round(math.dist(f(fl(k[:2])),(x,y)),3),k[2:]) for k in sq];o.sort(key=lambda z:z[0]);print(n,'nearest round feature in drawing: off by',o[:2])
