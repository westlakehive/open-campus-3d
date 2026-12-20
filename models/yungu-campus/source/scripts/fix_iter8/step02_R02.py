# -*- coding: utf-8 -*-
# iter8 step02 — R02: trim 03 Streets and paths where it falls inside the H1 (20 NE | colleges #1) OSM
# polygon 1086146163 (keep the building at its OSM-verified position, cut the paving under it).
# usage: blender --background --factory-startup --python step02_R02.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter8"
POLY = json.load(open(FIX + r"\work\h1_poly.json", encoding="utf-8"))["xy"]
LOG = {"step": "02", "finding": "R02", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
road = bpy.data.objects["03 Streets and paths"]
me = road.data
n0 = len(me.polygons)
pts = [(p[0], p[1]) for p in POLY]
a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
if a < 0: pts = pts[::-1]
Z0, Z1 = -2.0, 25.0
cm = bpy.data.meshes.new("cutter_H1_mesh")
bm = bmesh.new()
vb = [bm.verts.new((x, y, Z0)) for x, y in pts]
vt = [bm.verts.new((x, y, Z1)) for x, y in pts]
n = len(pts)
bm.faces.new(vb[::-1]); bm.faces.new(vt)
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(cm); bm.free()
cutter = bpy.data.objects.new("cutter_H1", cm)
bpy.context.scene.collection.objects.link(cutter)
mod = road.modifiers.new("cut_H1", 'BOOLEAN')
mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
bpy.context.view_layer.objects.active = road
road.select_set(True)
try:
    bpy.ops.object.modifier_apply(modifier=mod.name); ok = True
except Exception as e:
    ok = False; print("boolean failed", e)
print("R02 boolean", ok, "polys", n0, "->", len(road.data.polygons))
while any(s.material is None for s in road.material_slots):
    idx = next(i for i, s in enumerate(road.material_slots) if s.material is None)
    road.data.materials.pop(index=idx)
bpy.data.objects.remove(cutter, do_unlink=True); bpy.data.meshes.remove(cm)
LOG["actions"].append({"action": "boolean_difference_road_vs_H1", "ok": ok, "polys_after": len(road.data.polygons)})
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step02_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
