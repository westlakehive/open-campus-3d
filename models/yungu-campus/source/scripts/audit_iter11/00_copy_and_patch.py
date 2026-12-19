# -*- coding: utf-8 -*-
import os, shutil
s9 = r"G:\workplace\westlake\yungu_blend_project\audit_iter9\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter11\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "02_more_checks.py", "03_refine.py",
          "03_metrics.py", "05_buildings.py", "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py",
          "08_deck_orientation.py"]:
    shutil.copy(os.path.join(s9, f), os.path.join(dst, f))
p = os.path.join(dst, "geo_common.py")
s = open(p, encoding="utf-8").read().replace("audit_iter9", "audit_iter11")
open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read().replace("fix_iter8\\final_all_fixes_iter8.blend", "fix_iter10\\final_all_fixes_iter10.blend").replace("audit_iter9", "audit_iter11")
open(p, "w", encoding="utf-8").write(s)
print("copied")
