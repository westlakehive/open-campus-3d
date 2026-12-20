# -*- coding: utf-8 -*-
"""Run one fix step: blender apply_spec -> export -> metrics -> overlays.
usage: do_step.py <spec.json>
spec keys: step, src, dst, bridges, road_ops, measure_bridges, measure_blds, overlay(box, bridge, res, tag)
"""
import json, os, subprocess, sys

ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix")
BL = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
PY = r"C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
spec_path = sys.argv[1]
spec = json.load(open(spec_path, encoding="utf-8"))
step = spec["step"]
work = os.path.join(FIX, "work", "step" + step)
os.makedirs(work, exist_ok=True)

r = subprocess.run([BL, "--background", "--factory-startup", "--python", os.path.join(FIX, "scripts", "apply_spec.py"),
                    "--", spec_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
for line in r.stdout.splitlines():
    if any(k in line for k in ("translated", "rotated", "stretch", "deleted", "added", "SAVED")):
        print("  |", line)
if "SAVED" not in r.stdout:
    print(r.stdout[-2000:]); print(r.stderr[-2000:]); sys.exit(1)

r = subprocess.run([BL, "--background", "--factory-startup", "--python", os.path.join(FIX, "scripts", "export_step.py"),
                    "--", spec["dst"], work], capture_output=True, text=True, encoding="utf-8", errors="replace")
assert "WROTE" in r.stdout, r.stdout[-1500:]

mb = spec.get("measure_bridges", "")
mblds = spec.get("measure_blds", "")
mj = os.path.join(FIX, "work", "metrics_step%s.json" % step)
r = subprocess.run([PY, os.path.join(FIX, "scripts", "fix_metrics.py"), work, mj, mb, mblds],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode != 0:
    print(r.stdout[-1500:]); print(r.stderr[-1500:])
print("  metrics ->", mj)
for line in r.stdout.splitlines():
    if line.startswith("bridge ") or line.startswith("roads water") or "cluster" in line:
        print("  |", line[:260])

ov = spec.get("overlay")
if ov:
    for tag, p in (("before", spec["src"]), ("after", spec["dst"])):
        # export before state if needed
        wd = os.path.join(FIX, "work", "step" + step + "_" + tag)
        if tag == "before":
            continue
    out = os.path.join(FIX, "overlays", spec.get("overlay_name", "step%s" % step) + "_after.png")
    b = ov["box"]
    cmd = [PY, os.path.join(FIX, "scripts", "overlay_region.py"), work, out] + [str(v) for v in b] + \
          [str(ov.get("res", 0.25)), str(ov.get("bridge", "")), ov.get("title", "step%s after" % step)]
    subprocess.run(cmd, check=False)
print("DONE step", step)
