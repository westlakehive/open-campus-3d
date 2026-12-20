# -*- coding: utf-8 -*-
import os, shutil
s7 = r"G:\workplace\westlake\yungu_blend_project\audit_iter7\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter9\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "02_more_checks.py", "03_refine.py",
          "03_metrics.py", "05_buildings.py", "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py",
          "08_deck_orientation.py", "06_key_crops.py"]:
    shutil.copy(os.path.join(s7, f), os.path.join(dst, f))
p = os.path.join(dst, "geo_common.py")
s = open(p, encoding="utf-8").read().replace("audit_iter7", "audit_iter9")
open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read().replace("fix_iter6\\final_all_fixes_iter6.blend", "fix_iter8\\final_all_fixes_iter8.blend").replace("audit_iter7", "audit_iter9")
open(p, "w", encoding="utf-8").write(s)
print("copied")
