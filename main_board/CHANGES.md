# Main board, final version for ordering

This is the only current version. Start with `ORDER.md` to order it. The files in `order_files/` were made from the board here.

## Changed since the first order files

- **USB-C holes:** two ground vias were too close to the mounting slots of J1. The one at (140.63, 148.72) cut into its slot by 0.06 mm, and the one at (132.93, 149.22) was only 0.098 mm away. Both are gone. J1's ground pins now connect straight to its plated mounting legs, and one new ground via sits at (140.30, 150.17).
- **R43:** new 4.7k resistor from A2.1 (JTAG_TCK) to ground, at (118.0, 84.75). Variscite asks for it.
- **Ground pins:** A1.52, 55, 58, 61, 64, 67 and 70 now connect to ground. Pins 55, 61 and 67 are ground only on modules **without "WBE"**. Never plug in a module with "WBE".
- **C59 and R27** are not fitted. Fit both only for a module **without "EC"**, never with "EC".
- **U2** solder mask openings are at pad size (this was already in the first order files).
- **J7:** two ground shell pads trimmed at the board edge, from 0.19 to 0.30 mm away.
- **H5:** the copper ring and solder paste now stay 0.2 mm clear of the unplated screw hole. Before, the copper touched it.
- The NVCC_SD2 track was moved slightly to make room beside A2. The PCIe tracks did not move. No existing part moved, only the R19 label.

## Checks

- KiCad rule check: nothing unconnected, no shorts, no clearance errors. The schematic comparison shows only the known notes listed in `ROUTING.md`.
- `checks/holes.py`: all 824 holes, slots included, are at least 0.25 mm apart. The closest pair is 0.272 mm.
- `checks/holecu.py`: no hole is closer than 0.2 mm to copper of another connection; H5's own ground ring is exactly 0.2 mm from its hole.

- Socket positions (`checks/dx2.py`): compared with Variscite's drawings of their carrier board (V3.0) and of the module itself (V3.1). All 270 socket pins are within 0.014 mm of the carrier drawing, with the right pin 1 ends, and not mirrored. The posts SM1 to SM4 are within 0.025 mm. SM3 sits off to the side on purpose, as in Variscite's datasheet, figure 5.

## The 17 errors KiCad still shows

None needs a fix.

| Errors | Where | Why it is fine |
|---|---|---|
| 7 "items not allowed" | A1, A2, A3, SM1 to SM4 | They sit in the "no parts under the computer module" area. They are the module's own sockets and posts, so they must be there. |
| 6 "items not allowed" | H5 at (144.5, 127.7): the part, its hole, 4 ground pads | It sits in the "no parts under the Wi-Fi card" area. It is the card's own screw post. |
| 2 "copper edge clearance" | J1 shell legs at (132.38, 153.31) and (141.02, 153.31) | 0.39 mm from the edge. KiCad is set to 0.508 mm. The legs are ground and their place is fixed by the connector. |
| 2 "copper edge clearance" | J7 shell pads at (102.645, 98.895) and (102.195, 112.395) | 0.30 mm from the edge, ground only. The notes to PCBWay allow trimming. |

Both "no parts" areas were drawn on this board. No USB-C, antenna or microSD keep-out is broken.

**Why KiCad missed the two vias:** its hole-to-hole rule was on, set to 0.25 mm, with nothing excluded. It only compares round holes, and J1's legs are slots. In a test with the rule at 0.45 mm it reported 103 round pairs but still not these two. Run `checks/holes.py` as well after any change.
