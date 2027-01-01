# Flashable firmware images

These UF2 files are the images kept with the repository. Build output under
each source tree's `build/` directory is not committed.

| File | What it is | Source | License |
| --- | --- | --- | --- |
| [`buddy-1.0.4-patched.uf2`](buddy-1.0.4-patched.uf2) | Local Friend 1.0.4 image that advertises as `Buddy` | Built from [`../friend-xiao_nrf52840_ble_sense-1.0.4/`](../friend-xiao_nrf52840_ble_sense-1.0.4) | Compiled image: Omi MIT, Buddy MIT, Opus, battery Apache-2.0, Zephyr, nrfx, Nordic 5-Clause, picolibc |
| [`friend-xiao_nrf52840_ble_sense-1.0.4.uf2`](friend-xiao_nrf52840_ble_sense-1.0.4.uf2) | Upstream Friend 1.0.4 application | [BasedHardware/omi v1.0.4-firmware](https://github.com/BasedHardware/omi/releases/tag/v1.0.4-firmware) | Compiled image: Omi MIT, Opus, battery Apache-2.0, Zephyr, nrfx, Nordic 5-Clause, picolibc |
| [`Omi_DK2_v2.0.10.uf2`](Omi_DK2_v2.0.10.uf2) | Upstream DevKit 2.0.10 application | [BasedHardware/omi Omi_DK2_v2.0.10](https://github.com/BasedHardware/omi/releases/tag/Omi_DK2_v2.0.10) | Compiled image: Omi MIT, Opus, battery Apache-2.0, Zephyr, nrfx, Nordic 5-Clause, picolibc |
| [`bootloader0.9.0.uf2`](bootloader0.9.0.uf2) | Adafruit nRF52 UF2 bootloader 0.9.0, as published by Omi | [BasedHardware/omi v2.0.1-Omi](https://github.com/BasedHardware/omi/releases/download/v2.0.1-Omi/bootloader0.9.0.uf2) | MIT, Copyright (c) 2016 Adafruit Industries ([LICENSE.Adafruit](LICENSE.Adafruit)) |

[`LICENSE`](LICENSE) is the MIT text for the Omi application code and the
Buddy patches. The other notices required for the compiled application images
are in [`licenses/`](licenses):

- [`Apache-2.0.txt`](licenses/Apache-2.0.txt) — battery library and Zephyr
- [`nrfx-BSD-3-Clause.txt`](licenses/nrfx-BSD-3-Clause.txt) — nrfx
- [`Nordic-5-Clause.txt`](licenses/Nordic-5-Clause.txt) — SoftDevice Controller, MPSL, Oberon, and related Nordic libraries
- [`COPYING.NEWLIB`](licenses/COPYING.NEWLIB) — picolibc / newlib

The repository [`NOTICE`](../../../NOTICE) collects the same notices,
including the Opus BSD-3-Clause text.

On a bare Seeed XIAO nRF52840 Sense, leave the factory bootloader in place.
Do not copy `bootloader0.9.0.uf2` onto that board. [../README.md](../README.md)
has the flash sequence.
