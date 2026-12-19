# -*- coding: utf-8 -*-
# iter10 — raise the iter8 slab top to the road underside (sloped wedge).
#  step01 (M02): slab box x -177.8..-167.8, y -236.0..-231.8, existing top -1.09 (bottom -1.59);
#                 new top follows the red path ztop raster (min 0.02 gap), boundary skirts down to -1.09.
#  step02 (M08): slab box x -237.5..-229.4, y -158.0..-145.8, existing top -2.25 (bottom -2.75);
#                 new top follows the asphalt ztop raster.
# usage: blender --background --factory-startup --python fix_slab_top.py -- <M02|M08> <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, SRC, DST = argv[0], argv[1], argv[2]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter10"
CFG = {
    "M02": {"step": "01", "box": (-177.8, -236.0, -167.8, -231.8), "raster": (-178.5, -237.0, -167.0, -231.0), "top0": -1.09, "bottom": -1.59, "cell": 0.6},
    "M08": {"step": "02", "box": (-237.5, -158.0, -229.4, -145.8), "raster": (-238.5, -159.0, -228.5, -145.0), "top0": -2.25, "bottom": -2.75, "cell": 0.8},
}[MODE]
RES = 0.25
LOG = {"step": CFG["step"], "finding": MODE + " slab top", "actions": []}
arr = np.load(FIX + r"\work\road_ztop_%s.npy" % MODE)
H, W = arr.shape
rx0, ry1 = CFG["raster"][0], CFG["raster"][3]


def sample(x, y):
    ix = int((x - rx0) / RES); iy = int((ry1 - y) / RES)
    if 0 <= ix < W and 0 <= iy < H:
        v = float(arr[iy, ix])
        if v > -100:
            return v
    return None


def nearest_valid(x, y):
    ix = int((x - rx0) / RES); iy = int((ry1 - y) / RES)
    best = None
    ok = arr > -100
    ys, xs = np.nonzero(ok)
    if len(xs) == 0:
        return None
    d = (xs - ix) ** 2 + (ys - iy) ** 2
    j = int(d.argmin())
    return float(arr[ys[j], xs[j]])


bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
sm = slots.index("stone")
x0, y0, x1, y1 = CFG["box"]; top0 = CFG["top0"]; cell = CFG["cell"]
nx = max(2, int(round((x1 - x0) / cell)) + 1); ny = max(2, int(round((y1 - y0) / cell)) + 1)
xs = np.linspace(x0, x1, nx); ys = np.linspace(y0, y1, ny)
Z = np.full((ny, nx), top0)
for j, yy in enumerate(ys):
    for i, xx in enumerate(xs):
        r = sample(xx, yy)
        if r is None:
            r = nearest_valid(xx, yy)
        if r is not None:
            z = r - 0.02
            if z > top0:
                Z[j, i] = z
print(MODE, "z range", float(Z.min()), float(Z.max()), "grid", nx, ny)
LOG["actions"].append({"action": "wedge_top", "z_min": round(float(Z.min()), 3), "z_max": round(float(Z.max()), 3),
                       "grid": [nx, ny], "existing_top": top0})

V = {}
for j in range(ny):
    for i in range(nx):
        V[(i, j)] = bm.verts.new((float(xs[i]), float(ys[j]), float(Z[j, i])))


def tri(a, b, c):
    f = bm.faces.new((a, b, c)); f.material_index = sm; f.smooth = False
    if f.normal.z < 0: f.normal_flip()
    return f


for j in range(ny - 1):
    for i in range(nx - 1):
        tri(V[(i, j)], V[(i + 1, j)], V[(i + 1, j + 1)])
        tri(V[(i, j)], V[(i + 1, j + 1)], V[(i, j + 1)])
# boundary skirts from top down to the existing slab top (top0)
per = []
for i in range(nx): per.append((i, 0))
for j in range(1, ny): per.append((nx - 1, j))
for i in range(nx - 2, -1, -1): per.append((i, ny - 1))
for j in range(ny - 2, 0, -1): per.append((0, j))
for k in range(len(per)):
    a = per[k]; b = per[(k + 1) % len(per)]
    pa = V[a].co; pb = V[b].co
    if (pa.z - top0) < 0.02 and (pb.z - top0) < 0.02:
        continue
    va0 = bm.verts.new((pa.x, pa.y, top0)); vb0 = bm.verts.new((pb.x, pb.y, top0))
    f = bm.faces.new((V[a], V[b], vb0, va0)); f.material_index = sm; f.smooth = False
bm.faces.ensure_lookup_table()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.faces.ensure_lookup_table()
zf = [f for f in bm.faces if f.calc_area() < 1e-6]
if zf:
    bmesh.ops.delete(bm, geom=zf, context='FACES')
    print('deleted zero-area faces', len(zf))
G.finish_bm(obj, me, bm)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step%s_ops.json" % CFG["step"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
