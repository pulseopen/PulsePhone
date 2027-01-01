"""Regenerate the camera sheet, library, socket and parts list with KiCad Python."""
import csv
from pathlib import Path
import make_schematics as m

root = Path(m.ROOT)
folder = root / "camera"
socket = "Panasonic_AXK724147G"
fp = [f'''(footprint "{socket}" (version 20241229) (generator "pulsephone")
(layer "F.Cu") (attr smd)
(descr "Panasonic P4 socket without soldering terminals, Leopard numbering, tail at -Y")
(property "Reference" "REF**" (at 0 -4) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
(property "Value" "AXK724147G" (at 0 4) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
(fp_rect (start -3.85 -3.15) (end 3.85 3.15) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
(fp_circle (center 2.2 -3.13) (end 2.37 -3.13) (stroke (width 0.1) (type default)) (fill yes) (layer "F.SilkS"))''']
for n in range(1, 25):
    x = (6.5-n if n <= 12 else n-18.5)*0.4
    y = -2.3 if n <= 12 else 2.3
    fp.append(f'(pad "{n}" smd rect (at {x:.2f} {y}) (size 0.23 1.1) (layers "F.Cu" "F.Paste" "F.Mask"))')
assert (root/"PulseModules.pretty"/(socket+".kicad_mod")).read_text() == "\n".join(fp)+"\n)\n"
# Small probe targets, 0.8 mm. No paste or legend ring in the fold.
pretty = folder/"Camera.pretty"
pretty.mkdir(exist_ok=True)
(pretty/"Probe.kicad_mod").write_text("""(footprint "Probe" (version 20241229) (generator "pulsephone")
(layer "F.Cu") (attr exclude_from_pos_files exclude_from_bom)
(property "Reference" "REF**" (at 0 -1.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
(property "Value" "Probe" (at 0 1.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
(fp_circle (center 0 0) (end 0.5 0) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
(pad "1" smd circle (at 0 0) (size 0.8 0.8) (layers "F.Cu" "F.Mask")))
""")

# KiCad's X2SON land pattern leaves 0.12 mm between the pads. The middle pad is 0.02 mm smaller here, so that the gap is 0.13 mm.
import pcbnew, os
lib = Path(pcbnew.__file__).resolve().parents[2]
while not (lib/"share"/"kicad").exists(): lib = lib.parent
name = "Texas_X2SON-4_1x1mm_P0.65mm"
t = (lib/"share"/"kicad"/"footprints"/"Package_SON.pretty"/(name+".kicad_mod")).read_text(encoding="utf8")
i = t.index('(pad "5"'); j = t.index("(solder_mask_margin", i); k = t.index(")", j)
assert "(size 0.58 0.58)" in t[i:j]
t = t[:i]+t[i:j].replace("(size 0.58 0.58)", "(size 0.56 0.56)")+"(solder_mask_margin %.3f" % (float(t[j:k].split()[1])+0.01)+t[k:]
(pretty/"LP5907_X2SON.kicad_mod").write_text(t.replace(f'"{name}"', '"LP5907_X2SON"'), encoding="utf8")

s = m.Sheet("camera", "PulsePhone   /   Leopard LI-OV5640-MIPI-AF", [
    (20,29,"J1 mates with J3 through the camera spacer. Route CLK, D0 and D1 as direct 100 ohm differential pairs."),
    (119,40,"J2   /   On the underside. Seen from below with the tail up, pin 1 at upper right."),
    (205,29,"01    Switched supplies   /   250 mA each"),
    (205,130,"02    Active-low supervisors   /   CT open, 12 to 28 ms per stage"),
    (20,143,"03    Camera domain   /   1.8 V"),
    (20,210,"04    Test access   /   Leave EXT15 floating until Leopard confirms external core mode."),
    (20,245,"R8 and R9 normally open. Verify DVDD before CSI. Allow 20 ms after RESET_N before SCCB.   /   Shutdown control below")])
s.PWR = {}  # horizontal net labels throughout
s.plug({i:n for i,n in enumerate("CSI_CLK_P CSI_CLK_N GND GND CSI_0_N CSI_0_P GND GND CSI_1_N CSI_1_P GND GND - 3V3 GND BAT CAM_I2C_SDA CAM_I2C_SCL - CAM_GPIO".split(),1) if n!='-'})
def block(ref, name, mpn, footprint, x, y, left, right):
    """Pin entries are number, function, electrical type and net."""
    h = 2.54*max(len(left),len(right))
    body = f'(symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)'
    for k,val,dy in [("Reference",ref[0],h+5.08),("Value",name,h+2.54),("Footprint",footprint,0),("Description",mpn,0)]:
        style = m.EFF % (" (justify left)" if dy else " (hide yes)")
        body += f'\n(property "{k}" "{val}" (at -10.16 {dy:.2f} 0) {style})'
    body += f'(symbol "{name}_0_1" (rectangle (start -10.16 {h}) (end 10.16 -{h}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "{name}_1_1"'
    nets = {}
    for side, entries in [(-1,left),(1,right)]:
        for i, (n,label,kind,net) in enumerate(entries):
            nets[str(n)] = net
            body += f'\n(pin {kind} line (at {side*12.7} {h-2.54-i*5.08:.2f} {0 if side<0 else 180}) (length 2.54) (name "{label}" {m.EFF%""}) (number "{n}" {m.EFF%""}))'
    s.libs["PulseModules:"+name] = body+"))"
    s.part("PulseModules",name,ref,mpn,x,y,nets,fp=footprint,extra={"MPN":mpn},
           rp=(x-10,y-h-6),vp=(x-10,y-h-3))

names = "STROBE AGND SDA AVDD SCL RESET# NC PWDN NC DVDD DOVDD MDP1 XCLK MDN1 DGND MCP NC MCN NC MDP0 NC MDN0 AF-VCC AF-AGND".split()
nets = "- GND SDA AVDD SCL RESET_N - PWDN - DVDD DOVDD CSI_1_P XCLK CSI_1_N GND CSI_CLK_P - CSI_CLK_N - CSI_0_P - CSI_0_N AF_VCC GND".split()
contacts = [(i,a,"passive",None if b=="-" else b) for i,(a,b) in enumerate(zip(names,nets),1)]
block("J2","Leopard_P4","AXK724147G","PulseModules:"+socket,149.86,88.9,contacts[:12],contacts[12:][::-1])
g,d,v = "GND","DOVDD","3V3"
pi,po,inp,out,od,io = "power_in","power_out","input","output","open_collector","bidirectional"
nc = lambda n:(n,"NC","no_connect",None)
for i,(a,en,b) in enumerate([(v,"IO_EN",d),(v,"LDO_EN","AVDD"),("BAT","LDO_EN","AF_RAW")],1):
    part = "LP5907SNX-"+("1.8" if i==1 else "2.8")+"/NOPB"
    block("U"+str(i),"LP5907_"+str(i),part,"Camera:LP5907_X2SON",238.76,19.05+i*30.48,
          [(4,"IN",pi,a),(3,"EN",inp,en),(2,g,pi,g)],[(1,"OUT",po,b),(5,"PAD",pi,g)])
for i,(supply,sense,mr,q) in enumerate([(v,d,"CAM_GPIO","ANA_EN"),(d,"AV_SNS","ANA_EN","RUN"),(d,d,"RUN","RESET_N")],4):
    variant = "G01" if i==5 else "G18"
    block("U"+str(i),"TPS3808"+variant,"TPS3808"+variant+"DRVR","Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",238.76,152.4+(i-4)*33.02,
          [(1,"VDD",pi,supply),(2,"SENSE",inp,sense),(4,"MR#",inp,mr),(7,"PAD",pi,g)],
          [(6,"RESET#",od,q),(3,"CT","passive",None),(5,g,pi,g)])
drl = "Package_TO_SOT_SMD:Texas_R-PDSO-N5_DRL-5"
block("U7","LVC1G14","SN74LVC1G14DRLR",drl,365.76,185.42,
      [(2,"A",inp,"RUN"),(3,g,pi,g)],[(5,"VCC",pi,d),(4,"Y",out,"PWDN"),nc(1)])
block("U8","TCA9406","TCA9406DCUR","Package_SO:VSSOP-8_2.3x2mm_P0.5mm",63.5,170.18,
      [(7,"VCCB",pi,v),(1,"SDA_B",io,"CAM_I2C_SDA"),(8,"SCL_B",io,"CAM_I2C_SCL"),(2,g,pi,g)],
      [(3,"VCCA",pi,d),(4,"SDA_A",io,"SDA"),(5,"SCL_A",io,"SCL"),(6,"OE",inp,"RESET_N")])
block("Y1","SiT8008B","SIT8008BI-11-18N-24.000000","Oscillator:Oscillator_SMD_SiT_PQFN-4Pin_2.5x2.0mm",139.7,170.18,
      [(4,"VDD",pi,d),nc(1)],[(3,"OUT",out,"XO"),(2,g,pi,g)])
for ref,x,a,b,rail in [("U9",43.18,"IO_RC","IO_EN",v),("U10",139.7,"ANA_EN","CLK_EN",d)]:
    block(ref,"LVC1G17","SN74LVC1G17DRLR",drl,x,269.24,
          [(2,"A",inp,a),(3,g,pi,g)],[(5,"VCC",pi,rail),(4,"Y",out,b),nc(1)])
block("U11","LVC1G08","SN74LVC1G08DRLR",drl,236.22,269.24,
      [(1,"A",inp,"XO"),(2,"B",inp,"CLK_EN"),(3,g,pi,g)],
      [(5,"VCC",pi,d),(4,"Y",out,"CLK_OUT")])
for i,net in enumerate([g,v,"BAT"]):
    s.flag(net,43.18+20.32*i,129.54)

for i,(x,y,a,b,val,code) in enumerate([
    (353,50,"CAM_GPIO",g,"4k7","4K7"),(283,152,d,"ANA_EN","10k","10K"),
    (283,185,d,"RUN","10k","10K"),(283,218,d,"RESET_N","10k","10K"),
    (332,152,"AVDD","AV_SNS","52k3","52K3"),(360,152,"AV_SNS",g,"10k","10K"),
    (183,170,"CLK_OUT","XCLK","33","33R"),(353,110,"AF_RAW","AF_VCC","0 DNP","0R"),
    (382,110,"EXT15","DVDD","0 DNP","0R"),(78,269,"CAM_GPIO","IO_RC","10k","10K"),
    (174,269,"CLK_EN","LDO_EN","4k7","4K7")],1):
    mpn = "RC0201"+("J" if i in (8,9) else "F")+"R-07"+code+"L"
    m.R(s,"R"+str(i),val,round(x/1.27)*1.27,round(y/1.27)*1.27,a,b,"0201_0603",MPN=mpn,Power="1/20W")
    if i in (8,9):
        j = next(j for j,t in enumerate(s.items) if f'"Reference" "R{i}"' in t)
        s.items[j]=s.items[j].replace("(dnp no)","(dnp yes)")
caps = [(x,49.53+i*30.48,n) for i,pair in enumerate([(v,d),(v,"AVDD"),("BAT","AF_RAW")]) for x,n in zip([285.75,316.23],pair)]
caps += [(382.27,49.53,"DVDD"),(382.27,80.01,"AVDD"),(353.06,80.01,d),
         (308.61,152.4,v),(308.61,185.42,d),(308.61,218.44,d),(397.51,185.42,d),
         (43.18,195.58,v),(73.66,195.58,d),(139.7,195.58,d)]
caps += [(100.33,269.24,"IO_RC"),(194.31,269.24,"LDO_EN"),(283.21,269.24,d),
         (336.55,218.44,v),(381,218.44,d)]
for i,(x,y,a) in enumerate(caps,1):
    if i<=6 or i==17:
        m.C(s,"C"+str(i),"2.2uF",x,y,a,g,"0603_1608",MPN="GRM188R71A225KE15D",Voltage="10V X7R")
    else:
        m.C(s,"C"+str(i),"100nF",x,y,a,g,"0201_0603",MPN="GRM033R61A104KE15D",Voltage="10V X5R")
for i,net in enumerate("3V3 BAT DOVDD AVDD DVDD EXT15 AF_RAW AF_VCC RESET_N PWDN XCLK SDA SCL GND".split()):
    if i in (6,10,11,12): continue                  # AF_RAW is probed on C6
    x = 27.94+i*19.05
    s.part("Connector","TestPoint","TP"+str(i+1),net,x,234.95,{"1":net},fp="Camera:Probe",bom=False,rp=(x-3,226),hide=True)
s.save()
table = folder/"fp-lib-table"
table.write_text(table.read_text().rstrip()[:-1]+'  (lib (name "Camera")(type "KiCad")(uri "${KIPRJMOD}/Camera.pretty")(options "")(descr ""))\n)\n')
sch = folder/"camera.kicad_sch"
sch.write_text(sch.read_text(encoding="utf8").replace('(paper "A4")','(paper "A3")'),encoding="utf8")
groups = {}
for item in s.items:
    fields = dict(m.re.findall(r'\(property "([^"]+)" "([^"]*)"',item))
    if "MPN" in fields:
        key = tuple(fields.get(k,"") for k in ("Value","MPN","Footprint","Voltage","Power"))
        groups.setdefault(key,[]).append(fields["Reference"])
with (folder/"camera-parts.csv").open("w",newline="") as stream:
    writer = csv.writer(stream,quoting=csv.QUOTE_ALL)
    writer.writerow(["Ref","Qty","Value","Part number","Footprint","Rating","Power"])
    for key,refs in groups.items():
        writer.writerow([",".join(refs),len(refs),*key])
