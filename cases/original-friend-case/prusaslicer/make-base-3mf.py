#!/usr/bin/env python3
"""Build the case 3MF with a lanyard support enforcer and USB/switch blockers."""

from __future__ import annotations

import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "base" / "base.stl"
OUT = Path(__file__).resolve().parent / "base-mk3s-0.4.3mf"
# MK3S bed is 250 x 210. Keep the case on the same center as an STL slice.
BED_CENTER = (125.0, 105.0)

# Boxes are in the oriented STL coordinates (outer back on the bed).
# The enforcer covers the mid-wall lanyard loop and reaches the bed so
# supports can rise under it. Blockers keep supports out of the openings.
ENFORCER = ("lanyard-support", (14.5, 38.2, 0.0), (29.2, 43.2, 7.3))
BLOCKERS = (
    ("usb-blocker", (2.5, 10.5, 6.4), (11.0, 19.5, 8.8)),
    ("switch-blocker", (10.5, 1.5, 6.6), (17.2, 7.5, 8.8)),
)


def read_binary_stl(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    data = path.read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:200]:
        raise SystemExit(f"ASCII STL is not supported: {path}")
    count = struct.unpack_from("<I", data, 80)[0]
    tris = []
    offset = 84
    for _ in range(count):
        vals = struct.unpack_from("<12f", data, offset)
        tris.append(
            (
                (vals[3], vals[4], vals[5]),
                (vals[6], vals[7], vals[8]),
                (vals[9], vals[10], vals[11]),
            )
        )
        offset += 50
    return tris


def box_triangles(
    lo: tuple[float, float, float], hi: tuple[float, float, float]
) -> list[tuple[tuple[float, float, float], ...]]:
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    corners = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    faces = (
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    )
    tris = []
    for a, b, c, d in faces:
        tris.append((corners[a], corners[b], corners[c]))
        tris.append((corners[a], corners[c], corners[d]))
    return tris


def mesh_xml(tris: list[tuple[tuple[float, float, float], ...]]) -> str:
    index: dict[tuple[float, float, float], int] = {}
    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int]] = []
    for tri in tris:
        ids = []
        for point in tri:
            key = (round(point[0], 6), round(point[1], 6), round(point[2], 6))
            if key not in index:
                index[key] = len(vertices)
                vertices.append(key)
            ids.append(index[key])
        faces.append((ids[0], ids[1], ids[2]))
    lines = ["   <mesh>", "    <vertices>"]
    for x, y, z in vertices:
        lines.append(f'     <vertex x="{x}" y="{y}" z="{z}"/>')
    lines.append("    </vertices>")
    lines.append("    <triangles>")
    for a, b, c in faces:
        lines.append(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>')
    lines.append("    </triangles>")
    lines.append("   </mesh>")
    return "\n".join(lines)


def mesh_center_xy(tris: list[tuple[tuple[float, float, float], ...]]) -> tuple[float, float]:
    xs = [p[0] for tri in tris for p in tri]
    ys = [p[1] for tri in tris for p in tri]
    return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)


def main() -> None:
    case_tris = read_binary_stl(STL)
    volumes = [("base.stl", "ModelPart", case_tris)]
    name, lo, hi = ENFORCER
    volumes.append((name, "SupportEnforcer", box_triangles(lo, hi)))
    for name, lo, hi in BLOCKERS:
        volumes.append((name, "SupportBlocker", box_triangles(lo, hi)))

    all_tris: list[tuple[tuple[float, float, float], ...]] = []
    ranges: list[tuple[str, str, int, int]] = []
    for name, volume_type, tris in volumes:
        first = len(all_tris)
        all_tris.extend(tris)
        ranges.append((name, volume_type, first, len(all_tris) - 1))

    cx, cy = mesh_center_xy(case_tris)
    tx = BED_CENTER[0] - cx
    ty = BED_CENTER[1] - cy
    model = f"""<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
 <metadata name="slic3rpe:Version3mf">1</metadata>
 <metadata name="Title">base</metadata>
 <metadata name="Application">PrusaSlicer-2.9.8</metadata>
 <resources>
  <object id="1" type="model">
{mesh_xml(all_tris)}
  </object>
 </resources>
 <build>
  <item objectid="1" transform="1 0 0 0 1 0 0 0 1 {tx:.6f} {ty:.6f} 0" printable="1"/>
 </build>
</model>
"""

    config_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<config>",
        ' <object id="1" instances_count="1">',
        '  <metadata type="object" key="name" value="base.stl"/>',
    ]
    for name, volume_type, first, last in ranges:
        config_lines.append(f'  <volume firstid="{first}" lastid="{last}">')
        config_lines.append(f'   <metadata type="volume" key="name" value="{name}"/>')
        if volume_type != "ModelPart":
            config_lines.append('   <metadata type="volume" key="modifier" value="1"/>')
        config_lines.append(
            f'   <metadata type="volume" key="volume_type" value="{volume_type}"/>'
        )
        config_lines.append(
            '   <metadata type="volume" key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>'
        )
        config_lines.append("  </volume>")
    config_lines.append(" </object>")
    config_lines.append("</config>")
    config = "\n".join(config_lines) + "\n"

    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>
"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("3D/3dmodel.model", model)
        archive.writestr("Metadata/Slic3r_PE_model.config", config)
    print(f"wrote {OUT} volumes={len(volumes)} triangles={len(all_tris)}")


if __name__ == "__main__":
    main()
