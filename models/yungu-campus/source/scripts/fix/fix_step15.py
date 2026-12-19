# -*- coding: utf-8 -*-
# Step 15 — RG01: trim 03 Streets and paths where F16 (OSM 1087909154) rebuilt body covers it.
# Boolean difference of the road sheet with the F16 footprint prism.
# usage: blender --background --factory-startup --python fix_step15.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix"
POLY = json.load(open(FIX + r"\work\osm_polys.json", encoding="utf-8"))["1087909154"]
LOG = {"step": "15", "finding": "RG01", "actions": []}

bpy.ops.wm.open_mainfile(filepath=SRC)
road = bpy.data.objects["03 Streets and paths"]
me = road.data
n0 = len(me.polygons)
v0 = len(me.vertices)

# cutter prism from the F16 polygon
pts = [(p[0], p[1]) for p in POLY]
a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
if a < 0:
    pts = pts[::-1]
Z0, Z1 = -2.0, 25.0
cm = bpy.data.meshes.new("cutter_F16_mesh")
bm = bmesh.new()
vb = [bm.verts.new((x, y, Z0)) for x, y in pts]
vt = [bm.verts.new((x, y, Z1)) for x, y in pts]
n = len(pts)
bm.faces.new(vb[::-1])
bm.faces.new(vt)
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(cm); bm.free()
cutter = bpy.data.objects.new("cutter_F16", cm)
bpy.context.scene.collection.objects.link(cutter)

mod = road.modifiers.new("cut_F16", 'BOOLEAN')
mod.operation = 'DIFFERENCE'
mod.solver = 'EXACT'
mod.object = cutter
bpy.context.view_layer.objects.active = road
road.select_set(True)
try:
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ok = True
except Exception as e:
    ok = False
    print("boolean apply failed:", e)
print("boolean ok:", ok, "polys", n0, "->", len(road.data.polygons), "verts", v0, "->", len(road.data.vertices))
LOG["actions"].append({"action": "boolean_difference_road_vs_F16", "ok": ok,
                       "polys_before": n0, "polys_after": len(road.data.polygons),
                       "verts_before": v0, "verts_after": len(road.data.vertices)})

# remove empty material slots introduced by the boolean (cutter has no material)
while any(s.material is None for s in road.material_slots):
    me2 = road.data
    idx = next(i for i, s in enumerate(road.material_slots) if s.material is None)
    me2.materials.pop(index=idx)
print("slots after cleanup:", [s.material.name if s.material else None for s in road.material_slots])

# remove cutter
bpy.data.objects.remove(cutter, do_unlink=True)
bpy.data.meshes.remove(cm)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step15_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
