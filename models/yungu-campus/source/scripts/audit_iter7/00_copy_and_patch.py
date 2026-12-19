# -*- coding: utf-8 -*-
"""Copy iter6 audit scripts into audit_iter7/scripts and repoint at fix_iter6 final."""
import os, shutil
src6 = r"G:\workplace\westlake\yungu_blend_project\audit_iter6\scripts"
src5 = r"G:\workplace\westlake\yungu_blend_project\audit_iter5\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter7\scripts"
for f in ["geo_common.py", "01_terrain_audit.py", "02_more_checks.py", "03_refine.py"]:
    shutil.copy(os.path.join(src6, f), os.path.join(dst, f))
for f in ["01_export_blend.py", "03_metrics.py", "05_buildings.py", "06_vertical_audit.py",
          "07_roads.py", "07b_roads_followup.py", "08_deck_orientation.py", "06_key_crops.py"]:
    shutil.copy(os.path.join(src5, f), os.path.join(dst, f))

p = os.path.join(dst, "geo_common.py")
s = open(p, encoding="utf-8").read()
s = s.replace('audit_iter6', 'audit_iter7')
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read()
s = s.replace('fix_iter4\\final_all_fixes_iter4.blend', 'fix_iter6\\final_all_fixes_iter6.blend')
s = s.replace('audit_iter5', 'audit_iter7').replace('audit_iter4', 'audit_iter7')
open(p, "w", encoding="utf-8").write(s)
print("copied")
