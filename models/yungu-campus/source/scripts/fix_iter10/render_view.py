# -*- coding: utf-8 -*-
# Render one perspective view of a blend with EEVEE (fallback Workbench).
# usage: blender --background --factory-startup --python render_view.py -- <blend> <out.png> <cam x y z> <target x y z> <lens> [engine]
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT = argv[0], argv[1]
cam_pos = Vector([float(v) for v in argv[2:5]])
tgt = Vector([float(v) for v in argv[5:8]])
lens = float(argv[8]) if len(argv) > 8 else 35.0
engine = argv[9] if len(argv) > 9 else "BLENDER_EEVEE"

bpy.ops.wm.open_mainfile(filepath=BLEND)
scn = bpy.context.scene
try:
    scn.render.engine = engine
except Exception as e:
    print("engine fail", e)
    scn.render.engine = "BLENDER_EEVEE"
scn.render.resolution_x = 1200
scn.render.resolution_y = 800
scn.render.resolution_percentage = 100
scn.render.filepath = OUT
scn.render.image_settings.file_format = 'PNG'
try:
    scn.eevee.taa_render_samples = 16
except Exception:
    pass

# camera
cd = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cd)
scn.collection.objects.link(co)
co.location = cam_pos
d = tgt - cam_pos
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cd.lens = lens
cd.clip_start = 0.05
cd.clip_end = 5000
scn.camera = co

# sun
if not any(o.type == 'LIGHT' for o in scn.objects):
    ld = bpy.data.lights.new("sun", 'SUN')
    ld.energy = 3.5
    lo = bpy.data.objects.new("sun", ld)
    lo.rotation_euler = (math.radians(50), 0, math.radians(40))
    scn.collection.objects.link(lo)

# world
if scn.world is None:
    scn.world = bpy.data.worlds.new("w")
scn.world.use_nodes = True
bg = scn.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1.0)
    bg.inputs[1].default_value = 1.0

print("ENGINE", scn.render.engine)
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
