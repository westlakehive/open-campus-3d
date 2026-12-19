# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter5\scripts\05_iter5_json.py"
s = open(p, encoding="utf-8").read()
s = s.replace('O4["24"]["deck_box_deg"], O4["24"]["long_axis_bearing"], a4["A"]["step_m"], b4["B"]["step_m"]),',
              'OR4["24"]["deck_box_deg"], OR4["24"]["long_axis_bearing"], ends(V4[24])["A"]["step_m"], ends(V4[24])["B"]["step_m"]),')
s = s.replace('OR4["24"]["deck_box_deg"], OR4["24"]["long_axis_bearing"], a4["A"]["step_m"], b4["B"]["step_m"]),',
              'OR4["24"]["deck_box_deg"], OR4["24"]["long_axis_bearing"], ends(V4[24])["A"]["step_m"], ends(V4[24])["B"]["step_m"]),')
open(p, "w", encoding="utf-8").write(s)
print("patched", "ends(V4[24])" in s)
