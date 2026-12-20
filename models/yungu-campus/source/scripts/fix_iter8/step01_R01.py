# -*- coding: utf-8 -*-
# iter8 step01 — R01: rebuild the iter6 water patches so that water only exists where no road/paving covers it.
#   - M06/M07 patches removed (bank terrain -2.2 stays; water was buried)
#   - M03 patch re-added unchanged (octagon r=7, z=-3.20)
#   - M02 / M08 patches rebuilt as 1 m cells clipped by the road mask (0.5 m clearance);
#     the road crossing is given a 0.5 m slab + corner posts down to -3.20 ("小桥板+支撑")
# usage: blender --background --factory-startup --python step01_R01.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter8"
GX0, GY1, RES = -490.0, 530.0, 0.25
GH, GW = 4000, 4080
LOG = {"step": "01", "finding": "R01", "actions": []}
PTS = [("M02", -174.1, -234.2), ("M03", -249.0, -145.2), ("M06", -219.8, -206.2), ("M07", -101.3, -292.8), ("M08", -231.3, -151.0)]
ROAD_OBJS = ["03 Streets and paths", "03 Street markings", "03 Library | north seats and island promenade",
             "03 Science | waterside terraces", "03 South | reflecting pool and square"]
bpy.ops.wm.open_mainfile(filepath=SRC)

# ---- road raster mask (precomputed in the outer Python at 0.25 m over all road objects)
roadm = np.load(FIX + r"\work\road_mask.npy").astype(bool)
print("road mask cells", int(roadm.sum()))

def near_road(x, y, rad=2):
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            jx, jy = ix + dx, iy + dy
            if 0 <= jx < GW and 0 <= jy < GH and roadm[jy, jx]:
                return True
    return False

# ---- remove the 5 octagon water patches from iter6 step01
obj, me, bm, slots = G.new_bm("01 Water | design pool and revetments")
wm = slots.index("water")
removed = 0
todel = []
for f in bm.faces:
    if f.material_index != wm: continue
    c = f.calc_center_median()
    for tag, x, y in PTS:
        if math.hypot(c.x - x, c.y - y) < 8.0:
            todel.append(f); break
if todel:
    bmesh.ops.delete(bm, geom=todel, context='FACES')
removed = len(todel)
print("removed old water patch faces", removed)
LOG["actions"].append({"action": "remove_iter6_patches", "faces": removed})

# ---- rebuild: M03 octagon; M02/M08 cell water minus road; M06/M07 none
def octagon(cx, cy, r, nseg=24):
    return [(cx + r * math.cos(2 * math.pi * i / nseg), cy + r * math.sin(2 * math.pi * i / nseg)) for i in range(nseg)]

added = {}
for tag, x, y in PTS:
    if tag == "M03":
        f = G.face(bm, [(p[0], p[1], -3.20) for p in octagon(x, y, 7.0)], wm)
        if f is not None and f.normal.z < 0: f.normal_flip()
        added[tag] = 1
    elif tag in ("M02", "M08"):
        cnt = 0; cell = 1.0
        xs = [x - 7 + i * cell for i in range(14)]
        ys = [y - 7 + i * cell for i in range(14)]
        for xx in xs:
            for yy in ys:
                if (xx + cell / 2 - x) ** 2 + (yy + cell / 2 - y) ** 2 > 7.0 ** 2: continue
                if near_road(xx + cell / 2, yy + cell / 2, 2): continue
                f = G.face(bm, [(xx, yy, -3.20), (xx + cell, yy, -3.20), (xx + cell, yy + cell, -3.20), (xx, yy + cell, -3.20)], wm)
                if f is not None:
                    if f.normal.z < 0: f.normal_flip()
                    cnt += 1
        added[tag] = cnt
    else:
        added[tag] = 0
print("new water cells", added)
LOG["actions"].append({"action": "rebuild_water", "cells": added, "z": -3.2})
G.finish_bm(obj, me, bm)

# ---- slabs/beams under the road crossing at M02 and M08
obj, me, bm, slots = G.new_bm("03 Streets and paths")
st_ = slots.index("stone")
for tag, x, y, zlo, zhi in (("M02", -174.1, -234.2, -1.3, -0.5), ("M08", -231.3, -151.0, -2.3, -1.5)):
    vv = []
    # road vertices within the patch, above the water
    me2 = me
    for v in bm.verts:
        if zlo < v.co.z < zhi and (v.co.x - x) ** 2 + (v.co.y - y) ** 2 < 7.5 ** 2:
            vv.append((v.co.x, v.co.y, v.co.z))
    if not vv:
        print(tag, "no road verts"); continue
    xs = [p[0] for p in vv]; ys = [p[1] for p in vv]; zs = [p[2] for p in vv]
    x0, x1, y0, y1 = min(xs) - 0.2, max(xs) + 0.2, min(ys) - 0.2, max(ys) + 0.2
    ztop = min(zs) - 0.02; zbot = ztop - 0.5
    # slab top/bottom/sides
    ps = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    G.face(bm, [(p[0], p[1], zbot) for p in ps[::-1]], st_)
    for i in range(4):
        a = ps[i]; b = ps[(i + 1) % 4]
        G.face(bm, [(a[0], a[1], zbot), (b[0], b[1], zbot), (b[0], b[1], ztop), (a[0], a[1], ztop)], st_)
    # corner posts down to -3.2
    for (px, py) in ps:
        cx = px + (0.25 if px == x0 else -0.25); cy = py + (0.25 if py == y0 else -0.25)
        box = [(cx - 0.2, cy - 0.2), (cx + 0.2, cy - 0.2), (cx + 0.2, cy + 0.2), (cx - 0.2, cy + 0.2)]
        for i in range(4):
            a = box[i]; b = box[(i + 1) % 4]
            G.face(bm, [(a[0], a[1], -3.20), (b[0], b[1], -3.20), (b[0], b[1], zbot), (a[0], a[1], zbot)], st_)
    print(tag, "slab", round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1), "z", round(zbot, 2), round(ztop, 2))
    LOG["actions"].append({"action": "slab_beam", "tag": tag, "box": [x0, y0, x1, y1], "z": [zbot, ztop], "posts": 4})
G.finish_bm(obj, me, bm)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step01_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
