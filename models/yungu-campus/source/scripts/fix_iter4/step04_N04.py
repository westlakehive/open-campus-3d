# -*- coding: utf-8 -*-
# iter4 step04 — N04: bridge 04 east end: apron connecting the deck end to the east approach road
# (road east of x=318 sits at y 17.5..20.6, the bridge end spans y 19.25..27.0 -> cov 0.26)
# usage: blender --background --factory-startup --python step04_N04.py -- <src.blend> <dst.blend>
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "04", "finding": "N04", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
mat = slots.index("asphalt")

X_END = 317.62
X_FAR = 320.2
Y0, Y1 = 19.20, 27.00
Z0, Z1 = 0.13, 0.085   # at bridge end / at far edge (blend with road 0.08-0.09)


def A(x, y, z):
    return (x, y, z)


# top: two triangles as one quad (linear in x -> planar)
G.face(bm, [A(X_END, Y0, Z0), A(X_FAR, Y0, Z1), A(X_FAR, Y1, Z1), A(X_END, Y1, Z0)], mat)
# north skirt (y = Y1), from z 0.03 up to the top edge
G.face(bm, [A(X_END, Y1, 0.03), A(X_END, Y1, Z0), A(X_FAR, Y1, Z1), A(X_FAR, Y1, 0.03)], mat)
# east skirt (x = X_FAR): from z 0.05 up to Z1
G.face(bm, [A(X_FAR, Y0, Z1), A(X_FAR, Y1, Z1), A(X_FAR, Y1, 0.05), A(X_FAR, Y0, 0.05)], mat)
# south skirt (y = Y0) small strip down to road level 0.08
G.face(bm, [A(X_END, Y0, Z0 - 0.03), A(X_FAR, Y0, Z1 - 0.03), A(X_FAR, Y0, Z1), A(X_END, Y0, Z0)], mat)
G.finish_bm(obj, me, bm)
print("apron added x %.2f..%.2f y %.2f..%.2f" % (X_END, X_FAR, Y0, Y1))
LOG["actions"].append({"action": "bridge04_east_apron", "x": [X_END, X_FAR], "y": [Y0, Y1], "z": [Z0, Z1], "material": "asphalt"})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix_iter4\work\step04_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
