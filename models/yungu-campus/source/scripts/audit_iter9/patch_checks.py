# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter9\scripts\03_iter9_checks.py"
s = open(p, encoding="utf-8").read()
s = s.replace('mats = [sl[int(tm[i])] if int(tm[i]) < len(sl) else "?" for i in newf]',
              'mats = [sl[int(np.asarray(tm[i]).ravel()[0])] if int(np.asarray(tm[i]).ravel()[0]) < len(sl) else "?" for i in newf]')
open(p, "w", encoding="utf-8").write(s)
print("patched")
