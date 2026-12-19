# -*- coding: utf-8 -*-
# iter4 step06 — N07: flip downward-facing deck top faces (asphalt/paving/slate) on bridges
# 05, 13..23 (24 done in step01). Geometry untouched; face indices from n07_flip_idx.json
# (bridge meshes are all-triangle meshes, loop-triangle order == polygon order).
# usage: blender --background --factory-startup --python step06_N07.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, sys

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter4"
IDX = json.load(open(FIX + r"\work\n07_flip_idx.json", encoding="utf-8"))
KEYS = json.load(open(FIX + r"\work\n07_flips.json", encoding="utf-8"))
LOG = {"step": "06", "finding": "N07", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

total = 0
for num_s, idxs in IDX.items():
    if not idxs:
        continue
    obj = bpy.data.objects["04 Bridges | %02d" % int(num_s)]
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    # sanity: first index centroid must match the expected centroid
    ok = True
    if bm.faces[idxs[0]] and len(bm.faces[idxs[0]].verts) == 3:
        c = obj.matrix_world @ bm.faces[idxs[0]].calc_center_median(); k = KEYS[num_s][0]
        ok = abs(c.x - k[0]) < 0.1 and abs(c.y - k[1]) < 0.1 and abs(c.z - k[2]) < 0.1
    print("bridge %02d: index-order check %s (n=%d)" % (int(num_s), ok, len(idxs)))
    n = 0
    if ok:
        for i in idxs:
            f = bm.faces[i]
            if len(f.verts) == 3:
                f.normal_flip(); n += 1
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    LOG["actions"].append({"bridge": int(num_s), "flipped": n, "targets": len(idxs), "order_ok": bool(ok)})
    total += n
bpy.context.view_layer.update()
print("total flipped", total)
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step06_ops.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
