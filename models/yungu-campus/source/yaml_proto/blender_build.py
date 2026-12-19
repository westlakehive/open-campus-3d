import bpy, sys, os, json
import numpy as np
import bmesh
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
res = json.load(open(argv[0], encoding="utf-8"))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# materials
mats = {}
for name, m in res["materials"].items():
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    col = list(m.get("color", [0.8, 0.8, 0.8, 1.0]))
    if len(col) == 3:
        col = col + [1.0]
    if bsdf:
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Metallic"].default_value = float(m.get("metallic", 0.0))
        bsdf.inputs["Roughness"].default_value = float(m.get("roughness", 0.5))
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = float(m.get("emission", 0.0))
    mat.diffuse_color = col
    mats[name] = mat

def add_primitives(o):
    """Build one mesh from declarative primitives (box / cylinder / prism)."""
    bm = bmesh.new()
    slot_names = []
    def mat_index(nm):
        if nm not in slot_names:
            slot_names.append(nm)
        return slot_names.index(nm)
    for prim in o.get("primitives", []):
        kind = prim.get("primitive")
        pos = Vector(prim.get("position", (0, 0, 0)))
        rot = prim.get("rotation", (0, 0, 0))
        R = (Matrix.Rotation(float(rot[2]) * 3.141592653589793 / 180.0, 4, 'Z') @
             Matrix.Rotation(float(rot[1]) * 3.141592653589793 / 180.0, 4, 'Y') @
             Matrix.Rotation(float(rot[0]) * 3.141592653589793 / 180.0, 4, 'X'))
        T = Matrix.Translation(pos) @ R
        if kind == "box":
            sx, sy, sz = [float(v) for v in prim["size"]]
            verts = [bm.verts.new(T @ Vector(v)) for v in [
                (-sx/2, -sy/2, 0), (sx/2, -sy/2, 0), (sx/2, sy/2, 0), (-sx/2, sy/2, 0),
                (-sx/2, -sy/2, sz), (sx/2, -sy/2, sz), (sx/2, sy/2, sz), (-sx/2, sy/2, sz)]]
            faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
            mi = mat_index(prim.get("material", ""))
            for f in faces:
                try:
                    face = bm.faces.new([verts[i] for i in f])
                    face.material_index = mi
                    face.smooth = False
                except ValueError:
                    pass
        elif kind == "prism":
            prof = prim["profile"]; h = float(prim["height"])
            bot = [bm.verts.new(T @ Vector((float(x), float(y), 0))) for x, y in prof]
            top = [bm.verts.new(T @ Vector((float(x), float(y), h))) for x, y in prof]
            mi = mat_index(prim.get("material", ""))
            n = len(prof)
            try:
                f = bm.faces.new(bot[::-1]); f.material_index = mi
                f = bm.faces.new(top); f.material_index = mi
                for i in range(n):
                    j = (i + 1) % n
                    f = bm.faces.new([bot[i], bot[j], top[j], top[i]]); f.material_index = mi
            except ValueError:
                pass
        elif kind == "cylinder":
            r = float(prim["radius"]); h = float(prim["height"]); seg = int(prim.get("segments", 24))
            bot = [bm.verts.new(T @ Vector((r * np.cos(2*np.pi*i/seg), r * np.sin(2*np.pi*i/seg), 0))) for i in range(seg)]
            top = [bm.verts.new(T @ Vector((r * np.cos(2*np.pi*i/seg), r * np.sin(2*np.pi*i/seg), h))) for i in range(seg)]
            mi = mat_index(prim.get("material", ""))
            try:
                f = bm.faces.new(bot[::-1]); f.material_index = mi
                f = bm.faces.new(top); f.material_index = mi
                for i in range(seg):
                    j = (i + 1) % seg
                    f = bm.faces.new([bot[i], bot[j], top[j], top[i]]); f.material_index = mi
            except ValueError:
                pass
    mes = bpy.data.meshes.new(o["id"] + "_mesh")
    bm.to_mesh(mes); bm.free()
    return mes, slot_names

# collections
colls = {}
for o in res["objects"]:
    cn = o.get("collection", "")
    if cn and cn not in colls:
        colls[cn] = bpy.data.collections.new(cn)
        sc.collection.children.link(colls[cn])

for o in res["objects"]:
    if o.get("parts") and o["parts"][0].get("kind") == "mesh":
        d = np.load(o["parts"][0]["file"])
        verts = d["verts"].astype(np.float64)
        sizes = d["face_sizes"].astype(np.int64)
        fv = d["face_verts"].astype(np.int64)
        mi = d["mat_idx"].astype(np.int64)
        faces = []
        k = 0
        for s in sizes:
            faces.append(tuple(int(x) for x in fv[k:k+s]))
            k += s
        mes = bpy.data.meshes.new(o["id"] + "_mesh")
        mes.from_pydata(verts.tolist(), [], faces)
        mes.update()
        slot_names = [m for m in o.get("materials", [])]
        for nm in slot_names:
            mes.materials.append(mats.get(nm) or bpy.data.materials.new(nm))
        for p, idx in zip(mes.polygons, mi):
            p.material_index = int(idx)
            p.use_smooth = False
        for nm in o.get("materials", []):
            if nm not in mats:
                bpy.data.materials.new(nm)
    else:
        mes, slot_names = add_primitives(o)
        for nm in slot_names:
            mes.materials.append(mats.get(nm) or bpy.data.materials.new(nm))
    obj = bpy.data.objects.new(o["name"], mes)
    xf = o.get("transform") or [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
    obj.matrix_world = Matrix([[float(v) for v in xf[r*4:(r+1)*4]] for r in range(4)])
    cn = o.get("collection", "")
    (colls[cn] if cn else sc.collection).objects.link(obj)

print("BUILT objects", len(res["objects"]), "materials", len(mats))
bpy.ops.wm.save_as_mainfile(filepath=res["out_blend"])
print("SAVED", res["out_blend"])
if res.get("out_glb"):
    bpy.ops.export_scene.gltf(filepath=res["out_glb"], export_format='GLB', export_apply=True, export_yup=True)
    print("GLB", res["out_glb"])
