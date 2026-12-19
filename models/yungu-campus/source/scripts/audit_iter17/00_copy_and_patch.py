# -*- coding: utf-8 -*-
import os, shutil
s15 = r"G:\workplace\westlake\yungu_blend_project\audit_iter15\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter17\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "03_metrics.py", "05_buildings.py",
          "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py", "02_teeth_check.py"]:
    shutil.copy(os.path.join(s15, f), os.path.join(dst, f))
p = os.path.join(dst, "geo_common.py"); s = open(p, encoding="utf-8").read().replace("audit_iter15", "audit_iter17"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py"); s = open(p, encoding="utf-8").read().replace("fix_iter14\\final_all_fixes_iter14.blend", "fix_iter16\\final_all_fixes_iter16.blend").replace("audit_iter15", "audit_iter17"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "02_teeth_check.py"); s = open(p, encoding="utf-8").read().replace('os.path.join(ROOT, "audit_iter14", "data")', 'os.path.join(ROOT, "audit_iter15", "data")'); open(p, "w", encoding="utf-8").write(s)
print("copied")
