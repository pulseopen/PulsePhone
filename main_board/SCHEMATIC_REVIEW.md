# Main board schematic review, 27 December 2026

Design reviewed: `dev-som-imx8mm-swap` at `9db6a97` (DART-MX8M-MINI SoM). A1, A2 and A3 are the SoM's J1, J2 and J3.

**Status: schematic ready for layout, do not order yet.** The fixes below are in the schematic only. The PCB has not been changed, and the fabrication files from 2 October 2026 contain the shorts listed under "Layout".

## Fixed in the schematic

| Problem | Fix | New parts |
|---|---|---|
| SoM boot pins unconnected, so no SD or eMMC boot | Boot mode resistors, plus a switch that selects SD or eMMC | R15-R19 4.7k, SW2 |
| 5V boost U3 analog ground (pin 2) unconnected | Tied to GND | |
| LED D8 directly across 5V | Series resistor | R14 1k |
| DAC U2 pin 18 (1.8V output) shorted to GND | Own net with capacitors | C44, C45 |
| DAC permanently muted | R12 now pulls pin 17 up to 3.3V | |
| Capacitors wired in series at U4 and U3 | C33-C37 and C9-C11 each go from rail to GND | |
| 3.3V on before the SoM, and still on when the SoM is off | U1 enable now follows the SoM's own 3.3V (A1.27) | R20 100k |
| USB-C and M.2 shared one USB pair | M.2 now has the SoM's second USB port | |
| Display reset and camera GPIO went nowhere; no touch interrupt or backlight PWM | Wired to free SoM pins A3.36, A1.1, A2.60, A3.28 | R26 100k |
| No I2C pull-ups for camera and display | Added | R22-R25 4.7k |
| SD card detect had no pull-up | Pull-up to A1.90 | R21 10k |
| Missing local capacitors at SD, M.2, DAC and U3 | Added | C46-C58 |
| A2.12 analog ground unconnected | Tied to GND | |
| SoM without Ethernet PHY needs power on A1.31 | Link, not fitted by default. Fit only for a SoM without the EC option | R27 0R, C59 |
| M.2 Wi-Fi could not work: SDIO pins unpowered, Bluetooth crossed wrongly | Wi-Fi over PCIe with a 100 MHz clock, Bluetooth over USB. SDIO and UART removed | U6, FB1-FB5, C60-C65, R28-R34 |
| 3.3V regulator U1 overheated above about 0.27 A | Replaced by a TPS63021 switching regulator fed from the battery | U1, L4, C66-C71 (C1, C7 removed) |
| SoM ran at 5.0V, its operating maximum | Now fed from the 3.8V rail | |
| No battery protection | Cuts off at 2.8V, 4.28V and overcurrent (4.15 A or more) | U7, Q1, Q2, C72, R35-R38 |
| Module connector rows swapped against KiCad's standard part | J3, J4, J5 and J8 use the standard DF40C-34DS footprint | |
| Mod port J8 did not follow MBI-LITE.md | Pins 1-4 are 3.3V, 5V, battery rail, GND. Each supply has a 0.2 A resettable fuse | F3, R39, R40 33R |
| Few ground pins on J5 | GND added on 5, 6, 7 and 10 | |
| Footprint libraries pointed at another computer | Paths are relative to the project | |

The connector pinouts are in [MBI-LITE.md](../MBI-LITE.md).

U4 pins 1, 12 and 13 look unpowered but are correct. That is TI's Figure 7 circuit for the TPS63020.

## Changes since this review (checked 2026-12-27)

Checked on the routed board: exported netlist, pin by pin, plus part positions. Where this section differs from the rest of this file, this section is right.

| Change | Check |
|---|---|
| 5V converter U3 now runs from the battery (BAT_POS), with L2, R1, C8, C19, C20, C30 and C58 | Correct. It takes about 0.6 A off the 3.8V regulator at full load |
| U3 turns on from NVCC_3V3 through R5 and R42 (270k), so 5V should go off with the phone | Wiring correct. **R5 must be 100k. It was still 10k at this commit** |
| Battery gauge U8 (MAX17048G+T10) with C73 | Correct. Address 0x36, on the SoM's I2C2 (the nets are named I2C3) |
| J4 pins 29, 31, 32; J5 pins 11 to 14; J8 pins 9, 10 | Correct against the SoM's pin list. The microphone pins can be used as PDM clock and data |
| J9 is now TE 2199119-4 | All supply, PCIe, USB and control pins are on the right nets, and the card faces H5 |
| H5 spacer, Wurth 9774015243R, grounded | 28.25 mm from the socket's locating holes, which matches the M.2 specification for a 30 mm card |

- **U3 placement is good.** The output capacitors C9 and C11 are about 2 mm from the output, C10 3 mm, C58 1.5 mm from the input and L2 3 mm from the switch pin. The feedback pin joins the output right at the chip.
- **3.8V capacitors near the SoM:** C22, C24, C26, C29 and C32 are within 12 mm of its supply pins. At an assumed 60% loss from DC voltage they still give about 44 uF, and the whole rail about 127 uF. Estimated dip for a sudden 1 A step is about 0.16 V, against 0.3 V of room above the SoM's 3.5V minimum. Variscite's sheet gives no minimum capacitance.

**Still to fix before ordering** (found on 2026-12-27 in the V3 datasheet, checked against commit 26880a0):

- Add 4.7k from A2.1 (JTAG_TCK) to GND (p. 27 and 78).
- Connect A1 pins 52, 55, 58, 61, 64, 67 and 70 to GND (p. 25). They sit beside the PCIe pairs.

## Layout work for the routing step

First run "Update PCB from Schematic" in KiCad with "replace footprints" enabled, then place and route the 68 new parts.

1. **Short, 3.8V to GND:** the GND via at (115.47, 31.80) overlaps R5 pad 2. Move it.
2. **Short, 3.3V to a SoM output:** a 3.3V track ends on A1 pad 90. Remove it. That pin now carries only R21.
3. **Battery path:** battery to U4 is about 67 mm of 0.2 mm track, about 0.16 ohm. Use a pour or at least 2.5 mm. BT1, Q1 and Q2 sit together with wide copper, and the battery minus must not touch the GND pour.
4. **SoM supply:** move the SoM power pour and C14-C32 from +5V to +3.7VBAT.
5. **Regulators:** put L3 and L4 beside U4 and U1, and L2 beside U3. L3 is now 23 mm away on thin track.
6. **U3 power ground:** use a pour and several vias, and join pin 2 there.
7. **U4 and U1 thermal vias:** 0.2 mm drill in a 0.3 mm pad leaves a 0.05 mm ring. Check this with the fab. U6 needs four vias under its centre pad.
8. **Differential pairs:** DSI, CSI and clocks 100 ohm, USB 90 ohm, PCIe data 85 ohm. DSI skew is 11-15 mm and CSI 4-9 mm today, so reroute them as coupled pairs.
9. **PCIe parts:** R28/R29 at A1. R30/R31 and C64/C65 at J9. Remove the old SDIO and UART tracks.
10. **Module connectors:** J3 and J4 tracks still land on the right pads. Reroute J5 pins 1-10, and J8 pins 1-4 and its grounds.
11. **New capacitors:** place them right at the pins they serve.
12. **Smaller items:** clearance errors near J9, floating shell pads on J7 and J9, two holes named H3, and the SoM standoffs SM1-SM4 not grounded.

## Choosing parts to buy

- **SoM:** request `DART-MX8MMQ_V3_1800C_2048R_16G_CT` from Variscite. The name follows their ordering pattern and is not confirmed. It must not have LD, which replaces the screen's DSI signals. On 2026-12-27 every module in their web shop had LD, and other configurations were offered from 25 units, so ask about a small order first.
- **R27 and C59:** fit both only if the module has no EC option. With EC, that pin is a 1.8V output and both must stay off (V3 datasheet p. 24 and 83).
- **Wi-Fi card:** M.2 Key E or A+E, size 2230, PCIe for Wi-Fi and USB for Bluetooth. SDIO cards such as the FriendlyElec AC200 do not work.
- **Modules:** plug DF40C-34DP-0.4V(51) with KiCad's stock footprint. The connector also fits turned by 180 degrees, so each module needs an outline or peg that prevents that. The present display module has the wrong connector half and pinout.
- **Optional for this revision:** SD card power switch, watchdog reset circuit, USB ESD protection, audio output filter, camera reset.
- **Battery connector:** the protection does not cover a battery plugged in backwards, and BT1 is a plain 2-pin header. Fit a keyed connector and check the pack's polarity, because sellers wire them both ways.

## Simulation checks after routing

| Check | Needs |
|---|---|
| Impedance | The fab's exact 4-layer stackup. The PCB file has 0.21 mm outer dielectric at 4.4, which is not confirmed by the fab |
| Voltage drop | Final copper and the currents below |
| Heat | Final copper, currents and regulator losses |

Currents to use. These are planning figures, not measurements:

| Rail | Current | Basis |
|---|---|---|
| Battery | 4.7 A worst case, 3 A continuous limit | Worst case: estimated full load at a 2.8V battery (4 W SoM, 2 W backlight, 1 A Wi-Fi card, loud audio, 90% efficient regulators). Limit: the DNK 465768 pack is rated 3 A continuous and its own protection can trip from 3 A |
| 3.8V, SoM | 0.7 A typical | Variscite's 2.57 W measurement. Peak is not published |
| 3.3V, M.2 | 2 A peak | M.2 specification limit for Key E |
| Charger | 0.92 A | R4 value |
| Mod port, each supply | 0.2 A | F1-F3 rating |
| Display, camera, audio modules | Open | Modules not designed yet |

## Not verified

- Any Wi-Fi card on this exact SoM. Variscite's own carrier board uses the same PCIe circuit.
- **Bench tests for battery protection:** recovery of a very empty battery (the board may use up the small trickle current), and whether a new battery needs the charger plugged in once before the board starts.
- F1-F3 can reach 3.5 ohm, so a module may see up to 0.7V less at 0.2 A.
- U6's pinout came from a 2012 copy of Abracon's datasheet. Microchip's DSC557-03 matches it.
- FB1 has no part number yet, and most other parts have no part number or rating, so the BOM cannot be ordered.
- SW2 (C&K PCM12SMTR): pin mapping came from search extracts of the datasheet, not the drawing. Check it, the land pattern and which slider position is SD before printing labels.
- SoM peak current, which Variscite does not publish.
- The Amphenol M.2 socket and Hirose SD socket drawings, which would not download.
