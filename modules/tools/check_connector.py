"""Check a DF40 module against MBI-LITE and the routed board using KiCad Python."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
CLI = Path(sys.executable).with_name("kicad-cli.exe")
PINS = range(1, 35)

# Power nets shared across schematics and the routed board.
ALIASES = {
    "+3.3V": "3V3",  # routed board regulator
    "+3V3": "3V3",   # module power symbol
    "+5V": "5V",     # boost supply symbol
    "+BATT": "BAT",
    "+3.7VBAT": "BAT",  # legacy name of regulated BAT (MBI-LITE)
    "Net-(J8-Pin_1)": "3V3",  # F1 opposite pad +3.3V
    "Net-(J8-Pin_2)": "5V",   # F3 opposite pad +5V
    "Net-(J8-Pin_3)": "BAT",  # F2 opposite pad +3.7VBAT
}

MODULE_ALIASES = {
    "ir_mod.kicad_sch": {
        "MOD_TX": "MOD_UART_TX",  # UART transmit test point
        "MOD_RX": "MOD_UART_RX",  # UART receive test point
        "I2C_SDA": "I2C3_SDA",   # shared bus data test point
        "I2C_SCL": "I2C3_SCL",   # shared bus clock test point
        "IR_TX": "GPIO1_IO01",   # PWM1 carrier through R2
        "IR_RX": "GPIO1_IO05",   # U1 receiver output
    },
    "display_adapter.kicad_sch": {
        "TP_SDA": "I2C3_SDA",  # J1.21 to touch J3.3, data
        "TP_SCL": "I2C3_SCL",  # J1.22 to touch J3.4, clock
        "LCD_RST": "RST",      # J1.28 to LCD J2.20, panel reset
        "TP_RST": "TOUCH_RST", # J1.29 to touch J3.7, reset
        "TP_INT": "TOUCH_INT", # J1.30 to touch J3.6, interrupt
    },
}


def insert(mapping, pin, value):
    if pin in mapping:
        raise ValueError(f"duplicate pin {pin}")
    mapping[pin] = value


def table_map(ref):
    doc = (ROOT / "MBI-LITE.md").read_text(encoding="utf-8")
    section = doc.partition(f"### {ref}:")[2].split("\n#", 1)[0]
    pins = {}
    for number, signal in re.findall(r"(?m)^\| *(\d+) *\| *([^|\n]+)\|", section):
        insert(pins, int(number), signal.strip())
    if not pins:
        raise ValueError(f"no pin table for {ref}")
    return pins


def net_value(name, ref, pin, isolated):
    # None means a present, open contact. Missing contacts have no map entry.
    if not name or (isolated and re.fullmatch(
            rf"unconnected-\({re.escape(ref)}-.*Pad{pin}\)", name)):
        return None
    return name


def board_map(ref):
    import pcbnew
    from collections import Counter
    board = pcbnew.LoadBoard(str(ROOT / "main_board/pulsephone_main_board.kicad_pcb"))
    connector = board.FindFootprintByReference(ref)
    if not connector:
        raise ValueError(f"no routed footprint for {ref}")
    counts = Counter(p.GetNetCode() for p in board.GetPads())
    pins = {}
    for pad in connector.Pads():
        number = pad.GetNumber()
        if number.isdigit():
            insert(pins, int(number), net_value(pad.GetNetname(), ref, number,
                                                counts[pad.GetNetCode()] == 1))
    return pins


def module_map(schematic, ref=None):
    scratch = ROOT / ".scratch" / "connector"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=scratch, suffix=".xml", delete=False) as tmp:
        path = Path(tmp.name)
    try:
        run = subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml",
                              "-o", path, schematic], capture_output=True, timeout=45)
        if run.returncode:
            raise ValueError((run.stderr + run.stdout).decode(errors="replace")
                             or "KiCad netlist export failed")
        root = ET.parse(path)
    finally:
        path.unlink(missing_ok=True)

    refs = [c.attrib["ref"] for c in root.findall("components/comp")
            if "DF40C-34DP" in c.findtext("footprint", "")]
    if ref is not None:
        refs = [r for r in refs if r == ref]
    if len(refs) != 1:
        raise ValueError(f"expected one DF40C-34DP connector, found {refs}. Check --ref.")
    ref = refs[0]
    pins = {}
    for net in root.findall("nets/net"):
        nodes = net.findall("node")
        for node in nodes:
            if node.get("ref") == ref and node.attrib["pin"].isdigit():
                pin = int(node.attrib["pin"])
                insert(pins, pin, net_value(net.attrib["name"], ref, pin, len(nodes) == 1))
    return pins


def compare(table, board, module, ref, filename):
    aliases = MODULE_ALIASES.get(filename, {})
    nets = {pin: name.removeprefix("/") if name is not None else None
            for pin, name in module.items()}
    has_ground = any(nets.get(pin) == "GND" for pin in PINS if table.get(pin) == "GND")
    results = {}
    for pin in PINS:
        missing = [source for source, mapping in
                   (("table", table), ("main", board), ("module", module))
                   if pin not in mapping]
        if missing:
            results[pin] = "ERROR missing " + ", ".join(missing)
            continue
        expected = None if table[pin] == "NC" else table[pin]
        main = ALIASES.get(board[pin], board[pin])
        name = nets[pin]
        mod = aliases.get(name, ALIASES.get(name, name))
        if expected is None and name and re.fullmatch(r"NC\d+", name):
            mod = None                            # free contact that the camera spacer only passes on
        if expected == main == "GND" and mod is None:
            warn = ref in ("J5", "J8") and has_ground
            results[pin] = "WARNING open GND" if warn else "ERROR open GND"
            continue
        unused = mod is None and expected not in (None, "GND")
        errors = []
        if main != expected:
            errors.append("main/table")
        if not unused:
            if mod != expected:
                errors.append("module/table")
            if mod != main:
                errors.append("module/main")
        results[pin] = "ERROR " + ", ".join(errors) if errors else ("unused" if unused else "OK")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic", type=Path)
    parser.add_argument("--main", required=True, choices=["J3", "J4", "J5", "J8"])
    parser.add_argument("--ref")
    args = parser.parse_args()
    try:
        table = table_map(args.main)
        board = board_map(args.main)
        module = module_map(args.schematic, args.ref)
    except (ImportError, OSError, RuntimeError, ValueError, KeyError,
            ET.ParseError, subprocess.TimeoutExpired) as exc:
        print(f"Cannot check connector: {exc}", file=sys.stderr)
        return 2

    results = compare(table, board, module, args.main, args.schematic.name)
    print("Pin Table           Main                Module              Result")
    for pin, result in results.items():
        signal, host, plug = [m.get(pin, "MISSING") or "open" for m in (table, board, module)]
        print(f"{pin:3} {signal:15} {host:19} {plug:19} {result}")
    errors = sum(r.startswith("ERROR") for r in results.values())
    unused = list(results.values()).count("unused")
    warnings = sum(r.startswith("WARNING") for r in results.values())
    ok = list(results.values()).count("OK")
    print(f"Total {len(results)} pins, {ok} OK, {unused} unused, "
          f"{warnings} warnings, {errors} errors")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
