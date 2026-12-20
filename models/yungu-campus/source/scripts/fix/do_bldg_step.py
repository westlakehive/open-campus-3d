# -*- coding: utf-8 -*-
"""Run one building fix step: blender rebuild_building -> export -> metrics -> overlay pair.
usage: do_bldg_step.py <spec.json>"""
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

r = subprocess.run([BL, "--background", "--factory-startup", "--python", os.path.join(FIX, "scripts", "rebuild_building.py"),
                    "--", spec_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
for line in r.stdout.splitlines():
    if any(k in line for k in ("deleted", "prism", "translate_box", "SAVED")):
        print("  |", line)
if "SAVED" not in r.stdout:
    print(r.stdout[-1500:]); print(r.stderr[-1500:]); sys.exit(1)

r = subprocess.run([BL, "--background", "--factory-startup", "--python", os.path.join(FIX, "scripts", "export_step.py"),
                    "--", spec["dst"], work], capture_output=True, text=True, encoding="utf-8", errors="replace")
assert "WROTE" in r.stdout, r.stdout[-1200:]

mj = os.path.join(FIX, "work", "metrics_step%s.json" % step)
r = subprocess.run([PY, os.path.join(FIX, "scripts", "fix_metrics.py"), work, mj,
                    spec.get("measure_bridges", ""), spec.get("measure_blds", "")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print("  metrics ->", mj)
for line in r.stdout.splitlines():
    if '"center"' in line or line.startswith("roads water"):
        print("  |", line[:250])

# overlay pair: before work dir = previous step work dir
before_work = spec.get("before_work")
if before_work:
    box = spec["overlay_box"]; res = str(spec.get("overlay_res", 0.25))
    for tag, wd in (("before", before_work), ("after", work)):
        out = os.path.join(FIX, "overlays", "step%s_%s_%s.png" % (step, spec.get("tag", spec["object"].split()[0]), tag))
        subprocess.run([PY, os.path.join(FIX, "scripts", "overlay_bldg.py"), wd, out] + [str(v) for v in box] + [res, spec["object"],
                        "%s %s %s" % (step, spec.get("tag", ""), tag)], check=False)
print("DONE bldg step", step)
