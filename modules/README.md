# PulsePhone plug-in modules

Nothing here has been built yet. Infrared and audio have order files. The display and camera boards are laid out. I want to test fold the display cable before making its order files. The camera cable stays flat, and its order files are not made yet.

| Folder | Plugs into | What it is |
|---|---|---|
| `ir_mod/` | J8 | Infrared remote control, and the template for other mods |
| `audio/` | J5 | One speaker and its amplifier, no microphone |
| `display_er/` and `display_plug/` | J4 | The EastRising ER-TFT050-10 touch screen: a driver board, a plug board and a flat cable |
| `camera_spacer/` and `camera/` | J3 | Leopard LI-OV5640-MIPI-AF camera: a small spacer board with the camera board on top |
| `display_adapter/` | J4 | Earlier version for Khadas's TS050 screen, schematic only, not used |

Each folder has the KiCad schematic, a PDF of it and a parts list (`*-parts.csv`).

## Pins used

All signals are 3.3V unless noted. Every pin not listed is left open. Pin n here meets pin n on the main board.

ir_mod (J8)

| Pin | Use |
|---|---|
| 1 | 3.3V supply for everything on the module |
| 2 | 5V, only to a spare pad |
| 5, 6 | Serial port, only to spare pads |
| 9, 10 | I2C data and clock, only to spare pads. Shared with the touch screen |
| 11 | Infrared send (PWM1 on GPIO1_IO01). High turns the LED on. 100k to ground |
| 13 | Infrared receive (GPIO1_IO05). Low while a signal arrives. 30k pull-up inside the receiver |
| 4, 7, 8, 12 | Ground |

audio (J5)

| Pin | Use |
|---|---|
| 3 | 3.8V supply for the amplifier |
| 8, 9 | Left and right sound, up to 2.1 Vrms, 270k input resistors |
| 11 | Amplifier on when high. 100k to ground on the main board |
| 4 to 7, 10, 12 | Ground |
| 13, 14 | Kept open for a microphone later |

display_adapter (J4)

| Pin | Use |
|---|---|
| 1, 2, 5, 6, 9, 10, 13, 14, 17, 18 | Picture signals, five 100 ohm pairs |
| 21, 22 | Touch I2C. The pull-ups are on the main board |
| 23, 31, 32 | 5V for the backlight |
| 24 | 3.3V |
| 27 | Backlight brightness |
| 28 | Screen reset |
| 29, 30 | Touch reset and touch interrupt |
| 3, 4, 7, 8, 11, 12, 15, 16, 19, 20, 25 | Ground |

## Footprints

`PulseModules.pretty` holds the footprints that KiCad does not include or has slightly different. Each one names its source drawing. Their sizes were measured in KiCad and match the drawings, but no real part has been placed on them.

- Vishay TSOP75338TT and VSMB2020X01
- Same Sky (CUI) CMS-15113-078L100 with wires. The spring version, CMS-15113-078S, is there too but not used: its pads would reach past the board edge
- Hirose FH34SRJ-30S and FH34SRJ-10S
- Diodes U-DFN3030-8 for the amplifier. KiCad's version has its pads 0.225 mm too far out for this part

## Ordering the infrared and audio boards

To order both together on one panel, use [ordering/ir_audio_panel](../ordering/ir_audio_panel/). The files below are for ordering each board alone.

The files are in `ir_mod/pcbway_order/` and `audio/pcbway_order/`: the board files (`*_gerbers.zip`), the parts list (`*_bom.csv`) and the part positions (`*_positions.csv`). Nothing has been ordered.

| PCBWay setting | ir_mod | audio |
|---|---|---|
| Size | 21.4 x 13.8 mm | 12.2 x 15.2 mm |
| Layers, copper | 2, 1 oz | 2, 1 oz |
| Thickness | 1.0 mm (not the usual 1.6) | 1.0 mm (not the usual 1.6) |
| Smallest track and gap | 6 mil | 6 mil |
| Smallest hole | 0.3 mm | 0.3 mm |
| Finish | Lead-free HASL is the cheap one. If PCBWay wants a flatter finish for the 0.4 mm plug, take immersion gold | same |
| Assembly | Both sides: J1 is underneath | Bottom side only |

The boards are small, so PCBWay may ask to make them as a panel. Let it add the panel and its edge rails.

Stock on 2026-12-27. LCSC and Newark were read live. Digi-Key and Mouser block automated checks, so those numbers come from search results and may be old.

| Part | Seen in stock |
|---|---|
| Plug DF40C-34DP-0.4V(51) | Mouser 5,512, Digi-Key 6,517 (search results) |
| TSOP75338TT | Newark 2,089, LCSC 35 |
| VSMB2020X01 | Digi-Key 36,965, Mouser 24,220 (search results) |
| DMG2302U-7 | LCSC C96613 |
| PAM8302AAYCR | Newark 2,174 |
| Speaker CMS-15113-078L100 | Digi-Key 1,127 (search result). Buy it separately |
| Resistors and capacitors | LCSC, at least 18,000 of each |

Check before ordering: print both boards at full size and lay the real infrared receiver on the paper. Vishay gives its pad sizes but not where they sit against the body, so the footprint assumes 0.5 mm outside the lead edge. Have someone qualified look at the boards too.

## Putting the audio board together

1. Lay the speaker on the side marked "speaker goes on this side", with its wires at the end marked "wires here".
2. Bring both wires round that edge, cut them short, and solder them underneath: red to +, black to -.
3. Keep the solder joints low. There is 1.5 mm to the main board.
4. The case needs a support pad and foam, see `case/modules/README.md`.

## How the boards fit the main board

Checked with `tools/check_mating.py` against the main board at commit 861f8ab.

- All 34 contacts of each plug land on the same number of J8 and J5, and every signal matches.
- The infrared board has no parts underneath. Fuses F1 to F3 reach under its edges. They are at most 0.85 mm high and the space is 1.5 mm.
- The audio board has all its parts underneath, clear of the main board's capacitors C2, C3 and C6. C4 is beside C13: their bodies do not overlap, and even stacked they would be about 1.45 mm. The amplifier sits over R4, about 1.25 mm together.
- Infrared: the middle of the LED is at (158.76, 127.5) and the receiver at (158.76, 133.9) in main board coordinates. The LED is 2.8 mm high and the receiver 3.2 mm, on a board whose top is at 2.5 mm. Both sit inside the plate's window, which must let infrared through.

## Old TS050 display adapter: what was left

Only the schematic and the two cable connector footprints exist. Before the layout:

- Measure the real TS050 screen and its cable. J2 and J3 must face the same way, with their openings in line and 13.64 mm between their centres. Seen with the openings at the bottom, J3 is on the left. This comes from Khadas's cable drawing (V11). A mirrored pair would put 5V on the picture signals.
- Outline: turned by 180 degrees, this module shorts 5V and 3.3V to ground, so the outline must prevent that. The largest one is in `case/modules/README.md`.
- Underneath: put nothing above C48 at (110.8, 142.75).
- Picture signals: five pairs at 100 ohm, each pair equal in length, over unbroken ground. `tools/layout_lib.py` can't route such pairs, so do them by hand in KiCad.

## Sources

- Khadas: [TS050 schematic](https://dl.khadas.com/products/add-ons/screens/ts050/schematics/ts050-sch-v13.pdf), [VIM3 schematic](https://dl.khadas.com/products/vim3/schematics/vim3-sch-v12.pdf), [cable schematic](https://dl.khadas.com/products/add-ons/screens/ts050/fpc/ts050-fpc-30p-gen1-sch-v11.pdf)
- Vishay: [TSOP75338](https://www.vishay.com/docs/82495/tsop753.pdf), [VSMB2020X01](https://www.vishay.com/docs/81930/vsmb2000.pdf)
- Hirose: FH34 catalog, June 2025, pages 6, 8 and 9
- CUI Devices: CMS-15113-078X data sheet, 08/05/2022, page 2
- Diodes: [PAM8302A](https://www.diodes.com/assets/Datasheets/PAM8302A.pdf)

## Tools

- `make_footprints.py` and `make_schematics.py` drew the footprints and schematics, `layout_ir_mod.py` and `layout_audio.py` the boards. Running them again overwrites the files, so don't use them after editing by hand.
- `check.sh <folder>` checks the schematics, `check_board.sh <folder> <module>` the boards, and `check_mating.py <main board>` the fit.
- `make_order_files.py <module>` makes the order files again. Run it after any change to a board.
