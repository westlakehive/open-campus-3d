# -*- coding: utf-8 -*-
"""Copy the audit pipeline into audit_iter4/scripts and repoint at final_all_fixes.blend."""
import os, shutil

src = r"G:\workplace\westlake\yungu_blend_project\audit_recheck\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter4\scripts"
for f in ["geo_common.py", "01_export_blend.py", "03_metrics.py", "04_bridge_crops.py",
          "05_buildings.py", "06_key_crops.py", "07_roads.py", "07b_roads_followup.py"]:
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))

p = os.path.join(dst, "geo_common.py")
s = open(p, encoding="utf-8").read()
s = s.replace('AUDIT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_recheck"',
              'AUDIT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter4"')
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read()
s = s.replace('BLEND = r"G:\\workplace\\westlake\\yungu_blend_project\\fix\\final_all_fixes.blend"',
              'BLEND = r"G:\\workplace\\westlake\\yungu_blend_project\\fix\\final_all_fixes.blend"')
s = s.replace('OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_recheck\\data"',
              'OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter4\\data"')
open(p, "w", encoding="utf-8").write(s)

for f, what in (("geo_common.py", "AUDIT"), ("01_export_blend.py", "BLEND"), ("01_export_blend.py", "OUT")):
    for l in open(os.path.join(dst, f), encoding="utf-8").read().splitlines():
        if l.startswith(what):
            print(f, "|", l)
