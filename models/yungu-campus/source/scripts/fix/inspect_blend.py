# -*- coding: utf-8 -*-
# Blender inspect: UV layers, materials, custom normals of 03 Streets and paths
import bpy
BLEND = r"G:\workplace\westlake\yungu_blend_project\纸飞机预览\云谷校区_工学院与篮球场河湾双桥.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
o = bpy.data.objects["03 Streets and paths"]
me = o.data
print("UV layers:", [l.name for l in me.uv_layers])
print("color attrs:", [a.name for a in me.color_attributes])
print("attrs:", [(a.name, a.domain, a.data_type) for a in me.attributes])
print("has custom normals:", me.has_custom_normals if hasattr(me, "has_custom_normals") else "?")
print("polygons:", len(me.polygons), "loops:", len(me.loops), "verts:", len(me.vertices))
print("slots:", [s.material.name for s in o.material_slots])
for m in bpy.data.materials:
    if m.use_nodes:
        tex = [n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
        if tex:
            print("material with image:", m.name, tex)
print("modifiers:", [m.type for m in o.modifiers])
print("sharp/custom:", me.has_custom_normals if hasattr(me, "has_custom_normals") else "")
# check per-loop uv sample
uv = me.uv_layers[0].data if me.uv_layers else None
if uv:
    print("uv sample:", [tuple(round(c, 3) for c in uv[i].uv) for i in range(5)])
# check face normal orientation: sample first polygons
import mathutils
for i in [0, 100, 1000]:
    p = me.polygons[i]
    print("poly", i, "mat", p.material_index, "normal", tuple(round(x, 2) for x in p.normal), "center", tuple(round(x, 2) for x in p.center))
