# PulsePhone case

Fits the EastRising ER-TFT050-10 5 inch touch screen. The older version for the Khadas TS050 is in `case_khadas_ts050/`.

Don't print the whole set yet. Print the front frame first and try it with a real screen, because I don't know how tightly the screen's tails will fold.

Size: 78.5 x 139.7 x 22.1 mm. Board data: `main_board/`.

## Layers, from the front

1. Front frame, the only part that changes with another screen
2. Screen
3. Tray, with a walled battery bay
4. Battery, then a printed shield that separates it from the board
5. Main board, with its parts facing the back
6. Back cover, with swappable plates over the camera and the mod port

With the back off you can reach the modules, the SD card, the Wi-Fi card and the boot switch (SW2).

## Files

The STEP file, the picture and the files for the camera in `modules/` still show the earlier camera board with the folded cable. The printed parts are the same for both.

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
- `camera_plate.part` goes over the camera (LI-OV5640-MIPI-AF), with a 9.6 mm square opening for its head. Its two screws sit diagonally, beside the camera board. It does not swap with the mod plates.
- `plate.part` is a blank plate for an empty mod port, in `blank_mod_plate.3mf`. The other print files hold the camera plate and the infrared plate.
- The lens sits almost flush with the back and has no cover, so it can get scratched.
- The infrared openings are open to dust. A film that lets infrared through can be glued behind them.
- The infrared and audio boards were checked from `modules/`.

## Still guessed

| What | Now | Where |
|---|---|---|
| Wi-Fi card | up to 3.9 mm above the board, no card chosen yet | `board.part` |
| Screen's tails and the display flat cable | placed from the maker's drawing and the board layouts, bends estimated | `tray.part`, `cable.part` |
| Battery | 57 x 70 x 4.6 mm, plus 0.7 mm to swell and 4.5 mm spare length | `battery.part` |
| Height above the board | 5.8 mm (computer module 5.13 mm, from its V3 data sheet, page 92. Placed with Variscite's 3D model, V3.1) | `board.part` |
| Power switch tip | in the middle of a 1.35 mm high switch | `button.part` |
| Camera head and flat cable | sizes from the maker's 3D file, not measured on a real camera. The lens ends 0.5 mm below the back | `camera.part`, `camera_plate.part` |
| Way of making it | filament printer, PETG | every printed part |

## Chosen parts

- Screen: EastRising ER-TFT050-10 with touch, 70.5 x 133 x 3.74 mm. Its tails leave the bottom edge.
- Battery: 57 x 70 x 4.6 mm. The 60 x 92 x 5 mm pack does not fit together with the display board behind the screen.
- Display boards: `modules/display_er` (behind the screen) and `modules/display_plug` (on J4), joined by a 30-way 0.5 mm flat cable, 15.5 mm wide.
- Camera: `modules/camera_spacer` goes on J3 and `modules/camera` on top of it. The camera plugs in from below, so its cable lies flat between the two boards. Its head rests on the main board on an insulating pad, 1.7 mm thick at most including its adhesive.

### How the screen is held

- Front frame: the glass drops in from the front and is taped to a ledge behind its edge (0.3 mm of tape, on the touch sensor's rim). There is 0.3 mm between the glass and the frame all round.
- Tails: both leave the bottom end and fold onto the back of the screen. A slot 52 mm wide, hidden behind a 1.2 mm front lip, leaves about 1.6 mm past the glass for the fold.
- Display driver board: lies on the tray's floor, over an opening for the tails. Low ribs place it on all sides. Hold it down with thin double-sided tape on the wide strip of floor at its left.
- Tails: they fold up behind the screen, turn over the top edge of the driver board through a 2.5 mm slot, and plug in from above. Fit them before the main board.
- Flat cable: from the driver board round the bottom edge of the main board to the plug board. It has about 1 mm to the main board and 1 mm to the case wall. Its right edge passes about 0.25 mm beside the display tail's connector, so keep it straight.

### The screen, from page 7 of its data sheet

| What | Size |
|---|---|
| Glass | 133 x 70.5 x 1.1 mm |
| Touch sensor | 123.4 x 69.5 mm, starts 4.8 mm from the tail end |
| Panel | 117.43 x 64.6 mm |
| Whole stack | 3.74 +/- 0.2 mm (the case leaves 4.24) |
| Display tail | 30 contacts, 0.5 mm pitch, about 15.5 mm wide, reaches 78 mm past the glass |
| Touch tail | 6 contacts, about 3.5 mm wide, reaches 54 mm past the glass |

The folds are calculated, not tried. Behind the screen there is 1.7 mm for the tails. The touch tail's chip area is up to 1.5 mm thick, so a screen at the thick end of its tolerance leaves no spare room there. Measure this on the first screen.

## Modules that cannot go in backwards

The connector allows it, so the outside of each module board has to prevent it. The files in `modules/` are the largest outlines that fit, except for the camera: its board now sits higher, on a spacer, and its outline is in `modules/camera`.
Each has a long side that must be kept. Turned 180 degrees, it hits something:

| Module | Stopped by |
|---|---|
| Camera (J3) | raised wall at the top edge, but only just: the wall is 3.9 mm high and the board sits at 3.6 mm. Turned round, its contacts can touch, and the back does not close. No supply reaches the camera board that way |
| Display (J4) | raised wall and standoff at the lower left |
| Audio (J5) | raised wall at the bottom edge |
| Mod port (J8) | the Wi-Fi card and its screw, so only while a card is fitted |

## Known problems

- The USB-C socket sits about 3.8 mm inside the edge. Check that your cable reaches.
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
- 6 M2 x 3 screws (front frame), no longer
- 4 M2 x 3 flat-head screws (plates)
- thin foam tape for the screen and battery
- foam or thin tape, 1 mm in total, above and below the speaker (above it, use a ring that is open in the middle)
- 1.5 mm pad under the free end of the audio board

Wi-Fi socket: TE 2199119-4, with a 1.5 mm soldered spacer (Wurth 9774015243R). The case leaves room for a screw head up to 5.5 mm wide, reaching 4.1 mm above the board.

The standoffs' studs reach only about 1.35 mm into the inserts, because the board takes up 1.65 mm. Use a 4 mm stud if you can find one.

## What sets the thickness

Screen 3.74 plus 0.5 behind it, battery 4.6 plus 0.7 to swell, board 1.65 plus 1.8 below it, and 5.8 above it for the computer module (5.13). The rest is plastic and tape.

## Only checked in the model

- No overlaps between parts.
- Each turned module is blocked.
- The front frame (printed front face up), the tray and the back need no print supports.
- The tip of each frame screw hole almost touches the hidden corner of the glass pocket.
- Walls are at least 0.75 mm, apart from the battery shield and the ledge under the plates (0.6 mm), the lettering, and the edges of the countersunk holes.

Nothing has been printed. Strength, heat and drops are not checked. Have someone qualified check the battery space before use.
