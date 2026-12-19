import sys, os, json, subprocess, yaml

ROOT = r"G:\workplace\westlake\yungu_blend_project\yaml_proto"
CAMPUS = os.path.join(ROOT, "campus")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
BUILD_PY = os.path.join(ROOT, "blender_build.py")

def main(out_blend, out_glb=None):
    man = yaml.safe_load(open(os.path.join(CAMPUS, "campus.yaml"), encoding="utf-8"))
    mats = yaml.safe_load(open(os.path.join(CAMPUS, "materials.yaml"), encoding="utf-8"))["materials"]
    objs = []
    for ent in man["objects"]:
        o = yaml.safe_load(open(os.path.join(CAMPUS, ent["file"]), encoding="utf-8"))
        for p in o.get("parts", []):
            if p.get("kind") == "mesh" and p.get("file"):
                p["file"] = os.path.join(CAMPUS, p["file"])
        objs.append(o)
    res = {"materials": mats, "objects": objs, "out_blend": out_blend, "out_glb": out_glb}
    tmp = os.path.join(ROOT, "_resolved.json")
    json.dump(res, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    cmd = [BLENDER, "--background", "--factory-startup", "--python", BUILD_PY, "--", tmp]
    print("running", " ".join(cmd[:4]), "...")
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print("BUILD FAILED", r.returncode)
        sys.exit(r.returncode)
    print("BUILD OK", out_blend, os.path.getsize(out_blend))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "compiled_campus.blend")
    glb = sys.argv[2] if len(sys.argv) > 2 else None
    main(out, glb)
