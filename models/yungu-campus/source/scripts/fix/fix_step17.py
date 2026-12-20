# -*- coding: utf-8 -*-
# Step 17 — RG05: trim road surfaces where they run under a bridge deck that sits
# (near-)coplanar with them. Targets: bridges 17, 04, 12, 13, 14, 11 (deck top within ~0.2 m of road).
# Road objects trimmed: 03 Streets and paths + 03 Library | north seats and island promenade.
# Bridges 24 (deck 0.4 m above road) and 15 (2.9 m2) are left untouched (no z-fight).
# usage: blender --background --factory-startup --python fix_step17.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix"
MK = np.load(FIX + r"\work\bridge_masks_step16.npz")
GX0, GY1, RES = -490.0, 530.0, 0.25
TARGETS = [17, 4, 12, 13, 14, 11]
ROAD_OBJS = ["03 Streets and paths", "03 Library | north seats and island promenade"]
LOG = {"step": "17", "finding": "RG05", "actions": []}

bpy.ops.wm.open_mainfile(filepath=SRC)


def in_mask(m, x, y, rad=1):
    GH, GW = m.shape
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            jx, jy = ix + dx, iy + dy
            if 0 <= jx < GW and 0 <= jy < GH and m[jy, jx]:
                return True
    return False


for num in TARGETS:
    m = MK["b%d" % num]
    for objname in ROAD_OBJS:
        obj = bpy.data.objects.get(objname)
        if obj is None:
            continue
        me = obj.data
        slots = [s.material.name if s.material else None for s in obj.material_slots]
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        faces = [f for f in bm.faces if in_mask(m, f.calc_center_median().x, f.calc_center_median().y)]
        if faces:
            mats = {}
            for f in faces:
                k = slots[f.material_index]; mats[k] = mats.get(k, 0) + 1
            bmesh.ops.delete(bm, geom=faces, context='FACES')
            bm.normal_update(); bm.to_mesh(me); me.update()
            print("bridge %d | %s: deleted %d faces %s" % (num, objname, len(faces), mats))
            LOG["actions"].append({"bridge": num, "object": objname, "deleted_faces": len(faces), "mats": mats})
        else:
            bm.free()

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step17_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
