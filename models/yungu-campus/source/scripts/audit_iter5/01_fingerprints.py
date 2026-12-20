# -*- coding: utf-8 -*-
# Blender 5.3 --background --factory-startup --python 01_fingerprints_iter5.py
# Read-only fingerprints: original, step19 baseline snapshot, fix_iter4 step01..09, final.
import bpy, json, os, hashlib, glob
import numpy as np

ROOT = r"G:\workplace\westlake\yungu_blend_project"
OUT = os.path.join(ROOT, "audit_iter5", "data")
os.makedirs(OUT, exist_ok=True)

snap = os.path.join(ROOT, "snapshots", "20261219_0004_baseline_step19")
files = [
    ("original", os.path.join(snap, "original_云谷校区_工学院与篮球场河湾双桥.blend")),
    ("step19", os.path.join(snap, "final_all_fixes_step19.baseline.blend")),
]
for i in range(1, 10):
    hits = glob.glob(os.path.join(ROOT, "fix_iter4", "step%02d_*.blend" % i))
    if hits:
        files.append(("fix%02d" % i, hits[0]))
files.append(("final", os.path.join(ROOT, "fix_iter4", "final_all_fixes_iter4.blend")))


def h(arr, dtype="f4"):
    return hashlib.sha1(np.ascontiguousarray(arr, dtype=dtype).tobytes()).hexdigest()[:16]


out = {}
for tag, path in files:
    bpy.ops.wm.open_mainfile(filepath=path)
    rec = {"path": path, "objects": {}, "counts": {}, "materials": [], "collections": {}, "images": []}
    by = {}
    for o in bpy.data.objects:
        by[o.type] = by.get(o.type, 0) + 1
    rec["counts"] = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes), "materials": len(bpy.data.materials),
                     "collections": len(bpy.data.collections), "images": len(bpy.data.images),
                     "node_groups": len(bpy.data.node_groups), "objects_by_type": by}
    rec["materials"] = sorted(m.name for m in bpy.data.materials)
    rec["images"] = sorted(im.name for im in bpy.data.images)
    rec["collections"] = {c.name: sorted(o.name for o in c.objects) for c in bpy.data.collections}
    for o in sorted(bpy.data.objects, key=lambda x: x.name):
        e = {"type": o.type}
        if o.type == "MESH":
            me = o.data
            nv = len(me.vertices); npo = len(me.polygons)
            co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get("co", co); co = co.reshape(nv, 3)
            mw = np.array(o.matrix_world, dtype=np.float64)
            w = co.astype(np.float64) @ mw[:3, :3].T + mw[:3, 3]
            e["verts"] = nv; e["polys"] = npo
            e["slots"] = [s.material.name if s.material else None for s in o.material_slots]
            mi = np.empty(npo, dtype=np.int32); me.polygons.foreach_get("material_index", mi)
            e["mat_hash"] = h(mi, "i4")
            e["mat_counts"] = np.bincount(mi, minlength=max(1, len(e["slots"]))).tolist()
            e["co_hash"] = h(np.round(co, 3)); e["w_hash"] = h(np.round(w, 3))
            # face orientation hash: dot(normal, face-center) rel / normal signs via polygon normals
            nn = np.empty(npo * 3, dtype=np.float32); me.polygons.foreach_get("normal", nn); nn = nn.reshape(npo, 3)
            e["normal_hash"] = h(np.round(nn, 2))
            e["matrix"] = [round(float(x), 5) for x in mw.reshape(-1)]
            e["bbox"] = [round(float(w[:, i].min()), 3) for i in range(3)] + [round(float(w[:, i].max()), 3) for i in range(3)]
            e["uv_layers"] = [uv.name for uv in me.uv_layers]
            e["color_attrs"] = [a.name for a in me.color_attributes]
            e["mods"] = [(m.type, m.name) for m in o.modifiers]
            e["parent"] = o.parent.name if o.parent else None
            e["users_collection"] = sorted(c.name for c in o.users_collection)
        rec["objects"][o.name] = e
    out[tag] = rec
    print("FP", tag, rec["counts"]["objects"], rec["counts"]["materials"], rec["counts"]["collections"], flush=True)

json.dump(out, open(os.path.join(OUT, "fingerprints.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("WROTE fingerprints for", len(out), "versions")
