# Linux device tree (draft)

The device tree tells Linux what is wired to which pin of the computer module. This one was written from the main board's netlist. **It compiles, but nothing has been booted yet, because no board exists.**

| File | What it covers |
|---|---|
| `imx8mm-pulsephone.dts` | Main board: serial console, SD card, eMMC, USB-C, Wi-Fi/Bluetooth slot, battery gauge, sound, power button |
| `imx8mm-pulsephone-display-er.dtso` | EastRising screen and touch (J4) |
| `imx8mm-pulsephone-camera-ov5640.dtso` | Leopard camera (J3) |
| `imx8mm-pulsephone-ir.dtso` | Infrared module (J8) |
| `er-tft050-10-panel.patch` | Teaches the kernel's ILI9881C driver this screen |
| `pulsephone.config` | Kernel drivers that Variscite's configuration leaves out |

The `.dtso` files are overlays, one per plug-in module. For the first boot use only the main board file. Add one module at a time after that.

## Build

Base: Variscite's kernel, [varigit/linux-imx](https://github.com/varigit/linux-imx), branch `6.6-2.2.x-imx_var01`, commit `6165ba5f89b1`. It holds the module's own file, `imx8mm-var-dart.dtsi`.

1. Apply the screen patch from the kernel folder: `git am er-tft050-10-panel.patch`. Without it everything works except the screen.
2. Copy the `.dts` and `.dtso` files to `arch/arm64/boot/dts/freescale/` and `pulsephone.config` to `arch/arm64/configs/`.
3. Add to the `Makefile` in that `freescale` folder:

   ```make
   DTC_FLAGS_imx8mm-pulsephone := -@
   dtb-$(CONFIG_ARCH_MXC) += imx8mm-pulsephone.dtb

   imx8mm-pulsephone-full-dtbs := imx8mm-pulsephone.dtb \
   	imx8mm-pulsephone-display-er.dtbo \
   	imx8mm-pulsephone-camera-ov5640.dtbo \
   	imx8mm-pulsephone-ir.dtbo
   dtb-$(CONFIG_ARCH_MXC) += imx8mm-pulsephone-full.dtb
   ```

4. Build:

   ```sh
   export ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-
   make imx8_var_defconfig pulsephone.config
   make -j$(nproc) Image modules dtbs
   ```

5. Tell U-Boot to load `imx8mm-pulsephone.dtb`. In Variscite's U-Boot this should be the `fdt_file` variable. Check with `printenv`.

## Bus addresses

| Bus | Device | Address |
|---|---|---|
| I2C2 (called "I2C3" on the schematic) | battery gauge MAX17048 | 0x36 |
| I2C2 | touch GT911 | 0x5D |
| I2C4 | camera OV5640 | 0x3C |

## Set on purpose

- SD card stays at 3.3V (`no-1-8-v`), because its power can't be switched off to leave the 1.8V modes.
- The watchdog resets the chip internally, because its output pin is not connected.
- USB-C is device only: the board can't give out 5V.
- CPU limited to 1.2 GHz and backlight starting at 60 %, to spare the battery on the first boards. The backlight can still be turned up to 100 % by software.
- Ethernet, the module's own Wi-Fi and sound chip, and the LVDS bridge are off. The module is meant to be one without them.
- The microphone pins on J5 are left alone, since version 1 has no microphone.

## Checked

- All four files compile, and the overlays apply together, with no warnings that Variscite's own board file doesn't also give.
- No chip pin is claimed twice, with and without the modules.
- Every pin was compared with the main board netlist and with the pin table in Variscite's [data sheet for the V3 module](https://variscite.com/wp-content/uploads/2026/12/DART-MX8M-MINI_V3_Datasheet.pdf).
- The kernel's own rule files (dt-schema) find no fault in the parts added here, except for three camera properties that only NXP's driver uses.

## Not checked, or known not to work yet

1. **Screen timing is a guess.** The start-up commands are the seller's, all 186 of them, copied without changes. Their file gives no timing, so the patch uses that of another 5 inch 720x1280 panel with the same controller (`lhr050h41`): 62 MHz, about 60 pictures a second. If the picture rolls, flickers or is shifted, change `er_tft050_10_default_mode` first.
2. **TPM chip.** It is optional on the V3 module and not covered here. A module that has it also needs Variscite's `imx8mm-var-dart-tpm.dtso`.
3. **Full kernel build.** The configuration, the device tree files, and the screen, battery gauge, sound chip and infrared sender drivers were compiled with the steps above. The whole kernel was not.
4. **Reboot may still hang.** Firmware that runs before Linux also takes part in a reboot, and this file can't change that. If it hangs, hold the power button.
5. **SD card detection** assumes the socket pulls the pin low with a card in. If the card isn't found, replace `cd-gpios` with `broken-cd`.
6. **Sound.** The path that turns the amplifier on is only known to compile. If the sound card is missing, delete the `aux-devs`, `widgets` and `routing` lines first. The master clock is 256 times the sample rate.
7. **Wi-Fi link tuning** (`tx-deemph`) is Variscite's for their own board. The card also needs its firmware files from linux-firmware.
8. **Camera.** Leopard's camera may answer at 0x36 instead of 0x3C. The receiver timing is Variscite's for the same sensor. No autofocus. The camera stays powered once Linux has found it.
9. **Touch** may be rotated or mirrored. Fix it with `touchscreen-inverted-x`, `-inverted-y` or `-swapped-x-y`.
10. **Sleep** has not been looked at.

## First boot: what to look for

On the serial console (115200 baud, J2):

```sh
cat /proc/device-tree/model            # PulsePhone main board
ls /dev/mmcblk*                        # SD card and eMMC
i2cdetect -y 1                         # 36 or UU: battery gauge (bus 1 is I2C2)
cat /sys/class/power_supply/*/capacity # battery percent
lspci; lsusb                           # Wi-Fi card and its Bluetooth
aplay -l                               # PulsePhone sound card
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq  # 1200000
```
