# Older case, for the Khadas TS050 screen

Not the current version. Use `case/` unless you have a TS050.


**Do not print the full set yet.** The screen's cables should be measured on a real screen first, and the main board has not been built yet.

Size: 78.5 x 137 x 21.1 mm (the first version was 83.5 mm wide and 24.6 mm thick). The Wi-Fi screw hole is at (144.50, 127.70) on the main board.

## Layers, from the front

1. Front frame, the only part that changes with another screen
2. Screen
3. Tray, with a walled battery bay
4. Battery, then a printed shield that separates it from the board
5. Main board, with its parts facing the back
6. Back cover, with swappable plates over the camera and the mod port

With the back off you can reach the modules, the SD card, the Wi-Fi card and the boot switch (SW2).

## Files

- `pulsephone_case.step`: the whole model, for any CAD program
- `print_plate_1.3mf`, `print_plate_2.3mf`: the printed parts laid out on a 256 mm bed
- `blank_mod_plate.3mf`: a blank plate for an empty mod port
- `modules/`: outline, height limits and connector position for each module board
- `source/`: the text source of the 3D model, with the sizes at the top of each part

## Checked against the routed board

The part positions match the routed main board: module connectors, USB, serial, battery pads, buttons, SD slot, Wi-Fi socket and spacer, and mounting holes.

- An inserted SD card stops 0.8 mm from the case wall. It needs the back off to eject.
- The USB connector's body is 0.8 mm from the display module's outline.
- Positions and outlines are checked. Part heights come from data sheets or typical values, and the real board has not been measured.

## Plates

- `ir_plate.part` goes over the mod port with the infrared module. It has a 5 x 3 mm opening over the LED and a 9 x 4 mm opening over the receiver.
- `camera_plate.part` goes over the camera (LI-OV5640-MIPI-AF), with a 9.6 mm square opening for its head. Its two screws sit diagonally, clear of the folded camera cable. It does not swap with the mod plates.
- `plate.part` is a blank plate for an empty mod port, in `blank_mod_plate.3mf`. The other print files hold the camera plate and the infrared plate.
- The lens sits almost flush with the back and has no cover, so it can get scratched.
- The infrared openings are open to dust. A film that lets infrared through can be glued behind them.
- The infrared and audio boards were checked from `modules/`.

## Guesses to replace

| What | Now | Where |
|---|---|---|
| Wi-Fi card | up to 3.9 mm above the board, no card chosen yet | `board.part` |
| Screen's flex, tails and driver board | opening behind the lower end of the screen, placed from Khadas's 3D model | `tray.part`, `driver.part` |
| Battery | 57 x 70 x 4.6 mm, plus 0.7 mm to swell and 4.5 mm spare length | `battery.part` |
| Height above the board | 5.8 mm (computer module 5.13 mm, from a copy of its data sheet) | `board.part` |
| Power switch tip | in the middle of a 1.35 mm high switch | `button.part` |
| Camera head and folded cable | calculated from the maker's drawing, to be checked with a test fold | `camera.part`, `camera_plate.part` |
| Way of making it | filament printer, PETG | every printed part |

## Chosen parts

- Screen: Khadas TS050, 68.3 x 122.45 x 2.91 mm. Its cables leave the bottom edge. It sits 3 mm below the middle so the picture is centred.
- Battery: 57 x 70 x 4.6 mm. The 60 x 92 x 5 mm pack does not fit together with the display board behind the screen.
- Our display driver board is not designed yet. The space for it is about 32 x 29 mm, on the back of the screen.

### Screen cables, from Khadas's 3D model `ts050-3d-v10.stp`

Seen from the back with the cable edge down. x is from the left glass edge, y is up from the cable edge, in mm.

| Cable | Where | Its connector on Khadas's board |
|---|---|---|
| Display, 12 wide | folds round the left side of the panel at x 2, y 16 to 28, and reaches in to x 9.9 | x 6.9 to 10.4, y 15.5 to 28.7 |
| Touch, 5.5 wide | x 19.4 to 24.9, folds at y 1.2, runs up the back and ends at y 38. It widens to 15 between y 12 and 23, with a chip | x 18.5 to 25.8, y 36 to 39.1 |

A third short strip, at x 53 to 58 and y 1 to 9.5, ends on the screen's own flex and does not need a connector.
The glass is 1.05 mm thick and the panel behind it is about 2 mm smaller on each side. These are drawing sizes, so check them on a real screen.

## Modules that cannot go in backwards

The connector allows it, so the outside of each module board has to prevent it. The `*_module.part` files are the largest outlines that fit.
Each has a long side that must be kept. Turned 180 degrees, it hits something:

| Module | Stopped by |
|---|---|
| Camera (J3) | raised wall at the top edge |
| Display (J4) | raised wall and standoff at the lower left |
| Audio (J5) | raised wall at the bottom edge |
| Mod port (J8) | the Wi-Fi card and its screw, so only while a card is fitted |

## Known problems

- The existing `display/` board does not fit: placed on J4, it covers about 10 mm of the Wi-Fi card, which stands higher than the connector's 1.5 mm gap.
- The battery wires are soldered to two pads. The serial connector is reached with the back off.
- Unplug the serial cable before you put the back on. The connector is 4.25 mm tall, but about 6.3 mm with the cable plugged in, and there is only 5.8 mm under the back.
- The positions of those pads, the serial connector and the coils can still move while the board is being routed.

## Opening it

Four flush M2 screws hold the back. They go into standoffs that also hold the board, so the board stays in place while you swap modules.

## Hardware

- 4 M2 heat-set inserts (3.2 mm holes, up to 5 mm deep)
- 4 M2 standoffs: 5 mm body, 3 mm stud, 4 mm across flats
- 4 M2 x 5 flat-head screws (back)
- 6 M2 x 3 screws (front frame)
- 4 M2 x 3 flat-head screws (plates)
- thin foam tape for the screen and battery
- foam or thin tape, 1 mm in total, above and below the speaker (above it, use a ring that is open in the middle)
- 1.5 mm pad under the free end of the audio board

Wi-Fi socket: TE 2199119-4, with a 1.5 mm soldered spacer (Wurth 9774015243R). The case leaves room for a screw head up to 5.5 mm wide, reaching 4.1 mm above the board.

The standoffs' studs reach only about 1.35 mm into the inserts, because the board takes up 1.65 mm. Use a 4 mm stud if you can find one.

## What sets the thickness

Screen 2.91, battery 4.6 plus 0.7 to swell, board 1.65 plus 1.8 below it, and 5.8 above it for the computer module (5.13). The rest is plastic and tape.

## Checked on the model only

- No overlaps between parts.
- Each turned module is blocked.
- The tray and the back need no print supports.
- Walls are at least 0.8 mm, apart from the battery shield and the ledge under the plates (0.6 mm), the lettering, and the edges of the countersunk holes.

Nothing has been printed. Strength, heat and drops are not checked. Have someone qualified check the battery space before use.
