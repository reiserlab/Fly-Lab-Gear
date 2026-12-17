#!/usr/bin/env python3
"""Arrange the 10-14 v3 rings on 256 x 256 mm plates (plain 3MF, opens in Bambu Studio).

  plate_ring_10-14_v3.3mf           the ring
  plate_ring_10-14_v3_flanged.3mf   the ring with the two post flanges, turned 45 deg to fit the bed
  plate_test_coupon_10-14_v3.3mf    a two-panel piece (P2 and P3, one seam)
  plate_spider_ring_mount_v3.3mf    the sensor spider and the ring mount cut for this ring

Run after printed_top_10_14_v3.py and ../printed_sensor_holder/build_for_ring_v3.py:  python3 make_plates.py  (needs trimesh)
"""
import os
import zipfile

import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = {"plate_ring_10-14_v3": ["printed_top_10-14_v3"],
          "plate_ring_10-14_v3_flanged": ["printed_top_10-14_v3_flanged"],
          "plate_test_coupon_10-14_v3": ["test_coupon_10-14_v3"],
          "plate_spider_ring_mount_v3": ["../printed_sensor_holder/sensor_spider_10-14_v3",
                                         "../printed_sensor_holder/ring_mount_10-14_v3"]}
STACK_Y = {"plate_spider_ring_mount_v3"}             # parts one behind the other
TURN = {"printed_top_10-14_v3_flanged": 45.0}        # degrees about z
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
        if name in TURN:
            m.apply_transform(trimesh.transformations.rotation_matrix(TURN[name] * 0.017453292519943295, [0, 0, 1]))
        m.apply_translation(-m.bounds[0])
        k = 1 if plate in STACK_Y else 0
        m.apply_translation([0, x, 0] if k else [x, 0, 0])
        x += m.extents[k] + GAP
        meshes.append((os.path.basename(name), m))
    w, d = x - GAP, max(m.extents[1] for _, m in meshes)
    if plate in STACK_Y:
        w, d = max(m.extents[0] for _, m in meshes), x - GAP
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
