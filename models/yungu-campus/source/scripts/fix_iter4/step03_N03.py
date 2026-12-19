# -*- coding: utf-8 -*-
# iter4 step03 — N03: bridge 14 north end (y=-88, audit end B) stair down to the low red path (-0.45)
# usage: blender --background --factory-startup --python step03_N03.py -- <src.blend> <dst.blend>
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "03", "finding": "N03", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
mat = slots.index("paving")
Y_END = -88.0
X0, X1 = -302.90, -298.85
Z_TOP, Z_BOT = 0.10, -0.45
segs = G.stair_along_y(bm, mat, Y_END, +1, X0, X1, Z_TOP, Z_BOT, tread=0.28, riser=0.19, landing=0.22)
print("stair segs", segs)
G.finish_bm(obj, me, bm)
LOG["actions"].append({"action": "stair_bridge14_north_end", "y_start": Y_END, "x": [X0, X1], "z": [Z_TOP, Z_BOT],
                       "treads": segs, "material": "paving"})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix_iter4\work\step03_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
