# Ordering the main board from PCBWay

Nothing has been uploaded or ordered. These files were made from the board in this folder. Ignore every older set.

| File | Where it goes |
|---|---|
| `order_files/pulsephone_main_board_gerbers.zip` | The board itself. Upload it as is, don't unzip it. |
| `order_files/pulsephone_main_board_bom.csv` | Parts list |
| `order_files/pulsephone_main_board_positions.csv` | Part positions ("centroid" or "pick and place" file) |
| `order_files/pulsephone_main_board_assembly.pdf` | Assembly drawing with pin 1 marked |

## Board settings

If PCBWay's page words an option a little differently, pick the closest one.

| Setting | Pick |
|---|---|
| Board type | Single pieces |
| Different designs in panel | 1 |
| Size | 70.5 x 128.5 mm |
| Quantity | 5 (the smallest choice) |
| Layers | 4 |
| Material | FR-4, TG 150 (PCBWay says 4-layer boards get this free) |
| Thickness | 1.6 mm |
| Min track/spacing | 5/5 mil (the narrowest track is 0.16 mm, the smallest gap 0.127 mm) |
| Min hole size | 0.3 mm |
| Solder mask | Green |
| Silkscreen | White, both sides |
| Surface finish | Immersion gold (ENIG), 1U" |
| Via process | Tenting vias |
| Finished copper | 1 oz outer, 1 oz inner |
| Edge connector, impedance control, custom stackup, via in pad, HDI | No |
| Remove product No. | No (removing it costs extra) |

Why gold finish: PCBWay's calculator showed $106.51 for 5 bare boards with gold and $78.30 with the cheapest solder finish (HASL), both at 5/5 mil and before shipping (27 December 2026). HASL leaves uneven pads, and PCBWay's own guide says that becomes a problem below 0.5 mm pin spacing. The computer module sockets and the module connectors have 0.4 mm spacing, so this is not the place to save money.

Why 5/5 mil: the board has about 500 places with gaps between 5 and 6 mil. The prices above already include this setting.

## Assembly settings

| Setting | Pick |
|---|---|
| Service | Turnkey (PCBWay buys the parts) |
| Assembly side | Top |
| Quantity | How many boards you want with parts on them. Two is the cheapest useful start: the calculator showed $29 labour with a new-customer offer, against $136.42 for five. Parts cost extra |
| Unique parts | 51 |
| Surface-mount parts | 146 per board |
| BGA/QFP parts | 0 |
| Through-hole parts | 0 (J1's four metal legs go through the board and must be soldered) |
| Accept alternatives made in China | No. Let them ask first |
| Function test, firmware | No |

## Message to paste in the notes

> Layer order: L1 top copper, L2 ground, L3 ground, L4 bottom copper. Please use your standard 1.6 mm 4-layer stackup. No impedance control or test is needed.
> Solder mask openings are drawn at pad size. Please enlarge them to your normal rule and keep the mask between the 0.4 mm pitch pads.
> You may trim copper at the board edge at J1 (0.39 mm from the edge) and the J7 shell pads (0.30 mm).
> The board has no fiducials. Please add break-away rails with fiducials if you need them. J1, J7, SW1 and SW2 sit at the board edges, so keep rails clear of them.
> Do not fit: BT1, R27, C59, the test pads (GND1, VBAT1, 3.3V1, 5V1), H1 to H4, SM1 to SM4. H5 IS fitted: it is a solder-down spacer.
> J1 has four through-hole shell legs. Please solder them.
> Position file: millimetres, same zero point as the Gerber files, rotation counterclockwise, seen from the top.
> Please confirm pin 1 or direction against the assembly drawing before soldering: U1, U2, U3, U4, U5, U6, U7, U8, Q1, Q2, D4 to D8, A1 to A3, J1 to J5, J7 to J9, SW1, SW2. U6 needs special care: at 0 degrees its pin 1 is at the bottom left.
> Please use a stencil about 0.12 mm thick.
> Please have your engineer review the thermal holes under U1, U4, U5 and U6. They overlap the solder paste.
> H5: please keep its 3.0 mm hole unplated.
> Please send photos of the first assembled board before you finish the rest.

## Before ordering from this branch

U6 is now the Microchip DSC557-0344FI0T. The pins match the old Abracon part, but its pad drawing has not been compared with the board yet. Check it first, or put the Abracon part back in the parts list. The reasons and prices are in [COST.md](COST.md).

Four assembled boards still fit PCBWay's $29 labour offer (4 x 146 = 584 parts, the limit is 600). Five do not.

## Which computer module fits this board

- Buy a module without "WBE" in its name. Three pins that are now ground carry signals on "WBE" modules.
- C59 and R27 stay empty. Fit both only for a module without "EC", never with "EC".

## Check on PCBWay's page before paying

1. The preview shows 4 layers and about 70.5 x 128.5 mm.
2. The parts quote lists every line. U2, U3, L2, L3 and L4 are the parts most likely to be short in stock.
3. Any part they want to swap: ask first. C22, C26, C29, C32 and C48 must stay low (0.95 mm).

## Checks on the files

Done with a separate reader, not KiCad.

- Copper: all four layers match the board file, with no difference wider than 0.06 mm.
- Connections: 945 pad points on 368 nets, traced through the copper and holes. No shorts and no breaks.
- R5: its two pads connect to U3's enable pin and NVCC_3V3. Neither touches a battery or 3.8V supply, so the October short is gone.
- Holes: all 820 round holes match the board. The 4 slots are J1's legs. All 824 holes, slots included, are at least 0.25 mm apart.
- Outline and layer order: 70.5 x 128.5 mm with cut corners. Top, ground, ground, bottom.
- Labels and paste: no label ink on solder pads. No paste where there is no pad opening.
- Parts: the parts list and position file hold the same 146 parts, all on top. Every quantity matches.
- Pin 1: U1 to U8 number counterclockwise as they should. The dots in the drawing come from the board's own pads.

- Computer module sockets: A1, A2 and A3 match Variscite's own drawings to within 0.014 mm, pin by pin, with the same pin 1 ends. The four mounting posts match to within 0.025 mm.

Not checked: PCBWay's final price, stock, or how their machine reads the rotations. That is why the message asks them to confirm directions.

Sources: [PCBWay capabilities](https://www.pcbway.com/capabilities.html), [order page](https://www.pcbway.com/orderonline.aspx), [what costs extra](https://www.pcbway.com/helpcenter/paymentproblems/What_PCBs_will_be_charged_of_extra_cost_.html), [assembly files](https://www.pcbway.com/assembly-file-requirements.html), [surface finishes](https://www.pcbway.com/blog/Engineering_Technical/PCB_Surface_Finishes.html)
