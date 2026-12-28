# Routed main board

Open `pulsephone_main_board.kicad_pro` in this folder.

**Do not order it yet.** The simulations (impedance, power drop, heat) and the final label work come first.

## Rule check (KiCad)

- Nothing unconnected, no shorts, no crossing tracks, no clearance errors at 0.127 mm.
- The schematic and the board match. The remaining notes are pads that only exist on one side: "pin 35" on J3, J4, J5 and J8, the shield pads of J7 and J9, and the computer module's standoffs SM1 to SM4.
- Still listed, and accepted:
  - Copper close to the board edge at J1 (0.39 mm) and J7 (0.19 mm). These are the connectors' own pads and were there before.
  - The H5 spacer's own pad touches its own hole. That is how KiCad's footprint for the part is drawn.
  - Parts inside "no parts" areas: the computer module's own connectors and standoffs, and the Wi-Fi card's spacer.
  - Label (silkscreen) warnings, left for the label work.

## Ordering limits: PCBWay standard 4-layer, 1.6 mm

- Narrowest track 0.16 mm, smallest gap 0.127 mm (5 mil), smallest hole 0.3 mm. Only through vias, none filled.
- Layers: signals, ground, ground, signals. The file's layer settings use 0.18 mm outer insulation with DK 4.74.

| Pairs | Target | Width | Gap |
|---|---|---|---|
| Screen and camera (DSI, CSI), PCIe clocks | 100 ohm | 0.16 mm | 0.20 mm |
| USB, Wi-Fi card USB | 90 ohm | 0.215 mm | 0.20 mm |
| PCIe data | 85 ohm | 0.25 mm | 0.20 mm |

The two tracks of each pair match in length to within 0.15 mm, except CSI_0 (camera), which is 2.2 mm off. There was no room to correct it.

## Changes from the placement you approved

- **Wi-Fi socket J9** is now TE 2199119-4 at (114.75, 127.70). It holds the card 1.5 mm above the board. The old slot in the board is gone.
- **Wi-Fi screw H5** is a soldered 1.5 mm spacer, Wurth 9774015243R, at (144.50, 127.70).
- **Battery BT1** is two solder pads at (166.8, 71.5), marked BAT+ and BAT-. There is no protection against connecting it backwards.
- **Serial connector J2** is a small JST SH 5-pin at (103.75, 88.9).
- **5V converter U3** runs straight from the battery (BAT_POS), together with L2, R1, C8, C19, C20, C30 and C58. R5 now goes to NVCC_3V3, with new R42 (270k), so that 5V should turn off with the phone.
- **Battery gauge**: new U8 (MAX17048G+T10) at (159.7, 69.9) with C73.
- **New R41** (100k) keeps the audio amplifier off until software turns it on.
- **F1 to F3** are MF-PSMF020X-2. **L2** should be Wurth 74405042010.
- **U1, U4 and U5** heat holes were enlarged from 0.2 mm to 0.3 mm, to stay in the cheapest price class.
- **Moved:** C9, C10, C11, C16, C22, C24, C26, C27, C29, C32 to C37, C48, C50, C51, C64, C65, L2, L3, R30 to R34, R39.
- **Not moved:** J1, J3, J4, J5, J7, J8, SW1, SW2 and the computer module.
- All old tracks were replaced.

## Added module pins

| Connector | Pins |
|---|---|
| Display J4 | 29 touch reset, 31 and 32 extra 5V |
| Audio J5 | 11 amplifier enable, 12 ground, 13 microphone clock, 14 microphone data |
| Mod J8 | 9 I2C data, 10 I2C clock |

The I2C nets are named I2C3, but the pins belong to the chip's I2C2 controller. Software must use I2C2. `MBI-LITE.md` has the full pin list.

## Parts under the modules

The tallest parts under a module were the 22 uF 0805 capacitors C22, C26, C29, C32 (camera) and C48 (display). They are now Samsung CL21A226MOCLRNC, 0.95 mm maximum height according to the parts list thread. The limit is 1.5 mm.
The spot for the audio module's support pad, 3 x 6 mm at (157.7, 144.5), has no parts, pads or vias.

## Power drop simulation

A calculation on the real copper shapes, with 1 oz copper at 60 C. Nothing was measured. The loads are the estimated worst case: 4.7 A from a 2.8 V battery.

| Path | Load | Drop at the worst spot |
|---|---|---|
| Battery to the 3.8 V regulator U4 | 1.59 A | 18 mV |
| Battery to the 3.3 V regulator U1 | 1.31 A | 14 mV |
| Battery to the 5 V converter U3 | 1.79 A | 34 mV |
| 3.8 V to the computer module | 1.05 A | 10 mV |
| 5 V to the display, audio and mod connectors | 1.2 A in total | 100 mV, at F3 beside the mod connector |
| 3.3 V to the Wi-Fi socket | 2.0 A | 25 mV |
| USB to the charger | 1.0 A | 18 mV |
| Battery minus, copper only | 4.7 A | 4 mV before the protection transistors and 3 mV between them |
| Ground | all of the above | 5 mV |

- The 5 V tracks first dropped 0.2 V. Wider copper was added around them wherever there was room, which halved it.
- The protection transistors, the battery wires and the battery itself are not included.
- The ground group beside Q2 has 23 vias. The nearest one still carries 1.3 A, because the current takes the shortest way down. That is about 2 mW of heat in the via.
- At the battery's 3 A continuous limit, the battery path drops are about a third lower.
