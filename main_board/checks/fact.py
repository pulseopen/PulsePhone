import csv,collections,numpy as np,math;from gv import *
from PIL import Image
n='z/pulsephone_main_board-';top,fl,i=read(n+'1_top_copper.GTL');print(i['FileFunction'],[read(n+q)[2]['FileFunction'] for q in('2_inner1_ground.G2','3_inner2_ground.G3','4_bottom_copper.GBL','top_soldermask.GTS','bottom_soldermask.GBS','top_paste.GTP','outline.GKO')])
D=collections.defaultdict(list)
for x,y,t,p,net,c in fl:
    if p:D[p.split(',')[0]].append((x,y))
for r in csv.DictReader(open('out/pulsephone_main_board_positions.csv')):
    q=D[r['Designator']];x,y=float(r['Mid X (mm)']),float(r['Mid Y (mm)'])
    if not q:print('no pads',r['Designator']);continue
    cx=(min(a for a,_ in q)+max(a for a,_ in q))/2;cy=(min(a for _,a in q)+max(a for _,a in q))/2
    if math.hypot(cx-x,cy-y)>.15:print('offset',r['Designator'],round(cx-x,2),round(cy-y,2))
    if len(q)==2:
        a=math.degrees(math.atan2(q[1][1]-q[0][1],q[1][0]-q[0][0]))
        if abs((a-float(r['Rotation'])+90)%180-90)>1:print('rot',r['Designator'],a,r['Rotation'])
print('refs with pads not in positions',set(D)-{r['Designator'] for r in csv.DictReader(open('out/pulsephone_main_board_positions.csv'))})
cu,m,s=np.array(top)>0,np.array(read(n+'top_soldermask.GTS')[0])>0,np.array(read(n+'top_silkscreen.GTO')[0])>0
o=np.array(read(n+'outline.GKO')[0])>0;a=np.zeros((H,W,3),np.uint8);a[:]=(20,80,45);a[cu]=(35,120,65);a[m&cu]=(222,184,80);a[m&~cu]=(150,140,100);a[s]=255;a[o]=(255,0,0)
im=Image.fromarray(a);d=ImageDraw.Draw(im);bm=np.array(read(n+'bottom_soldermask.GBS')[0]);bs=np.array(read(n+'bottom_silkscreen.GBO')[0])>0;bc=np.array(read(n+'4_bottom_copper.GBL')[0])>0
for z in(drill(n+'plated_holes.DRL')+drill(n+'unplated_holes.DRL')):
    for t in np.linspace(0,1,9):
        x=((z[1][0]+(z[2][0]-z[1][0])*t)-X0)*S;y=(-(z[1][1]+(z[2][1]-z[1][1])*t)-25)*S;q=z[0]/2*S;d.ellipse([x-q,y-q,x+q,y+q],fill=(0,0,0))
im.save('x/top.png');im.crop((0,0,W,H//2)).save('x/t1.png');im.crop((0,H//2,W,H)).save('x/t2.png')
q=np.zeros((H,W,3),np.uint8);q[:]=(20,80,45);q[bc]=(35,120,65);q[(bm>0)]=(222,184,80);q[bs]=255;Image.fromarray(q[:,::-1]).resize((W//4,H//4)).save('x/bot.png')
g=lambda a,b,c,e,f:im.crop((int((a-X0)*S),int((b-25)*S),int((c-X0)*S),int((e-25)*S))).resize((int((c-a)*f),int((e-b)*f)),Image.LANCZOS)
g(101,63,120,84,60).save('x/c1.png');g(153,60,172,95,45).save('x/c2.png');g(118,26,140,50,50).save('x/c3.png');g(140,104,172,125,42).save('x/c4.png')
