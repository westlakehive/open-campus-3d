# -*- coding: utf-8 -*-
# Generic object transform + road sub-mesh ops driven by a JSON spec.
# usage: blender --background --factory-startup --python apply_spec.py -- <spec.json>
import bpy, bmesh, json, math, sys
from mathutils import Matrix, Vector

spec = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=spec["src"])
LOG = {"step": spec.get("step"), "actions": []}

for b in spec.get("bridges", []):
    obj = bpy.data.objects[b["name"]]
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    for st in b.get("stretch", []):
        ax = {"x": 0, "y": 1, "z": 2}[st["axis"]]
        d = st["delta"] if isinstance(st["delta"], list) else [st["delta"], 0, 0]
        cnt = 0
        for v in bm.verts:
            c = v.co[ax]
            hit = c > st["value"] if st["op"] == ">" else c < st["value"]
            if hit:
                v.co.x += d[0]; v.co.y += d[1]; v.co.z += d[2]; cnt += 1
        LOG["actions"].append({"action": "stretch", "object": b["name"], "axis": st["axis"],
                               "op": st["op"], "value": st["value"], "delta": d, "verts": cnt})
        print("stretch", b["name"], st["axis"], st["op"], st["value"], d, "verts", cnt)
    if b.get("rotate_z_deg"):
        ang = math.radians(b["rotate_z_deg"])
        cx, cy = b.get("rotate_center", [0, 0])
        R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((-cx, -cy, 0))
        for v in bm.verts:
            p = R @ Vector((v.co.x, v.co.y, v.co.z))
            v.co = p
        LOG["actions"].append({"action": "rotate_z", "object": b["name"], "deg": b["rotate_z_deg"],
                               "center": [cx, cy]})
        print("rotated", b["name"], b["rotate_z_deg"], "deg about", (cx, cy))
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    t = b.get("translate", [0, 0, 0])
    if any(t):
        obj.matrix_world = Matrix.Translation(t) @ obj.matrix_world
        LOG["actions"].append({"action": "translate", "object": b["name"], "delta": t})
        print("translated", b["name"], t)
bpy.context.view_layer.update()

road = bpy.data.objects.get("03 Streets and paths")
if road is not None and spec.get("road_ops"):
    me = road.data
    slots = [s.material.name for s in road.material_slots]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    for op in spec["road_ops"]:
        if op["type"] == "delete":
            box = op["box"]
            faces = []
            for f in bm.faces:
                c = f.calc_center_median()
                if op.get("mat") and slots[f.material_index] != op["mat"]:
                    continue
                if box[0] <= c.x <= box[2] and box[1] <= c.y <= box[3]:
                    faces.append(f)
            bmesh.ops.delete(bm, geom=faces, context='FACES')
            print("deleted", len(faces), "road faces", op)
            LOG["actions"].append({"action": "road_delete", "op": op, "count": len(faces)})
        elif op["type"] == "warp_dx":
            box = op["box"]; f0, f1 = op["fade_y"]; dx = op["dx"]
            cnt = 0
            for v in bm.verts:
                if box[0] <= v.co.x <= box[2] and box[1] <= v.co.y <= box[3]:
                    w = max(0.0, min(1.0, (v.co.y - f0) / (f1 - f0)))
                    if w > 0:
                        v.co.x += dx * w
                        cnt += 1
            print("warp_dx", dx, "verts", cnt)
            LOG["actions"].append({"action": "road_warp_dx", "op": op, "verts": cnt})
        elif op["type"] == "add_quads":
            for q in op["quads"]:
                pts = [tuple(p) for p in q["pts"]]
                vs = []
                for p in pts:
                    v = None
                    for vv in bm.verts:
                        if abs(vv.co.x - p[0]) < 0.05 and abs(vv.co.y - p[1]) < 0.05 and abs(vv.co.z - p[2]) < 0.05:
                            v = vv; break
                    if v is None:
                        v = bm.verts.new(p)
                    vs.append(v)
                f = bm.faces.new(vs)
                f.material_index = slots.index(q["mat"])
                f.smooth = False
                print("added quad", q["mat"], [round(c, 2) for c in f.calc_center_median()])
            LOG["actions"].append({"action": "road_add_quads", "count": len(op["quads"])})
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    bpy.context.view_layer.update()

bpy.ops.wm.save_as_mainfile(filepath=spec["dst"], copy=True)
print("SAVED", spec["dst"])
outlog = spec.get("log") or (spec["dst"] + ".ops.json")
json.dump(LOG, open(outlog, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
