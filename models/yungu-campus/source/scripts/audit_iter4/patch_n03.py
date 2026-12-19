# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter4\scripts\09_iter4_json.py"
s = open(p, encoding="utf-8").read()
s = s.replace('"id": "N03", "sev": "P1", "object": "04 Bridges | 14 北端"', '"id": "N03", "sev": "P1", "object": "04 Bridges | 14 南端（y≈-116）"')
s = s.replace('"issue": "桥面 0.10 vs 北岸路 −0.45（低步道）→ 0.55 m 台阶；南端 0.02"', '"issue": "桥面 0.10 vs 南岸路 −0.45（低步道）→ 0.55 m 台阶；北端 0.02"')
s = s.replace('"action": "北端加 0.55 m 坡道/两步台阶接低步道（或把北端降 0.45 m）"', '"action": "南端加 0.55 m 坡道/两步台阶接低步道（或把南端降 0.45 m）"')
open(p, "w", encoding="utf-8").write(s)
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter4\scripts\10_iter4_md.py"
s = open(p, encoding="utf-8").read()
s = s.replace("桥 14 北端 **+0.55 m**（0.10 vs −0.45）", "桥 14 南端 **+0.55 m**（桥面 0.10 vs 南岸路 −0.45）")
open(p, "w", encoding="utf-8").write(s)
print("patched")
