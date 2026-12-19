# -*- coding: utf-8 -*-
# Step 14 — F03b: bridge 13 north approach east shift + kerb overlap cleanup.
# Based on step13. Only touches 03 Streets and paths (north approach zone) and deletes the
# east kerb segment lying under the bridge 13 deck. Bridge object itself is NOT modified.
# usage: blender --background --factory-startup --python fix_step14.py -- <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST = argv[0], argv[1]
LOG = {"step": "14", "finding": "F03b", "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)

DX = 6.9            # band full extent 349.0..356.4 (center 352.7) -> 355.9..363.3 (center 359.6 = bridge center)
Y_FULL = 168.0      # full shift up to y=168
Y_END = 194.0       # fade out to 0 at y=194 (before the north junction at y~199)
Y_MIN = 124.0
XW_LO0, XW_LO1 = 334.0, 349.0   # west side branch falloff
XW_HI1, XW_HI0 = 375.0, 356.6   # east side branch falloff

road = bpy.data.objects["03 Streets and paths"]
me = road.data
slots = [s.material.name for s in road.material_slots]
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# 1) delete the east kerb segment that sits under the bridge 13 deck (x 356.0..356.4, y 102.2..131.2)
faces = []
for f in bm.faces:
    c = f.calc_center_median()
    if slots[f.material_index] == "stone" and 355.5 <= c.x <= 357.0 and 100.0 <= c.y <= 131.15:
        faces.append(f)
bmesh.ops.delete(bm, geom=faces, context='FACES')
print("deleted east-kerb faces under deck:", len(faces))
LOG["actions"].append({"action": "delete_stone_kerb_under_deck", "count": len(faces),
                       "box": [355.5, 100.0, 357.0, 131.15]})

# 2) warp the north approach band east
bm.verts.ensure_lookup_table()
n = 0
for v in bm.verts:
    x, y = v.co.x, v.co.y
    if not (Y_MIN <= y <= Y_END + 2.0):
        continue
    if y <= Y_FULL:
        wy = 1.0
    else:
        wy = 1.0 - smoothstep((y - Y_FULL) / (Y_END - Y_FULL))
    if x < XW_HI0:
        wx = max(0.0, min(1.0, (x - XW_LO0) / (XW_LO1 - XW_LO0)))
    else:
        wx = max(0.0, min(1.0, (XW_HI1 - x) / (XW_HI1 - XW_HI0)))
    dx = DX * wy * wx
    if dx > 1e-4:
        v.co.x += dx
        n += 1
print("warped verts:", n)
LOG["actions"].append({"action": "warp_north_approach", "dx": DX, "verts": n,
                       "y_full": Y_FULL, "y_end": Y_END, "y_min": Y_MIN,
                       "x_west_fade": [XW_LO0, XW_LO1], "x_east_fade": [XW_HI0, XW_HI1]})

bm.normal_update()
bm.to_mesh(me)
bm.free()
me.update()
bpy.context.view_layer.update()

bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(r"G:\workplace\westlake\yungu_blend_project\fix\work\step14_ops.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
