# -*- coding: utf-8 -*-
# Rebuild building sub-block(s) as extruded prisms from the OSM polygon (blend coords).
# usage: blender --background --factory-startup --python rebuild_building.py -- <spec.json>
import bpy, bmesh, json, math, sys
from mathutils import Vector

spec = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
POLYS = {k: v for k, v in json.load(open(spec["polys_json"], encoding="utf-8")).items()}
bpy.ops.wm.open_mainfile(filepath=spec["src"])
LOG = {"step": spec.get("step"), "actions": []}
obj = bpy.data.objects[spec["object"]]
me = obj.data
slots = [s.material.name for s in obj.material_slots]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()

# 1) delete old sub-block geometry (faces whose centroid is inside any delete box)
boxes = spec.get("delete_boxes", [])
faces = []
for f in bm.faces:
    c = f.calc_center_median()
    if any(b[0] <= c.x <= b[2] and b[1] <= c.y <= b[3] for b in boxes):
        faces.append(f)
bmesh.ops.delete(bm, geom=faces, context='FACES')
print("deleted faces", len(faces))
LOG["actions"].append({"action": "delete_faces", "count": len(faces), "boxes": boxes})

# 2) extrude OSM polygon(s)
def add_prism(poly, z0, z1, wall_mat, roof_mat, plinth_h, plinth_mat):
    pts = [(p[0], p[1]) for p in poly]
    # ensure CCW (signed area > 0)
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    if a < 0:
        pts = pts[::-1]
    n = len(pts)
    wm = slots.index(wall_mat); rm = slots.index(roof_mat); pm = slots.index(plinth_mat)
    zb = z0; zp = min(z0 + plinth_h, z1)
    vb = [bm.verts.new((x, y, zb)) for x, y in pts]
    vp = [bm.verts.new((x, y, zp)) for x, y in pts]
    vt = [bm.verts.new((x, y, z1)) for x, y in pts]
    nf = 0
    # bottom
    f = bm.faces.new(vb[::-1]); f.material_index = pm; f.smooth = False; nf += 1
    # plinth walls: (vb_i, vb_{i+1}, vp_{i+1}, vp_i)  -> outward normal for CCW
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((vb[i], vb[j], vp[j], vp[i])); f.material_index = pm; f.smooth = False; nf += 1
        f = bm.faces.new((vp[i], vp[j], vt[j], vt[i])); f.material_index = wm; f.smooth = False; nf += 1
    # roof
    f = bm.faces.new(vt); f.material_index = rm; f.smooth = False; nf += 1
    print("prism", len(pts), "pts faces", nf)
    return nf

total = 0
for p in spec.get("polygons", []):
    total += add_prism(POLYS[p["id"]], p["z0"], p["z1"], p.get("wall", "steel"), p.get("roof", "roof"),
                       p.get("plinth", 0.9), p.get("plinth_mat", "stone"))
LOG["actions"].append({"action": "add_prisms", "faces": total,
                       "polys": [p["id"] for p in spec.get("polygons", [])]})

# 3) optional vertex translate (box select) for wings
for t in spec.get("translate_box", []):
    cnt = 0
    b = t["box"]; d = t["delta"]
    for v in bm.verts:
        if b[0] <= v.co.x <= b[2] and b[1] <= v.co.y <= b[3]:
            v.co.x += d[0]; v.co.y += d[1]; v.co.z += d[2]; cnt += 1
    print("translate_box", b, d, "verts", cnt)
    LOG["actions"].append({"action": "translate_box", "box": b, "delta": d, "verts": cnt})

bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=spec["dst"], copy=True)
print("SAVED", spec["dst"])
json.dump(LOG, open(spec["log"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
