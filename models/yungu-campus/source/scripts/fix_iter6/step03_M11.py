# -*- coding: utf-8 -*-
# iter6 step03 — M11: bridge 22 underpass clearance 1.83 m -> lower the path under the deck by 0.28 m
# (only road verts inside the bridge-22 footprint, mid span y 30..72).
# usage: blender --background --factory-startup --python step03_M11.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter6"
M = np.load(FIX + r"\work\b22_mask.npy")
GH, GW = M.shape
GX0, GY1, RES = -490.0, 530.0, 0.25
LOG = {"step": "03", "finding": "M11", "actions": []}
DZ = 0.28
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
bm.verts.ensure_lookup_table()
n = 0
vids = set()
for f in bm.faces:
    c = f.calc_center_median()
    if not (30.0 <= c.y <= 72.0):
        continue
    ix = int((c.x - GX0) / RES); iy = int((GY1 - c.y) / RES)
    if 0 <= ix < GW and 0 <= iy < GH and M[iy, ix]:
        for v in f.verts:
            vids.add(v)
for v in vids:
    if v.co.z < 0.5:
        v.co.z -= DZ; n += 1
print("M11 lowered road verts", n)
G.finish_bm(obj, me, bm)
LOG["actions"].append({"action": "lower_path_under_b22", "dz": DZ, "verts": n, "y_range": [30, 72]})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step03_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
