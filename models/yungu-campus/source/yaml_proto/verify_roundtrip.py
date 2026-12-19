import bpy, numpy as np, sys

SRC = r"G:\workplace\westlake\yungu_blend_project\fix_iter20\final_all_fixes_iter20.blend"
DST = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else r"G:\workplace\westlake\yungu_blend_project\yaml_proto\compiled_campus.blend"

def snap():
    out = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data
        v = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", v)
        n = len(me.polygons)
        mi = np.empty(n, dtype=np.int32); me.polygons.foreach_get("material_index", mi)
        lv = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", lv)
        out[o.name] = dict(v=v.reshape(-1, 3), mi=mi, lv=lv, m=np.array(o.matrix_world), mats=[s.material.name if s.material else None for s in o.material_slots], nv=len(me.vertices), nf=n)
    return out

bpy.ops.wm.open_mainfile(filepath=SRC); a = snap()
bpy.ops.wm.open_mainfile(filepath=DST); b = snap()
print("counts source/compiled", len(a), len(b))
missing = sorted(set(a) - set(b)); extra = sorted(set(b) - set(a))
print("missing", missing[:5], "extra", extra[:5])
bad = 0; maxd = 0.0; nv_ok = 0
for k in sorted(set(a) & set(b)):
    if a[k]["nv"] != b[k]["nv"] or a[k]["nf"] != b[k]["nf"] or a[k]["mats"] != b[k]["mats"]:
        bad += 1; print("DIFF META", k, a[k]["nv"], b[k]["nv"], a[k]["nf"], b[k]["nf"], a[k]["mats"], b[k]["mats"]); continue
    if a[k]["v"].shape != b[k]["v"].shape or not np.allclose(a[k]["v"], b[k]["v"], atol=1e-5):
        bad += 1; print("DIFF VERTS", k, float(np.abs(a[k]["v"] - b[k]["v"]).max()) if a[k]["v"].shape == b[k]["v"].shape else "shape"); continue
    if not np.array_equal(a[k]["mi"], b[k]["mi"]) or not np.array_equal(a[k]["lv"], b[k]["lv"]):
        bad += 1; print("DIFF FACES", k); continue
    if not np.allclose(a[k]["m"], b[k]["m"], atol=1e-5):
        bad += 1; print("DIFF MATRIX", k); continue
    nv_ok += 1
print("VERIFY ok", nv_ok, "bad", bad, "src", len(a), "dst", len(b))
