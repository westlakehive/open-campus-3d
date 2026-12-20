# -*- coding: utf-8 -*-
# iter20 step01 — Z01: replace the M02/M08 1 m water cells with smooth simplified water polygons (z=-3.20)
# usage: blender --background --factory-startup --python step01_Z01.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter20"
POLY = json.load(open(FIX + r"\work\water_polys.json", encoding="utf-8"))
CENTERS = {"M02": (-174.1, -234.2), "M08": (-231.3, -151.0)}
LOG = {"step": "01", "finding": "Z01", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("01 Water | design pool and revetments")
wm = slots.index("water")
bm.faces.ensure_lookup_table()

# 1) delete the 1 m cells (tri area 0.5, z=-3.20, within 10 m of the two centres)
delf = []
for f in bm.faces:
    if f.material_index != wm: continue
    c = f.calc_center_median()
    if abs(c.z + 3.20) > 0.02: continue
    xs=[v.co.x for v in f.verts]; ys=[v.co.y for v in f.verts]
    if max(xs)-min(xs) > 1.06 or max(ys)-min(ys) > 1.06: continue
    for tag, (x, y) in CENTERS.items():
        if math.hypot(c.x - x, c.y - y) < 10.0:
            delf.append(f); break
if delf:
    bmesh.ops.delete(bm, geom=delf, context='FACES')
print("deleted cells tris", len(delf))
LOG["actions"].append({"action": "delete_cells", "tris": len(delf)})

# 2) add new smooth polygons at z=-3.20
added = {}
for tag, d in POLY.items():
    n = 0
    for pg in d["polys"]:
        pts = pg["pts"]
        try:
            vs = [bm.verts.new((p[0], p[1], -3.20)) for p in pts]
            f = bm.faces.new(vs)
        except ValueError:
            continue
        f.material_index = wm; f.smooth = False
        # ensure upward normal (CCW from above): compute signed area
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if a < 0: f.normal_flip()
        n += 1
    added[tag] = n
bm.faces.ensure_lookup_table()
ng = [f for f in bm.faces if len(f.verts) > 3 and f.material_index == wm]
if ng:
    bmesh.ops.triangulate(bm, faces=ng)
print("polygons added", added)
LOG["actions"].append({"action": "add_polys", "counts": added})

# 3) normalise normals + zero-area cleanup on water faces
bm.faces.ensure_lookup_table()
for f in bm.faces:
    if f.material_index == wm and f.normal.z < 0:
        f.normal_flip()
zf = [f for f in bm.faces if f.calc_area() < 1e-6]
if zf:
    bmesh.ops.delete(bm, geom=zf, context='FACES')
print("zero-area faces removed", len(zf))
LOG["actions"].append({"action": "zero_area_removed", "count": len(zf)})
G.finish_bm(obj, me, bm)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step01_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
