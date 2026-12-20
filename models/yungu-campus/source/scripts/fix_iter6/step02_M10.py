# -*- coding: utf-8 -*-
# iter6 step02 — M10: NW river bend shoreline. In the box (-392..-358, 268..302) make the terrain follow the
# OSM water polygon (lower to -3.2 where OSM says water) and add water quads (z=-3.20) covering the same cells.
# usage: blender --background --factory-startup --python step02_M10.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter6"
WM = np.load(r"G:\workplace\westlake\yungu_blend_project\fix\work\osm_water_mask.npy")  # 0.25 m global grid
GX0, GY1, RES = -490.0, 530.0, 0.25
GH, GW = WM.shape
LOG = {"step": "02", "finding": "M10", "actions": []}
BOX = (-392.0, 268.0, -358.0, 302.0)
bpy.ops.wm.open_mainfile(filepath=SRC)


def inw(x, y, rad=1):
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            jx, jy = ix + dx, iy + dy
            if 0 <= jx < GW and 0 <= jy < GH and WM[jy, jx]:
                return True
    return False


# terrain: lower verts inside/near OSM water to -3.20
obj, me, bm, slots = G.new_bm("02 Terrain")
n = 0
for v in bm.verts:
    if BOX[0] <= v.co.x <= BOX[2] and BOX[1] <= v.co.y <= BOX[3]:
        if inw(v.co.x, v.co.y, 2) and v.co.z > -3.2:
            v.co.z = -3.20; n += 1
G.finish_bm(obj, me, bm)
print("M10 terrain verts lowered", n)
LOG["actions"].append({"action": "lower_terrain_to_osm_water", "box": BOX, "verts": n})

# water: 2 m cells covering OSM water within the box
obj, me, bm, slots = G.new_bm("01 Water | design pool and revetments")
wm = slots.index("water")
cnt = 0
step = 2.0
x = BOX[0]
while x < BOX[2]:
    y = BOX[1]
    while y < BOX[3]:
        if inw(x + step / 2, y + step / 2, 0):
            f = G.face(bm, [(x, y, -3.20), (x + step, y, -3.20), (x + step, y + step, -3.20), (x, y + step, -3.20)], wm)
            if f is not None:
                if f.normal.z < 0: f.normal_flip()
                cnt += 1
        y += step
    x += step
G.finish_bm(obj, me, bm)
print("M10 water quads", cnt)
LOG["actions"].append({"action": "add_water_quads_from_osm_cells", "cell": step, "quads": cnt})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step02_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
