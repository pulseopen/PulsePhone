# J3 camera search · both rounds · 2026-12-27

**Nothing passes yet.** Try measuring Odseven first. Keep the [$60 Leopard study](PROPOSAL.md) pending fit checks. Public single prices exclude shipping.

| Possible, measure first | Price and availability | Image and trade-off | Approx. assembly, mm | Move boss? |
|---|---|---|---|---|
| [Odseven Pi Zero](https://odseven.com/products/odseven-camera-for-raspberry-pi-zero) | $16.80, cart enabled, stock count unknown | OV5647, 5 MP RAW10, no AF specified | 60 × 11.5 × 4.5 | Yes |
| [Pi Hut ZeroCam 102310](https://thepihut.com/collections/zerocam/products/zerocam-camera-for-raspberry-pi-zero) | £15 in stock, US$20 cap unconfirmed | 5 MP, OV5647 and fixed focus unconfirmed | 60 × 11.4 × 5.1 | Yes |

## Electrical evidence for both

Both sellers specify direct Pi Zero connection. Use the [official 22-pin host numbering](https://www.raspberrypi.com/documentation/accessories/camera.html) against [J3](../../MBI-LITE.md#j3-camera-dedicated-pinout). Verify contact face and 1→1 versus 1→22 order on each actual tail before layout.

| Signal in stated order | Odseven | ZeroCam | J3 |
|---|---|---|---|
| CLK + / − | 9 / 8 | 9 / 8 | 1 / 2 |
| D0 + / − | 3 / 2 | 3 / 2 | 6 / 5 |
| D1 + / − | 6 / 5 | 6 / 5 | 10 / 9 |
| SCL / SDA | 20 / 21 | 20 / 21 | 18 / 17 |
| 3.3 V / IO0 | 22 / 17 | 22 / 17 | 14 / 20 |
| Ground | 1,4,7,10,13,16,19 | same | 3,4,7,8,11,12,15 |

100 Ω differential. Leave 11/12/14/15 and IO1 (18) open pending confirmation. **Direct 3.3 V I²C at the Pi interface** with existing 4.7 kΩ pulls. Expect OV5647 at 0x36 on dedicated I²C4, separate from gauge. Verify ID, parallel pull-ups, IO0 enable polarity, onboard regulators and clock, and peak ≤300 mA on J3.14. Neither seller supplies a verified circuit here.

## Fit trial for either tail

[Case coordinates](../../.scratch/ref/case-modules-README.md) in mm. J3 (137.80,31.29), lens (157.26,41.25). Keep the 9.2 square cutout and insulated seat at z=1.65. **Head height unverified for both**, maximum 7.30 − 1.65 = **5.65** including tolerances. Check head width separately from the wider tail.

Try [Hirose FH34SRJ-22S-0.5SH(50)](https://www.hirose.com/en/product/p/CL0580-1254-3-50), 22 × 0.5 pitch, dual contact, 0.30 end, 13 × 3.8 × 1 high. Top centre (149.90,40.00), mouth left, body x148–151.8, y33.5–46.5. **Move Ø5 boss (148.26,41.25)** clear of socket and loop. Its 0.90 clearance fails even the socket.

Assume 8.6 head like [Adafruit 3508](https://www.adafruit.com/product/3508), hence 60 − 8.6 = 51.4 tail from x152.96. To an assumed seated tip x149.90 leaves 48.34 excess. Trial accordion along x at y40, descending from z5.4 through 4.6 and 3.8 to 3.0. Turn 180° at tangent x137.5, 147.4, 137.5, radius 0.4. Runs 15.46 + 9.90 + 9.90 + 12.40 plus 3π × 0.4 = 51.43. Left extreme 137.1 clears 136.47. Free height 5.8 − 2.5 = 3.3, less local slope and plate.

**Length estimate only.** Exit must rise over the socket and shift 1.25 in y. Extra path, insertion depth, plate relief, bend limit and populated flex sections are unknown. Only 0.8 layer spacing. Reject if components or stiffeners occupy turns or stack too high.

## Linux and rejects

[Mainline ov5647.c lines 917–945](https://github.com/torvalds/linux/blob/master/drivers/media/i2c/ov5647.c#L917-L945) writes sensor AWB (0x5001), AGC and AEC (clear 0x3503 bits 1 and 0), plus manual gain/exposure. [Lines 1002–1016](https://github.com/torvalds/linux/blob/master/drivers/media/i2c/ov5647.c#L1002-L1016) default AWB/AGC off and exposure manual. Enable explicitly and test RAW effects. Software still needs debayer, colour conversion and calibrated lens shading. [libcamera simple](https://github.com/libcamera-org/libcamera/blob/master/src/libcamera/pipeline/simple/simple.cpp#L252) enables SoftISP for imx7-csi. Exact Mini RAW10 operation, shading and speed unknown given a [reported crash, superseded revert](https://patchwork.libcamera.org/patch/27955/).

- Round 1. [PinePhone rear](https://files.pine64.org/doc/datasheet/pinephone/QZ01-rear-2019-0717%28HW%29%20Model.pdf) parallel, [Pro front](https://pine64.com/product/pinephone-pro-8mp-front-camera-module/) owner-only, Sincere SF-V5640TS03A five minimum at $21.50, SC3336 no mainline driver found, B0066 $31.56, Radxa 8M 219 32 square.
- Round 2. Adafruit $19.95 and [Kiwi](https://www.kiwi-electronics.com/en/camera-module-for-raspberry-pi-zero-3882) sold out. [MYIR](https://myirtech.com/list.asp?id=611) publishes MIPI pins but [Mouser](https://www.mouser.com/en/ProductDetail/MYIR/MY-CAM003M?qs=PzGy0jfpSMsILE5x3bfuLw%3D%3D) lists $26.57 non-stocked. [Variscite](https://shop.variscite.com/product/accessories/camera-modules/vcam-5640s-1st-serial-camera-board/) $99. No matched compact drawing, wiring and budget listing verified for Banana Pi, FriendlyElec, Radxa, ALIENTEK, 100ask or Forlinx. [Olimex P4](https://www.olimex.com/Products/Components/Camera/CAMERA-OV5647-5MPIX-3-6mm/) €12 in stock and [Waveshare B](https://www.waveshare.com/rpi-fpc-camera-b.htm) $19.99 lack verified head footprint and usable fold dimensions. No stronger Seeed, SparkFun, PiShop or Pimoroni match found.
