# Flash Omi onto a Seeed XIAO nRF52840 Sense (macOS)

Plan for putting Omi DevKit firmware on a bare [Seeed Studio XIAO nRF52840 Sense](https://wiki.seeedstudio.com/XIAO_BLE/) from a Mac, then pairing it with Mobido.

Done when a BLE scan shows a device named `Buddy`, `Friend`, or `Omi` advertising audio service `19b10000-e8f2-537e-4f6c-d104768a1214`, and Mobido can connect. The local Friend 1.0.4 image advertises as `Buddy`. Stock DevKit images still use `Friend`. Mobido treats those names as an Omi (`src/protocol/uuids.ts`).

## What the board is

The XIAO nRF52840 Sense is the microcontroller inside Omi DevKit 1 and DevKit 2. A bare Sense already has:

- Nordic nRF52840 and a UF2 bootloader with SoftDevice S140 7.3.0
- Onboard PDM microphone and LSM6DS3TR-C IMU
- A tiny reset button on the USB-C end, a user LED, and a charge LED
- USB mass-storage flashing. No J-Link, no Arduino IDE, and no nRF Connect are required for the first attempt

Omi’s consumer pendant (CV1) is a different board. Its `merged.hex` / `merged_CPUNET.hex` files and J-Link scripts do not belong on this module.

DevKit 2 firmware expects this MCU on a carrier: external microphone enable pins, button, haptic, speaker, battery sense, and an SD card. The prebuilt image can still boot on a bare Sense. Button, haptic, speaker, battery, and the onboard microphone will not match that carrier until the devicetree overlay is changed. Pairing can succeed while captured audio is silence.

## Files

Kept UF2 images are in [`releases/`](releases/README.md).

| File | Role |
| --- | --- |
| Newest DevKit 2 `.uf2` | Application to copy onto the board. As of September 2026 that asset is [`Omi_DK2_v2.0.10.uf2`](https://github.com/BasedHardware/omi/releases?q=release_firmware+DK2). A copy is in [`releases/Omi_DK2_v2.0.10.uf2`](releases/Omi_DK2_v2.0.10.uf2). Confirm the newest `release_firmware DK2` asset before downloading a newer one. |
| [`Omi_DK2_v2.0.10/`](Omi_DK2_v2.0.10) | Source for that UF2. `omi/firmware/devkit` at tag [`Omi_DK2_v2.0.10`](https://github.com/BasedHardware/omi/tree/b6ed65399e975915544120f1c7d485cebf781971/omi/firmware/devkit) (`b6ed653`). The shipped image is preset `build_xiao_ble_sense_devkitv2-adafruit`. |
| [`friend-xiao_nrf52840_ble_sense-1.0.4/`](friend-xiao_nrf52840_ble_sense-1.0.4) | Source for the DK1 UF2. `firmware/firmware_v1.0` at tag [`v1.0.4-firmware`](https://github.com/BasedHardware/omi/tree/58407fb0c4b07d81e6b0b45ee345f02053a40606/firmware/firmware_v1.0) (`58407fb`). |
| Factory Seeed bootloader | Already on the board. Leave it there. |
| [`releases/bootloader0.9.0.uf2`](releases/bootloader0.9.0.uf2) | Skip. Official flash docs list it as the first step. On a bare Sense it replaces the factory bootloader with a 69 KB image that does not contain SoftDevice S140. `INFO_UF2.TXT` then says `SoftDevice: not found`, and every reset returns to the bootloader ([omi#6000](https://github.com/BasedHardware/omi/issues/6000)). |

## 1. Prepare the Mac

1. Use a data USB-C cable plugged straight into the Mac. A charge-only cable or a hub often never mounts the drive.
2. Have a pin or SIM tool ready. The reset button is small and sits beside the USB-C connector.
3. Use [`releases/Omi_DK2_v2.0.10.uf2`](releases/Omi_DK2_v2.0.10.uf2), or download a newer DevKit 2 `.uf2` from the releases page above into `~/Downloads`.

## 2. Enter the bootloader and check SoftDevice

1. Plug in the XIAO.
2. Double-click reset quickly. A slow double-click is a normal reset and does not mount a drive.
3. Finder should show a volume named `XIAO-SENSE` (`/Volumes/XIAO-SENSE`). The non-Sense XIAO uses `XIAO-BOOT`; this plan is for the Sense.
4. Open `INFO_UF2.TXT` on that volume. Continue only when `SoftDevice` names a version (factory boards report S140 7.3.0). If it says `not found`, stop and recover the factory bootloader (below) before copying any application.

## 3. Copy the firmware

Drag the `.uf2` onto `XIAO-SENSE`, or:

```bash
cp releases/Omi_DK2_v2.0.10.uf2 /Volumes/XIAO-SENSE/
```

The volume ejects itself when the copy finishes, and the board reboots into the application. macOS often reports that the transfer did not complete (Finder error -36, or a “transfer incomplete” dialog). That message is expected: the drive disappears mid-copy because the bootloader resets. Wait about 30 seconds, then check that `/Volumes/XIAO-SENSE` is gone.

If the volume is still there, open `INFO_UF2.TXT` again. A lingering drive with `SoftDevice: not found` means the application never started.

## 4. Confirm it advertises

Scan from Mobido, or from any BLE scanner:

- Name: `Buddy` (local Friend 1.0.4 image), `Friend` (DevKit 2 stock image), or `Omi`
- Service: `19b10000-e8f2-537e-4f6c-d104768a1214`

Then connect in Mobido and start Listen. A successful pair with silent audio means the radio path is fine and the microphone overlay still describes the DevKit carrier, not the Sense’s onboard PDM mic. That is a firmware-overlay follow-up, not a failed flash.

Unplug USB before judging a “dead” board. DevKit release notes say a USB cable can block the boot sequence.

## 5. If nothing advertises, rebuild with offline storage off

Stock `Omi_DK2_v2.0.10.uf2` mounts an SD card before it starts Bluetooth. A missing or unreadable card makes `main()` return, so the board never advertises and the LEDs stay dark ([omi#9771](https://github.com/BasedHardware/omi/issues/9771)). A bare Sense has no SD card, so this is the likely result of step 4.

Rebuild the DevKit tree (not `omi/firmware/omi`) with Nordic Connect SDK **2.7.0**:

1. Install the [nRF Connect for VS Code](https://docs.nordicsemi.com/bundle/ncs-latest/page/nrf/installation/install_ncs.html) extension and the 2.7.0 SDK plus toolchain. The consumer tree uses SDK 2.9.0 and is the wrong project for this board.
2. Open [`Omi_DK2_v2.0.10/`](Omi_DK2_v2.0.10) in this folder (`omi/firmware/devkit` at tag `Omi_DK2_v2.0.10`).
3. In `prj_xiao_ble_sense_devkitv2-adafruit.conf`, set `CONFIG_OMI_ENABLE_OFFLINE_STORAGE=n`.
4. Add a build configuration with board target `xiao_ble/nrf52840/sense` and the DevKit 2 Adafruit overlay that `CMakePresets.json` already names: `overlay/xiao_ble_sense_devkitv2-adafruit.overlay`. Later upstream renamed that file to `xiao_ble_sense_devkitv2-adafruit_module.overlay`; this snapshot still uses the name without `_module`.
5. Build. The image is `zephyr.uf2` under `Omi_DK2_v2.0.10/build/<preset>/zephyr/`.
6. Double-click reset again and copy that `zephyr.uf2` the same way as step 3.

The reporter of omi#9771 saw the rebuilt image advertise as `Friend` immediately, with the same audio service.

`omi/firmware/scripts/build-firmware-in-docker.sh` builds this board in a Zephyr container, but it still enables offline storage and points at the older overlay path. Use it only after those two settings match the steps above.

## 6. If the board only ever shows up as a drive

| What you see | What to do |
| --- | --- |
| No volume after a double-click | Faster double-click, a different data cable, a port on the Mac itself. Single-click reset, unplug, and try again. |
| Volume stays mounted and `SoftDevice` is present | The `.uf2` did not land. Copy it again. Ignore the Mac “incomplete” dialog and wait for the eject. |
| `SoftDevice: not found` | Factory SoftDevice is gone, usually because `bootloader0.9.0.uf2` was copied. UF2 copies cannot put it back. Restore `Seeed_XIAO_nRF52840_Sense_bootloader-0.6.1_s140_7.3.0.hex` over SWD (pads on the back of the module) with OpenOCD or J-Link, including a mass erase so a bad application cannot overwrite the bootloader again. Seeed documents the wiring on the [XIAO nRF52840 wiki](https://wiki.seeedstudio.com/XIAO_BLE/). |
| Serial port vanishes after a flash | Double-click reset. The application and the bootloader use different USB identities; the bootloader is the one that mounts `XIAO-SENSE`. |

## Out of scope for this board

- Consumer CV1 flashing (`JLinkExe`, `program_net.jlink`, `program_app.jlink`)
- OTA from the Omi phone app, which needs a device that already runs firmware
- DK1 `friend-xiao_nrf52840_ble_sense-1.0.4.uf2`, which is older and is the image that fails to boot in omi#6000 when paired with `bootloader0.9.0.uf2`

## License

The firmware source trees come from [BasedHardware/omi](https://github.com/BasedHardware/omi) under the MIT License. Each source tree keeps its own `LICENSE` and `ORIGIN.txt`. The kept binaries and their notices are in [`releases/`](releases/README.md).

Those trees also vendor Opus 1.2.1 (BSD-3-Clause) and a battery library (Apache License 2.0). The kept application UF2s are compiled images and also include Zephyr, nrfx, Nordic 5-Clause libraries, and picolibc. `releases/bootloader0.9.0.uf2` is the Adafruit nRF52 bootloader (MIT). The collected notices are in the repository [`NOTICE`](../../NOTICE).
