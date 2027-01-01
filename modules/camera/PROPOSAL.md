# Choosing the camera

These notes were written before the board was laid out. The pick is the Leopard LI-OV5640-MIPI-AF. The fold described below is dropped: Leopard says 1.3 mm is too tight, so the cable now stays flat (see [README](README.md)). [Leopard Rev 2.2](https://leopardimaging.com/wp-content/uploads/2024/10/LI-OV5640-MIPI-AF_SPEC.pdf) p. 5 gives the pinout. Page 6 marks V2.2 and AXK824145 on the lens face. Verify suffix WG before using [Panasonic AXK724147G](https://industry.panasonic.com/global/en/products/control/connector/base-fpc/number/axk724147g), P4, 0.4 mm pitch, 1.5 mm mated.

## Two-lane CSI-2 to J3

| Flex | Destination | Flex | Destination |
|---|---|---|---|
| 1 STROBE | open | 13 XCLK | local oscillator |
| 2 AGND | GND | 14 MDN1 | J3.9 D1− |
| 3 SDA | translator ↔ J3.17 | 15 DGND | GND |
| 4 AVDD | 2.8 V | 16 MCP | J3.1 CLK+ |
| 5 SCL | translator ↔ J3.18 | 17 NC | open |
| 6 RESET# | sequencer | 18 MCN | J3.2 CLK− |
| 7 NC | open | 19 NC | open |
| 8 PWDN | sequencer | 20 MDP0 | J3.6 D0+ |
| 9 NC | open | 21 NC | open |
| 10 DVDD | decouple* | 22 MDN0 | J3.5 D0− |
| 11 DOVDD | 1.8 V | 23 AF-VCC | switched 2.8 V |
| 12 MDP1 | J3.10 D1+ | 24 AF-AGND | GND |

Don't swap P and N on CLK, D0 or D1. Keep 100 Ω differential. Common plane to J3.3/4/7/8/11/12/15. J3.14 supplies 3.3 V, J3.20 enables sequencing. Leave 13 (5 V), 16 (MBI 3.8 V, PCB +3.7VBAT), 19 and 21–34 unused. Checked all 34 against MBI-LITE §J3 with `check_connector.board_map("J3")` on the routed PCB.

Address. Page 6 gives 0x6C, presumably the write byte for 7-bit 0x36. The gauge is on another bus. Dedicated CAM_I2C (I2C4, A1.17 SCL/A1.19 SDA, R22/R23 4.7 kΩ to 3.3 V) needs bidirectional translation to 1.8 V with local pull-ups. Before binding, read ID 0x5640 at registers 0x300A/B after cold reset at 0x36 and 0x3C. Set device-tree reg and unit address to the responding address. [Linux ov5640.c](https://github.com/torvalds/linux/blob/master/drivers/media/i2c/ov5640.c) assumes 0x3C in ov5640_init_slave_id. For native 0x36 patch that routine to skip reassignment after verifying identity, including on resume.

Power. [OmniVision OV5640](https://file.hstatic.net/1000180878/file/ov5640_csp3_ds_2.01_ruisipusheng.pdf) §2.7.1 and table 8-3 favour internal 1.5 V at 1.8 V I/O (Leopard p. 4). *Decouple pin 10 only. Leave the external 1.5 V link (0 Ω) empty unless Leopard confirms external mode and EVDD wiring. Verify core voltage before streaming.

Use sequenced LDOs. Hold RESET# low and PWDN high. Stabilize DOVDD then AVDD, start local 24 MHz 1.8 V XCLK, wait ≥5 ms after AVDD, lower PWDN, wait ≥1 ms, release reset, wait ≥20 ms before access.

Focus. Driver IC NC and OV pp. 35–36 suggest the sensor sinks coil current from AF-VCC. Confirm wiring and resting focus. No autofocus in mainline (driver above exposes no focus control). MIPI I/O including core 140 + analog 42 + motor 100 = 282 mA, leaving 18 mA for clock, controls, losses and surges on J3.14. Keep AF off until measured peaks stay below 300 mA.

## Fit in the existing case

Millimetres from the [case outline](../../.scratch/ref/case-modules-README.md), J3 (137.80,31.29), lens (157.26,41.25). Heights above main PCB include the 1.5 gap and 1.0 carrier.

| Leopard datum | Height | On carrier | Recessed at 1.65 |
|---|---:|---:|---:|
| p. 6 normal | 4.88 ±0.20 | 7.38 ±0.20 | 6.53 ±0.20 |
| Macro | 5.08 ±0.20 | 7.58 ±0.20 | 6.73 ±0.20 |
| Body | 4.98 ±0.20 | 7.48 ±0.20 | 6.63 ±0.20 |
| p. 4 design allowance | 5.50 | 8.00 | 7.15 |

Cut a centred 9.2 square through the carrier for the 8.5 square head. Use relieved corners and an insulated independent seat including adhesive at 1.65 maximum. Open the plate within the 12 × 11 window. Flush limit 7.30 leaves 0.15 for excess over p. 4, whose tolerance is unspecified.

Frozen PCB. No footprint centres within 6 mm on either face. Nearest 3.3V1 at (164.5,41) is a bare Ø2.5 pad, edge 5.99 from lens, outside cutout. GND1 at (164.5,36) also clears. Neither adds component height.

Fold trial. A flat header faces away from the top socket. On p. 6 the hatched bend strip spans roughly 4.8–20.5 from lens (scaled). Try a 180° return centred at developed distance 18.25, neutral radius 1.35. Arc runs 16.13–20.37, reaches 17.48 outward and puts socket centre at 2 × 18.25 − 28 = 8.50. The 10-wide reinforced end occupies 4.50–15.50 along the axis, clearing the nominal head by 0.25.

| Tail | Edge distance | Socket centre | Conflict |
|---|---:|---|---|
| Right | 5.71 | 165.76,41.25 | Off board, second boss |
| Down | 5.73 | 157.26,49.75 | Off board |
| Up | 13.48 | 157.26,32.75 | Fold overruns 4.00 |
| Left | 20.79 | 148.76,41.25 | Boss centre only 0.50 away |

Left spans y 36.25–46.25 inside the notch-side boundary x ≥136.47. Move the Ø5 fixing at (148.26,41.25) outside the tail, e.g. shift ≥8 upward subject to plate support. Boss underside 3.4 conflicts with mated stack 4.0 plus 0.35 backing. Slot the carrier at the turn and pass outgoing flex underneath. A 2.70 rise targets flex near z 1.3 below the 1.5 underside. Check exit step, C16/C22/C26/C29 heights, slot support, bend radius and stiffener limits on a sample.

There is no checked backup camera. [Kailap KLT-H7MA-OV5647 V1.2](https://kailaptech.net/KLT/EN/PDF/KLT-H7MA-OV5647%20V1.2%205MP%20OmniVision%20OV5647%20MIPI%20Interface%20Auto%20Focus%20Camera%20Module.pdf) indexed drawing allows 4.97 + 0.20 = 5.17. Full pinout and single stock unverified. [Arducam B0180 IMX219](https://www.arducam.com/b0180-arducam-imx219-wide-angle-camera-module-drop-replacement-raspberry-pi-v2-nvidia-jetson-camera.html) lacks verified ≤5.0 height and bare-flex pinout.

| Owner choice | One unit | Picture | Lens protrusion | Case work |
|---|---|---|---|---|
| Leopard | [US$60](https://www.digikey.com/en/products/detail/leopard-imaging-inc/LI-OV5640-MIPI-AF/21324183) | 5 MP, AF hardware, no Linux AF | 0 recessed, 0.70 flat budget | Open plate, relocate screw, add seat |
| Fallback unavailable | — | — | — | — |
