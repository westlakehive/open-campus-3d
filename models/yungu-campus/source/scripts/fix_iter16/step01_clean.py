# -*- coding: utf-8 -*-
# iter16 step01 — 02 Terrain only: remove zero-area sliver triangles left by iter14 subdivision
#   dissolve_degenerate (dist 1e-6) -> delete any remaining faces with area < 1e-6
# usage: blender --background --factory-startup --python step01_clean.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter16"
LOG = {"step": "01", "finding": "zero-area terrain tris", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj = bpy.data.objects["02 Terrain"]
me = obj.data
n_v0, n_f0 = len(me.vertices), len(me.polygons)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()


def triA(f):
    if len(f.verts) != 3:
        return 1.0
    a, b, c = [v.co for v in f.verts]
    return 0.5 * abs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x))


def stats(bm):
    z = [f.calc_area() for f in bm.faces]
    nm = sum(1 for e in bm.edges if len(e.link_faces) not in (1, 2))
    bd = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    return {"verts": len(bm.verts), "faces": len(bm.faces), "area<1e-6": sum(1 for a in z if a < 1e-6),
            "area<1e-9": sum(1 for a in z if a < 1e-9), "nonmanifold": nm, "boundary_edges": bd,
            "zmin": round(min(v.co.z for v in bm.verts), 4), "zmax": round(max(v.co.z for v in bm.verts), 4)}


s0 = stats(bm)
print("BEFORE", s0)
# 1) dissolve degenerate geometry (zero-area faces / zero-length edges), tiny distance
bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=list(bm.edges))
bm.faces.ensure_lookup_table()
s1 = stats(bm)
print("after dissolve_degenerate", s1)
# 2) remaining tiny faces: collapse their shortest edge (weld the collinear midpoint), keeps manifoldness
for it in range(6):
    bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    tiny = [f for f in bm.faces if triA(f) < 1e-6]
    if not tiny: break
    print('pass', it, 'tiny', len(tiny))
    ed = []
    for f in tiny:
        se = min(f.edges, key=lambda e: e.calc_length())
        ed.append(se)
    ed = list({e for e in ed})
    try:
        bmesh.ops.collapse(bm, edges=ed, uvs=False)
    except Exception as e:
        print('collapse err', e); break
    bm.faces.ensure_lookup_table()
    ng = [f for f in bm.faces if len(f.verts) > 3]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
print('remaining tiny faces', sum(1 for f in bm.faces if triA(f) < 1e-6))
# 3) triangulate every n-gon then collapse any remaining degenerate triangle (area<1e-6)
bm.faces.ensure_lookup_table()
ng = [f for f in bm.faces if len(f.verts) > 3]
if ng:
    bmesh.ops.triangulate(bm, faces=ng)
    print('triangulated n-gons', len(ng))
for it in range(8):
    bm.faces.ensure_lookup_table()
    tiny = [f for f in bm.faces if len(f.verts) == 3 and triA(f) < 1e-6]
    if not tiny: break
    print('tri pass', it, 'tiny', len(tiny))
    ed = list({min(f.edges, key=lambda e: e.calc_length()) for f in tiny})
    bmesh.ops.collapse(bm, edges=ed, uvs=False)
    bm.faces.ensure_lookup_table()
    ng = [f for f in bm.faces if len(f.verts) > 3]
    if ng: bmesh.ops.triangulate(bm, faces=ng)
print('final tiny tris', sum(1 for f in bm.faces if len(f.verts)==3 and triA(f) < 1e-6))
bm.faces.ensure_lookup_table()
bm.faces.ensure_lookup_table()
s2 = stats(bm)
print("AFTER", s2)
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.context.view_layer.update()
print("mesh verts/faces", n_v0, "->", len(me.vertices), "/", n_f0, "->", len(me.polygons))
LOG["actions"].append({"before": s0, "after_dissolve": s1, "after": s2})
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step01_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
