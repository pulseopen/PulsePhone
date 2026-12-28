![PulsePhone logo](assets/pulsephone.png)

# PulsePhone

> A modular, open-source phone built for repair, upgrades and hardware freedom.

PulsePhone runs on the Variscite **DART-MX8M-MINI** system-on-module. Every subsystem plugs into the main board through the same **Hirose DF40** connector, so modules can be swapped and developed on their own.

| Main board, top | Main board, bottom |
|---|---|
| ![Main board top](main_board/render_top.png) | ![Main board bottom](main_board/render_bottom.png) |

![Case](case/case_overview.png)

## Status

**Designed, not yet built.** No board from the current design has been ordered or tested, and nothing for the case has been printed.

| Part | Where | State |
|---|---|---|
| Main board | [main_board/](main_board/) | Routed, last fix being finalised. Order files to follow |
| Infrared module | [modules/ir_mod/](modules/ir_mod/) | Laid out, with order files |
| Audio module | [modules/audio/](modules/audio/) | Laid out, with order files |
| Display adapter | [modules/display_adapter/](modules/display_adapter/) | Schematic only, waiting on screen measurements |
| Display module | [display/](display/) | Earlier board, does not fit the current case |
| Camera module | [modules/camera/](modules/camera/) | In progress |
| Case | [case/](case/) | Modelled, fit still to be checked against real parts |
| Power-on guide | [docs/](docs/) | In progress |

## Repository layout

```
main_board/    schematic, board, order files, parts list, review and simulation
modules/       plug-in modules and their order files
display/       earlier display module
case/          3D model and print files
footprints/  symbols/  3dmodels/    KiCad libraries
custom_hardware/    1.8 mm spacer
docs/          guides
MBI-LITE.md    module connector specification
```

## How to build

1. Open the projects in **KiCad 10**. The main board is `main_board/pulsephone_main_board.kicad_pro`.
2. Do not order the main board yet. See [main_board/README.md](main_board/README.md).
3. Order the infrared and audio boards with [modules/README.md](modules/README.md).
4. Read [case/README.md](case/README.md) before printing. The screen cables should be measured first.

Have someone qualified check the boards and the battery space before you build or use them.

## History

<!-- TODO: add the work from before September 2025. -->

- **September 2025:** repository started, first KiCad files and the battery module.
- **October and November 2025:** battery and USB module routed, MIPI display connections, first display folder.
- **December 2025 and January 2026:** main board redesign, the MBI-LITE connector specification, power management and charging.
- **February and March 2026:** main board and display module finished, audio module started, move to 4 layers.
- **April 2026:** first iMX93 revision ordered.
- **June to August 2026:** second revision, mod port, M.2 slot, custom spacer.
- **September and October 2026:** switch to the DART-MX8M-MINI.
- **December 2026:** DART-MX8M-MINI main board routed, plug-in modules and case designed.

Development was sped up with third-party tools, including AI-assisted ones.

The earlier iMX93 boards are kept under two tags: `imx93-ordered` (April 2026) and `imx93-board` (the last version, August 2026).

## More

- [Wiki](https://github.com/pulseopen/PulsePhone/wiki)
- [MBI-LITE module connector specification](MBI-LITE.md)
- [Contributing](CONTRIBUTING.md)

## License

Hardware released under the [GNU GPL v3.0](LICENSE).
