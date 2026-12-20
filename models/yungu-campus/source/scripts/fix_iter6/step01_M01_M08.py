# -*- coding: utf-8 -*-
# iter6 step01 — M01..M08 bank/water level points.
# Decision from z18/z19 imagery (contact sheet m01_m08_sat_sheet.png):
#   adjust (design + imagery agree water/low bank): M02, M03, M06, M07, M08
#   no change (imagery land / model already water): M01 (approach: imagery water -> keep), M04 (imagery land), M05 (imagery land, model lower)
# For adjusted points: lower 02 Terrain locally to the design z and add a water polygon patch (z=-3.20).
# usage: blender --background --factory-startup --python step01_M01_M08.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter6"
ADJUST = [("M02", -174.1, -234.2, -3.20), ("M03", -249.0, -145.2, -2.20), ("M06", -219.8, -206.2, -2.20),
          ("M07", -101.3, -292.8, -2.20), ("M08", -231.3, -151.0, -3.20)]
SKIP = [("M01", -189.4, -223.6), ("M04", -285.7, -26.7), ("M05", 128.9, -366.4)]
R_FULL, R_FADE = 7.0, 13.0
LOG = {"step": "01", "finding": "M01-M08", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


# ---- terrain lowering
obj, me, bm, slots = G.new_bm("02 Terrain")
n = 0
for tag, x, y, zt in ADJUST:
    for v in bm.verts:
        d = math.hypot(v.co.x - x, v.co.y - y)
        if d > R_FADE:
            continue
        w = 1.0 if d <= R_FULL else 1.0 - smooth((d - R_FULL) / (R_FADE - R_FULL))
        if v.co.z > zt:
            v.co.z = v.co.z - (v.co.z - zt) * w
            n += 1
G.finish_bm(obj, me, bm)
print("terrain verts lowered", n)
LOG["actions"].append({"action": "lower_terrain", "points": ADJUST, "r_full": R_FULL, "r_fade": R_FADE, "verts": n})

# ---- water patches (octagon at z=-3.20) in 01 Water
obj, me, bm, slots = G.new_bm("01 Water | design pool and revetments")
wm = slots.index("water")
def octagon(cx, cy, r, nseg=24):
    return [(cx + r * math.cos(2 * math.pi * i / nseg), cy + r * math.sin(2 * math.pi * i / nseg)) for i in range(nseg)]
cnt = 0
for tag, x, y, zt in ADJUST:
    pts = octagon(x, y, 7.0)
    f = G.face(bm, [(p[0], p[1], -3.20) for p in pts], wm)
    if f is not None:
        if f.normal.z < 0:
            f.normal_flip()
        cnt += 1
G.finish_bm(obj, me, bm)
print("water patches", cnt)
LOG["actions"].append({"action": "add_water_patches", "z": -3.2, "radius": 7.0, "count": cnt, "skipped_points": SKIP})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step01_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
