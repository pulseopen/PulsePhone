# MBI-Lite Specification — Modular Board Interconnect

MBI-Lite is the connector standard for PulsePhone's general-purpose DF-40 modules. Two blocks: Power and a flexible Custom block. Display and Camera have their own dedicated pinouts.

> **Dev Note:** DF-40 connectors are 34-pin instead of 30-pin — better mechanical stability, and honestly, 30-pin options were just hard to find.

---

## Pin Map

### Power (Pins 1–4)

| Pin | Name | Description                    |
|-----|------|--------------------------------|
| 1   | 3V3  | Regulated 3.3V rail            |
| 2   | 5V   | Boosted 5V rail                |
| 3   | BAT  | Raw battery voltage (3.7–4.2V) |
| 4   | GND  | Ground reference               |

Don't back-feed any rail. BAT is raw battery voltage — treat it accordingly.

---

### Custom Block (Pins 5–22)

18 pins, fully open. Assign them however your module needs — GPIO, UART, SPI, I²S, USB, ADC, PWM, whatever fits. No mandated mapping.

Constraints:
- All pins operate at **3.3V (or lower) logic**
- All pins default to **high-impedance** until configured
- Any differential pair must be routed with impedance control, Include GND pins between EVERY pair of differentials.
- Anything externally accessible needs handheld-grade ESD protection

**Documentation is required.** For every pin you use, you must provide a clear description of its assignment, the reasoning behind it, any relevant electrical characteristics (pull-ups, drive strength, impedance, etc.), and how it interacts with the rest of the module. Undocumented pin usage is not up to standard with our requirements.

---

### Reserved (Pins 23–34)

Reserved for future GPIOs, system features, or optional high-speed lanes. Leave unassigned unless stated in a future revision.

---

## Electrical Rules

A few interface-specific things to keep in mind:

- **UART** — 22–100Ω series resistors recommended
- **SPI** — document clock polarity/phase in your module's profile
- **I²S** — declare whether your module is clock master or slave
- **ADC** — specify input impedance; add overvoltage protection
- **PWM** — logic-level only, add an external driver for any real load

---

## Backwards Compatibility

Modules that use pins beyond the basics will still work on boards that only implement a subset — they just won't use those features. Each module should document which pins it uses.

---

## Main board connector pinouts (DART-MX8M-MINI revision)

These tables describe the main board schematic. All four connectors are the Hirose receptacle **DF40C-34DS-0.4V(51)**. The mating plug on every module is **DF40C-34DP-0.4V(51)**.

- Modules must use KiCad's stock footprint `Connector_Hirose_DF40:Hirose_DF40C-34DP-0.4V_2x17-1MP_P0.4mm`. With it, module pin n meets main board pin n. A footprint with swapped rows puts every signal on the wrong pin.
- The DF40 is not polarized and can be plugged in turned by 180 degrees. Give each module an outline, a peg or a screw position that prevents this, and mark pin 1.
- Hirose rates each contact at 0.3A.
- BAT on this board is a regulated 3.8V rail, not the raw battery.
- "NC" pins are not connected on the main board.

### J3: Camera (dedicated pinout)

| Pin | Signal | Direction | Voltage | Note |
|-----|--------|-----------|---------|------|
| 1 | CSI_CLK_P | module -> main | MIPI D-PHY | CSI-2 clock, 100 ohm pair |
| 2 | CSI_CLK_N | module -> main | MIPI D-PHY | CSI-2 clock, 100 ohm pair |
| 3 | GND | - | 0V | Ground |
| 4 | GND | - | 0V | Ground |
| 5 | CSI_0_N | module -> main | MIPI D-PHY | CSI-2 lane 0, 100 ohm pair |
| 6 | CSI_0_P | module -> main | MIPI D-PHY | CSI-2 lane 0, 100 ohm pair |
| 7 | GND | - | 0V | Ground |
| 8 | GND | - | 0V | Ground |
| 9 | CSI_1_N | module -> main | MIPI D-PHY | CSI-2 lane 1, 100 ohm pair |
| 10 | CSI_1_P | module -> main | MIPI D-PHY | CSI-2 lane 1, 100 ohm pair |
| 11 | GND | - | 0V | Ground |
| 12 | GND | - | 0V | Ground |
| 13 | 5V | main -> module | 5V | Boosted rail |
| 14 | 3V3 | main -> module | 3.3V | Regulated rail |
| 15 | GND | - | 0V | Ground |
| 16 | BAT | main -> module | 3.8V | Regulated 3.8V rail |
| 17 | CAM_I2C_SDA | both | 3.3V | I2C4, 4.7k pull-up on main |
| 18 | CAM_I2C_SCL | main -> module | 3.3V | I2C4, 4.7k pull-up on main |
| 19 | NC | - | - | Free |
| 20 | CAM_GPIO | both | 3.3V | SoM GPIO1_IO00, camera control |
| 21 | NC | - | - | Free |
| 22 | NC | - | - | Free |
| 23 | NC | - | - | Free |
| 24 | NC | - | - | Free |
| 25 | NC | - | - | Free |
| 26 | NC | - | - | Free |
| 27 | NC | - | - | Free |
| 28 | NC | - | - | Free |
| 29 | NC | - | - | Free |
| 30 | NC | - | - | Free |
| 31 | NC | - | - | Free |
| 32 | NC | - | - | Free |
| 33 | NC | - | - | Free |
| 34 | NC | - | - | Free |

### J4: Display and touch (dedicated pinout)

| Pin | Signal | Direction | Voltage | Note |
|-----|--------|-----------|---------|------|
| 1 | DSI_CLK_P | main -> module | MIPI D-PHY | DSI clock, 100 ohm pair |
| 2 | DSI_CLK_N | main -> module | MIPI D-PHY | DSI clock, 100 ohm pair |
| 3 | GND | - | 0V | Ground |
| 4 | GND | - | 0V | Ground |
| 5 | DSI_0_P | main -> module | MIPI D-PHY | DSI lane 0, 100 ohm pair |
| 6 | DSI_0_N | main -> module | MIPI D-PHY | DSI lane 0, 100 ohm pair |
| 7 | GND | - | 0V | Ground |
| 8 | GND | - | 0V | Ground |
| 9 | DSI_1_P | main -> module | MIPI D-PHY | DSI lane 1, 100 ohm pair |
| 10 | DSI_1_N | main -> module | MIPI D-PHY | DSI lane 1, 100 ohm pair |
| 11 | GND | - | 0V | Ground |
| 12 | GND | - | 0V | Ground |
| 13 | DSI_2_P | main -> module | MIPI D-PHY | DSI lane 2, 100 ohm pair |
| 14 | DSI_2_N | main -> module | MIPI D-PHY | DSI lane 2, 100 ohm pair |
| 15 | GND | - | 0V | Ground |
| 16 | GND | - | 0V | Ground |
| 17 | DSI_3_P | main -> module | MIPI D-PHY | DSI lane 3, 100 ohm pair |
| 18 | DSI_3_N | main -> module | MIPI D-PHY | DSI lane 3, 100 ohm pair |
| 19 | GND | - | 0V | Ground |
| 20 | GND | - | 0V | Ground |
| 21 | I2C3_SDA | both | 3.3V | Touch I2C, 4.7k pull-up on main |
| 22 | I2C3_SCL | main -> module | 3.3V | Touch I2C, 4.7k pull-up on main |
| 23 | 5V | main -> module | 5V | Boosted rail |
| 24 | 3V3 | main -> module | 3.3V | Regulated rail |
| 25 | GND | - | 0V | Ground |
| 26 | BAT | main -> module | 3.8V | Regulated 3.8V rail |
| 27 | DISP_BL_PWM | main -> module | 3.3V | Backlight dimming, SoM PWM2_OUT |
| 28 | RST | main -> module | 3.3V | Reset, SoM GPIO5_IO03, 100k to GND on main |
| 29 | TOUCH_RST | main -> module | 3.3V | Touch reset, SoM GPIO3_IO22 |
| 30 | TOUCH_INT | module -> main | 3.3V | Touch interrupt, SoM GPIO4_IO26 |
| 31 | 5V | main -> module | 5V | Boosted rail, joined to pin 23 for the backlight current |
| 32 | 5V | main -> module | 5V | Boosted rail, joined to pin 23 for the backlight current |
| 33 | NC | - | - | Free |
| 34 | NC | - | - | Free |

### J5: Audio (MBI-Lite)

| Pin | Signal | Direction | Voltage | Note |
|-----|--------|-----------|---------|------|
| 1 | 3V3 | main -> module | 3.3V | Regulated rail |
| 2 | 5V | main -> module | 5V | Boosted rail |
| 3 | BAT | main -> module | 3.8V | Regulated 3.8V rail |
| 4 | GND | - | 0V | Ground |
| 5 | GND | - | 0V | Ground |
| 6 | GND | - | 0V | Ground |
| 7 | GND | - | 0V | Ground |
| 8 | AUD_L | main -> module | 2.1 Vrms max | Line output, left (PCM5102A), centered on GND |
| 9 | AUD_R | main -> module | 2.1 Vrms max | Line output, right (PCM5102A), centered on GND |
| 10 | GND | - | 0V | Ground |
| 11 | AMP_EN | main -> module | 3.3V | Amplifier on when high, SoM GPIO3_IO23, 100k to GND on main |
| 12 | GND | - | 0V | Ground |
| 13 | MIC_CLK | main -> module | 3.3V | Digital microphone clock, SoM PDM_CLK |
| 14 | MIC_DATA | module -> main | 3.3V | Digital microphone data, SoM PDM_BIT0 |
| 15 | NC | - | - | Free |
| 16 | NC | - | - | Free |
| 17 | NC | - | - | Free |
| 18 | NC | - | - | Free |
| 19 | NC | - | - | Free |
| 20 | NC | - | - | Free |
| 21 | NC | - | - | Free |
| 22 | NC | - | - | Free |
| 23 | NC | - | - | Reserved, leave unassigned |
| 24 | NC | - | - | Reserved, leave unassigned |
| 25 | NC | - | - | Reserved, leave unassigned |
| 26 | NC | - | - | Reserved, leave unassigned |
| 27 | NC | - | - | Reserved, leave unassigned |
| 28 | NC | - | - | Reserved, leave unassigned |
| 29 | NC | - | - | Reserved, leave unassigned |
| 30 | NC | - | - | Reserved, leave unassigned |
| 31 | NC | - | - | Reserved, leave unassigned |
| 32 | NC | - | - | Reserved, leave unassigned |
| 33 | NC | - | - | Reserved, leave unassigned |
| 34 | NC | - | - | Reserved, leave unassigned |

### J8: Module port (MBI-Lite)

| Pin | Signal | Direction | Voltage | Note |
|-----|--------|-----------|---------|------|
| 1 | 3V3 | main -> module | 3.3V | Regulated rail, through a 0.2A resettable fuse |
| 2 | 5V | main -> module | 5V | Boosted rail, through a 0.2A resettable fuse |
| 3 | BAT | main -> module | 3.8V | Regulated 3.8V rail, through a 0.2A resettable fuse |
| 4 | GND | - | 0V | Ground |
| 5 | MOD_UART_TX | module -> main | 3.3V | Module transmits, SoM UART2_RXD. 33 ohm in series on main |
| 6 | MOD_UART_RX | main -> module | 3.3V | Module receives, SoM UART2_TXD. 33 ohm in series on main |
| 7 | GND | - | 0V | Ground |
| 8 | GND | - | 0V | Ground |
| 9 | I2C3_SDA | both | 3.3V | I2C data, shared with touch, 4.7k pull-up on main |
| 10 | I2C3_SCL | main -> module | 3.3V | I2C clock, shared with touch, 4.7k pull-up on main |
| 11 | GPIO1_IO01 | both | 3.3V | SoM GPIO1_IO01 |
| 12 | GND | - | 0V | Ground |
| 13 | GPIO1_IO05 | both | 3.3V | SoM GPIO1_IO05 |
| 14 | GPIO1_IO03 | both | 3.3V | SoM GPIO1_IO03 |
| 15 | GPIO1_IO08 | both | 3.3V | SoM GPIO1_IO08 |
| 16 | GPIO1_IO06 | both | 3.3V | SoM GPIO1_IO06 |
| 17 | GPIO1_IO11 | both | 3.3V | SoM GPIO1_IO11 |
| 18 | GPIO1_IO10 | both | 3.3V | SoM GPIO1_IO10 |
| 19 | GPIO1_IO14 | both | 3.3V | SoM GPIO1_IO14 |
| 20 | GPIO1_IO12 | both | 3.3V | SoM GPIO1_IO12 |
| 21 | GND | - | 0V | Ground |
| 22 | GND | - | 0V | Ground |
| 23 | NC | - | - | Reserved, leave unassigned |
| 24 | NC | - | - | Reserved, leave unassigned |
| 25 | NC | - | - | Reserved, leave unassigned |
| 26 | NC | - | - | Reserved, leave unassigned |
| 27 | NC | - | - | Reserved, leave unassigned |
| 28 | NC | - | - | Reserved, leave unassigned |
| 29 | NC | - | - | Reserved, leave unassigned |
| 30 | NC | - | - | Reserved, leave unassigned |
| 31 | NC | - | - | Reserved, leave unassigned |
| 32 | NC | - | - | Reserved, leave unassigned |
| 33 | NC | - | - | Reserved, leave unassigned |
| 34 | NC | - | - | Reserved, leave unassigned |

J8 fuse note: a 0805L020 fuse can have up to 3.5 ohm after soldering. At 0.2A the voltage at the module can drop by up to 0.7V.

I2C note: the nets are named I2C3, but these SoM pins belong to the **I2C2** controller, so the software must use I2C2. J4 (touch) and J8 share this bus. Do not add strong pull-ups on a module, and do not use the touch controller's address. Addresses already in use on this bus: 0x36 (battery gauge U8 on the main board), 0x38 and 0x3E. Do not reuse them.
