import bpy, os, re, json
import numpy as np

SRC = r"G:\workplace\westlake\yungu_blend_project\fix_iter20\final_all_fixes_iter20.blend"
OUT = r"G:\workplace\westlake\yungu_blend_project\yaml_proto\campus"
os.makedirs(os.path.join(OUT, "objects"), exist_ok=True)
os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=SRC)

def slugify(s):
    s = s.lower()
    s = s.replace("|", "-").replace("·", "-").replace(" ", "-")
    s = re.sub(r"[^a-z0-9\-]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s or "object"

used = {}
objects = []
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if o.type != "MESH":
        continue
    base = slugify(o.name)
    if base in used:
        used[base] += 1
        sid = f"{base}-{used[base]}"
    else:
        used[base] = 0
        sid = base
    me = o.data
    nv = len(me.vertices)
    verts = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", verts)
    verts = verts.reshape(-1, 3)
    nf = len(me.polygons)
    face_sizes = np.empty(nf, dtype=np.int32)
    me.polygons.foreach_get("loop_total", face_sizes)
    mat_idx = np.empty(nf, dtype=np.int32)
    me.polygons.foreach_get("material_index", mat_idx)
    loop_verts = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", loop_verts)
    np.savez_compressed(os.path.join(OUT, "parts", sid + ".npz"),
                        verts=verts, face_sizes=face_sizes, face_verts=loop_verts, mat_idx=mat_idx)
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    cols = [c.name for c in o.users_collection]
    m = o.matrix_world
    xf = [round(float(m[r][c]), 6) for r in range(4) for c in range(4)]
    yml = []
    yml.append(f"id: {sid}")
    yml.append(f"name: {json.dumps(o.name, ensure_ascii=False)}")
    yml.append(f"collection: {json.dumps(cols[0] if cols else '', ensure_ascii=False)}")
    yml.append("transform: [" + ", ".join(str(v) for v in xf) + "]")
    yml.append("materials: [" + ", ".join(json.dumps(x, ensure_ascii=False) for x in mats) + "]")
    yml.append("parts:")
    yml.append("  - kind: mesh")
    yml.append(f"    file: parts/{sid}.npz")
    yml.append(f"    vertices: {nv}")
    yml.append(f"    faces: {nf}")
    open(os.path.join(OUT, "objects", sid + ".yaml"), "w", encoding="utf-8").write("\n".join(yml) + "\n")
    objects.append({"id": sid, "name": o.name, "collection": cols[0] if cols else "", "vertices": nv, "faces": nf, "file": "objects/" + sid + ".yaml"})

# materials
mat_lines = ["materials:"]
for m in sorted(bpy.data.materials, key=lambda x: x.name):
    base = list(m.diffuse_color)
    metal = rough = emis = 0.0
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                try:
                    bc = n.inputs["Base Color"].default_value
                    base = list(bc)
                except Exception:
                    pass
                try: metal = float(n.inputs["Metallic"].default_value)
                except Exception: pass
                try: rough = float(n.inputs["Roughness"].default_value)
                except Exception: pass
                try: emis = float(n.inputs["Emission Strength"].default_value)
                except Exception: pass
                break
    mat_lines.append(f"  {json.dumps(m.name, ensure_ascii=False)}:")
    mat_lines.append("    color: [" + ", ".join(f"{c:.4f}" for c in base) + "]")
    mat_lines.append(f"    metallic: {metal:.4f}")
    mat_lines.append(f"    roughness: {rough:.4f}")
    mat_lines.append(f"    emission: {emis:.4f}")
open(os.path.join(OUT, "materials.yaml"), "w", encoding="utf-8").write("\n".join(mat_lines) + "\n")

# campus manifest
campus = ["name: Westlake University Yungu Campus"]
campus.append("units: meters")
campus.append("objects:")
for it in objects:
    campus.append(f"  - id: {it['id']}")
    campus.append(f"    file: {it['file']}")
open(os.path.join(OUT, "campus.yaml"), "w", encoding="utf-8").write("\n".join(campus) + "\n")

tot_v = sum(x["vertices"] for x in objects)
tot_f = sum(x["faces"] for x in objects)
print("YAML_EXPORT objects", len(objects), "verts", tot_v, "faces", tot_f, "materials", len(bpy.data.materials))
