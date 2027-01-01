# Buddy case (Omi / Friend classic triangle)

Printable enclosure source from Omi `triangle v1` (original Friend case).

A second shell, with the lanyard loop turned vertical on the tip opposite USB and switch, is in [`../angel-top-hook/`](../angel-top-hook/README.md).

## Origin and license

These files come from [BasedHardware/omi](https://github.com/BasedHardware/omi) `omi/hardware/triangle v1`. The STEP files and the Bambu Studio project match that tree. The STLs in this folder are rotated so the large faces print on the bed.

The upstream design is under the MIT License, Copyright (c) 2024 Based Hardware Contributors. Local additions in this folder are the print-oriented STLs, PrusaSlicer configs, G-code, and print photos, under the MIT License, Copyright (c) 2026 Mike Prince. See [`LICENSE`](LICENSE).

## Files

- `base/base.stl` — case bottom, oriented with the outer back on the bed
- `top_cover/top_cover.STL` — lid, oriented with the outer face and three holes on the bed
- `3d_printing/bambu-3mfs/enclosure.3mf` — original Bambu Studio project
- `3d_printing/bambu_profile/` — custom Bambu print profile
- `prusaslicer/mk3s-0.4-pla-enclosure.ini` — flattened PrusaSlicer config for 0.4 mm nozzle
- `prusaslicer/base-mk3s-0.4.3mf` — case with a lanyard support enforcer and USB/switch support blockers
- `prusaslicer/make-base-3mf.py` — rebuilds that 3MF from `base/base.stl`
- `prusaslicer/mk3s-0.8-pla-enclosure.ini` — flattened PrusaSlicer config for 0.8 mm nozzle
- `gcode/` — ready-to-print PLA G-code

STEP sources sit next to the STLs in the original CAD pose. The STLs are rotated so the large faces print on the bed: the case cavity opens upward, and the lid snap pads face upward. The original Bambu project uses that same print orientation.

## Prusa MK3S + 0.4 mm nozzle G-code (1.75 mm PLA)

Sliced with PrusaSlicer 2.9.8 for **Original Prusa i3 MK3S & MK3S+** with the stock **0.4 mm** nozzle:

| File | Filament | Time (est.) |
|------|----------|-------------|
| `gcode/base-mk3s-0.4-pla.gcode` | ~5.3 g | ~43m |
| `gcode/top_cover-mk3s-0.4-pla.gcode` | ~3.7 g | ~31m |

Settings:

- Printer: `Original Prusa i3 MK3S & MK3S+` (`M862.3 P "MK3S"`, `M862.1 P0.4`)
- Print profile base: `0.15mm QUALITY @MK3`
- Filament: `Prusament PLA` — 1.75 mm PLA, 215 °C first layer, 210 °C after, bed 60 °C
- Layer height: 0.15 mm (0.2 mm first layer)
- Infill: 100% rectilinear
- Perimeters: 3
- Brim: 5 mm
- Avoid crossing perimeters: on
- Retraction: 1.0 mm
- Supports: on, auto off. The case is sliced from `prusaslicer/base-mk3s-0.4.3mf`, which enforces supports only under the mid-wall lanyard loop and blocks supports in the USB slot and switch notch. Bridges are not supported. The lid generates no supports.

### Re-slice 0.4 mm

```bash
PS="/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
CFG="buddy-case/original-case/prusaslicer/mk3s-0.4-pla-enclosure.ini"
python3 buddy-case/original-case/prusaslicer/make-base-3mf.py
"$PS" --load "$CFG" --center 125,105 --export-gcode --output buddy-case/original-case/gcode/base-mk3s-0.4-pla.gcode buddy-case/original-case/prusaslicer/base-mk3s-0.4.3mf
"$PS" --load "$CFG" --export-gcode --output buddy-case/original-case/gcode/top_cover-mk3s-0.4-pla.gcode buddy-case/original-case/top_cover/top_cover.STL
```

## Prusa MK3S + 0.8 mm nozzle G-code (1.75 mm PLA)

Sliced with PrusaSlicer 2.9.8 for **Original Prusa i3 MK3S & MK3S+** with a **0.8 mm** nozzle:

| File | Filament | Time (est.) |
|------|----------|-------------|
| `gcode/base-mk3s-0.8-pla.gcode` | ~5.7 g | ~16m |
| `gcode/top_cover-mk3s-0.8-pla.gcode` | ~3.7 g | ~10m |

Settings:

- Printer: `Original Prusa i3 MK3S & MK3S+ 0.8 nozzle` (`M862.3 P "MK3S"`, `M862.1 P0.8`)
- Print profile base: `0.30mm DETAIL @0.8 nozzle`
- Filament: `Prusament PLA @0.8 nozzle` — 1.75 mm PLA, 215 °C / bed 60 °C
- Layer height: 0.30 mm
- Infill: 100% rectilinear
- Perimeters: 3
- Supports: on (auto)

A 0.8 mm nozzle is coarse for this small shell (tight lid fit may need sanding or glue). The official minimum layer height for this nozzle on MK3S is 0.2 mm; 0.30 mm DETAIL is the finest stock quality preset.

### Re-slice 0.8 mm

```bash
PS="/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
CFG="buddy-case/original-case/prusaslicer/mk3s-0.8-pla-enclosure.ini"
"$PS" --load "$CFG" --export-gcode --output buddy-case/original-case/gcode/base-mk3s-0.8-pla.gcode buddy-case/original-case/base/base.stl
"$PS" --load "$CFG" --export-gcode --output buddy-case/original-case/gcode/top_cover-mk3s-0.8-pla.gcode buddy-case/original-case/top_cover/top_cover.STL
```
