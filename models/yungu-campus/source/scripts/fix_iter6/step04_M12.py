# -*- coding: utf-8 -*-
# iter6 step04 — M12: translate 4 building islands to their OSM-verified positions
#   H1 (20 NE | colleges #1) +4,+6 ; F2 (23 NW | housing #1) +2,+2 ; West court #8 +4,0 ; 27 Dining #2 +7,-4
#   21 North #7: no translation improves IoU (0.524 -> 0.524), left as is (shape difference).
# Islet faces are selected by centroid inside the island raster mask (0.25 m grid).
# usage: blender --background --factory-startup --python step04_M12.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter6"
SPEC = json.load(open(FIX + r"\work\m12_apply.json", encoding="utf-8"))
GX0, GY1, RES = -490.0, 530.0, 0.25
LOG = {"step": "04", "finding": "M12", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

for sp in SPEC:
    mask = np.load(FIX + r"\work" + "\\" + sp["mask"])
    GH, GW = mask.shape
    dx, dy = sp["shift"]
    obj = bpy.data.objects[sp["object"]]
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    verts = set()
    for f in bm.faces:
        c = f.calc_center_median()
        ix = int((c.x - GX0) / RES); iy = int((GY1 - c.y) / RES)
        if 0 <= ix < GW and 0 <= iy < GH and mask[iy, ix]:
            for v in f.verts:
                verts.add(v)
    for v in verts:
        v.co.x += dx; v.co.y += dy
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    print("%s: moved %d verts by (%d,%d)" % (sp["object"], len(verts), dx, dy))
    LOG["actions"].append({"object": sp["object"], "shift": [dx, dy], "verts": len(verts), "area": sp.get("area")})

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step04_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
