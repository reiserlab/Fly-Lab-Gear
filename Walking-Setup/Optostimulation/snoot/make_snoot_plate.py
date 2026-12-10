#!/usr/bin/env python3
"""Arrange the snoot parts on 256 x 256 mm plates (plain 3MF, opens in Bambu Studio).

  snoots_x2.3mf      the two snoot variants
  focus_tube.3mf     the focusing-lens tube and its lens ring

Run after optostim_snoot.py and optostim_focus_tube.py:  python3 make_snoot_plate.py   (needs trimesh)"""
import os
import zipfile
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = {"snoots_x2": ["optostim_snoot_40mm_d8", "optostim_snoot_25mm_d10"],
          "focus_tube": ["optostim_focus_tube", "optostim_lens_ring"]}
GAP, BED = 8.0, 256.0
TYPES = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
         '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')

for plate, PARTS in PLATES.items():
    meshes, x = [], 0.0
    for name in PARTS:
        m = trimesh.load(os.path.join(HERE, name + ".stl"))
        m.merge_vertices()
        assert m.is_watertight, name
        m.apply_translation(-m.bounds[0])       # collar (wide end) is already at z = 0
        m.apply_translation([x, 0, 0])
        x += m.extents[0] + GAP
        meshes.append((name, m))
    w = x - GAP
    d = max(m.extents[1] for _, m in meshes)
    objs, items = [], []
    for i, (name, m) in enumerate(meshes, start=1):
        m.apply_translation([BED / 2 - w / 2, BED / 2 - d / 2, 0])
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{v}</vertices>'
                    f'<triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
        print(name, "x %.1f..%.1f z %.1f..%.1f" % (m.bounds[0][0], m.bounds[1][0], m.bounds[0][2], m.bounds[1][2]),
              "vol cm3 %.1f" % (m.volume / 1000))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(os.path.join(HERE, plate + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)
