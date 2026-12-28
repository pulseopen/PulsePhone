import pcbnew,subprocess,collections;from gv import *
b=pcbnew.LoadBoard('../pulsephone_main_board.kicad_pcb');o=[];I=lambda x,y:(int((x-X0)*S),int((-y-25)*S))
D=drill('g/pulsephone_main_board-PTH.drl');N=drill('g/pulsephone_main_board-NPTH.drl')
for d,p,q in D:
    for e in{p,q}:o.append('H %d %d %d -'%(*I(*e),(d/2+.06)*S))
n=0
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname() and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH:
            for k,L in enumerate([pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]):
                if p.IsOnLayer(L) and k in(0,3):
                    c=p.GetPosition();o.append('P %d %d %d %s|%s.%s'%(*I(c.x/1e6,-c.y/1e6),k,p.GetNetname(),f.GetReference(),p.GetNumber()));n+=1
open('x/pts.txt','w',encoding='utf8').write('\n'.join(o));print(subprocess.run(['./nets.exe',str(W),str(H)],capture_output=True,text=True).stderr)
c=collections.defaultdict(set);nn=collections.defaultdict(set);miss=[];w={}
for l in open('x/comp.txt',encoding='utf8'):
    if l.startswith('NOC'):print(l.strip());continue
    k,_,r=l.strip().partition(' ');net,_,pad=r.rpartition('|')
    if k=='-1':miss.append(r)
    c[k].add(net);nn[net].add(k);w[pad]=(net,k)
print('pad points',n,'pad with no copper',miss,'nets',len(nn));print('SHORTS',[v for k,v in c.items() if len(v)>1 and k!='-1']);print('OPENS',[(k,len(v)) for k,v in nn.items() if len(v)>1])
print('R5',w['R5.1'],w['R5.2']);print('+3.7VBAT',nn['+3.7VBAT'],'BAT_POS',nn['BAT_POS'],'GND',nn['GND'],'+3.3V',nn['+3.3V'],'NVCC',nn['NVCC_3V3'])
# drill against board file
B=sorted((round(t.GetPosition().x/1e6,3),round(-t.GetPosition().y/1e6,3),round(t.GetDrillValue()/1e6,2)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA')
th=[(f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSizeX()]
for q in(p for _,p in th):
    if q.GetDrillShape()==pcbnew.PAD_DRILL_SHAPE_CIRCLE:B.append((round(q.GetPosition().x/1e6,3),round(-q.GetPosition().y/1e6,3),round(q.GetDrillSizeX()/1e6,2)))
G=[(round(p[0],3),round(p[1],3),round(d,2)) for d,p,q in D+N if p==q]
far=[g for g in G if min(abs(g[0]-z[0])+abs(g[1]-z[1])+abs(g[2]-z[2]) for z in B)>.012];far2=[z for z in B if min(abs(g[0]-z[0])+abs(g[1]-z[1])+abs(g[2]-z[2]) for g in G)>.012]
print('round holes file',len(G),'board',len(B),'unmatched',far,far2);print('slots',[(d,p,q) for d,p,q in D+N if p!=q]);print('sizes',collections.Counter(d for d,_,_ in D),collections.Counter(d for d,_,_ in N))
