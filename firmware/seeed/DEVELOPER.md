# Build the Seeed firmware on a Mac

Both trees in this folder are Zephyr applications. They build with nRF Connect SDK **2.7.0**, and the image to copy onto the board is `zephyr.uf2`. A newer SDK uses a different board name and Kconfig set.

| Directory | What it is | Bluetooth name |
| --- | --- | --- |
| [`friend-xiao_nrf52840_ble_sense-1.0.4/`](friend-xiao_nrf52840_ble_sense-1.0.4) | Friend 1.0.4, the bare XIAO nRF52840 Sense image | `Buddy` |
| [`Omi_DK2_v2.0.10/`](Omi_DK2_v2.0.10) | DevKit 2.0.10, the image in `Omi_DK2_v2.0.10.uf2` | `Omi DevKit 2` |

Flashing, the SoftDevice check, and recovery of a broken bootloader are in [README.md](README.md). Licenses for these trees and the kept UF2s are in that README and in the repository [NOTICE](../../NOTICE).

## Install the tools

The toolchain bundle includes CMake, Ninja, the Arm compiler, Python, `west`, and `dtc`. Git comes from the Xcode command line tools. SEGGER J-Link is only needed for the SWD recovery in README section 6. UF2 builds and drag-and-drop flashing do not use it.

### 1. Git

```bash
xcode-select --install
git --version
```

### 2. nrfutil

Install Nordic’s current `nrfutil` (7 or newer). Homebrew’s `nrfutil` cask is the old 1.x tool and has no `sdk-manager` command.

```bash
curl -fL https://files.nordicsemi.com/artifactory/swtools/external/nrfutil/executables/universal-apple-darwin/nrfutil -o nrfutil
chmod +x nrfutil
sudo mv nrfutil /usr/local/bin/nrfutil
xattr -d com.apple.quarantine /usr/local/bin/nrfutil 2>/dev/null || true
nrfutil --version
```

`xattr` clears the quarantine flag macOS puts on a downloaded binary. `No such xattr: com.apple.quarantine` means the flag was never set; the `|| true` keeps that message from stopping the script. `nrfutil --version` should report a 7.x or 8.x version and a `universal-apple-darwin` or `aarch64-apple-darwin` host.

The product page, if you would rather download it by hand, is [nRF Util](https://www.nordicsemi.com/Products/Development-tools/nRF-Util).

### 3. nRF Connect SDK 2.7.0

```bash
nrfutil install sdk-manager
nrfutil sdk-manager search
nrfutil sdk-manager install v2.7.0
```

`search` should list `v2.7.0` before you install it. The install downloads the SDK and its matching toolchain and takes several minutes.

On a Mac the only allowed location is `/opt/nordic/ncs/` for the SDK and `/opt/nordic/ncs/toolchains/` for the toolchain. The first install asks for an administrator password so it can create `/opt/nordic/ncs`. Enter that password at the prompt. Leave `sudo` off the `nrfutil` command itself; running the whole command as root leaves the tree owned by root and later builds fail.

When it finishes, `/opt/nordic/ncs/v2.7.0` contains the SDK, including Zephyr.

### 4. Open a toolchain shell

`west` has to come from this toolchain. A normal Terminal window does not have it on `PATH`.

```bash
nrfutil sdk-manager toolchain launch --ncs-version v2.7.0 --shell
```

That starts a new shell and puts `west` on `PATH`. It does not set `ZEPHYR_BASE`. Set that yourself in the same shell, then check both:

```bash
export ZEPHYR_BASE=/opt/nordic/ncs/v2.7.0/zephyr
west --version
echo "$ZEPHYR_BASE"
west topdir
```

`west topdir` should print `/opt/nordic/ncs/v2.7.0`. Run every `west build` below from a shell prepared this way. Open a new toolchain shell and export `ZEPHYR_BASE` again each time you come back.

## Build Friend 1.0.4

From the toolchain shell, in the `seeed` directory:

```bash
cd friend-xiao_nrf52840_ble_sense-1.0.4
west build -b xiao_ble/nrf52840/sense -d build --pristine
```

The board target on SDK 2.7.0 is `xiao_ble/nrf52840/sense`. Leave `--sysbuild` off. The tree has no devicetree overlay; `prj.conf` is picked up on its own.

`prj.conf` sets `CONFIG_BT_PERIPHERAL_PREF_TIMEOUT=500` (5 seconds). Zephyr's default is 42 (420 ms), which drops the link after a short stall and makes the first Listen start take a long time.

The image is `build/zephyr/zephyr.uf2`.

## Build DevKit 2.0.10

This configuration is the one that produced `Omi_DK2_v2.0.10.uf2`: `prj_xiao_ble_sense_devkitv2-adafruit.conf` and `overlay/xiao_ble_sense_devkitv2-adafruit.overlay`.

`CMakeLists.txt` sets a fallback board, `seeed_xiao_nrf52840_sense`, which SDK 2.7.0 does not ship. Passing `-b` overrides that fallback.

```bash
cd Omi_DK2_v2.0.10
west build -b xiao_ble/nrf52840/sense \
  -d build/build_xiao_ble_sense_devkitv2-adafruit --pristine -- \
  -DCONF_FILE=prj_xiao_ble_sense_devkitv2-adafruit.conf \
  -DDTC_OVERLAY_FILE="$PWD/overlay/xiao_ble_sense_devkitv2-adafruit.overlay" \
  -DCMAKE_BUILD_TYPE=Debug
```

The image is `build/build_xiao_ble_sense_devkitv2-adafruit/zephyr/zephyr.uf2`.

The same tree has DevKit 1 configs (`prj_xiao_ble_sense_devkitv1.conf` and `prj_xiao_ble_sense_devkitv1-spisd.conf`). Those build different images from the 2.0.10 UF2. Swap `CONF_FILE` and `DTC_OVERLAY_FILE` to the matching pair, and use another `-d` directory, if you want one of those.

### Bare Sense, no SD card

`prj_xiao_ble_sense_devkitv2-adafruit.conf` sets `CONFIG_OMI_ENABLE_OFFLINE_STORAGE=y`. `main()` mounts the SD card before it starts Bluetooth and returns if the mount fails, so a bare Sense with this stock config never advertises. For a board with no card, set this and build again:

```
CONFIG_OMI_ENABLE_OFFLINE_STORAGE=n
```

## Copy the image onto the board

Double-click the reset button so the volume `/Volumes/XIAO-SENSE` appears. Read `INFO_UF2.TXT` on that volume and continue only when `SoftDevice` names a version. Then copy the UF2. macOS often reports that the copy failed because the board ejects itself mid-transfer; that message is expected. [README.md](README.md) has the full sequence.

Friend:

```bash
cp build/zephyr/zephyr.uf2 /Volumes/XIAO-SENSE/
```

`friend-xiao_nrf52840_ble_sense-1.0.4/build.sh` runs that copy. It does not configure or compile.

DevKit 2:

```bash
./flash.sh
```

`flash.sh` copies `build/build_xiao_ble_sense_devkitv2-adafruit/zephyr/zephyr.uf2` and exits if that file or the volume is missing.
