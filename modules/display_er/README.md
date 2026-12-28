# Display boards for the EastRising ER-TFT050-10 with touch

Two boards and one flat cable:

| Board | Where | Size | What it does |
|---|---|---|---|
| `display_er/` | behind the screen, in the tray | 52.4 x 36 mm, 1.0 mm, 4 layers | panel supply, backlight, reset and touch levels, both screen tails |
| `display_plug/` | on J4, under the back cover | 29.0 x 12.1 mm, 1.0 mm, 4 layers | joins J4 to the flat cable |

A single board does not work: J4 is on the side facing the back, and a board large enough for the circuit would cover the Wi-Fi card, the infrared port, the USB socket and the audio module.

Nothing has been built. KiCad's electrical and layout checks are clean, and `modules/tools/check_display.py` follows every signal by position from J4 to the screen's own pin numbers.

## Flat cable

30 ways, 0.5 mm pitch, 0.3 mm thick ends, about 51 mm long. Contacts on the same side or on opposite sides both work, because every connector here (Hirose FH34SRJ) has contacts on both faces. It leaves both boards downward and turns round the bottom edge of the main board, beside the USB socket, so contact n meets contact n. The length is calculated from the case model: about 49 mm is needed.

## How the screen's tails fold

Seen from the back. Both tails fold up behind the screen, pass between the screen and the driver board, turn round the top edge of the driver board and come down into J2 and J3, which open upward. Pin 1 of both tails stays on the right, so pad n of J2 is screen pin 31-n, and pad n of J3 is touch pin 7-n. The schematic has this built in.

Slack is calculated as about 2 mm on the display tail and 1.5 mm on the touch tail. **Try the fold with a real screen before ordering this board.** Moving J2 or J3 is easy, but only before it is made.

## Settled from the makers' documents

- **Power order:** the screen has only VDD and IODD, which is the ILI9881C's power mode 3. Its data sheet, page 282, lets the two rise in either order, each in 200 us or more. U1 feeds both and takes about 300 us (TPS7A20 data sheet, figure 5-79). Reset must stay low for 5 ms after that, and the first command waits 10 ms after reset (120 ms before sleep out, page 307).
- **Contact sides:** screen data sheet, page 7. The display tail has its contacts on the back and its stiffener on the front. The touch tail is the other way round.
- **Touch controller:** the seller's page names a GT911, which uses 0x5D or 0x14. The bus already has 0x36, 0x38 and 0x3E.

## Still to measure on real parts

- LCD and touch current together, including the start. J4 pin 26 may carry 300 mA.
- The touch bus edges and low levels with the real tail.
- The FH34SRJ-6S footprint follows the same table as the checked 10 and 30 way ones. Compare it with Hirose's drawing before ordering.

## Layout

Coordinates are the main board's page coordinates. Driver board outline: (110.8, 118.5) (163.2, 118.5) (163.2, 154.5) (112.2, 154.5) (112.2, 145) (110.8, 145). Tallest part: 1.8 mm (L1). Nothing on the underside.

Five picture-signal pairs, 0.205 mm wide with a 0.2 mm gap, 100 ohm on PCBWay's 1.0 mm 4-layer board, with ground on both inner layers. Over both boards they are 34 to 43 mm long, and the two halves of a pair differ by 2.7 mm at most (about 18 ps).

Rebuild with `make_display.py`, then `layout_display.py` and `check_display.py` in `modules/tools/`.

## Parts and design checks

- J1 on the plug board: Hirose DF40C-34DP-0.4V(51). Pins: MBI-LITE.md, J4. Each contact carries at most 0.3 A.
- Flat cable and screen connectors: Hirose FH34SRJ-30S-0.5SH(50) and FH34SRJ-6S-0.5SH(50).
- U1 [TI TPS7A2030PDBVR](https://www.ti.com/lit/ds/symlink/tps7a20.pdf), 300 mA DBV. Nominal 3.0 V ±1.5% gives 2.955–3.045 V under specified conditions. This meets the stricter p. 8 VDD range of 2.8–3.3 V, p. 9 IOVDD range of 1.8–3.3 V and touch 2.8–3.3 V. C1/C2 bypass IN/OUT. R1/R2 are [Yageo 0 Ω links](https://yageogroup.com/component-documentation/download/specsheet/RC0603JR-070RL).
- U2 [TI SN74LVC1G34DBVR](https://www.ti.com/lit/ds/symlink/sn74lvc1g34.pdf) buffers RST without inversion at LCD_IO. J4 has a 100 kΩ pull-down. U3 [TI TXS0104EPWR](https://www.ti.com/lit/ds/symlink/txs0104e.pdf) uses 3.0 V A with OE tied to A supply and 3.3 V B. J4 supplies 4.7 kΩ I2C pull-ups in addition to internal U3 pulls. Provisional startup holds resets low and PWM off until supplies settle, then initializes the display before lighting it.
- U4 [TI TPS61160DRVR](https://www.ti.com/lit/ds/symlink/tps61160.pdf) uses 20 kHz PWM. Keep CTRL low for at least 2.5 ms for shutdown. Avoid long low pulses during the first millisecond to prevent EasyScale selection. Ground exposed pad 7 without via-in-pad. SW open-LED detection trips at 25–27 V. [D1 onsemi MBR0540T1G](https://www.onsemi.com/pdf/datasheet/mbr0540t1-d.pdf) is 40 V, 0.5 A, cathode to LEDA. [L1 Coilcraft LPS4018-223MRC](https://www.coilcraft.com/getmedia/31b05c96-4c4c-4498-8dbb-fe092de76bad/lps4018.pdf) is 22 µH ±20%.
- EastRising p. 9 specifies two parallel strings of six LEDs, 18 V typical and 19.2 V maximum, 30 mA typical and 40 mA maximum total. [R3 Yageo 6.65 Ω ±1%](https://yageogroup.com/component-documentation/download/specsheet/RC0603FR-076R65L) gives 200 mV / 6.65 Ω = 30.1 mA, and 204 mV / 6.58 Ω = 31.0 mA at the high tolerance corner. LEDK connects only to FB and R3. At 19.2 V plus 0.204 V, 31 mA and an assumed 80% efficiency, the input is about 150 mA at 5 V. Check transient sharing across all three contacts.
- Murata X7R [GRM series](https://ds.murata.com/simsurfing/mlcc.html) per maker component tables. C1/C2/C8/C9 are 4.7 µF 10 V, C3–C7 are 100 nF 16 V, C10 is 220 nF 16 V compensation and C11 is 1 µF 50 V boost output. Exact codes are in the CSV.
