# Making the boards cheaper

Checked 29 December 2026. Nothing was uploaded or ordered. PCBWay prices are the ones its calculator showed on 27 December. Part prices are from Digi-Key, Mouser, Newark, RS and LCSC pages, some of them saved copies from October to December, so check them live before paying.

The copper, layers, board size and connectors are the same as on `main`. The order's Gerber files are unchanged, so signal speed is too.

## Where the money goes

PCBWay order with 5 bare boards of each design and 2 of each assembled, before shipping and duty:

| Item | USD |
|---|---|
| Infrared and audio assembly labour (88 each) | 176.00 |
| Main board, 5 bare boards | 106.51 |
| Main board parts, about 39 per board | 78 |
| Main board assembly labour (offer price) | 29.00 |
| Infrared and audio parts | 11 |
| Infrared and audio, 5 bare boards of each | 10.00 |

Dearest parts on one main board (unit price for 1 to 5 pieces):

| Part | USD per board |
|---|---|
| U6, PCIe clock, Abracon | 8.37 |
| U1, 3.3 V converter, DSJT version | 5.61 |
| U2, audio DAC | 3.81 |
| A1 to A3, computer module sockets | 3.21 |
| U8, battery gauge | 1.93 |
| L3 and L4, coils | about 1.54 |
| J9, Wi-Fi socket | 1.54 |
| J3, J4, J5, J8, module sockets | 1.42 |
| All resistors and capacitors together | 1.97 |

In the whole phone, the computer module (about $230 for the version sold singly) and the camera ($60) cost far more than anything soldered to the board.

## Changed on this branch

| Part | Before | Now | Saves per board |
|---|---|---|---|
| U6 | Abracon AB-557-03-HCHC-F-L-C-T, $8.37 | Microchip DSC557-0344FI0T, $3.09 | $5.28 |
| U1 | TPS63021DSJT, $5.61 | TPS63021DSJR, $4.02 | $1.59 |

- U1 is the same chip on a larger reel.
- U6: both datasheets give the same job for all 14 pins, the same 2.25 to 3.6 V supply, the same 3.2 x 2.5 mm body and the same output type (HCSL, 100 MHz, two outputs). Microchip rates it for PCIe Gen 1 to 4, Abracon for Gen 1 to 3. Frequency tolerance is 100 ppm instead of 50; PCIe allows 300.
- **Still open for U6:** Microchip's pad drawing could not be read here. Compare it with the board's pads before ordering: 0.25 x 0.5 mm, 0.5 mm pitch, centre pad 2.1 x 1.4 mm.

## Recommended, no design change

1. **Order the module boards separately from the main board.** PCBWay's $29 labour offer covers one order at a time: once a month for new customers, twice a month for returning ones. Three separate orders at $29 come to $87 instead of $205, so up to $118 less. PCBWay decides at review whether each order qualifies, and extra shipping could take some of it back.
2. **Or put infrared and audio on one panel.** Both are 2 layers and 1.0 mm thick. One order at $29 makes labour $58 in total, up to $147 less, with one extra shipment. The panel still has to be drawn, and PCBWay charges more than $5 for a panel with two designs.
3. **If more than two main boards are wanted, assemble four, not five.** Four have 584 parts and stay under the offer's 600 limit. Labour is $29, against $136.42 for five.

## Worth a price check

- **6/6 mil instead of 5/5 mil.** Change only that setting in the calculator. About 500 gaps are between 5 and 6 mil, so it means rerouting. Only worth it if the difference is large.

## Looked at and rejected

| Idea | Why not |
|---|---|
| Two layers | Breaks the ground under the fast pairs |
| Tin finish (HASL), $28 less | Uneven pads under the 0.4 mm sockets |
| OSP finish, the cheapest flat one | Short shelf life, and the bare battery, test and screw pads would lose their gold |
| Smaller board | The case, computer module and module positions fix the size |
| 1.6 mm module boards, to join the main board's panel | Takes 0.6 mm from the space above each module |
| No PCIe clock chip, using the processor's own clock | Not proven to give the same link quality |
| Cheaper audio DAC (PCM5100A) | 12 dB more noise |
| Fewer resistors and capacitors | All of them together cost about $2 |

## For the next revision

U1 could be the TPS63020 already used for U4 ($0.98), with two resistors to set 3.3 V. That saves about $3 per board, but needs a layout change and a new check of the main 3.3 V supply.

## Sources

[PCBWay $29 offer](https://www.pcbway.com/blog/PCB_Assembly/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html), [PCBWay extra costs](https://www.pcbway.com/helpcenter/paymentproblems/What_PCBs_will_be_charged_of_extra_cost_.html), [PCBWay finishes](https://pcbway.com/pcb_prototype/Comparison_of_several_PCB_surface_finish_types.html), [Abracon AB-557-03 price](https://www.digikey.com/en/products/detail/abracon-llc/AB-557-03-HCHC-F-L-C-T/3761094), [datasheet](https://www.farnell.com/datasheets/3552095.pdf), [Microchip DSC557-0344FI0T price](https://www.digikey.com/en/products/detail/microchip-technology/DSC557-0344FI0T/8638087), [datasheet](https://www.mouser.com/datasheet/2/268/DSC557_03_Two_Output_PCIe_Gen1_2_3_4_Clock_Generat-1917017.pdf), [TPS63021DSJR price](https://www.digikey.com/en/products/detail/texas-instruments/TPS63021DSJR/2271632), [PCM5102A price](https://www.findchips.com/search/PCM5102APWR)
