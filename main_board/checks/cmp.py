# compares one Gerber copper layer with the board file's own shapes
import sys,pcbnew,pickle;sys.path.insert(0,'.')
from gv import *
from PIL import ImageChops,ImageFilter
name,L=sys.argv[1],int(sys.argv[2]);im,fl,info=read('g/pulsephone_main_board-'+name+'.gbr');open('x/L%s.raw'%sys.argv[3],'wb').write(im.tobytes());pickle.dump(fl,open('x/L%s.pkl'%sys.argv[3],'wb'))
b=pcbnew.LoadBoard('../pulsephone_main_board.kicad_pcb');L=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu][L];E=pcbnew.ERROR_INSIDE
ref=Image.new('L',(W,H),0)
def add(s):
    for i in range(s.OutlineCount()):
        P=lambda c:[((c.CPoint(k).x/1e6-X0)*S,(c.CPoint(k).y/1e6-25.)*S) for k in range(c.PointCount())]
        if s.HoleCount(i):
            t=Image.new('L',(W,H),0);d=ImageDraw.Draw(t);d.polygon(P(s.Outline(i)),fill=1)
            for k in range(s.HoleCount(i)):d.polygon(P(s.Hole(i,k)),fill=0)
            ref.paste(1,(0,0),t.point(lambda v:v*255))
        else:ImageDraw.Draw(ref).polygon(P(s.Outline(i)),fill=1)
for z in b.Zones():
    if z.IsOnLayer(L) and not z.GetIsRuleArea():add(z.GetFilledPolysList(L))
for t in b.GetTracks():
    if t.IsOnLayer(L):s=pcbnew.SHAPE_POLY_SET();t.TransformShapeToPolygon(s,L,0,5000,E);add(s)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(L) and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH and p.FlashLayer(L):s=pcbnew.SHAPE_POLY_SET();p.TransformShapeToPolygon(s,L,0,5000,E);add(s)
    for g in f.GraphicalItems():
        if g.IsOnLayer(L):print('graphic copper',f.GetReference())
g=lambda im:im.point(lambda v:255 if v else 0)
a,r=g(im),g(ref);er=lambda d:d.filter(ImageFilter.MinFilter(3))
h1=sum(er(ImageChops.subtract(a,r)).histogram()[1:]);h2=sum(er(ImageChops.subtract(r,a)).histogram()[1:])
print(name,info['FileFunction'],'copper mm2 %.1f'%(sum(a.histogram()[1:])/S/S),'differences wider than 0.06 mm: extra',h1,'missing',h2)
