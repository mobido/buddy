#!/usr/bin/env python3
"""Build the top-hook case: vertical torus centered on the small flat of the tip."""

from __future__ import annotations

import math
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from cadquery import exporters

ROOT = Path(__file__).resolve().parent
SRC_STEP = ROOT.parent / "original-friend-case" / "base" / "base.STEP"
OUT_STEP = ROOT / "base" / "base.STEP"
OUT_STL = ROOT / "base" / "base.stl"

# Original STEP pose: Y is case height (0 = outer back, 10.5 = rim).
# The tip opposite USB/switch has a small flat. Face center and outward
# normal come from that planar face on the original STEP.
FLAT_CENTER_X = 19.01114687
FLAT_CENTER_Z = -10.97609076
CASE_HEIGHT = 10.50
# Torus: outside diameter equals the case height.
# Inner diameter is 6.0 mm so a necklace cord can pass through.
OUTER_RADIUS = CASE_HEIGHT / 2.0
INNER_RADIUS = 3.00
MAJOR_RADIUS = (OUTER_RADIUS + INNER_RADIUS) / 2.0
MINOR_RADIUS = (OUTER_RADIUS - INNER_RADIUS) / 2.0
# Keep the hole outside the small flat. The torus still bites into the wall.
HOLE_CLEARANCE = 0.25
SIDE_ANGLE = math.radians(60.0)
HOLE_AXIS = (math.cos(SIDE_ANGLE), 0.0, math.sin(SIDE_ANGLE))
OUTWARD = (math.sin(SIDE_ANGLE), 0.0, -math.cos(SIDE_ANGLE))
TORUS_CENTER_OFFSET = INNER_RADIUS + HOLE_CLEARANCE
TORUS_CENTER_X = FLAT_CENTER_X + TORUS_CENTER_OFFSET * OUTWARD[0]
TORUS_CENTER_Y = CASE_HEIGHT / 2.0
TORUS_CENTER_Z = FLAT_CENTER_Z + TORUS_CENTER_OFFSET * OUTWARD[2]

# Print STL matches original-friend-case/base/base.stl: outer back on the bed.
STL_X_SHIFT = 21.83102036
STL_Y_FROM_Z = 21.95218086


def cut_old_hook(case: cq.Workplane) -> cq.Workplane:
    cutter = cq.Workplane("XY").box(20.0, 5.2, 5.0, centered=True).translate((0.0, 5.5, -19.7))
    return case.cut(cutter)


def make_hook() -> cq.Workplane:
    torus = cq.Solid.makeTorus(
        MAJOR_RADIUS,
        MINOR_RADIUS,
        cq.Vector(TORUS_CENTER_X, TORUS_CENTER_Y, TORUS_CENTER_Z),
        cq.Vector(*HOLE_AXIS),
    )
    return cq.Workplane("XY").newObject([torus])


def to_print_stl(solid: cq.Workplane, path: Path) -> None:
    exporters.export(solid, str(path), tolerance=0.05, angularTolerance=0.1)
    mesh = trimesh.load(path, force="mesh")
    verts = mesh.vertices.copy()
    mapped = np.column_stack(
        [
            verts[:, 0] + STL_X_SHIFT,
            STL_Y_FROM_Z - verts[:, 2],
            verts[:, 1],
        ]
    )
    mesh.vertices = mapped
    mesh.export(path)


def main() -> None:
    case = cq.importers.importStep(str(SRC_STEP))
    case = cut_old_hook(case)
    hook = make_hook()
    result = case.union(hook)
    if len(result.solids().vals()) != 1:
        raise SystemExit(f"expected one solid, got {len(result.solids().vals())}")

    OUT_STEP.parent.mkdir(parents=True, exist_ok=True)
    exporters.export(result, str(OUT_STEP))
    to_print_stl(result, OUT_STL)

    printed = trimesh.load(OUT_STL, force="mesh")
    print(f"wrote {OUT_STEP}")
    print(f"wrote {OUT_STL} watertight={printed.is_watertight} bounds={printed.bounds.tolist()}")


if __name__ == "__main__":
    main()
