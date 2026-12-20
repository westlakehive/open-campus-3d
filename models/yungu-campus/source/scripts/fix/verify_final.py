# -*- coding: utf-8 -*-
import bpy
BLEND = r"G:\workplace\westlake\yungu_blend_project\fix\final_all_fixes.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
print("collections", len(bpy.data.collections), "objects", len(bpy.data.objects), "meshes", len([o for o in bpy.data.objects if o.type == "MESH"]))
for n in ("03 Streets and paths", "21 North | colleges", "27 Dining halls", "10 E4 | Engineering", "04 Bridges | 14"):
    o = bpy.data.objects[n]
    me = o.data
    print(n, "verts", len(me.vertices), "polys", len(me.polygons), "uv", [l.name for l in me.uv_layers], "slots", [s.material.name for s in o.material_slots], "loc", tuple(round(x, 3) for x in o.location))
imgs = [m.name for m in bpy.data.materials if m.use_nodes and any(nd.type == "TEX_IMAGE" and nd.image for nd in m.node_tree.nodes)]
print("materials with image textures:", imgs)
print("materials total:", len(bpy.data.materials))
# quick bbox check of final bridge 14
o = bpy.data.objects["04 Bridges | 14"]
import mathutils
mw = o.matrix_world
xs = [(mw @ v.co).x for v in o.data.vertices]
print("bridge14 x range", min(xs), max(xs))
