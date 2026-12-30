#!/usr/bin/env python3
"""Arrange the final printed parts on two 256 x 256 mm plates (plain 3MF, one named object per
part; opens in Bambu Studio and other slicers).

  plate1_top_ring_wands.3mf   the panel top ring, with the two wands inside it
  sensor_wand_x1 / _x2.3mf    one or two more sensor wands (one per sensor board)
  test_wand_and_clips.3mf     one sensor wand and the two clips, for a fit test
  clips_only.3mf              just the two Qwiic clips, for a quick reprint
  plate2_spider_clips.3mf     the spider, the panel carriage, the ring mount and the two Qwiic clips

Run after the part scripts:  python3 make_final_plates.py     (needs trimesh)
"""
import os
import zipfile

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
GAP = 6.0
BED = 256.0
# each plate: rows of parts, front to back; INSIDE parts go in the middle of the first part
PLATES = {
    "plate1_top_ring_wands": [["printed_top/printed_top_10-14"]],
    "plate2_spider_clips": [
        ["printed_sensor_holder/sensor_spider_10-14"],
        ["printed_sensor_holder/panel_carriage_10-14", "printed_qwiic_clip/qwiic_edge_clip",
         "printed_qwiic_clip/qwiic_over_clip", "printed_sensor_holder/ring_mount_10-14"],
    ],
    "sensor_wand_x1": [["printed_sensor_holder/sensor_wand_10-14"]],
    "sensor_wand_x2": [["printed_sensor_holder/sensor_wand_10-14",
                        "printed_sensor_holder/sensor_wand_10-14"]],
    "test_wand_and_clips": [["printed_sensor_holder/sensor_wand_10-14",
                             "printed_qwiic_clip/qwiic_edge_clip",
                             "printed_qwiic_clip/qwiic_over_clip"]],
    "clips_only": [["printed_qwiic_clip/qwiic_edge_clip", "printed_qwiic_clip/qwiic_over_clip"]],
}
INSIDE = {"plate1_top_ring_wands": ["printed_sensor_holder/sensor_wand_10-14",
                                    "printed_sensor_holder/fiber_wand_10-14"]}


def load(rel):
    m = trimesh.load(os.path.join(A, rel + ".stl"))
    m.merge_vertices()
    assert m.is_watertight, rel
    return m


TYPES = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
         '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')

for plate, rows in PLATES.items():
    meshes, y = [], 0.0
    for row in rows:
        x, depth = 0.0, 0.0
        for rel in row:
            m = load(rel)
            axis = -m.bounds[0]                 # where the part's own origin lands
            m.apply_translation(-m.bounds[0])
            m.apply_translation([x, y, 0])
            x += m.extents[0] + GAP
            depth = max(depth, m.extents[1])
            meshes.append((os.path.basename(rel), m))
        y += depth + GAP
    inner = [load(rel) for rel in INSIDE.get(plate, [])]      # side by side around the ring axis
    x = axis[0] - (sum(m.extents[0] for m in inner) + GAP * (len(inner) - 1)) / 2
    for rel, m in zip(INSIDE.get(plate, []), inner):
        m.apply_translation([x - m.bounds[0][0], axis[1] - m.bounds[:, 1].mean(), -m.bounds[0][2]])
        x += m.extents[0] + GAP
        ring = trimesh.sample.sample_surface(meshes[0][1], 20000, seed=0)[0][:, :2]
        part = trimesh.sample.sample_surface(m, 4000, seed=0)[0][:, :2]
        gap = np.sqrt(((part[:, None, :] - ring[None, :, :]) ** 2).sum(-1)).min()
        assert gap > 3.0, (rel, "too close to the ring", gap)
        print(f"  {os.path.basename(rel)}: {gap:.0f} mm from the ring")
        meshes.append((os.path.basename(rel), m))
    lo = np.min([m.bounds[0] for _, m in meshes], axis=0)
    hi = np.max([m.bounds[1] for _, m in meshes], axis=0)
    assert (hi - lo)[0] <= BED - 10 and (hi - lo)[1] <= BED - 10, (plate, hi - lo)
    shift = [BED / 2 - (lo[0] + hi[0]) / 2, BED / 2 - (lo[1] + hi[1]) / 2, 0]
    objs, items = [], []
    for i, (name, m) in enumerate(meshes, start=1):
        m.apply_translation(shift)
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{v}</vertices>'
                    f'<triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    out = os.path.join(HERE, plate + ".3mf")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)
    print(plate, [n for n, _ in meshes], "extent", (hi - lo).round(1).tolist(),
          "volume cm3", round(sum(m.volume for _, m in meshes) / 1000, 1))
