# -*- coding: utf-8 -*-
import os, shutil
s13 = r"G:\workplace\westlake\yungu_blend_project\audit_iter13\scripts"
s9 = r"G:\workplace\westlake\yungu_blend_project\audit_iter9\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter14\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "03_metrics.py", "05_buildings.py",
          "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py", "02_more_checks.py", "03_refine.py"]:
    shutil.copy(os.path.join(s13, f), os.path.join(dst, f))
shutil.copy(os.path.join(s9, "06_key_crops.py"), os.path.join(dst, "06_key_crops.py"))
p = os.path.join(dst, "geo_common.py"); s = open(p, encoding="utf-8").read().replace("audit_iter13", "audit_iter14").replace("audit_iter11", "audit_iter14").replace("audit_iter9", "audit_iter14"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py"); s = open(p, encoding="utf-8").read().replace("audit_iter13", "audit_iter14"); open(p, "w", encoding="utf-8").write(s)
print("copied")
