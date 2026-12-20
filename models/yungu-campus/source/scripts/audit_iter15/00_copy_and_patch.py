# -*- coding: utf-8 -*-
import os, shutil
s14 = r"G:\workplace\westlake\yungu_blend_project\audit_iter14\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter15\scripts"
for f in ["geo_common.py", "01_export_blend.py", "01_terrain_audit.py", "03_metrics.py", "05_buildings.py",
          "06_vertical_audit.py", "07_roads.py", "07b_roads_followup.py", "01_b15_inspect.py", "04_teeth.py"]:
    shutil.copy(os.path.join(s14, f), os.path.join(dst, f))
p = os.path.join(dst, "geo_common.py"); s = open(p, encoding="utf-8").read().replace("audit_iter14", "audit_iter15"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "01_export_blend.py"); s = open(p, encoding="utf-8").read().replace("fix_iter12\\final_all_fixes_iter12.blend", "fix_iter14\\final_all_fixes_iter14.blend").replace("audit_iter14", "audit_iter15"); open(p, "w", encoding="utf-8").write(s)
p = os.path.join(dst, "04_teeth.py"); s = open(p, encoding="utf-8").read(); 
print("copied")
