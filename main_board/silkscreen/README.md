# Main board silkscreen

`silkscreen.py` adds the text and graphics to a main board file. It changes only silkscreen, so it can be run again whenever the board changes:

```
"C:/Program Files/KiCad/10.0/bin/python.exe" silkscreen.py IN.kicad_pcb OUT.kicad_pcb
```

- What is printed and where is in `design.py`. `preview.png` shows both sides.
- The script stops nothing by itself: read the `PROBLEM` and `note` lines it prints, then run KiCad's rule check.
- Text is at least 0.8 mm high with 0.15 mm lines, [PCBWay's published minimum](https://www.pcbway.com/capabilities.html).
- Dashed outlines are the largest module shapes from `case/modules`. Update `MODULES` if those change.
- It needs the Bahnschrift font (part of Windows). The finished board file does not.

## Boot switch SW2

Lever up (towards pin 1) is SD card, lever down is eMMC.

- [Switch datasheet](https://www.ckswitches.com/media/1424/pcm.pdf): position 1 joins pins 1-2, position 2 joins pins 2-3, and the bridge moves with the lever.
- Board: pins 1-2 pull BOOT_CFG10 and BOOT_CFG12 high, pins 2-3 pull BOOT_CFG13 high.
- Variscite DART-MX8M-MINI datasheet 1.16, table 55: CFG10 and CFG12 high is the external source (SD), CFG13 high is internal (eMMC).

Not tested on a real switch. Check it with a multimeter on the first board.

## Finished board

The board in `../` already has this silkscreen. Copper, solder mask, paste, outline and drill files exported from it are the same as from the routed board. If the routing changes, run the script on the new board again.
