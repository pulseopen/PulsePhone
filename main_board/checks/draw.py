import pcbnew,csv,math;from PIL import Image,ImageDraw,ImageFont
b=pcbnew.LoadBoard('brd/pulsephone_main_board.kicad_pcb');S=52;OX,OY=101-3,26-9;W,H=int(76.5*S),int(142*S)
im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);T=lambda x,y:((x-OX)*S,(y-OY)*S);ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(s))
pos={r['Designator']:r for r in csv.DictReader(open('out/pulsephone_main_board_positions.csv'))}
c=[(105,26),(167.5,26),(171.5,30),(171.5,150.5),(167.5,154.5),(105,154.5),(101,150.5),(101,30),(105,26)];d.line([T(*p) for p in c],fill='black',width=6)
lab=[]
for f in b.GetFootprints():
    r=f.GetReference();fit=r in pos
    if r=='G***':continue
    bb=[9e9,9e9,-9e9,-9e9];p1=None
    for p in f.Pads():
        s=pcbnew.SHAPE_POLY_SET();p.TransformShapeToPolygon(s,pcbnew.F_Cu,0,5000,pcbnew.ERROR_INSIDE)
        for i in range(s.OutlineCount()):
            q=[(s.Outline(i).CPoint(k).x/1e6,s.Outline(i).CPoint(k).y/1e6) for k in range(s.Outline(i).PointCount())];d.polygon([T(*t) for t in q],fill='#c9c9c9' if fit else '#ececec')
            bb=[min(bb[0],*(t[0] for t in q)),min(bb[1],*(t[1] for t in q)),max(bb[2],*(t[0] for t in q)),max(bb[3],*(t[1] for t in q))]
        if p.GetNumber() in('1','A1') and p1 is None:p1=(p.GetPosition().x/1e6,p.GetPosition().y/1e6)
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_Fab and g.GetClass()=='PCB_SHAPE' and g.GetShape()==pcbnew.SHAPE_T_SEGMENT:d.line([T(g.GetStart().x/1e6,g.GetStart().y/1e6),T(g.GetEnd().x/1e6,g.GetEnd().y/1e6)],fill='#3a62a8',width=3)
    lab.append((r,bb,fit,p1))
for r,bb,fit,p1 in lab:
    cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2;w,h=bb[2]-bb[0],bb[3]-bb[1]
    if r=='H5':cy+=0
    if not fit:
        a,e=T(bb[0],bb[1]),T(bb[2],bb[3]);d.line([a,e],fill='#b0b0b0',width=5);d.line([(a[0],e[1]),(e[0],a[1])],fill='#b0b0b0',width=5)
    v=h>w*1.15;L,K=(h,w) if v else (w,h);s=min(K*S*.85,L*S*1.0/(.62*len(r)),2.2*S);s=max(s,.62*S);f=ft(s);t=Image.new('L',(int(d.textlength(r,font=f))+6,int(s*1.25)),0);ImageDraw.Draw(t).text((3,0),r,font=f,fill=255)
    if v:t=t.rotate(90,expand=True)
    x,y=T(cx,cy);im.paste(('#000000' if fit else '#8a8a8a'),(int(x-t.width/2),int(y-t.height/2)),t)
    if fit and p1 and r[0] in 'AUQJDS':
        x,y=T(*p1);z=.3*S;d.ellipse([x-z,y-z,x+z,y+z],fill='#d40000')
f1=ft(1.9*S);f2=ft(1.35*S);d.text((3*S,.6*S),'PulsePhone main board: assembly drawing, top side',font=f1,fill='black')
d.text((3*S,3.2*S),'Red dot = pin 1. On D4, D5, D6, D7 and D8 the red dot is the cathode (minus). Seen from the top.',font=f2,fill='#d40000')
d.text((3*S,5.0*S),'Grey and crossed out = leave empty: BT1, R27, C59, test pads and mounting holes. No parts on the bottom.',font=f2,fill='#444444')
d.text((3*S,139.2*S),'Board 70.5 x 128.5 mm. Positions are in pulsephone_main_board_positions.csv.',font=f2,fill='black')
im.save('out/pulsephone_main_board_assembly.pdf',resolution=S*25.4/2.6);im.resize((W//3,H//3),Image.LANCZOS).save('x/asm.png')
