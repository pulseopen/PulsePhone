<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pulsephone-dark.png">
  <img alt="PulsePhone logo" src="assets/pulsephone.png">
</picture>

# PulsePhone

PulsePhone is an open-source modular phone that you can repair and upgrade. It runs on a Variscite DART-MX8M-MINI module, and the other parts plug into the main board with the same Hirose DF40 connector.

| Top of the main board | Bottom |
|---|---|
| ![Main board, top](main_board/render_top.png) | ![Main board, bottom](main_board/render_bottom.png) |

![Exploded view of the whole phone](assets/exploded.png)

## Where it's at

Nothing from the current design has been ordered, built or printed yet.

- [Main board](main_board/): routed, order files ready.
- [Infrared](modules/ir_mod/) and [audio](modules/audio/) modules: order files ready.
- Display ([driver board](modules/display_er/), [plug board](modules/display_plug/)) and [camera](modules/camera/): laid out. I need to test fold the display cable before making its order files.
- [Case](case/): modelled around the EastRising ER-TFT050-10 screen.
- [Power-on guide](docs/): still being written.

## Building one

You need KiCad 10. The main board project is `main_board/pulsephone_main_board.kicad_pro`.

- To order the main board, follow [ORDER.md](main_board/ORDER.md).
- For the infrared and audio boards, see the [modules README](modules/README.md).
- Before printing the case, read its [README](case/README.md) and try the front frame on a real screen.

This is an untested design. Have someone qualified look over the boards and the battery space first.

## What's in here

```
main_board/          main board, order files, checks, simulation
modules/             plug-in boards
ordering/            infrared and audio on one panel, order files
case/                case for the EastRising screen
case_khadas_ts050/   older case for the Khadas screen
display/             earlier display board
footprints/, symbols/, 3dmodels/   KiCad libraries
custom_hardware/     1.8 mm spacer
docs/                guides
```

## History

<!-- TODO: add the work from before September 2025. -->

I started this repo in September 2025 with the first KiCad files and a battery module. That fall was the battery and USB board and the first display connections. Over the winter I redesigned the main board, wrote the [MBI-LITE](MBI-LITE.md) connector spec and worked out power and charging.

The main board and display module were finished in February and March 2026, and the first iMX93 board was ordered in April. Over the summer came a second revision with a mod port and an M.2 slot. In September I started moving to the DART-MX8M-MINI, and in December the new main board was routed and the modules and case were designed. Development was sped up with third-party tools, including AI-assisted ones.

The old iMX93 boards are saved under the tags `imx93-ordered` and `imx93-board`.

## Links

[Wiki](https://github.com/pulseopen/PulsePhone/wiki) · [Contributing](CONTRIBUTING.md) · [License (GPL v3.0)](LICENSE)
