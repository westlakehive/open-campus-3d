"""Starter Blender script for Open Campus 3D.

Run from Blender:

    blender --background --python templates/blender/build_model.py

It creates a simple placeholder building and exports model.glb next to this
script. Copy, rename, and edit freely; not every contribution needs a script.
"""

from pathlib import Path

import bpy

try:
    HERE = Path(__file__).resolve().parent
except NameError:
    HERE = Path.cwd()

OUT = HERE / "model.glb"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def material(name, color, roughness=0.72, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def box(name, size, location, mat, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


def main():
    clear_scene()

    wall = material("Wall - warm white", (0.86, 0.84, 0.79), 0.82)
    accent = material("Accent - brick", (0.62, 0.24, 0.16), 0.78)
    glass = material("Glass - blue grey", (0.16, 0.30, 0.38), 0.25, 0.15)
    roof = material("Roof - dark grey", (0.20, 0.22, 0.24), 0.68)

    # Main massing (meters). Adjust to match your chosen building.
    box("Main block", (32, 18, 13), (0, 0, 6.5), wall)
    box("West wing", (12, 16, 10), (-21, 0, 5.0), accent)
    box("Roof slab", (34, 20, 0.8), (0, 0, 13.4), roof)
    box("Wing roof", (13, 17, 0.6), (-21, 0, 10.3), roof)

    # Entrance canopy and columns.
    box("Entrance canopy", (12, 5, 0.55), (0, -11.2, 4.2), roof)
    for x in (-4.5, -1.5, 1.5, 4.5):
        box(f"Column {x}", (0.45, 0.45, 4.0), (x, -11.2, 2.0), wall)

    # Simple horizontal window bands on the front facade.
    for index, z in enumerate((4.2, 7.4, 10.4)):
        box(f"Window band {index + 1}", (26, 0.25, 1.7), (0, -9.1, z), glass)

    # Small side windows on the west wing.
    for index, y in enumerate((-4.0, 0.0, 4.0)):
        box(f"Wing window {index + 1}", (0.25, 1.5, 2.2), (-27.1, y, 6.2), glass)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB")
    print(f"Exported {OUT}")


if __name__ == "__main__":
    main()
