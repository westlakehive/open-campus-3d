# -*- coding: utf-8 -*-
import os, shutil
s11 = r"G:\workplace\westlake\yungu_blend_project\audit_iter11\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter13\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "02_more_checks.py", "03_refine.py",
          "03_metrics.py", "05_buildings.py", "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py",
          "03_iter11_checks.py", "03b_wedge_exact.py", "03c_outliers.py"]:
    shutil.copy(os.path.join(s11, f), os.path.join(dst, f))
for f in ["geo_common.py"]:
    p = os.path.join(dst, f); s = open(p, encoding="utf-8").read().replace("audit_iter11", "audit_iter13"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read().replace("fix_iter10\\final_all_fixes_iter10.blend", "fix_iter12\\final_all_fixes_iter12.blend").replace("audit_iter11", "audit_iter13")
open(p, "w", encoding="utf-8").write(s)
# iter11 checks compare against iter9 baseline; repoint baseline to iter11 data
for f in ["03_iter11_checks.py", "03b_wedge_exact.py", "03c_outliers.py"]:
    p = os.path.join(dst, f)
    s = open(p, encoding="utf-8").read().replace('os.path.join(ROOT, "audit_iter9", "data")', 'os.path.join(ROOT, "audit_iter11", "data")')
    open(p, "w", encoding="utf-8").write(s)
print("copied")
