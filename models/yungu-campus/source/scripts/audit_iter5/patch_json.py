# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter5\scripts\05_iter5_json.py"
s = open(p, encoding="utf-8").read()
s = s.replace('O5 = os.path.join(ROOT, "audit_iter5", "overlays")', 'OUTDIR = os.path.join(ROOT, "audit_iter5", "overlays")')
s = s.replace('O4 = json.load(open(os.path.join(D4, "deck_orientation.json"), encoding="utf-8"))', 'OR4 = json.load(open(os.path.join(D4, "deck_orientation.json"), encoding="utf-8"))')
s = s.replace('O5 = json.load(open(os.path.join(D5, "deck_orientation.json"), encoding="utf-8"))', 'OR5 = json.load(open(os.path.join(D5, "deck_orientation.json"), encoding="utf-8"))')
s = s.replace('O4[', 'OR4[').replace('O5[', 'OR5[')
s = s.replace('os.path.join(O5, "render_b24_after_camB.png")', 'os.path.join(OUTDIR, "render_b24_after_camB.png")')
s = s.replace('os.path.join(O5, "compare_user_vs_after.jpg")', 'os.path.join(OUTDIR, "compare_user_vs_after.jpg")')
open(p, "w", encoding="utf-8").write(s)
print("patched")
