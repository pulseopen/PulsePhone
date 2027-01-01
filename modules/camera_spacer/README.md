# Camera spacer

Goes between J3 on the main board and the [camera board](../camera/). It lifts the camera board by 2.1 mm, so that the camera's cable can lie flat under it. KiCad's checks pass, but nothing has been built.

![Top](camera_spacer-top.png)

- 11.2 x 7.0 x 0.6 mm, 2 layers, no parts except the two connectors.
- Underneath: plug DF40C-34DP-0.4V(51). On top: socket DF40C-34DS-0.4V(51), the same type as J3.
- Every contact goes straight up to the same contact, so the spacer works either way round.
- It is smaller than PCBWay assembles on its own, so order it on a panel.

`python modules/tools/make_camera_spacer.py` draws the schematic and the board. Use KiCad's Python.
