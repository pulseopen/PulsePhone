"""Check the exported KiCad netlist against Leopard Rev 2.2 pp. 5-6."""
import re
import subprocess
import xml.etree.ElementTree as ET
from check_connector import CLI, ROOT, insert, net_value

# Page 5 in pin order. RESET is active low. STROBE is unused.
signals = """STROBE AGND SDA AVDD SCL RESET NC PWDN NC DVDD DOVDD MDP1
             XCLK MDN1 DGND MCP NC MCN NC MDP0 NC MDN0 AF-VCC AF-AGND""".split()
# Flex name -> J3 contact and MBI signal
pairs = {"MCP": (1,"CSI_CLK_P"), "MCN": (2,"CSI_CLK_N"),
         "MDP0": (6,"CSI_0_P"), "MDN0": (5,"CSI_0_N"),
         "MDP1": (10,"CSI_1_P"), "MDN1": (9,"CSI_1_N")}
local = {"NC":None, "STROBE":None, "RESET":"RESET_N", "AF-VCC":"AF_VCC",
         "DGND":"GND", "AGND":"GND", "AF-AGND":"GND"}
scratch = ROOT/".scratch"/"camera"
scratch.mkdir(parents=True,exist_ok=True)
xml = scratch/"camera.xml"
subprocess.run([CLI,"sch","export","netlist","--format","kicadxml","-o",xml,
                ROOT/"modules/camera/camera.kicad_sch"],check=True,timeout=45,
               stderr=subprocess.PIPE)
tree = ET.parse(xml)
errors = []
pads = {}
for net in tree.findall("nets/net"):
    nodes = net.findall("node")
    for node in nodes:
        ref, pin = node.get("ref"), node.get("pin")
        if ref in ("J1","J2") and pin.isdigit():
            value = net_value(net.get("name"),ref,int(pin),len(nodes)==1)
            insert(pads,(ref,int(pin)),(value and value.removeprefix("/"),len(nodes)))
for pin,signal in enumerate(signals,1):
    got,count = pads.get(("J2",pin),("missing",0))
    expected = local.get(signal,signal)
    if signal in pairs:
        dest,expected = pairs[signal]
        if count != 2 or pads.get(("J1",dest)) != (expected,2):
            errors.append(f"{signal} must run directly to J1.{dest}")
    if got != expected or (expected and count < 2):
        errors.append(f"J2.{pin} {signal} expected {expected}, got {got} ({count} nodes)")
name = "Panasonic_AXK724147G"
if tree.findtext("components/comp[@ref='J2']/footprint") != "PulseModules:"+name:
    errors.append("Wrong socket footprint")
pattern = (ROOT/"modules/PulseModules.pretty"/(name+".kicad_mod")).read_text()
lands = re.findall(r'\(pad "(\d+)" smd rect\s+\(at ([-.\d]+) ([-.\d]+)\)',pattern)
# Read the board from left to right with the tail at the top.
expected = [(n,round(-2.2+0.4*i,3),y) for y,row in
            [(-2.3,range(12,0,-1)),(2.3,range(13,25))] for i,n in enumerate(row)]
if sorted((int(n),float(x),float(y)) for n,x,y in lands) != sorted(expected):
    errors.append("Check P4 pad count, position and mirror")
if errors:
    raise SystemExit("\n".join(errors))
print("PASS: 24 Leopard pins, six direct CSI conductors, 24 mirrored lands")
