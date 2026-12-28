# Can PCBWay get the parts? Checked 27 December 2026

`pcbway_bom.csv` is the parts list for PCBWay's assembly quote: 51 different parts, 146 pieces per board. Nothing was ordered or sent.

## How the stock was checked

PCBWay buys the parts after you order. Its assembly page names Digi-Key, Mouser, Farnell/element14, Arrow and Avnet as suppliers. I found no PCBWay stock list to look parts up in, so only its quote can confirm supply and price.

- **LCSC** numbers were read live from LCSC. PCBWay's pages do not say whether it buys there.
- **Newark, TME, Avnet, Heilind, RS, Sager and Powell** numbers come from the search site Findchips on the same day.
- **Digi-Key and Mouser** block automated checks. Their numbers come from saved copies of their pages with no date, so they are marked "undated".

## Results

- **In stock:** everything not named below.
- **Swapped:** F1-F3. The Littelfuse 0805L020YR showed 0 at Newark, TME, RS and Sager. The Bourns MF-PSMF020X-2 has the same size, hold current and trip current.
- **Swapped:** J9, the Wi-Fi card socket. The Amphenol MDT180E03001 had about 2,000 pieces at two sellers and needed an extra cut-out in the board. TE 2199119-4 is easier to buy and sits on top of the board, see below.
- **Swapped:** C22, C26, C29, C32 and C48, which sit under the modules. The usual 22 uF part can be 1.40 mm high in a 1.5 mm space. Samsung CL21A226MOCLRNC is at most 0.95 mm high. It is a 16 V part, so it may hold a little less charge in use than the 25 V one.
- **Watch, U2 (audio chip):** 0 at LCSC and TI. Digi-Key and Mouser listings show stock. PCM5100APWR is a backup with the same pinout but more background noise.
- **Watch, U3 (5 V chip):** Avnet shows 5,000, but the factory lead time is about a year and no drop-in replacement was found.
- **Watch, L2-L4 (power coils):** the Wurth parts fit the board pads exactly. An undated Mouser page showed 2,451 of the L3/L4 part, and no count was found for L2. The backup is the cjiang FNR4020S series, in stock at LCSC with nearly the same pads. It is enough for this board, see below. The common Coilcraft XFL4020 does not match these pads.

## The J9 swap: TE 2199119-4

The parts list now has the TE socket. The board has to change with it.

| | Before: Amphenol MDT180E03001 | TE 2199119-4 |
|---|---|---|
| Stock | about 2,000 at two sellers | LCSC 3,811 (C5163551); TE's page shows Mouser 11,006, Arrow 6,495, Avnet 3,600 |
| Height | 1.8 mm, sunk into a slot in the board | 3.2 mm, sits on the board |
| Board slot | needed | none |
| Card underside | 0.04 to 0.10 mm below the board surface | about 1.5 mm above the board |
| Card stop to socket origin | 4.00 mm towards the card | 0.25 mm away from the card |
| Screw hole from socket origin (2230 card) | 34.00 mm | 29.75 mm |
| Locating holes | 22 mm apart, on the origin line | 20 mm apart, 1.5 mm towards the card |
| Pad rows (centres) | -1.55 and +1.09 mm | -3.775 and +3.775 mm |
| Mounting pads | 11.385 mm to each side, +4.97 mm | 10.35 mm to each side, -3.00 mm |

- Distances are along the card, with + towards the screw. They come from the makers' drawings and the footprint files.
- **Problem with the Amphenol socket:** its drawing says the board may need another cut-out for the card. The board file has a slot for the socket only, so the card would press on the board.
- KiCad has a ready footprint, `TE_M.2_E_2x38-1MP_P0.5mm`, with the same pin order and direction. Its large locating hole is 1.8 mm, while TE's drawing says 1.6 mm.
- With the screw hole at (144.50, 127.70), the TE origin goes to (114.75, 127.70) at the same 90 degree rotation. With the socket left at x = 110.495, the hole goes to x = 140.245.
- The body is 7.75 mm long, 21.9 mm wide and at most 3.2 mm high. It is not centred: it runs from -3.75 to +4.00 mm along the card. The solder pads reach 4.55 mm each way.

## Spacer and screw for the Wi-Fi card

| | Spacer (H5) | Screw |
|---|---|---|
| Part | Wurth 9774015243R, soldered by PCBWay | Metric Screws #22105, M2 x 3 mm wafer head, stainless |
| Size | 1.5 mm high, 4.35 mm wide | 5.0 mm head, 0.60 mm high |
| On the board | 5.3 mm round pad, 3.0 mm unplated hole | none |

- KiCad footprint: `Mounting_Wuerth_WA-SMSI-M2_H1.5mm_9774015243`. It replaces the 2.2 mm hole at H5.
- Height above the board: 1.5 spacer + 0.8 card + 0.6 screw head = 2.9 mm. Parts on the card can be taller: 3.8 mm if they are 1.5 mm tall. The case allows 5.8 mm.
- The screw reaches 0.7 mm below the board surface, so it stays inside the board.
- Backup screw: Accu SIP-M2-3-A4, 4.0 mm head, 1.72 mm high, 4.0 mm in total. Its head covers less of the card's 3.5 mm notch.
- The screw's sizes come from a search copy of the seller's page, because the page blocks automated checks. Its stock is not confirmed. The Accu page was read live and showed stock.
- The screw is not in the PCBWay list. It goes in by hand with the Wi-Fi card.

## Are the backup coils strong enough?

Calculated at a 2.8 V battery and 90% efficiency. The coil ratings come from LCSC's listings, not the maker's data sheet.

| Coil | Most it should see | Backup saturates at | Result |
|---|---|---|---|
| L4 (3.3 V) | 3.1 A, with the Wi-Fi card at 2 A and 0.3 A for the rest | 4.9 A | Enough |
| L3 (3.8 V) | 3.1 A at 2 A output | 4.9 A | Enough |
| L2 (5 V) | 1.7 A at 1 A output | 5.2 A | Enough in normal use |

- The chips at L3 and L4 limit their current to 4.5 A at most, so those backups stay below saturation even in an overload.
- The 5 V chip limits at 6.5 A (typical), so a short on 5 V could saturate the L2 backup. The Wurth part (9.5 A) would not. Prefer Wurth for L2.
- The backups are rated for 3.0 A (L3, L4) of continuous heating current. L4 reaches that only with a nearly empty battery and the Wi-Fi card at its limit.
- The loads of the display, camera and audio modules are not known yet.

## Before ordering

- "Proposed" means the schematic gave no exact part number, or its part was swapped, and this one was picked with tool assistance. Look those over.
- Not in the list: BT1 (bare pads), R27 (not fitted), test pads and mounting holes. The computer module, screen, battery, Wi-Fi card, its screw and the other standoffs are bought separately.
- The list matches the finished board in every reference and quantity, including R5 at 100k.
- The parts list is only one of the files PCBWay needs. The board files and the placement file must come from the finished routing.

## Full list

| Parts | Qty per board | Part number | Number from | Result | Stock seen |
|---|---|---|---|---|---|
| A1, A2, A3 | 3 | Hirose DF40C-90DS-0.4V(51) | In schematic | In stock | LCSC 2,525; TME 4,218 |
| J3, J4, J5, J8 | 4 | Hirose DF40C-34DS-0.4V(51) | In schematic | In stock | LCSC 3,537 |
| J9 | 1 | TE Connectivity 2199119-4 | Proposed | Swap | LCSC 3,811; TE's page showed Mouser 11,006, Arrow 6,495, Avnet 3,600 |
| H5 | 1 | Wurth Elektronik 9774015243R | Proposed | In stock | Newark 1,538; Mouser listings 24,000 or more (undated); LCSC only 9 |
| J1 | 1 | Korean Hroparts (HRO) TYPE-C-31-M-12 | Proposed | In stock | LCSC 150,935 |
| J2 | 1 | JST BM05B-SRSS-TB(LF)(SN) | In schematic | In stock | LCSC 27,160; Newark 91,191 |
| J7 | 1 | Hirose DM3AT-SF-PEJM5 | Proposed | In stock | LCSC 666; Newark 4,394; TME 4,511 |
| SW1 | 1 | Panasonic EVQ-P7A01P | Proposed | In stock | LCSC 0; Heilind 15,000; Digi-Key and Mouser listings show tens of thousands (undated) |
| SW2 | 1 | C&K PCM12SMTR | In schematic | In stock | Newark 16,745; TME 8,819; LCSC only 6 |
| U1 | 1 | Texas Instruments TPS63021DSJT | In schematic | In stock | LCSC 332; TPS63021DSJR: TME 40 |
| U4 | 1 | Texas Instruments TPS63020DSJR | In schematic | In stock | LCSC 24,323 |
| U2 | 1 | Texas Instruments PCM5102APWR | In schematic | Watch | LCSC 0; TI out of stock; Digi-Key listing 1,408 and Mouser listing 35 plus 4,000 due 19 Nov 2026 (all undated) |
| U3 | 1 | Microchip MIC2877-5.0YFT-TR | In schematic | Watch | Avnet 5,000; Digi-Key listing 6,848 and Mouser listing 9,923 (undated); LCSC has only other versions |
| U5 | 1 | TOP POWER ASIC TP4056-42-ESOP8 | In schematic | In stock | LCSC 89,640 |
| U6 | 1 | Abracon AB-557-03-HCHC-F-L-C-T | In schematic | In stock | Newark 888; not at LCSC |
| U7 | 1 | Texas Instruments BQ29728DSER | In schematic | In stock | LCSC 158; Digi-Key listing 1,347 (undated) |
| U8 | 1 | Analog Devices / Maxim MAX17048G+T10 | In schematic | In stock | LCSC 23,671; Digi-Key and Mouser listings show thousands (undated) |
| Q1, Q2 | 2 | Texas Instruments CSD13202Q2 | In schematic | In stock | LCSC 875 |
| D4, D6 | 2 | MDD SS14 | Proposed | In stock | LCSC 1,965,350 |
| D5, D7, D8 | 3 | Hubei KENTO KT-0805R | Proposed | In stock | LCSC 108,550 |
| F1, F2, F3 | 3 | Bourns MF-PSMF020X-2 | Proposed | Swap | LCSC 3,080; Newark 9,540 |
| FB1 | 1 | Murata BLM18PG121SN1D | Proposed | In stock | LCSC 2,237,600 |
| FB2, FB3, FB4, FB5 | 4 | Murata BLM15BA330SN1D | In schematic | In stock | LCSC 7,700 |
| L2 | 1 | Wurth Elektronik 74405042010 | Proposed | Watch | No stock count confirmed: Mouser lists the part without a visible quantity |
| L3, L4 | 2 | Wurth Elektronik 74405042015 | Proposed | Watch | Mouser listing 2,451 (undated); Newark 0 |
| C2, C3, C6, C12, C13, C33, C34, C45, C46, C53, C55, C57, C66, C67 | 14 | Samsung CL10A106MA8NRNC | Proposed | In stock | LCSC 1,202,300 |
| C4, C5, C60, C63 | 4 | Samsung CL10A225KO8NNNC | Proposed | In stock | LCSC 114,650 |
| C8, C9, C10, C11, C20, C21, C23, C24, C25, C27, C28, C30, C31, C35, C36, C37, C50, C69, C70, C71 | 20 | Samsung CL21A226MAQNNNE | Proposed | In stock | LCSC 312,980 |
| C22, C26, C29, C32, C48 | 5 | Samsung CL21A226MOCLRNC | Proposed | Swap | LCSC 23,360 |
| C14, C15, C16, C17, C18, C19 | 6 | Samsung CL21B104KBCNNNC | Proposed | In stock | LCSC 149,300 |
| C43, C44, C47, C49, C51, C52, C54, C56, C59, C61, C62, C68, C72, C73 | 14 | Yageo CC0603KRX7R9BB104 | Proposed | In stock | LCSC 4,100 |
| C58 | 1 | Samsung CL10B105KA8NNNC | Proposed | In stock | LCSC 2,944,150 |
| C64, C65 | 2 | Samsung CL05B104KO5NNNC | Proposed | In stock | LCSC 7,665,300 |
| R1 | 1 | UNI-ROYAL 0603WAF1004T5E | Proposed | In stock | LCSC 2,273,400 |
| R2, R3 | 2 | UNI-ROYAL 0805W8F5101T5E | Proposed | In stock | LCSC 1,493,700 |
| R4 | 1 | UNI-ROYAL 0805W8F1201T5E | Proposed | In stock | LCSC 814,600 |
| R21, R32, R33, R34 | 4 | UNI-ROYAL 0603WAF1002T5E | Proposed | In stock | LCSC 12,103,100 |
| R7 | 1 | UNI-ROYAL 0805W8F1104T5E | Proposed | In stock | LCSC 4,400 |
| R8, R13, R14 | 3 | UNI-ROYAL 0805W8F1001T5E | Proposed | In stock | LCSC 24,888,300 |
| R9 | 1 | UNI-ROYAL 0805W8F1743T5E | Proposed | In stock | LCSC 4,100 |
| R10 | 1 | UNI-ROYAL 0805W8F1004T5E | Proposed | In stock | LCSC 600,300 |
| R11 | 1 | UNI-ROYAL 0805W8F5102T5E | Proposed | In stock | LCSC 148,200 |
| R12 | 1 | UNI-ROYAL 0805W8F1002T5E | Proposed | In stock | LCSC 23,280,500 |
| R15, R16, R17, R18, R19, R22, R23, R24, R25 | 9 | UNI-ROYAL 0603WAF4701T5E | Proposed | In stock | LCSC 7,145,500 |
| R5, R20, R26, R41 | 4 | UNI-ROYAL 0603WAF1003T5E | Proposed | In stock | LCSC 6,699,500 |
| R42 | 1 | UNI-ROYAL 0603WAF2703T5E | Proposed | In stock | LCSC 166,000 |
| R28, R29, R30, R31 | 4 | UNI-ROYAL 0402WGF499JTCE | Proposed | In stock | LCSC 723,300 |
| R35 | 1 | UNI-ROYAL 0603WAF3300T5E | Proposed | In stock | LCSC 1,102,500 |
| R36 | 1 | UNI-ROYAL 0603WAF2201T5E | Proposed | In stock | LCSC 1,437,200 |
| R37, R38 | 2 | UNI-ROYAL 0603WAF5104T5E | Proposed | In stock | LCSC 688,800 |
| R39, R40 | 2 | UNI-ROYAL 0603WAF330JT5E | Proposed | In stock | LCSC 1,287,800 |
