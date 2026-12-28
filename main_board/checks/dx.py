import sys,glob,collections
f=glob.glob(sys.argv[1]+'/**/*'+sys.argv[2],recursive=True)[0]
L=open(f,encoding='latin1').read().splitlines();P=[(a.strip(),b.strip()) for a,b in zip(L[::2],L[1::2])]
k=[i for i,p in enumerate(P) if p==('2','ENTITIES')];b=[i for i,p in enumerate(P) if p==('2','BLOCKS')];print(f,'blocks at',b,'entities at',k)
E=[];cur=None
for c,v in P[(k[0] if k else 0):]:
    if c=='0':
        if v=='VERTEX':cur=('V',{});E[-1][2].append(cur[1]) if E else 0;cur=cur[1];continue
        if v=='SEQEND':cur={};continue
        E.append((v,{},[]));cur=E[-1][1]
    elif cur is not None and c in('8','10','20','40','1','50'):cur[c]=v
pads=[]
for t,d,vs in E:
    if t=='POLYLINE' and vs:
        x=[float(v['10']) for v in vs if '10' in v];y=[float(v['20']) for v in vs if '20' in v];pads.append((d.get('8') or vs[0].get('8'),(min(x)+max(x))/2,(min(y)+max(y))/2,max(x)-min(x),max(y)-min(y)))
circ=[(d['8'],float(d['10']),float(d['20']),float(d['40'])) for t,d,_ in E if t=='CIRCLE'];txt=[(d.get('8'),float(d['10']),float(d['20']),d.get('1')) for t,d,_ in E if t=='TEXT']
