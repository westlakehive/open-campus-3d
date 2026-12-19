# -*- coding: utf-8 -*-
# iter4 step01 — N01: bridge 24
#   1) rotate back -18.2 deg about (185.2,-241.0)  (undo the wrong step06 rotation; deck box -> 0 deg)
#   2) lower the stone kerb tops in the end 1.6 m bands to the deck top 0.657 (no white kerb standing above the deck)
#   3) flip the down-facing asphalt deck top faces (nz=-1 -> +1)
#   4) raise the approach ramps: west to 0.657 at the bridge west end, east down from 0.657 to 0.08
# usage: blender --background --factory-startup --python step01_N01.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "01", "finding": "N01", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

CX, CY, ANG = 185.2, -241.0, -18.2
DECK_Z = 0.657

# ---------------------------------------------------------------- 1) bridge 24 rotation
b24 = bpy.data.objects["04 Bridges | 24"]
me = b24.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
ang = math.radians(ANG)
ca, sa = math.cos(ang), math.sin(ang)
for v in bm.verts:
    dx = v.co.x - CX; dy = v.co.y - CY
    v.co.x = CX + dx * ca - dy * sa
    v.co.y = CY + dx * sa + dy * ca
bm.verts.ensure_lookup_table()
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
print("bridge24 after rotate: x %.2f..%.2f y %.2f..%.2f" % (x0, x1, y0, y1))
LOG["actions"].append({"action": "rotate_bridge24", "deg": ANG, "center": [CX, CY],
                       "bbox_after": [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)]})

# ---------------------------------------------------------------- 2) lower end kerb stones
slots = [s.material.name for s in b24.material_slots]
stone_idx = slots.index("stone")
END_BAND = 1.6
vert_ids = set()
for f in bm.faces:
    if f.material_index != stone_idx:
        continue
    c = f.calc_center_median()
    if (c.x <= x0 + END_BAND or c.x >= x1 - END_BAND) and c.z > DECK_Z - 0.02:
        for v in f.verts:
            if v.co.z > DECK_Z:
                vert_ids.add(v)
n = 0
for v in vert_ids:
    v.co.z = DECK_Z; n += 1
bm.verts.ensure_lookup_table()
print("stone kerb verts lowered:", n)
LOG["actions"].append({"action": "lower_end_kerb", "band_m": END_BAND, "new_top_z": DECK_Z, "verts": n})

# ---------------------------------------------------------------- 3) flip deck top faces (asphalt, horizontal, nz<0)
bm.normal_update()
asph_idx = slots.index("asphalt")
flipped = 0
for f in bm.faces:
    if f.material_index != asph_idx:
        continue
    nz = f.normal.z
    if abs(nz) > 0.5 and nz < 0:
        f.normal_flip(); flipped += 1
print("flipped asphalt deck faces:", flipped)
LOG["actions"].append({"action": "flip_deck_normals", "mat": "asphalt", "faces": flipped})

bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
bpy.context.view_layer.update()

# ---------------------------------------------------------------- 4) approach ramps (road + markings)
PROF_W = [(148, -0.01), (152, -0.02), (153, 0.13), (155, 0.13), (156, 0.19), (157, 0.24), (158, 0.26),
          (159, 0.29), (160, 0.33), (161, 0.41), (162, 0.46), (163, 0.46), (164, 0.48), (165, 0.52),
          (166, 0.52), (172, 0.52)]
PROF_E = [(202, 0.52), (205, 0.52), (206, 0.47), (207, 0.39), (208, 0.38), (209, 0.27), (210, 0.20),
          (211, 0.11), (212, 0.11), (213, 0.09), (216, 0.09)]
PSW = np.array(PROF_W); PSE = np.array(PROF_E)
SLOPE_W = 0.04
SLOPE_E = (DECK_Z - 0.08) / (212.0 - x1)


def delta_w(x):
    if x > x0 or x < 148.0:
        return 0.0
    top = float(np.interp(x, PSW[:, 0], PSW[:, 1]))
    target = DECK_Z - SLOPE_W * (x0 - x)
    return max(0.0, target - top)


def delta_e(x):
    if x < x1 or x > 212.0:
        return 0.0
    top = float(np.interp(x, PSE[:, 0], PSE[:, 1]))
    target = DECK_Z - SLOPE_E * (x - x1)
    return max(0.0, target - top)


def warp_object(objname, mats, box, fn):
    obj = bpy.data.objects.get(objname)
    if obj is None:
        return 0
    me2 = obj.data
    sl2 = [s.material.name if s.material else None for s in obj.material_slots]
    bm2 = bmesh.new(); bm2.from_mesh(me2); bm2.verts.ensure_lookup_table(); bm2.faces.ensure_lookup_table()
    vids = set()
    for f in bm2.faces:
        m = sl2[f.material_index]
        if mats is not None and m not in mats:
            continue
        c = f.calc_center_median()
        if box[0] <= c.x <= box[2] and box[1] <= c.y <= box[3]:
            for v in f.verts:
                vids.add(v)
    cnt = 0
    for v in vids:
        dz = fn(v.co.x)
        if abs(dz) > 1e-5:
            v.co.z += dz; cnt += 1
    bm2.normal_update(); bm2.to_mesh(me2); bm2.free(); me2.update()
    return cnt


CW = warp_object("03 Streets and paths", {"asphalt", "stone"}, (148.0, -246.9, x0 + 0.05, -235.0), delta_w)
CE = warp_object("03 Streets and paths", {"asphalt", "stone"}, (x1 - 0.05, -246.9, 213.0, -235.0), delta_e)
CM = warp_object("03 Street markings", None, (x1 - 0.05, -246.9, 213.0, -235.0), delta_e)
print("ramp verts: west", CW, "east road", CE, "east markings", CM)
LOG["actions"].append({"action": "approach_ramps", "west_verts": CW, "east_road_verts": CE, "east_marking_verts": CM,
                       "slope_w": SLOPE_W, "slope_e": round(SLOPE_E, 4)})

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix_iter4\work\step01_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
