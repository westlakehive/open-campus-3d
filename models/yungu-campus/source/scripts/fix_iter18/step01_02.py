# -*- coding: utf-8 -*-
# iter18 step01 (Y01) / step02 (Y02)
#  Y01: terrain under the bridge-15 west-end footprint lowered to -1.72 (was up to -1.25, deck -1.65)
#  Y02: bridge-24 east approach: z of the asphalt corridor x 203.3..206.2, y -244.5..-237.5 replaced by a
#       least-squares plane z=a*x+b*y+c (removes the local bump at x~204, keeps the overall slope)
# usage: blender --background --factory-startup --python step01_02.py -- <Y01|Y02> <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, SRC, DST = argv[0], argv[1], argv[2]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter18"
LOG = {"step": "01" if MODE == "Y01" else "02", "finding": MODE, "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

if MODE == "Y01":
    obj, me, bm, slots = G.new_bm("02 Terrain")
    n = 0; zmax0 = -9
    for v in bm.verts:
        if -131.40 <= v.co.x <= -127.55 and 271.55 <= v.co.y <= 276.25:
            if v.co.z > -1.70:
                zmax0 = max(zmax0, v.co.z)
                v.co.z = -1.72; n += 1
    print("Y01 lowered", n, "verts; max before %.3f" % zmax0)
    G.finish_bm(obj, me, bm)
    LOG["actions"].append({"action": "lower_terrain_b15_west", "verts": n, "z_to": -1.72, "max_before": round(float(zmax0), 3)})

elif MODE == "Y02":
    obj, me, bm, slots = G.new_bm("03 Streets and paths")
    am = slots.index("asphalt")
    # corridor vertices: inside the box and belonging to asphalt faces
    vids = set()
    for f in bm.faces:
        if f.material_index != am: continue
        c = f.calc_center_median()
        if 202.9 <= c.x <= 206.6 and -245.0 <= c.y <= -237.0:
            for v in f.verts: vids.add(v)
    P = np.array([[v.co.x, v.co.y, v.co.z] for v in vids])
    A = np.c_[P[:, 0], P[:, 1], np.ones(len(P))]
    coef, *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
    res = A @ coef - P[:, 2]
    print("Y02 corridor verts", len(P), "plane a=%.4f b=%.4f c=%.3f" % tuple(coef), "resid rms %.3f max %.3f" % (res.std(), np.abs(res).max()))
    for v in vids:
        v.co.z = float(coef[0] * v.co.x + coef[1] * v.co.y + coef[2])
    G.finish_bm(obj, me, bm)
    LOG["actions"].append({"action": "plane_fit_b24_east", "verts": len(P), "coef": [round(float(x), 4) for x in coef],
                           "resid_rms": round(float(res.std()), 3), "resid_max": round(float(np.abs(res).max()), 3)})

bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step%s_ops.json" % LOG["step"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
