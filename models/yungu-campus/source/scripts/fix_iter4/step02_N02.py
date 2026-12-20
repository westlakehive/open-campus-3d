# -*- coding: utf-8 -*-
# iter4 step02 — N02: bridge 11 west end stair down to the low riverside red path (z -1.0)
# usage: blender --background --factory-startup --python step02_N02.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "02", "finding": "N02", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

obj, me, bm, slots = G.new_bm("03 Streets and paths")
mat = slots.index("paving")
X_END = -245.27
Y0, Y1 = 138.85, 143.60
Z_TOP = 0.12
Z_BOT = -1.00
segs = G.stair_along_x(bm, mat, X_END, -1, Y0, Y1, Z_TOP, Z_BOT, tread=0.42, riser=0.17, landing=0.60)
print("stair segs", segs, "x_end", X_END)
G.finish_bm(obj, me, bm)
LOG["actions"].append({"action": "stair_bridge11_west", "x_start": X_END, "y": [Y0, Y1], "z": [Z_TOP, Z_BOT],
                       "treads": segs, "material": "paving"})

bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix_iter4\work\step02_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
