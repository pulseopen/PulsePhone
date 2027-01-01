# Module board outlines

These are the largest outlines that fit in the 21.05 mm thick case. They come from the case model and the main board placement. No real module has been made or fitted yet.

The camera rows and files below are for the earlier camera board with the folded cable. The present board sits on a spacer, 3.6 mm above the main board. Its outline and heights are in `../../modules/camera/README.md`.

Check the connector positions again on the finished main board before designing a module. If a connector moved, its outline must be checked again too.

## Files

- `*_module.step`: 3D block for each module, in the same position as in `../pulsephone_case.step`
- `*_outline.dxf`: outline in mm, with the centre of the connector at 0,0
- The editable versions are `../source/*_module.part.txt`

## Sizes and connector positions

Positions are KiCad page coordinates in mm on the main board, x to the right and y down, seen from the parts side (the back of the phone).

| Module | Connector | Largest size, x by y | Connector centre | Turn | Pin 1 |
|---|---|---|---|---|---|
| camera | J3 | 31.1 x 19.2 | 137.8, 31.29 | 180 | 141.0, 29.75 |
| display | J4 | 29.2 x 12.3 | 116.8, 146.54 | 0 | 113.6, 148.08 |
| audio | J5 | 12.2 x 15.2 | 156.8, 151.25 | 0 | 153.6, 152.79 |
| mod | J8 | 21.4 x 13.8 | 156.16, 131.9 | -90 | 154.62, 128.7 |

Outline corners from the connector centre, in mm, x right and y down, same view:

- camera (J3): (-5.92, -3.52), (25.17, -3.52), (25.17, 15.69), (-1.33, 15.69), (-1.33, 5.29), (-5.92, 5.29)
- display (J4): (-9.23, -6.26), (19.98, -6.26), (19.98, 1.24), (13.17, 1.24), (13.17, 6.03), (-9.23, 6.03)
- audio (J5): (-4.42, -12.18), (7.77, -12.18), (7.77, 3.03), (-4.42, 3.03)
- mod (J8): (-5.99, -7.32), (15.41, -7.32), (15.41, 6.48), (-5.99, 6.48)

## Rules for every module

- Connector on the module: Hirose DF40C-34DP-0.4V(51), on the side facing the main board. Use the KiCad footprint named in `MBI-LITE.md`, and mark pin 1.
- The outlines are drawn as seen from the back of the phone, so you look at the module's outer side. The connector is on the other side.
- Keep the long side of each outline. It is what stops a module that is turned 180 degrees. The mod module is only stopped while a Wi-Fi card is fitted. That card reaches about 3.9 mm above the main board, and its screw is at (144.50, 127.70).

## Heights

All heights are measured from the top of the main board. The inside of the back is at 5.8 mm.

- The module's underside is at 1.5 mm. This assumes the 1.5 mm version of the connector pair, so check it when ordering. Keep the underside free of parts apart from the connector, unless you check what is below.
- With a 1.0 mm thick module board, its top is at 2.5 mm. That leaves 3.3 mm for parts. A thicker board takes that much away.
- Near the case edge the back slopes in, and at the corner standoffs it hangs 0.8 mm lower. Leave more room there.
- Camera and mod: the plate screws have round bosses, 5 mm across, that hang down to 3.4 mm. That leaves only 0.9 mm above a 1.0 mm board, so put no tall parts there. Boss centres, in page coordinates: camera (148.26, 32.60); mod (149.76, 131.45) and (167.76, 131.45). The second camera boss, at (166.26, 49.90), is outside the outline.
- Mod window: 12 x 11 mm, centred on (158.76, 131.45). With a hole in the plate, a part there can be 4.8 mm tall and still sit flush with the back.
- Camera: for the Leopard Imaging LI-OV5640-MIPI-AF with a flat cable. The plate has a 9.6 x 9.6 mm opening centred on (157.26, 41.25), over a head of 8.5 x 8.5 mm that reaches 6.83 mm (flush is 7.3). The cable and its stiff plug end have x 125.3 to 153.0, y 36.25 to 46.25, from 1.75 to 2.1 mm.
- Audio: the speaker is the CMS-15113-078L100, 15 x 11 x 3 mm (+/-0.2), with 100 mm wires attached. It is centred on (158.36, 146.7) with its long side up and down and its wires at the connector end. A pocket in the back holds it. Between a 1.0 mm audio board and the pocket there is 4.0 mm: 3.0 for the speaker and 1.0 (0.8 to 1.2 with the tolerance) for foam or thin tape, for example 0.5 under it and 0.5 pressed above it. The rim round the pocket hangs down to 4.3 mm. It has two notches, each 3 mm wide, centred at x 154.16 and 162.56 on the connector end, where the wires leave. From there the wires have about 2.4 mm between the audio board's edge and the case wall to bend down. The speaker covers the board right to that edge, so put the solder pads for the wires on the underside, or make room for them elsewhere. The wires are 100 mm long, so cut them short. Support the free end of the audio board with a pad 1.5 mm thick, 3 x 6 mm (6 mm up and down), centred on (157.7, 144.5) on the top of the main board. That spot is clear by part outlines, and the finished board still has to confirm it. The pad is needed because the foam pushes down beside the connector.
- Display: the present `display/` board does not fit. It covers part of the Wi-Fi card. The screen is not chosen, so the display outline may change.

Have someone qualified check a module design before ordering it.
