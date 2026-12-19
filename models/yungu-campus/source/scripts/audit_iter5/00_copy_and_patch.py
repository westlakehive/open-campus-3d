# -*- coding: utf-8 -*-
"""Copy the iter4 pipeline into audit_iter5/scripts and repoint at fix_iter4/final_all_fixes_iter4.blend."""
import os, shutil

src = r"G:\workplace\westlake\yungu_blend_project\audit_iter4\scripts"
dst = r"G:\workplace\westlake\yungu_blend_project\audit_iter5\scripts"
for f in ["geo_common.py", "01_export_blend.py", "03_metrics.py", "04_bridge_crops.py",
          "05_buildings.py", "06_key_crops.py", "06_vertical_audit.py", "07_roads.py",
          "07b_roads_followup.py", "08_deck_orientation.py", "05_vertical_probe.py"]:
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))

p = os.path.join(dst, "geo_common.py")
s = open(p, encoding="utf-8").read()
s = s.replace('AUDIT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter4"',
              'AUDIT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter5"')
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(dst, "01_export_blend.py")
s = open(p, encoding="utf-8").read()
s = s.replace('BLEND = r"G:\\workplace\\westlake\\yungu_blend_project\\fix\\final_all_fixes.blend"',
              'BLEND = r"G:\\workplace\\westlake\\yungu_blend_project\\fix_iter4\\final_all_fixes_iter4.blend"')
s = s.replace('OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_recheck\\data"',
              'OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter5\\data"')
s = s.replace('OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter4\\data"',
              'OUT = r"G:\\workplace\\westlake\\yungu_blend_project\\audit_iter5\\data"')
open(p, "w", encoding="utf-8").write(s)

for f, what in (("geo_common.py", "AUDIT"), ("01_export_blend.py", "BLEND"), ("01_export_blend.py", "OUT")):
    for l in open(os.path.join(dst, f), encoding="utf-8").read().splitlines():
        if l.startswith(what):
            print(f, "|", l)
