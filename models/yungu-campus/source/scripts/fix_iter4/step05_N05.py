# -*- coding: utf-8 -*-
# iter4 step05 — N05: bridge 03 both ends: raise the approach road in a 4 m ramp from 0.10 up to the
# deck level 0.27 at the end faces (removes the 0.17 m step at both ends).
# usage: blender --background --factory-startup --python step05_N05.py -- <src.blend> <dst.blend>
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "05", "finding": "N05", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

ENDS = [(-0.985, -0.173, 191.32, 174.42), (0.985, 0.173, 312.30, 196.03)]  # outward dir, end point
RAMP = 4.0
DZ = 0.17
HALF_W = 6.5
SKIP_MATS = {"red"}

for objname in ("03 Streets and paths",):
    obj = bpy.data.objects[objname]
    me = obj.data
    slots = [s.material.name if s.material else None for s in obj.material_slots]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    vids = set()
    for f in bm.faces:
        if slots[f.material_index] in SKIP_MATS:
            continue
        c = f.calc_center_median()
        for (ux, uy, ex, ey) in ENDS:
            dx = c.x - ex; dy = c.y - ey
            d = dx * ux + dy * uy
            lat = -dx * uy + dy * ux
            if -0.6 <= d <= RAMP + 0.3 and abs(lat) <= HALF_W:
                for v in f.verts:
                    vids.add(v)
                break
    # per-vertex delta (by vertex position): max over ends
    n = 0
    for v in vids:
        best = 0.0
        for (ux, uy, ex, ey) in ENDS:
            dx = v.co.x - ex; dy = v.co.y - ey
            d = max(0.0, dx * ux + dy * uy)
            lat = -dx * uy + dy * ux
            if d <= RAMP and abs(lat) <= HALF_W:
                dz = DZ * (1 - d / RAMP)
                if dz > best:
                    best = dz
        if best > 1e-4:
            # only raise the low road part (z <= 0.16) so the bridge paving is not lifted
            if v.co.z <= 0.16:
                v.co.z += best; n += 1
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    print("ramp verts", n)
    LOG["actions"].append({"action": "ramp_bridge03_ends", "ramp_m": RAMP, "dz": DZ, "verts": n, "object": objname})

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix_iter4\work\step05_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
