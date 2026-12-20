# -*- coding: utf-8 -*-
# Blender 5.3: dump every mesh object of the Yungu blend to Pythons npz + meta json.
# Read-only: never saves the .blend.
import bpy
import json
import os
import sys
import numpy as np
from mathutils import Vector

BLEND = r"G:\workplace\westlake\yungu_blend_project\fix_iter16\final_all_fixes_iter16.blend"
OUT = r"G:\workplace\westlake\yungu_blend_project\audit_iter18\data"

bpy.ops.wm.open_mainfile(filepath=BLEND)
print("BLEND:", bpy.data.filepath)

os.makedirs(OUT, exist_ok=True)
arrays = {}
meta = {"blend": bpy.data.filepath, "objects": [], "collections": {}, "materials": []}

# collection membership incl. parents
col_parent = {}
for c in bpy.data.collections:
    for ch in c.children:
        col_parent[ch.name] = c.name

for c in bpy.data.collections:
    meta["collections"][c.name] = {
        "parent": col_parent.get(c.name),
        "objects": [o.name for o in c.objects],
        "children": [ch.name for ch in c.children],
    }

meta["materials"] = [m.name if m else None for m in bpy.data.materials]

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("MESH_OBJECTS:", len(meshes))

for idx, obj in enumerate(sorted(meshes, key=lambda o: o.name)):
    me = obj.data
    if me.users > 1:
        me = me.copy()  # evaluated copies only in memory, no save
    nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    mw = np.array(obj.matrix_world, dtype=np.float64)
    w = co.astype(np.float64) @ mw[:3, :3].T + mw[:3, 3]
    w = w.astype(np.float32)

    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tris = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", tris)
    tris = tris.reshape(nt, 3)
    poly_idx = np.empty(nt, dtype=np.int32)
    me.loop_triangles.foreach_get("polygon_index", poly_idx)
    npo = len(me.polygons)
    pmat = np.empty(npo, dtype=np.int32) if npo else np.zeros(0, dtype=np.int32)
    if npo:
        me.polygons.foreach_get("material_index", pmat)
    tri_mat = pmat[poly_idx] if npo else np.zeros(nt, dtype=np.int32)

    slot_names = [s.material.name if s.material else None for s in obj.material_slots]
    key = "o%02d" % idx
    arrays[key + "_v"] = w
    arrays[key + "_t"] = tris
    arrays[key + "_tm"] = tri_mat.astype(np.int16)

    bmin = w.min(axis=0).tolist() if nv else [0, 0, 0]
    bmax = w.max(axis=0).tolist() if nv else [0, 0, 0]
    meta["objects"].append({
        "key": key,
        "name": obj.name,
        "collections": [c.name for c in obj.users_collection],
        "verts": int(nv),
        "tris": int(nt),
        "min": [round(v, 3) for v in bmin],
        "max": [round(v, 3) for v in bmax],
        "slots": slot_names,
        "mods": [m.type for m in obj.modifiers],
        "parent": obj.parent.name if obj.parent else None,
        "matrix_world": [[round(float(x), 6) for x in row] for row in mw],
    })
    print("%s | %s | v=%d t=%d | x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f | mats=%s" % (
        key, obj.name, nv, nt, bmin[0], bmax[0], bmin[1], bmax[1], bmin[2], bmax[2], slot_names))

np.savez_compressed(os.path.join(OUT, "blend_meshes.npz"), **arrays)
with open(os.path.join(OUT, "blend_meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)
print("WROTE", os.path.join(OUT, "blend_meshes.npz"))
print("WROTE", os.path.join(OUT, "blend_meta.json"))
