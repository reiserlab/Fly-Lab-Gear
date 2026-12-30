#!/usr/bin/env python3
"""Arrange the coupon STLs on one plate and write test_coupons_plate.3mf
(plain 3MF, one named object per coupon; opens in Bambu Studio and other slicers).

Run after test_coupons_10-14.py:  python3 make_plate_3mf.py     (needs trimesh)
"""
import os
import zipfile

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["coupon_ring_2panels", "coupon_hub", "coupon_cc_clamp", "coupon_board_seat",
         "coupon_post_sensor_wand", "coupon_post_fiber_wand"]
GAP = 6.0
PLATE_CENTER = (128.0, 128.0)      # center of a 256 x 256 mm bed

meshes, x, y = [], 0.0, 0.0
for i, name in enumerate(NAMES):
    m = trimesh.load(os.path.join(HERE, name + ".stl"))
    m.merge_vertices()
    m.apply_translation(-m.bounds[0])
    if i == 1:                     # second row starts after the ring coupon
        x, y = 0.0, meshes[0][1].extents[1] + GAP
    m.apply_translation([x, y, 0])
    x += m.extents[0] + GAP
    meshes.append((name, m))
lo = np.min([m.bounds[0] for _, m in meshes], axis=0)
hi = np.max([m.bounds[1] for _, m in meshes], axis=0)
shift = [PLATE_CENTER[0] - (lo[0] + hi[0]) / 2, PLATE_CENTER[1] - (lo[1] + hi[1]) / 2, 0]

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
types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
         '</Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
out = os.path.join(HERE, "test_coupons_plate.3mf")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", model)
print("wrote", out, "plate extent", (hi - lo).round(1)[:2].tolist())
