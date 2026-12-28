import pcbnew,numpy as np;from gv import *
b=pcbnew.LoadBoard('../pulsephone_main_board.kicad_pcb');G=lambda n:np.array(read('g/pulsephone_main_board-'+n+'.gbr')[0])>0
I=lambda x,y:(int((x-X0)*S),int((-y-25)*S))
fm,bm,ft,bt,fp,bp=G('Top Solder'),G('Board Layer Stack Bottom Solder'),G('Top Overlay'),G('Board Layer Stack Bottom Overlay'),G('F_Paste'),G('B_Paste')
np.save('x/fm.npy',fm);np.save('x/ft.npy',ft)
tc=np.frombuffer(open('x/L0.raw','rb').read(),np.uint8).reshape(H,W)>0
print('silk on open mask mm2 top %.3f bottom %.3f'%((ft&fm).sum()/S/S,(bt&bm).sum()/S/S),'paste top mm2 %.1f bottom %.1f'%(fp.sum()/S/S,bp.sum()/S/S),'paste outside mask %.3f'%((fp&~fm).sum()/S/S),'paste not on copper %.3f'%((fp&~tc).sum()/S/S))
no=[];np_=[]
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu):continue
        x,y=I(p.GetPosition().x/1e6,-p.GetPosition().y/1e6)
        if p.GetDrillSizeX():x+=int(p.GetSizeX()/2e6*S)-2 if p.GetSizeX()<=p.GetSizeY() else 0
        if not fm[y,x]:no.append(f.GetReference()+'.'+p.GetNumber())
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and p.GetNumber() and not fp[y-8:y+9,x-8:x+9].any():np_.append(f.GetReference()+'.'+p.GetNumber())
print('pads without mask opening',no);print('SMD pads without paste',np_)
v=0
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        x,y=I(t.GetPosition().x/1e6,-t.GetPosition().y/1e6)
        if fm[y-7:y+8,x-7:x+8].any() :v+=1;print('via in top opening',t.GetNetname(),t.GetPosition().x/1e6,t.GetPosition().y/1e6)
# narrow mask bridges: gaps under 0.1 mm between openings
from PIL import Image,ImageFilter
def close(a,k):
    im=Image.fromarray(a.astype(np.uint8)*255);return np.array(im.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)))>0
for nm,a in(('top',fm),('bottom',bm)):
    d=close(a,5)&~a;ys,xs=np.nonzero(d);print(nm,'mask bridge under 0.1 mm px',len(xs),sorted({(round(xs_/S+X0),round(ys_/S+25)) for xs_,ys_ in zip(xs,ys)})[:20])
