# -*- coding: utf-8 -*-
# Step 01 — F01 (bridge 14 east 22.15 m) + R01 (approach ramps removed, bank paths restored,
# west riverside band warped south clear of the OSM water inlet).
# usage: blender --background --factory-startup --python fix_step01.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
WARP = json.load(open(r"G:\workplace\westlake\yungu_blend_project\fix\work\r01_warp.json", encoding="utf-8"))
LOG = {"step": "01", "actions": []}

bpy.ops.wm.open_mainfile(filepath=SRC)
scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'

# ---------------------------------------------------------------- F01: bridge 14
DX = 22.15
o = bpy.data.objects["04 Bridges | 14"]
loc0 = list(o.location)
o.matrix_world = Matrix.Translation((DX, 0.0, 0.0)) @ o.matrix_world
bpy.context.view_layer.update()
mw = o.matrix_world
LOG["actions"].append({"action": "translate_bridge", "object": o.name, "dx": DX,
                       "loc_before": [round(v, 3) for v in loc0],
                       "loc_after": [round(v, 3) for v in list(o.location)]})
print("bridge14 moved", loc0, "->", list(o.location))

# ---------------------------------------------------------------- R01: road mesh
road = bpy.data.objects["03 Streets and paths"]
me = road.data
slots = [s.material.name for s in road.material_slots]
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()


def face_center(f):
    c = f.calc_center_median()
    return c.x, c.y, c.z


def delete_faces(pred, label):
    faces = [f for f in bm.faces if pred(f)]
    n = len(faces)
    if n:
        bmesh.ops.delete(bm, geom=faces, context='FACES')
    print("deleted", n, label)
    LOG["actions"].append({"action": "delete_faces", "label": label, "count": n})
    return n


# 1) north bridgehead landing + the two ramps (island 13 paving patch, 227 faces)
delete_faces(lambda f: slots[f.material_index] == "paving" and -328.2 < face_center(f)[0] < -315.0
             and -92.4 < face_center(f)[1] < -80.5, "north landing+ramps (bridge 14)")
# 2) south bridgehead oval plaza (island 12 paving, 188 faces)
delete_faces(lambda f: slots[f.material_index] == "paving" and -329.0 < face_center(f)[0] < -316.0
             and -123.0 < face_center(f)[1] < -111.0, "south oval plaza (bridge 14)")

bm.verts.ensure_lookup_table()


def find_vert(x, y, z, tol=0.03):
    for v in bm.verts:
        if abs(v.co.x - x) < tol and abs(v.co.y - y) < tol and abs(v.co.z - z) < tol:
            return v
    return None


def add_face(points, matname):
    """points: list of (x,y,z) CCW seen from +z. Reuses nearby existing verts."""
    vs = []
    for p in points:
        v = find_vert(*p)
        if v is None:
            v = bm.verts.new(p)
        vs.append(v)
    try:
        f = bm.faces.new(vs)
    except ValueError:
        print("face exists", points)
        return None
    f.material_index = slots.index(matname)
    f.smooth = False
    return f


# 3) restore red bank path across the old bridge deck notch (z 0.06)
add_face([(-324.80, -89.42, 0.06), (-321.20, -89.27, 0.06), (-321.20, -88.00, 0.06), (-324.80, -88.00, 0.06)], "red")
# 4) restore asphalt band across the old bridge deck notch (z 0.11)
add_face([(-324.80, -112.25, 0.11), (-321.20, -112.25, 0.11), (-321.20, -115.00, 0.11), (-324.80, -114.27, 0.11)], "asphalt")
# 5) restore stone kerb line across the old bridge gap (z 0.12)
add_face([(-324.80, -112.245, 0.12), (-321.20, -112.24, 0.12), (-321.20, -111.875, 0.12), (-324.80, -111.88, 0.12)], "stone")
LOG["actions"].append({"action": "add_restore_faces", "faces": 3})

# 6) R01 warp: shift the riverside band south clear of the OSM water inlet
X0, DXW, DELTA = WARP["x0"], WARP["dx"], WARP["delta"]


def delta_at(x):
    t = (x - X0) / DXW
    i = int(math.floor(t))
    if i < 0:
        return DELTA[0]
    if i >= len(DELTA) - 1:
        return DELTA[-1]
    fr = t - i
    return DELTA[i] * (1 - fr) + DELTA[i + 1] * fr


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


n_warped = 0
for v in bm.verts:
    x, y = v.co.x, v.co.y
    if -448.5 <= x <= -382.5 and -126.0 <= y <= -103.5:
        w = 1.0
        if y < -121.0:
            w = smoothstep((y + 126.0) / 5.0)
        if y > -105.0:
            w = min(w, smoothstep((-103.5 - y) / 1.5))
        if w > 0:
            v.co.y += delta_at(x) * w
            n_warped += 1
print("warped verts", n_warped)
LOG["actions"].append({"action": "warp_riverside_band", "verts": n_warped,
                       "x_range": [-448.5, -382.5], "y_range": [-126.0, -103.5]})

bm.normal_update()
# 7) trim the remnant: the N-S road ramp at x=-441 dead-ends into the river per OSM water;
#    delete its part north of the shoreline so nothing pokes into the water inlet.
SHORE = WARP["shore"]


def shore_at(x):
    t = (x - X0) / DXW
    i = int(math.floor(t))
    if i < 0: i = 0
    if i >= len(SHORE) - 1: return SHORE[-1]
    a, b = SHORE[i], SHORE[i + 1]
    if a is None: a = b
    if b is None: b = a
    return a * (1 - (t - i)) + b * (t - i)


bm.faces.ensure_lookup_table()
trim = []
for f in bm.faces:
    c = f.calc_center_median()
    if -446.0 <= c.x <= -431.5 and -125.0 <= c.y <= -101.0:
        s = shore_at(c.x)
        if s is not None and c.y > s - 0.8:
            trim.append(f)
print("trim ramp faces", len(trim))
if trim:
    bmesh.ops.delete(bm, geom=trim, context='FACES')
LOG["actions"].append({"action": "trim_river_ramp_faces", "count": len(trim), "x_range": [-446.0, -431.5]})

bm.normal_update()
bm.to_mesh(me)
bm.free()
me.update()
bpy.context.view_layer.update()

bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix\work\step01_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
