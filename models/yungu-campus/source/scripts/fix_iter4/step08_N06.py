# -*- coding: utf-8 -*-
# iter4 step08 — N06: bridgehead aprons (paving) at end faces with end-face road coverage < 0.9
# (b02 A/B, b06 A/B, b07 A/B, b12 B, b13 A/B, b14 A, b15 A/B). 1.2 m deep, span = end width + 0.8 m.
# usage: blender --background --factory-startup --python step08_N06.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter4"
V = json.load(open(FIX + r"\work\vertical_step07.json", encoding="utf-8"))
LOG = {"step": "08", "finding": "N06", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
mat = slots.index("paving")
DEEP = 1.2
EXTRA = 0.8
for r in V:
    num = r["bridge"]
    for e in r["ends"]:
        cov = e["end_face_road_cov"]
        w = e["width_m"]
        if cov >= 0.9 or w < 2.0:
            continue
        cx, cy = e["centre"]
        ux, uy = e["outward"]
        z = max(e["deck_z"] or 0.1, e["road_z"] or 0.1) + 0.004
        hw = w / 2.0 + EXTRA / 2.0
        nx, ny = -uy, ux
        p0 = (cx - nx * hw, cy - ny * hw)
        p1 = (cx + nx * hw, cy + ny * hw)
        q0 = (p0[0] + ux * DEEP, p0[1] + uy * DEEP)
        q1 = (p1[0] + ux * DEEP, p1[1] + uy * DEEP)
        # top quad (CCW seen from +z when viewed along -u; use (p0,q0,q1,p1) and check normal)
        f = G.face(bm, [(p0[0], p0[1], z), (q0[0], q0[1], z), (q1[0], q1[1], z), (p1[0], p1[1], z)], mat)
        if f is not None and f.normal.z < 0:
            f.normal_flip()
        # outer skirt down 0.25
        f2 = G.face(bm, [(q0[0], q0[1], z), (q0[0], q0[1], z - 0.25), (q1[0], q1[1], z - 0.25), (q1[0], q1[1], z)], mat)
        print("apron b%02d %s cov %.2f w %.2f centre (%.1f,%.1f) z %.3f" % (num, e["end"], cov, w, cx, cy, z))
        LOG["actions"].append({"bridge": num, "end": e["end"], "cov_before": cov, "width": w, "centre": [cx, cy],
                               "outward": [ux, uy], "z": round(z, 3), "deep": DEEP})
G.finish_bm(obj, me, bm)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step08_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
