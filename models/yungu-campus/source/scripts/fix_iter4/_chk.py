import bpy
bpy.ops.wm.open_mainfile(filepath=r"G:\workplace\westlake\yungu_blend_project\snapshots\20261219_0004_baseline_step19\final_all_fixes_step19.baseline.blend")
for n in ("04 Bridges | 05","04 Bridges | 13","04 Bridges | 24","04 Bridges | 17","04 Bridges | 18"):
    o=bpy.data.objects[n]; me=o.data
    nt=sum(1 for p in me.polygons if len(p.vertices)==3)
    print(n,"polys",len(me.polygons),"tris",nt, "ntri",len(me.loop_triangles) if False else "")
