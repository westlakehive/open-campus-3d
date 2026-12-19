# -*- coding: utf-8 -*-
# iter4 step07 — N08 (G2 west edge road overlap 36.9 m2) + N09 (RG07 road over West residences north edge)
#   N08: Boolean DIFFERENCE of 03 Streets and paths with the G2 OSM polygon prism (1089412873)
#   N09: delete road faces whose centroid falls inside the '24 West | residences' footprint
#        (0.25 m raster + 1 cell dilation) within the north-edge box
# usage: blender --background --factory-startup --python step07_N08_N09.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter4"
POLY = json.load(open(r"G:\workplace\westlake\yungu_blend_project\fix\work\osm_polys.json", encoding="utf-8"))["1089412873"]
LOG = {"step": "07", "finding": ["N08", "N09"], "actions": []}

bpy.ops.wm.open_mainfile(filepath=SRC)
road = bpy.data.objects["03 Streets and paths"]
me = road.data
n0, v0 = len(me.polygons), len(me.vertices)

# ---------- N08: boolean cutter = G2 polygon prism
pts = [(p[0], p[1]) for p in POLY]
a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
if a < 0:
    pts = pts[::-1]
Z0, Z1 = -2.0, 25.0
cm = bpy.data.meshes.new("cutter_G2_mesh")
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
cutter = bpy.data.objects.new("cutter_G2", cm)
bpy.context.scene.collection.objects.link(cutter)
mod = road.modifiers.new("cut_G2", 'BOOLEAN')
mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
bpy.context.view_layer.objects.active = road
road.select_set(True)
try:
    bpy.ops.object.modifier_apply(modifier=mod.name); okb = True
except Exception as e:
    okb = False; print("boolean failed", e)
print("N08 boolean ok", okb, "polys", n0, "->", len(road.data.polygons))
while any(s.material is None for s in road.material_slots):
    me2 = road.data
    idx = next(i for i, s in enumerate(road.material_slots) if s.material is None)
    me2.materials.pop(index=idx)
bpy.data.objects.remove(cutter, do_unlink=True); bpy.data.meshes.remove(cm)
LOG["actions"].append({"action": "N08_boolean_G2", "ok": okb, "polys_after": len(road.data.polygons)})

# ---------- N09: delete road faces inside West residences north-edge box
m = np.load(FIX + r"\work\west_residences_mask.npy")
GH, GW = m.shape
GX0, GY1, RES = -490.0, 530.0, 0.25
me = road.data
slots = [s.material.name if s.material else None for s in road.material_slots]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
BOX = (-430.0, -142.0, -388.0, -120.0)
faces = []
for f in bm.faces:
    c = f.calc_center_median()
    if not (BOX[0] <= c.x <= BOX[2] and BOX[1] <= c.y <= BOX[3]):
        continue
    ix = int((c.x - GX0) / RES); iy = int((GY1 - c.y) / RES)
    hit = False
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            jx, jy = ix + dx, iy + dy
            if 0 <= jx < GW and 0 <= jy < GH and m[jy, jx]:
                hit = True; break
        if hit:
            break
    if hit:
        faces.append(f)
if faces:
    bmesh.ops.delete(bm, geom=faces, context='FACES')
print("N09 deleted road faces", len(faces))
LOG["actions"].append({"action": "N09_trim_west_residences", "deleted_faces": len(faces), "box": BOX})
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step07_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
