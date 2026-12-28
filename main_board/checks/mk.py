import csv,zipfile,re,os
N='pulsephone_main_board'
M=[('Top Layer.gbr','1_top_copper.GTL'),('Ground Layer 1.gbr','2_inner1_ground.G2'),('Ground Layer 2.gbr','3_inner2_ground.G3'),('Bottom Layer.gbr','4_bottom_copper.GBL'),('Top Solder.gbr','top_soldermask.GTS'),('Board Layer Stack Bottom Solder.gbr','bottom_soldermask.GBS'),('F_Paste.gbr','top_paste.GTP'),('B_Paste.gbr','bottom_paste_empty.GBP'),('Top Overlay.gbr','top_silkscreen.GTO'),('Board Layer Stack Bottom Overlay.gbr','bottom_silkscreen.GBO'),('Edge_Cuts.gbr','outline.GKO'),('PTH.drl','plated_holes.DRL'),('NPTH.drl','unplated_holes.DRL')]
z=zipfile.ZipFile('out/%s_gerbers.zip'%N,'w',zipfile.ZIP_DEFLATED)
for a,b in M:z.write('g2/%s-%s'%(N,a),'%s-%s'%(N,b))
z.close()
rows=list(csv.reader(open('bom_src.csv',encoding='utf-8-sig')));h=rows[0];k=len(h)-1
for r in rows[1:]:
    d=[x.strip() for x in r[1].split(',')]
    if 'C59' in d and len(d)>1:d.remove('C59');r[1]=', '.join(d);r[2]=str(len(d))
    if 'R25' in d and 'R43' not in d:d.append('R43');r[1]=', '.join(d);r[2]=str(len(d))
rows.append([str(len(rows)),'C59','0','','','','Capacitor, 100 nF','0603','SMD','DO NOT FIT. Leave the pads empty. Not in the position file.'])
for r in rows[1:]:
    if r[k].startswith('Part number taken') or r[k].startswith('Changed in the routing'):r[k]=''
    if r[1]=='U1':r[k]='TPS63021DSJR (larger reel) is the same chip. Either is fine.'
    if r[1]=='R27':r[k]='DO NOT FIT. Leave the pads empty. Not in the position file.'
csv.writer(open('out/%s_bom.csv'%N,'w',encoding='utf-8-sig',newline='')).writerows(rows)
bom={x.strip():(r[4],r[7]) for r in rows[1:] for x in r[1].split(',')};bom.pop('R27');bom.pop('C59')
P=list(csv.DictReader(open('pos2.csv')));o=[];skip=[]
for p in P:
    if p['Ref'] in bom:o.append([p['Ref'],'%.4f'%float(p['PosX']),'%.4f'%float(p['PosY']),'%g'%(float(p['Rot'])%360),'Top' if p['Side']=='top' else 'Bottom',*bom[p['Ref']]])
    else:skip.append(p['Ref'])
key=lambda r:(re.match(r'[A-Z]+',r[0]).group(),int(re.search(r'\d+',r[0]).group()));o.sort(key=key)
csv.writer(open('out/%s_positions.csv'%N,'w',newline='')).writerows([['Designator','Mid X (mm)','Mid Y (mm)','Rotation','Layer','Part Number','Package']]+o)
print(len(o),'placed; missing',set(bom)-{r[0] for r in o},'left out',skip,{r[4] for r in o})
