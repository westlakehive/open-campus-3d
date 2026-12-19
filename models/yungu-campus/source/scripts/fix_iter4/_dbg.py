import bpy, json
FIX=r"G:\workplace\westlake\yungu_blend_project\fix_iter4"
KEYS=json.load(open(FIX+r"\work\n07_flips.json"))
bpy.ops.wm.open_mainfile(filepath=FIX+r"\step05_N05_bridge03.blend")
for num in ("14","13"):
    o=bpy.data.objects["04 Bridges | %02d"%int(num)]; me=o.data
    print(num,"polys",len(me.polygons),"keys",len(KEYS[num]),"first key",KEYS[num][0])
    k=KEYS[num][0]
    best=None
    for i,f in enumerate(me.polygons):
        c=f.center
        d=abs(c.x-k[0])+abs(c.y-k[1])+abs(c.z-k[2])
        if best is None or d<best[0]: best=(d,i,c.x,c.y,c.z)
    print("  nearest poly",best)
    f0=me.polygons[0]
    print("  poly0 center",f0.center[:],"nverts",len(f0.vertices))
