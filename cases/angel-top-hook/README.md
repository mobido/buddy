# Buddy case — top hook

Same triangle shell as [`../original-friend-case/`](../original-friend-case/README.md), with the lanyard loop moved and turned.

The lid files and the starting case solid come from the Omi `triangle v1` design, which is under the MIT License, Copyright (c) 2024 Based Hardware Contributors. The vertical tip loop is the change in this folder, under the MIT License, Copyright (c) 2026 Mike Prince. See [`LICENSE`](LICENSE).

The original mid-wall loop lay flat on the outside of the shell. This design puts a vertical torus on the small flat of the tip opposite the USB slot and switch. The torus is centered on that small flat and comes out perpendicular to it. The loop outside diameter matches the case height. It attaches only to the case and does not meet the lid.

## Files

- `base/base.stl` — case, outer back on the bed
- `base/base.STEP` — same solid in the original CAD pose
- `top_cover/top_cover.STL` — original lid
- `top_cover/top_cover.STEP` — original lid STEP
- `make_base.py` — rebuilds the case from `../original-friend-case/base/base.STEP` (needs CadQuery and trimesh)
- `gcode/` — Prusa MK3S 0.4 mm PLA

Print orientation matches the original case: cavity opens upward, lid snap pads face upward.

## Hook

- Tip: corner of the triangle opposite the USB/switch side
- Placement: centered on the small flat of that tip
- Loop plane: vertical, and perpendicular to the small flat
- Shape: torus
- Outside diameter: 10.5 mm, same as the case height
- Tube diameter: 2.25 mm
- Hole diameter: 6.0 mm
- The loop stands on the bed, so this case needs no supports

## Prusa MK3S + 0.4 mm nozzle G-code (1.75 mm PLA)

Same profile as `../original-friend-case/prusaslicer/mk3s-0.4-pla-enclosure.ini`. The case is sliced with supports off.

| File | Filament | Time (est.) |
|------|----------|-------------|
| `gcode/base-mk3s-0.4-pla.gcode` | 5.20 g | 43m 22s |
| `gcode/top_cover-mk3s-0.4-pla.gcode` | ~3.7 g | ~31m |

### Rebuild and re-slice

```bash
python3 cases/angel-top-hook/make_base.py
PS="/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
CFG="cases/original-friend-case/prusaslicer/mk3s-0.4-pla-enclosure.ini"
"$PS" --load "$CFG" --support-material=0 --center 125,105 --export-gcode --output cases/angel-top-hook/gcode/base-mk3s-0.4-pla.gcode cases/angel-top-hook/base/base.stl
"$PS" --load "$CFG" --export-gcode --output cases/angel-top-hook/gcode/top_cover-mk3s-0.4-pla.gcode cases/angel-top-hook/top_cover/top_cover.STL
```
