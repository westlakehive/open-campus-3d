# -*- coding: utf-8 -*-
# Step 19 (cleanup, optional item): remove the degenerate wall faces + duplicate closing vertex
# left by the prism rebuild of G2, G1, F16, F17 (OSM polygons are closed rings whose last point
# equals the first -> duplicate vertex + zero-area wall quad).
# usage: blender --background --factory-startup --python fix_step19.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix"
POLYS = json.load(open(FIX + r"\work\osm_polys.json", encoding="utf-8"))
TARGETS = {
    "21 North | colleges": ["1089412873", "1086146160"],
    "27 Dining halls": ["1087909154", "1087909163"],
}
LOG = {"step": "19", "finding": "cleanup-rebuilt-prisms", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)


def man_stats(bm):
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bd = sum(1 for e in bm.edges if e.is_boundary)
    return nm, bd


for objname, pids in TARGETS.items():
    obj = bpy.data.objects[objname]
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    nv0, nf0 = len(bm.verts), len(bm.faces)
    nm0, bd0 = man_stats(bm)
    # 1) merge duplicate closing vertices on the prism vertex columns (match polygon xy, tol 1e-3)
    pset = []
    for pid in pids:
        for p in POLYS[pid]:
            pset.append((p[0], p[1]))
    dup = []
    for v in bm.verts:
        for (px, py) in pset:
            if abs(v.co.x - px) < 1e-3 and abs(v.co.y - py) < 1e-3:
                dup.append(v)
                break
    ndup_before = len(dup)
    if dup:
        bmesh.ops.remove_doubles(bm, verts=dup, dist=1e-4)
    # 2) delete zero-area faces
    bm.faces.ensure_lookup_table()
    zf = [f for f in bm.faces if f.calc_area() < 1e-6]
    nzf = len(zf)
    if zf:
        bmesh.ops.delete(bm, geom=zf, context='FACES')
    nm1, bd1 = man_stats(bm)
    nv1, nf1 = len(bm.verts), len(bm.faces)
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    print("%s: verts %d->%d faces %d->%d | prism-column verts merged %d | zero-area faces deleted %d | non-manifold edges %d->%d boundary %d->%d"
          % (objname, nv0, nv1, nf0, nf1, ndup_before, nzf, nm0, nm1, bd0, bd1))
    LOG["actions"].append({"object": objname, "verts_before": nv0, "verts_after": nv1,
                           "faces_before": nf0, "faces_after": nf1, "prism_col_verts": ndup_before,
                           "zero_faces_deleted": nzf, "nonmanifold_before": nm0, "nonmanifold_after": nm1,
                           "boundary_before": bd0, "boundary_after": bd1})

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step19_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
