# -*- coding: utf-8 -*-
# iter12 — rebuild the M02/M08 slab TOP by exact road-triangle interpolation:
#   node z = road top z (barycentric in the road triangle) - 0.02, no clamp / no raster.
#   Old top/wedge/skirt faces (stone, z > bottom) are deleted and rebuilt; bottom, posts untouched.
# usage: blender --background --factory-startup --python fix_slab_top2.py -- <M02|M08> <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, SRC, DST = argv[0], argv[1], argv[2]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter12"
CFG = {
    "M02": {"step": "01", "box": (-177.8, -236.0, -167.8, -231.8), "bottom": -1.59, "mat": "red", "cell": 0.5},
    "M08": {"step": "02", "box": (-237.5, -158.0, -229.4, -145.8), "bottom": -2.75, "mat": "asphalt", "cell": 0.5},
}[MODE]
LOG = {"step": CFG["step"], "finding": MODE + " slab top (exact)", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

# ---- collect road triangles (exact interpolation source) from every road object
road_tris = []
for obj in bpy.data.objects:
    if obj.type != 'MESH': continue
    if "02 道路与广场" not in [c.name for c in obj.users_collection]: continue
    if CFG["mat"] not in [s.material.name if s.material else None for s in obj.material_slots]: continue
    me = obj.data; mw = obj.matrix_world
    mi = [s.material.name if s.material else None for s in obj.material_slots].index(CFG["mat"])
    for p in me.polygons:
        if p.material_index != mi: continue
        if p.normal.z < 0.5: continue
        vs = [mw @ me.vertices[i].co for i in p.vertices]
        if len(vs) == 3:
            road_tris.append((vs[0].copy(), vs[1].copy(), vs[2].copy()))
        else:
            for k in range(1, len(vs) - 1):
                road_tris.append((vs[0].copy(), vs[k].copy(), vs[k + 1].copy()))
print(MODE, "road tris", len(road_tris))
bx0, by0, bx1, by1 = CFG["box"]
# keep triangles near the box
road_tris = [t for t in road_tris if all(bx0 - 3 <= v.x <= bx1 + 3 and by0 - 3 <= v.y <= by1 + 3 for v in t)]
print(MODE, "road tris near box", len(road_tris))


def bary(px, py, a, b, c):
    d = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
    if abs(d) < 1e-12: return None
    u = ((b.y - c.y) * (px - c.x) + (c.x - b.x) * (py - c.y)) / d
    v = ((c.y - a.y) * (px - c.x) + (a.x - c.x) * (py - c.y)) / d
    w = 1 - u - v
    return u, v, w


def road_z(px, py):
    """exact z of the road top at (px,py): inside triangle -> barycentric; else nearest triangle by its
    closest point on the triangle (using the barycentric-clamped approach), z from that closest point."""
    inside = None
    for (a, b, c) in road_tris:
        r = bary(px, py, a, b, c)
        if r is None: continue
        u, v, w = r
        if u >= -1e-9 and v >= -1e-9 and w >= -1e-9:
            return u * a.z + v * b.z + w * c.z, True
    # fallback: true nearest point on the road triangles (clamped barycentric), z from that point
    best = None
    for (a, b, c) in road_tris:
        r = bary(px, py, a, b, c)
        if r is None: continue
        u, v, w = r
        if u < 0 or v < 0 or w < 0:
            u = max(0.0, min(1.0, u)); v = max(0.0, min(1.0, v)); w = max(0.0, 1 - u - v)
            if u + v > 1:
                s2 = u + v
                if s2 > 0: u /= s2; v /= s2
                w = 0.0
        qx = u * a.x + v * b.x + w * c.x; qy = u * a.y + v * b.y + w * c.y; qz = u * a.z + v * b.z + w * c.z
        d = (qx - px) ** 2 + (qy - py) ** 2
        if best is None or d < best[0]:
            best = (d, qz)
    return (best[1], False) if best else (None, False)


# ---- delete old top / wedge / skirt faces (stone, z > bottom, in the slab bbox)
obj, me, bm, slots = G.new_bm("03 Streets and paths")
sm = slots.index("stone")
bottom = CFG["bottom"]
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
delf = []
for f in bm.faces:
    if f.material_index != sm: continue
    c = f.calc_center_median()
    if bx0 - 0.05 <= c.x <= bx1 + 0.05 and by0 - 0.05 <= c.y <= by1 + 0.05 and c.z > bottom + 0.001:
        delf.append(f)
if delf:
    bmesh.ops.delete(bm, geom=delf, context='FACES')
print(MODE, "deleted old top faces", len(delf))
LOG["actions"].append({"action": "delete_old_top", "faces": len(delf), "z_rule": "> bottom+0.001"})

# ---- new top grid
cell = CFG["cell"]
nx = max(2, int(round((bx1 - bx0) / cell)) + 1); ny = max(2, int(round((by1 - by0) / cell)) + 1)
xs = np.linspace(bx0, bx1, nx); ys = np.linspace(by0, by1, ny)
Z = np.zeros((ny, nx)); DIFF = np.zeros((ny, nx)); INSIDE = np.zeros((ny, nx), bool)
for j, yy in enumerate(ys):
    for i, xx in enumerate(xs):
        z, ins = road_z(float(xx), float(yy))
        Z[j, i] = z - 0.02
        DIFF[j, i] = -0.02 if ins else abs(z - Z[j, i])  # inside -> exactly 0.02 below road
        INSIDE[j, i] = ins
print(MODE, "top z range %.3f..%.3f  inside %d/%d" % (float(Z.min()), float(Z.max()), int(INSIDE.sum()), INSIDE.size))
LOG["actions"].append({"action": "grid_top", "z_min": round(float(Z.min()), 3), "z_max": round(float(Z.max()), 3),
                       "grid": [nx, ny], "inside_nodes": int(INSIDE.sum()), "nodes": int(INSIDE.size)})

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
# boundary skirts from top down to the slab bottom
per = []
for i in range(nx): per.append((i, 0))
for j in range(1, ny): per.append((nx - 1, j))
for i in range(nx - 2, -1, -1): per.append((i, ny - 1))
for j in range(ny - 2, 0, -1): per.append((0, j))
for k in range(len(per)):
    a = per[k]; b = per[(k + 1) % len(per)]
    pa = V[a].co; pb = V[b].co
    if abs(pa.z - bottom) < 0.02 and abs(pb.z - bottom) < 0.02:
        continue
    va0 = bm.verts.new((pa.x, pa.y, bottom)); vb0 = bm.verts.new((pb.x, pb.y, bottom))
    f = bm.faces.new((V[a], V[b], vb0, va0)); f.material_index = sm; f.smooth = False
# cleanup: triangulate everything new, delete zero-area
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.faces.ensure_lookup_table()
zf = [f for f in bm.faces if f.calc_area() < 1e-6]
if zf:
    bmesh.ops.delete(bm, geom=zf, context='FACES')
print(MODE, "deleted zero-area", len(zf))
G.finish_bm(obj, me, bm)
LOG["actions"].append({"action": "zero_area_deleted", "count": len(zf)})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step%s_ops.json" % CFG["step"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
