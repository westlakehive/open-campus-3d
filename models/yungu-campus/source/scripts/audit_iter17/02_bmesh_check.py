# -*- coding: utf-8 -*-
# Blender: bmesh checks on 02 Terrain for baseline_iter14 and fix_iter16 final
import bpy, bmesh, json, os
ROOT = r"G:\workplace\westlake\yungu_blend_project"
OUT = os.path.join(ROOT, "audit_iter17", "data")
res = {}
for tag, path in (("baseline_iter14", os.path.join(ROOT, "fix_iter14", "final_all_fixes_iter14.blend")),
                  ("final", os.path.join(ROOT, "fix_iter16", "final_all_fixes_iter16.blend"))):
    bpy.ops.wm.open_mainfile(filepath=path)
    o = bpy.data.objects["02 Terrain"]; me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    wire = sum(1 for e in bm.edges if e.is_wire)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
    degen6 = sum(1 for f in bm.faces if f.calc_area() < 1e-6)
    res[tag] = {"verts": len(bm.verts), "edges": len(bm.edges), "faces": len(bm.faces), "nonmanifold_edges": nonman, "boundary_edges": boundary,
                "wire_edges": wire, "degen_lt1e-9": degen, "degen_lt1e-6": degen6}
    bm.free()
    print("BM", tag, res[tag], flush=True)
json.dump(res, open(os.path.join(OUT, "bmesh_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE bmesh_check.json")
