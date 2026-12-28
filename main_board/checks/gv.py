# small independent Gerber/Excellon reader. usage: gv.py file.gbr out.raw   (1 byte per pixel, 0.02 mm)
import re,sys,math
from PIL import Image,ImageDraw
S=50.0;X0,Y0=100.0,-155.5;W,H=int(72.5*S),int(130.5*S)
def ev(e,p):
    e=re.sub(r'\$(\d+)',lambda m:'(%r)'%p[int(m.group(1))-1],e).replace('x','*').replace('X','*')
    if not re.fullmatch(r"[-+*/().\de ]*",e):raise ValueError(e)
    return float(eval(e))
def rot(x,y,a):
    a=math.radians(a);return(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
def line(x1,y1,x2,y2,w):
    d=math.hypot(x2-x1,y2-y1) or 1;nx,ny=-(y2-y1)/d*w/2,(x2-x1)/d*w/2
    return[(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)]
def shapes(t,p,mac):
    if t=='C':return[('c',0,0,p[0]/2)]
    if t=='R':a,b=p[0]/2,p[1]/2;return[('p',[(-a,-b),(a,-b),(a,b),(-a,b)])]
    if t=='O':
        a,b=p[0]/2,p[1]/2
        if a>b:return[('p',[(-a+b,-b),(a-b,-b),(a-b,b),(-a+b,b)]),('c',-a+b,0,b),('c',a-b,0,b)]
        return[('p',[(-a,-b+a),(a,-b+a),(a,b-a),(-a,b-a)]),('c',0,-b+a,a),('c',0,b-a,a)]
    r=[]
    for pr in mac[t]:
        f=pr.split(',');c=int(f[0]);v=[ev(q,p) for q in f[1:]]
        if c==1:x,y=rot(v[2],v[3],v[4] if len(v)>4 else 0);r.append(('c',x,y,v[1]/2))
        elif c==4:n=int(v[1]);q=v[2:2+2*(n+1)];a=v[2+2*(n+1)];r.append(('p',[rot(q[2*i],q[2*i+1],a) for i in range(n+1)]))
        elif c==20:r.append(('p',[rot(x,y,v[6]) for x,y in line(v[2],v[3],v[4],v[5],v[1])]))
        elif c==21:a,b=v[1]/2,v[2]/2;r.append(('p',[rot(v[3]+x,v[4]+y,v[5]) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))]))
        else:raise ValueError(c)
        if v[0]!=1:raise ValueError('exposure off')
    return r
def read(fn,on=None):
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);s=open(fn,encoding='utf8').read()
    T=lambda x,y:((x-X0)*S,(-(y)+Y0+130.5-0+0)*S if 0 else ((-y)-25.0)*S)
    mac={};ap={};cur=None;x=y=0.;col=1;reg=False;cont=[];mode='G01';flash=[];info={};obj={}
    def poly(q):d.polygon([T(*c) for c in q],fill=col)
    def circ(cx,cy,r):a,b=T(cx,cy);d.ellipse([a-r*S,b-r*S,a+r*S,b+r*S],fill=col)
    for m in re.finditer(r'%([^%]*)%|([^*%]+)\*',s):
        if m.group(1) is not None:
            c=m.group(1).strip()
            if c.startswith('AM'):
                b=[re.sub(r'\s','',q) for q in c.split('*')];mac[b[0][2:]]=[q for q in b[1:] if q and not q.startswith('0')]
            elif c.startswith('ADD'):
                g=re.match(r'ADD(\d+)([^,*]+),?([^*]*)',c);ap[int(g.group(1))]=(g.group(2),shapes(g.group(2),[float(v) for v in g.group(3).split('X')] if g.group(3) else [],mac),g.group(3))
            elif c.startswith('LP'):col=1 if c[2]=='D' else 0
            elif c.startswith('FS'):assert '46' in c,c
            elif c.startswith('MO'):assert 'MM' in c
            elif c.startswith('TO'):k,_,v=c[3:].rstrip('*').partition(',');obj[k]=v
            elif c.startswith('TD'):obj={}
            elif c.startswith('TF'):k,_,v=c[3:].rstrip('*').partition(',');info[k]=v
            elif c[:2] in('LR','LM','LS','SR'):raise ValueError(c)
            continue
        c=m.group(2).strip()
        if c.startswith('G04') or not c:continue
        if c=='G36':reg=True;cont=[];continue
        if c=='G37':
            if len(cont)>2:poly(cont)
            reg=False;cont=[];continue
        g=re.match(r'^(G0[123]|G7[45])',c)
        if g:
            if g.group(1)[1]=='0':mode=g.group(1)
            c=c[3:]
        if re.fullmatch(r'D\d+',c) and int(c[1:])>=10:cur=int(c[1:]);continue
        if not c or c=='M02':continue
        g=re.fullmatch(r'(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(?:D0?([123]))?',c)
        if not g:raise ValueError(c)
        nx=int(g.group(1))/1e6 if g.group(1) else x;ny=int(g.group(2))/1e6 if g.group(2) else y;op=g.group(5)
        if op=='2':
            if reg:
                if len(cont)>2:poly(cont)
                cont=[(nx,ny)]
        elif op=='1':
            pts=[(x,y),(nx,ny)]
            if mode!='G01':
                i,j=int(g.group(3) or 0)/1e6,int(g.group(4) or 0)/1e6;cx,cy=x+i,y+j;r=math.hypot(i,j);a0=math.atan2(-j,-i);a1=math.atan2(ny-cy,nx-cx)
                if mode=='G03' and a1<=a0+1e-9:a1+=2*math.pi
                if mode=='G02' and a1>=a0-1e-9:a1-=2*math.pi
                pts=[(cx+r*math.cos(a0+(a1-a0)*k/24),cy+r*math.sin(a0+(a1-a0)*k/24)) for k in range(25)]
            if reg:cont+=pts[1:]
            else:
                q=float(ap[cur][2].split('X')[0]);assert ap[cur][0]=='C',ap[cur]
                for u,v in zip(pts,pts[1:]):poly(line(*u,*v,q));circ(*u,q/2);circ(*v,q/2)
        elif op=='3':
            for h in ap[cur][1]:
                if h[0]=='c':circ(nx+h[1],ny+h[2],h[3])
                else:poly([(nx+u,ny+v) for u,v in h[1]])
            flash.append((nx,ny,ap[cur][0],obj.get('P'),obj.get('N'),obj.get('C')))
        x,y=nx,ny
    return im,flash,info
def drill(fn):
    t={};c=None;r=[];a=b=0.
    for l in open(fn):
        l=l.strip();m=re.match(r'T(\d+)C([\d.]+)',l)
        if m:t[int(m.group(1))]=float(m.group(2));continue
        if re.fullmatch(r'T\d+',l):c=int(l[1:]);continue
        q=re.findall(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
        if q:
            q=[(float(u),float(v)) for u,v in q]
            if l.startswith('G00'):a=q[0];continue
            if l.startswith('G01'):r.append((t[c],a,q[-1]));a=q[-1];continue
            r.append((t[c],q[0],q[-1]))
    return r
