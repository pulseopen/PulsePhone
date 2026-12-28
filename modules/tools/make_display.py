"""Draws the two display schematics: display_er (driver board behind the screen) and display_plug (plug board on J4).
Run with KiCad 10 installed: python modules/tools/make_display.py"""
import os,sys,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import make_schematics as m
ROOT=os.path.abspath(m.ROOT)
# Flat cable between the boards, conductor by conductor from left to right, seen from the back of the phone.
# Both connectors open downward and have contact 1 on the right, so contact n meets contact n.
CABLE="GND DSI_CLK_P DSI_CLK_N GND DSI_0_P DSI_0_N GND DSI_1_P DSI_1_N GND GND GND GND DSI_2_P DSI_2_N GND DSI_3_P DSI_3_N GND I2C3_SDA I2C3_SCL +3V3 +BATT DISP_BL_PWM RST TOUCH_RST TOUCH_INT +5V +5V GND".split()
assert len(CABLE)==30
FFC='FH34SRJ-30S-0.5SH(50)','PulseModules:Hirose_FH34SRJ-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal'
s=m.Sheet('display_er','PulsePhone    /    driver board for EastRising ER-TFT050-10    +    capacitive touch',[])
s.text(20,30,'Sits behind the screen. J1 takes the flat cable from the plug board on J4. J2 and J3 open upward, so their contacts count backward from the pins of the screen.')
def head(x,y,t): s.text(x,y,t,1.9)
head(26,47,'01    Flat cable from the plug board')
head(118,47,'02    LCD    /    four lanes')
head(207,47,'03    Touch    /    3.3 V host to 3.0 V panel')
g,p,v,a='GND','+3V3','PANEL_3V0','+5V'
def con(ref,x,y,mpn,fp,nets):
 n=nets.split()
 s.part('Connector_Generic_MountingPin','Conn_01x%02d_MountingPin'%len(n),ref,mpn,x,y,{**{str(i):z for i,z in enumerate(n,1)},'MP':g},fp=fp,extra={'MPN':mpn},rp=(x+4,y-3),vp=(x+4,y))
con('J1',63.5,93.98,*FFC,' '.join(CABLE[::-1]))
back=lambda t:' '.join(t.split()[::-1])   # pad k meets screen pin n+1-k
con('J2',149.86,93.98,'FH34SRJ-30S-0.5SH(50)','PulseModules:Hirose_FH34SRJ-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal',back('LEDK LEDK LEDK LEDA LEDA LEDA GND GND DSI_3_N DSI_3_P GND DSI_2_N DSI_2_P GND DSI_CLK_N DSI_CLK_P GND DSI_1_N DSI_1_P GND DSI_0_N DSI_0_P GND GND LCD_VDD LCD_VDD GND LCD_IO LCD_RST GND'))
con('J3',347.98,76.2,'FH34SRJ-6S-0.5SH(50)','PulseModules:Hirose_FH34SRJ-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal',back('GND TP_SCL TP_SDA TP_RST TP_INT PANEL_3V0'))
s.text(26,137,'+BATT is the regulated 3.8 V rail. Route all five pairs at 100 ohms differential.')
for i,z in enumerate([g,p,'+BATT',a]):s.flag(z,30.48+17.78*i,149.86)
def ic(ref,name,mpn,fp,x,y,left,right):
 h=max(len(left),len(right))*1.27
 lib='PulseModules:'+name
 b=m.IRRX.split('(property "Datasheet"')[0].replace('TSOP75338',name)
 b+=f'(property "Datasheet" "https://www.ti.com/lit/ds/symlink/{name.lower()}.pdf" (at 0 0 0) (effects (font (size 1 1)) (hide yes)))'
 b+=f'(symbol "{name}_0_1" (rectangle (start -8.89 {h}) (end 8.89 {-h}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "{name}_1_1"'
 nets={}
 for side,row in ((-1,left),(1,right)):
  for i,(num,label,net,kind) in enumerate(row):
   nets[str(num)]=net
   b+=f'(pin {kind} line (at {side*11.43} {round(h-1.27-2.54*i,2)} {180 if side==1 else 0}) (length 2.54) (name "{label}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))'
 s.libs[lib]=b+'))'
 s.part('PulseModules',name,ref,mpn,x,y,nets,fp=fp,extra={'MPN':mpn},rp=(x-9,y-h-5.08),vp=(x-9,y-h-2.54))
pi,po,bi,ip,pa='power_in','power_out','bidirectional','input','passive'
nc=lambda n:(n,'NC',None,'no_connect')
sot='Package_TO_SOT_SMD:SOT-23-5'
ic('U3','TXS0104E','TXS0104EPWR','Package_SO:TSSOP-14_4.4x5mm_P0.65mm',254,78.74,
 [(14,'VCCB',p,pi),(13,'B1','I2C3_SCL',bi),(12,'B2','I2C3_SDA',bi),(11,'B3','TOUCH_RST',bi),(10,'B4','TOUCH_INT',bi),nc(9),(7,'GND',g,pi)],
 [(1,'VCCA',v,pi),(2,'A1','TP_SCL',bi),(3,'A2','TP_SDA',bi),(4,'A3','TP_RST',bi),(5,'A4','TP_INT',bi),nc(6),(8,'OE',v,ip)])
head(26,164,'04    Panel supplies    /    both start together (ILI9881C data sheet p. 282 allows either order)')
ic('U1','TPS7A20','TPS7A2030PDBVR',sot,60.96,191.77,[(1,'IN','+BATT',pi),(3,'EN',p,ip),(2,'GND',g,pi)],[(5,'OUT',v,po),nc(4)])
head(206,164,'05    LCD reset')
ic('U2','SN74LVC1G34','SN74LVC1G34DBVR',sot,246.38,191.77,[(5,'VCC','LCD_IO',pi),(2,'A','RST',ip),(3,'GND',g,pi)],[(4,'Y','LCD_RST','output'),nc(1)])
head(26,231,'06    Backlight    /    30 mA at full duty')
ic('U4','TPS61160','TPS61160DRVR','Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm',60.96,256.54,[(6,'VIN',a,pi),(5,'CTRL','DISP_BL_PWM',ip),(3,'GND',g,pi),(7,'EP',g,pi)],[(4,'SW','SW',pa),(1,'FB','LEDK',ip),(2,'COMP','COMP','output')])
def cap(i,x,y,z,t=0):
 val,mpn,size,volt=[('100nF','GRM188R71C104KA01D','0603_1608','16V'),('4.7uF','GRM21BR71A475KA73L','0805_2012','10V'),('220nF','GRM188R71C224KA01D','0603_1608','16V'),('1uF','GRM21BR71H105KA12L','0805_2012','50V')][t]
 m.C(s,'C'+str(i),val,x,y,z,g,size,MPN=mpn,Voltage=volt+' X7R')
cap(1,33.02,212.09,'+BATT',1)
cap(2,67.31,214.63,v,1)
for i,z in enumerate(['LCD_VDD','LCD_IO']):
 m.R(s,'R'+str(i+1),'0R',105.41+i*44.45,191.77,v,z,'0603_1608',MPN='RC0603JR-070RL')
 cap(i+3,125.73+i*44.45,204.47,z)
cap(5,294.64,194.31,'LCD_IO')
cap(6,238.76,113.03,p)
cap(7,266.7,113.03,v)
cap(8,340.36,113.03,v,1)
cap(9,104.14,260.35,a,1)
cap(10,127,260.35,'COMP',2)
cap(11,205.74,260.35,'LEDA',3)
m.R(s,'R3','6R65 1%',232.41,260.35,'LEDK',g,'0603_1608',MPN='RC0603FR-076R65L',Power='100mW')
s.part('Device','L','L1','22uH',152.4,251.46,{'1':a,'2':'SW'},fp='Inductor_SMD:L_Coilcraft_LPS4018',extra={'MPN':'LPS4018-223MRC'})
s.part('Device','D_Schottky','D1','MBR0540T1G',176.53,251.46,{'1':'LEDA','2':'SW'},rot=180,fp='Diode_SMD:D_SOD-123',extra={'MPN':'MBR0540T1G'},rp=(181,244),vp=(181,246.5))
s.text(208,134,'J4 already provides 4.7k pull-ups on SDA and SCL. U3 adds internal pull-ups.\nDrive TOUCH_RST low during start-up. GT911 answers at 0x5D or 0x14.')
s.text(206,215,'J4 pin 28 has a 100k pull-down. Hold reset low until both LCD rails are stable.\nILI9881C: release reset 5 ms or more after the rails, pulse low 10 us, wait 10 ms (120 ms before sleep out).')
s.text(268,239,'20 kHz PWM on CTRL. Keep low for shutdown.\nOpen LED trips at 25 to 27 V on SW.\nLEDK returns through R3 only. Kelvin sense FB.')
s.flag('LCD_IO',328.93,189.23)
s.text(318,213,'LCD_IO is supplied through R2.')
def finish(s):
 s.save()
 path=os.path.join(ROOT,s.name,s.name)
 data=open(path+'.kicad_sch',encoding='utf8').read().replace('(paper "A4")','(paper "A3")').replace('2026-12-27','2026-12-28')
 open(path+'.kicad_sch','w',encoding='utf8',newline='\n').write(data)
 groups={}
 for item in s.items:
  props=dict(m.re.findall(r'\(property "([^"]+)" "([^"]*)"',item))
  if 'MPN' in props:
   key=tuple(props.get(k,'') for k in ('Value','MPN','Footprint','Voltage','Power'))
   groups.setdefault(key,[]).append(props['Reference'])
 with open(path+'-parts.csv','w',newline='') as out:
  w=csv.writer(out,quoting=csv.QUOTE_ALL)
  w.writerow(['Ref','Qty','Value','Part number','Footprint','Rating','Power'])
  for k,refs in sorted(groups.items(),key=lambda pair:pair[1][0]):
   w.writerow([','.join(refs),len(refs),*k])
finish(s)

s=m.Sheet('display_plug','PulsePhone    /    display plug board on J4',[])
s.text(20,30,'Only joins J4 to the flat cable. The driver board behind the screen holds the circuit.')
head(26,47,'01    Main board    /    J4'); head(140,47,'02    Flat cable to the driver board')
s.plug(dict(enumerate("DSI_CLK_P DSI_CLK_N GND GND DSI_0_P DSI_0_N GND GND DSI_1_P DSI_1_N GND GND DSI_2_P DSI_2_N GND GND DSI_3_P DSI_3_N GND GND I2C3_SDA I2C3_SCL +5V +3V3 GND +BATT DISP_BL_PWM RST TOUCH_RST TOUCH_INT +5V +5V".split(),1)))
con('J2',185.42,93.98,*FFC,' '.join(CABLE[::-1]))
for i,z in enumerate([g,p,'+BATT',a]):s.flag(z,30.48+17.78*i,149.86)
s.text(26,124,'Pins 23, 31 and 32 share +5V. Pin 26 is the regulated 3.8 V rail.')
finish(s)
