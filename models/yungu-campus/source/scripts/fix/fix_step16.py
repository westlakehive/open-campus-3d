# -*- coding: utf-8 -*-
# Step 16 — RG03: remove the old red-path remnant at bridge 11 (in OSM water) and the small
# road/kerb slivers over OSM water at the bridge 12 / bridge 13 ends.
# Deletes road faces of 03 Streets and paths whose centroid falls inside OSM water within the
# four cluster boxes. Nothing else is touched.
# usage: blender --background --factory-startup --python fix_step16.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix"
WM = np.load(FIX + r"\work\osm_water_mask.npy")
GX0, GY1, RES = -490.0, 530.0, 0.25
GH, GW = WM.shape
LOG = {"step": "16", "finding": "RG03", "actions": []}

BOXES = [("b11_old_red_remnant", (-226.0, 128.0, -208.0, 152.0)),
         ("b12_west_end", (-172.0, 227.0, -155.0, 238.0)),
         ("b12_east_end", (-170.0, 227.0, -150.0, 236.0)),
         ("b13_north_end", (352.0, 99.0, 364.0, 116.0))]


def in_water(x, y, rad=1):
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
    if 0 <= ix < GW and 0 <= iy < GH:
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                jx, jy = ix + dx, iy + dy
                if 0 <= jx < GW and 0 <= jy < GH and WM[jy, jx]:
                    return True
    return False


bpy.ops.wm.open_mainfile(filepath=SRC)
road = bpy.data.objects["03 Streets and paths"]
me = road.data
slots = [s.material.name for s in road.material_slots]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()

removed = {}
for label, box in BOXES:
    faces = []
    for f in bm.faces:
        c = f.calc_center_median()
        if box[0] <= c.x <= box[2] and box[1] <= c.y <= box[3] and in_water(c.x, c.y):
            faces.append(f)
    if faces:
        mats = {}
        for f in faces:
            m = slots[f.material_index]
            mats[m] = mats.get(m, 0) + 1
        bmesh.ops.delete(bm, geom=faces, context='FACES')
        print("deleted", len(faces), "faces in", label, mats)
        removed[label] = {"count": len(faces), "mats": mats, "box": box}
LOG["actions"].append({"action": "delete_water_overlapping_faces", "removed": removed})

bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step16_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
