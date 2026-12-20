import bpy
FIX=r"G:\workplace\westlake\yungu_blend_project\fix_iter4"
for fn in (r"G:\workplace\westlake\yungu_blend_project\snapshots\20261219_0004_baseline_step19\final_all_fixes_step19.baseline.blend",
           FIX+r"\step01_N01_bridge24.blend", FIX+r"\step05_N05_bridge03.blend"):
    bpy.ops.wm.open_mainfile(filepath=fn)
    for num in ("14","13"):
        o=bpy.data.objects["04 Bridges | %02d"%int(num)]
        vs=[o.matrix_world @ v.co for v in o.data.vertices]
        xs=[p.x for p in vs]; ys=[p.y for p in vs]
        print(fn.split("\\")[-1], num, "x %.1f..%.1f y %.1f..%.1f"%(min(xs),max(xs),min(ys),max(ys)), "loc",tuple(round(x,2) for x in o.location), "polys",len(o.data.polygons))
