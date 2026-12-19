# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter21\scripts\01_export_blend.py"
s = open(p, encoding="utf-8").read()
s = s.replace("fix_iter18\\final_all_fixes_iter18.blend", "fix_iter20\\final_all_fixes_iter20.blend")
open(p, "w", encoding="utf-8").write(s)
for l in s.splitlines():
    if l.startswith("BLEND") or l.startswith("OUT"):
        print(l)
