# -*- coding: utf-8 -*-
# iter14 step01 — X01/X02: terrain shore-band sawtooth along the library island (bridge 15 east end)
#   1) tooth bed vertices (z=-3.21) adjacent to plateau vertices (z=-1.71) in the same triangle -> raise
#      to mid-slope -2.45 (kills the direct top->bed plunge; waterline becomes the bed ring)
#   2) steep triangles (z-range > 0.8) in the island zone -> 1-level subdivision (linear, surface unchanged,
#      per-triangle z-range halved)
# usage: blender --background --factory-startup --python step01_teeth.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter14"
ZONE = (-200.0, 150.0, -10.0, 330.0)
LOG = {"step": "01", "finding": "X01/X02", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)
obj, me, bm, slots = G.new_bm("02 Terrain")
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()


def zr(f):
    zs = [v.co.z for v in f.verts]
    return max(zs) - min(zs)


# --- iterate: raise teeth (top+bed in one triangle) and subdivide steep triangles (>0.8) up to 4 passes
total_teeth = 0; total_sub = 0
for it in range(4):
    teeth = set()
    for f in bm.faces:
        if len(f.verts) != 3: continue
        c = f.calc_center_median()
        if not (ZONE[0] < c.x < ZONE[2] and ZONE[1] < c.y < ZONE[3]): continue
        if zr(f) <= 0.8: continue
        zs = [v.co.z for v in f.verts]
        if max(zs) >= -1.75 and min(zs) <= -3.1:
            for v in f.verts:
                if v.co.z <= -3.1: teeth.add(v)
    if not teeth:
        pass
    else:
        for v in teeth: v.co.z = -2.45
        total_teeth += len(teeth)
    bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    steep_edges = set(); nf = 0
    for f in bm.faces:
        if len(f.verts) != 3: continue
        c = f.calc_center_median()
        if not (ZONE[0] < c.x < ZONE[2] and ZONE[1] < c.y < ZONE[3]): continue
        if zr(f) > 0.8:
            for e in f.edges: steep_edges.add(e)
            nf += 1
    print('pass', it, 'teeth', len(teeth), 'steep tris', nf)
    if nf == 0 and not teeth: break
    if steep_edges:
        bmesh.ops.subdivide_edges(bm, edges=list(steep_edges), cuts=1, use_grid_fill=True)
        bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.faces.ensure_lookup_table()
    total_sub += nf
    if nf == 0: break
print('total teeth raised', total_teeth, 'total steep tris subdivided', total_sub)
LOG['actions'].append({'action': 'iterate_teeth_and_subdivide', 'teeth': total_teeth, 'steep_subdivided': total_sub})
G.finish_bm(obj, me, bm)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step01_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
