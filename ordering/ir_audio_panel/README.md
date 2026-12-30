# Infrared and audio boards on one panel

One infrared board and one audio board in a 60 x 50 mm frame, so PCBWay can build both in one order. Nothing has been uploaded or ordered. The boards are the same as in `modules/`; only the frame is new.

![Panel, top and bottom](preview.png)

| File | Where it goes |
|---|---|
| `ir_audio_panel_gerbers.zip` | The board. Upload it as is |
| `ir_audio_panel_bom.csv` | Parts list |
| `ir_audio_panel_positions.csv` | Part positions |
| `ir_audio_panel_assembly.pdf` | Drawing with part names |

Part names end in `_IR` or `_AU`, because both boards have a C1, J1, U1 and so on.

## Settings

| Setting | Pick |
|---|---|
| Board type | Panel by customer |
| Different designs in panel | 2 |
| Panel size | 60 x 50 mm |
| Quantity | 5 panels, which gives 5 of each board |
| Layers, copper | 2, 1 oz |
| **Thickness** | **1.0 mm** (not the default 1.6) |
| Min track/spacing | 6/6 mil |
| Min hole | 0.3 mm |
| Finish | Lead-free HASL. If PCBWay wants a flatter finish for the 0.4 mm plugs, price immersion gold |
| Break-away rails | No, the frame already has them |
| Assembly | Turnkey, both sides |
| Different parts | 13 |
| Parts per panel | 21, all surface-mount |

## Price

- PCBWay counts two designs on one panel as a panel and [charges more than its $5 minimum](https://www.pcbway.com/helpcenter/paymentproblems/What_PCBs_will_be_charged_of_extra_cost_.html). It doesn't publish the amount.
- Its [$29 assembly offer](https://www.pcbway.com/blog/PCB_Assembly/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html) says nothing about panels. This order is inside every limit it does list: 5 panels are 10 boards and 105 parts, against 20 boards and 600 parts.
- The offer covers one order at a time, once a month for new customers and twice for returning ones. Don't submit this together with the main board.

Ask PCBWay before paying:

> Does a 60 x 50 mm panel with 2 different designs, 21 SMD parts on both sides, qualify for the $29 assembly price? What is the extra charge for the second design?

## Message to paste in the notes

> Customer panel with 2 designs, tab routed with 0.6 mm break holes. Please keep the frame and tabs, and deliver the boards in the panel.
> Board thickness is 1.0 mm.
> Position file: millimetres, zero at the panel's lower left corner, rotation counterclockwise. Bottom parts use the same top-view X coordinates, not mirrored.
> Please confirm pin 1 or direction before soldering: D1_IR, Q1_IR, U1_IR, J1_IR, U1_AU, J1_AU.
> The two large bare pads (+ and -) on the audio board and the seven square pads on the infrared board stay empty.

## After it arrives

Snap each board out and file the break points flush. Up to about 0.3 mm can stick out, and the boards sit in close-fitting spaces. Then solder the speaker by hand, see [modules/README.md](../../modules/README.md).

Before ordering, still do the 1:1 paper check of the infrared receiver described there.

## Checks

- Every layer was drawn from the panel files and compared with the two original boards. They match, apart from single-pixel rounding at 0.02 mm.
- 70 vias, the same as the two boards together, all on copper on both layers.
- Copper is at least 0.30 mm from the routed gaps and 0.25 mm from the break holes.
- KiCad's rule check was not run on the panel. PCBWay's own file review still has to pass.

`modules/tools/make_panel.py` makes the files again, except the drawing and the preview.
