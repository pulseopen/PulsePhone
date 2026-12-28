# PulsePhone camera · LI-OV5640-MIPI-AF Rev 2.2

Laid out on 2026-12-28, plugs into J3. KiCad's electrical and layout checks are clean. Nothing has been built, and **there are no order files on purpose**: try the cable fold with a real camera first, see [PROPOSAL](PROPOSAL.md).

![Outer side](camera-top.png)
![Side facing the main board](camera-bottom.png)

### Layout

- 1.0 mm thick, 4 layers. All parts are on the outer side, only J1 is underneath. Smallest track and gap 0.127 mm, holes 0.3 mm in 0.6 mm pads.
- Inner layer 1 is solid ground. Inner layer 2 is ground under the pairs that run on the back, and carries supplies and slow signals elsewhere. Four layers because two pairs change sides and need ground under both; the price difference to 2 layers was not looked up.
- The three camera pairs are 0.205 mm wide with a 0.2 mm gap, the same as on the display boards. Between J1's pad rows they narrow to 0.17 mm. The calculation behind the width is not kept here: **order with "100 ohm differential" impedance control so that PCBWay confirms or corrects it.**
- Length CLK 21.16, D0 21.16, D1 21.56 mm. Both halves of each pair are equal, with one via each.
- To fit, U1 to U3 became LP5907 in X2SON, U4 to U6 TPS3808 in WSON, and the resistors and 100 nF capacitors 0201. These are hard to solder by hand, so let PCBWay assemble the board.
- U1 turns about 0.2 W into heat. At the data sheet's 216 °C/W that is roughly 45 °C above its surroundings on TI's test board. Measure it in the closed phone.

`tools/check_camera_layout.py` checks outline, lens hole, cable opening, heights, connector places, pair lengths and the ground under them. `tools/check_mating.py` puts J1 on the main board's J3: all 34 contacts meet the same number.

**Not checked:** the fold of the real cable, the real plug on J2, and the pinout of the small gates U7 and U9 to U11 against their data sheets.

`layout_camera.py` rebuilds the board from `place_camera.txt` and the saved tracks in `camera_routes.txt`. One track in there was corrected by hand, so deleting that file means routing again.

### Socket and CSI

[Leopard](https://leopardimaging.com/wp-content/uploads/2024/10/LI-OV5640-MIPI-AF_SPEC.pdf) p. 5 defines the nets. Page 6 labels the header AXK824145. [Panasonic](https://industry.panasonic.com/global/en/products/control/connector/base-fpc/number/axk724147g) pairs **AXK824145WG** with **AXK724147G**, 1.5 mm, without hold-down terminals. [P4 socket pattern](https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electric%20Works%20PDFs/AXK7%2C8_P4_Series_DS.pdf#page=9) uses 0.40 pitch, 0.23 wide lands, length (5.70 − 3.50)/2 = 1.10, centres at y = ±2.30 mm.

1. Look into the plug, flex leaving upwards. Across the top read 1…12 and across the bottom 24…13.
2. Keep the tail up and flip the plug face down about the vertical axis. Left and right exchange places. Top and bottom stay put.
3. Viewed from above J2, read **12…1** above and **13…24** below. Silk dot marks 1 at (+2.20, −2.30). Rotate the entire pattern with the tail. Confirm the actual header suffix, tail orientation and ground contacts 2/15/24 on a sample before power.

|100 Ω direct|J2 +|J1 +|J2 −|J1 −|
|---|---:|---:|---:|---:|
|CLK|16|1|18|2|
|D0|20|6|22|5|
|D1|12|10|14|9|

### Sequencing and limits

[OV5640](https://file.hstatic.net/1000180878/file/ov5640_csp3_ds_2.01_ruisipusheng.pdf) pp. 2-10–2-11, internal core. CAM_GPIO high charges R10/C17 through U9's input network. R1 holds boot low even with U4's 70 kΩ minimum MR pull-up (≤0.21 V at 3.3 V). U1 starts DOVDD. [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) pp. 3–7 gives **12–28 ms** per open-CT stage over temperature. All three open drains pull up to DOVDD.

|Event|Earliest timing and conditions|
|---|---|
|U4 enables clock path and starts AVDD/AF ramp|≥12 ms from DOVDD sense trip (1.67 V ±1.5%, up to 2.5% hysteresis). [SiT8008B](https://www.sitime.com/api/gated/SiT8008B-datasheet.pdf) pp. 1–3 starts within 5 ms of rated VDD. U11 passes 24 MHz through 33 Ω during analog startup.|
|U5 releases RUN, U7 lowers PWDN|≥12 ms from AVDD trip. 0.405 V ±2%, 52.3k/10k ±1%, ±25 nA and 0–3% hysteresis give 2.42–2.70 V rising bounds. With a board acceptance limit of 5 ms from trip to stable, **≥7 ms after stable**. Reject slower or nonmonotonic ramps.|
|U6 releases RESET_N|≥12 ms from RUN crossing MR high. Allow 2 µs for RUN rise and inversion, leaving **≥11.998 ms** from PWDN low at ≤50 pF (10.1k × 50 pF, 3τ plus [U7](https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf) p. 8).|
|SCCB access|Software waits ≥20 ms after RESET_N rises. Allow for the initial RC and all three maximum delays.|

**Off** — Stop streaming and idle I²C first. GPIO low asserts U4 MR, dropping CLK_EN and cascading reset through U5/U6. U11 forces XCLK low. R11/C18 delays analog disable (~0.47 ms RC), R10/C17 holds IO_EN longer (~22 ms RC). [Schmitt buffers](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) pp. 4–6 and [AND](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) p. 3 use local supplies. Scope reset, PWDN, clock, rail decay and rapid restart under load. Allow full discharge before retry. RC constants alone cannot guarantee shutdown order on loss of host power.

[TCA9406](https://www.ti.com/lit/ds/symlink/tca9406.pdf) pp. 1, 5–7 enables with RESET_N. Internal 10k each side gives 3.20k with host 4.7k, 10k local, ~1.21 mA total per low line. No powered drive off, Ioff specified up to 2 µA. Verify leakage, edges and ID 0x5640 at 0x36 or 0x3C.

### J3 budget and first power

- **14** · 140 mA IO/core + 42 analog (OV table 8-3) + 4.1 XO + 10 allowance for control, switching and losses = 196.1 mA. **16** · AF regulator idle by default, reserve 101 mA with R8 fitted (Leopard p. 6). **17/18** · ~0.70 mA each from host pulls. **20** · ~1.04 mA peak into R1/R10. **3/4/7/8/11/12/15** share return. **13, 19, 21–34** open. Scope inrush and return sharing against 300 mA/contact.
- [LP5907](https://www.ti.com/lit/ds/symlink/lp5907.pdf) pp. 3–6, 250 mA, 250 mV maximum dropout at full load. Nominal margins before dropout are 1.5/0.5/1.0 V. Verify effective 2.2 µF X7R input/output stays ≥1 µF with bias and total output <10 µF. The 150 µs startup limit is at 25 °C. Verify AVDD at 0.5 V headroom since ±2% is specified at ≥1 V.
- Confirm EVDD strapping and measure DVDD ~1.5 V before streaming. R9 leaves external injection disconnected. Leave R8 open for Linux, check resting focus. Confirm plate clearance, stiffener, bend radius, thermals and CSI integrity before release.
