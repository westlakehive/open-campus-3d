# -*- coding: utf-8 -*-
# Blender batch: render walk cameras (EEVEE, 384x256) from walk_cams.json
import bpy, json, os, sys, math
from mathutils import Vector

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BLEND = os.path.join(ROOT, "fix_iter12", "final_all_fixes_iter12.blend")
OUTD = os.path.join(ROOT, "audit_iter14", "overlays", "walk")
os.makedirs(OUTD, exist_ok=True)
cams = json.load(open(os.path.join(ROOT, "audit_iter14", "data", "walk_cams.json"), encoding="utf-8"))["cams"]

bpy.ops.wm.open_mainfile(filepath=BLEND)
scn = bpy.context.scene
try:
    scn.render.engine = "BLENDER_EEVEE"
except Exception:
    scn.render.engine = "BLENDER_EEVEE"
scn.render.resolution_x = 384; scn.render.resolution_y = 256; scn.render.resolution_percentage = 100
scn.render.image_settings.file_format = 'PNG'
try:
    scn.eevee.taa_render_samples = 8
except Exception:
    pass
cd = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cd); scn.collection.objects.link(co)
cd.lens = 26.0; cd.clip_start = 0.05; cd.clip_end = 5000
scn.camera = co
if not any(o.type == 'LIGHT' for o in scn.objects):
    ld = bpy.data.lights.new("sun", 'SUN'); ld.energy = 3.5
    lo = bpy.data.objects.new("sun", ld); lo.rotation_euler = (math.radians(50), 0, math.radians(40)); scn.collection.objects.link(lo)
if scn.world is None:
    scn.world = bpy.data.worlds.new("w")
scn.world.use_nodes = True
bg = scn.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1.0); bg.inputs[1].default_value = 1.0

for i, c in enumerate(cams):
    cam_pos = Vector(c["cam"]); tgt = Vector(c["tgt"])
    co.location = cam_pos
    co.rotation_euler = (tgt - cam_pos).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = os.path.join(OUTD, "w_%03d.png" % i)
    bpy.ops.render.render(write_still=True)
    if i % 20 == 0:
        print("WALK", i, c["p"], flush=True)
print("WALK DONE", len(cams))
