# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter7\scripts\06_iter7_md.py"
s = open(p, encoding="utf-8").read()
old = "**M01–M17：已解决 7（M02、M03、M06、M07、M08、M11、M13、M14、M15 计 9 项，其中 M13/M14/M15 为轻量）；未改/接受 4（M01、M04、M05 依据影像保留，M10 判度量伪差，M09 复核确认）；部分 1（M12 4/5，且 H1 新压路）；未动 2（M16、M17）。**"
new = "**M01–M17：已解决 9（M02、M03、M06、M07、M08、M11；M13/M14/M15 为轻量）；未改/接受 5（M01、M04、M05 依据影像保留，M09 复核确认，M10 判度量伪差）；部分 1（M12 4/5，且 H1 新压路）；未动 2（M16、M17）。**"
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched")
