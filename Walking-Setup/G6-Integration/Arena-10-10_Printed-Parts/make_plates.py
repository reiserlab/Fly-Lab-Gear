#!/usr/bin/env python3
"""Arrange the 10-10 parts on 256 x 256 mm plates (plain 3MF, opens in Bambu Studio).

  plate_ring_and_bar.3mf   the top ring and the sensor cross-member
  plate_ring_v3.3mf        the top ring alone (the cross-member is unchanged)
  plate_test_coupon.3mf    a two-panel piece of the ring (one seam, four fingers)
  plate_panel_shroud.3mf   the single-panel light shroud: funnel, rails, two clips and two foot clips
                           (one spare of each clip)
  plate_panel_scanner.3mf  the servo scanner: bar, rotor, head, lid, axle, pinion
  plate_scanner_coupon.3mf servo window and spline bores, to print first

Run after printed_top_10_10.py, sensor_bar_10_10.py, panel_shroud_10_10.py and panel_scanner_10_10.py:  python3 make_plates.py  (needs trimesh)
"""
import os
import zipfile

import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = {"plate_ring_and_bar": ["printed_top_10-10", "sensor_bar_10-10"],
          "plate_ring_v3": ["printed_top_10-10"],
          "plate_test_coupon": ["test_coupon_10-10"],
          "plate_panel_shroud": ["panel_shroud_10-10", "shroud_rails_10-10", "shroud_clip_10-10", "shroud_clip_10-10",
                                 "shroud_foot_clip_10-10", "shroud_foot_clip_10-10"],
          "plate_panel_scanner": ["scanner_bar_10-10", "scanner_rotor", "scanner_head", "scanner_lid", "scanner_axle",
                                  "scanner_pinion"],
          "plate_scanner_coupon": ["scanner_coupon"]}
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

for plate, parts in PLATES.items():
    meshes, x = [], 0.0
    for name in parts:
        m = trimesh.load(os.path.join(HERE, name + ".stl"))
        m.merge_vertices()
        assert m.is_watertight, name
        if m.extents[0] > m.extents[1] and len(parts) > 1:      # long parts stand along y
            m.apply_transform(trimesh.transformations.rotation_matrix(1.5707963267948966, [0, 0, 1]))
        m.apply_translation(-m.bounds[0])
        m.apply_translation([x, 0, 0])
        x += m.extents[0] + GAP
        meshes.append((name, m))
    w = x - GAP
    d = max(m.extents[1] for _, m in meshes)
    assert w <= BED - 10 and d <= BED - 10, (plate, w, d)
    objs, items = [], []
    for i, (name, m) in enumerate(meshes, start=1):
        m.apply_translation([BED / 2 - w / 2, BED / 2 - d / 2, 0])
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{v}</vertices>'
                    f'<triangles>{t}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(os.path.join(HERE, plate + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)
    print(plate, [n for n, _ in meshes], "extent %.1f x %.1f" % (w, d),
          "height %.1f" % max(m.bounds[1][2] for _, m in meshes),
          "volume cm3 %.1f" % (sum(m.volume for _, m in meshes) / 1000))
