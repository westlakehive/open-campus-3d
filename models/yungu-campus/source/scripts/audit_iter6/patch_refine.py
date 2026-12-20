# -*- coding: utf-8 -*-
p = r"G:\workplace\westlake\yungu_blend_project\audit_iter6\scripts\03_refine.py"
s = open(p, encoding="utf-8").read()
old = '''# H5 island: x 269..316 y 249..303
sel = (cx > 267) & (cx < 318) & (cy > 247) & (cy < 305)
out["H5"] = {"faces": int(sel.sum()), "mats": dict(Counter(mats[sel].tolist())), "zmin": round(float(v[t[sel]][:, :, 2].min()), 2), "zmax": round(float(v[t[sel]][:, :, 2].max()), 2)}
print("H5:", out["H5"])'''
new = '''# H5 island: x 269..316 y 249..303  (in "21 North | colleges")
oH = objs["21 North | colleges"]; vH = npz[oH["key"] + "_v"].astype(float); tH = npz[oH["key"] + "_t"]; tmH = npz[oH["key"] + "_tm"]; slH = oH["slots"]
aH, bH, cH = vH[tH[:, 0]], vH[tH[:, 1]], vH[tH[:, 2]]
cxH = (aH[:, 0] + bH[:, 0] + cH[:, 0]) / 3; cyH = (aH[:, 1] + bH[:, 1] + cH[:, 1]) / 3
selH = (cxH > 267) & (cxH < 318) & (cyH > 247) & (cyH < 305)
mH = np.array([slH[int(i)] for i in tmH])
out["H5"] = {"faces": int(selH.sum()), "mats": dict(Counter(mH[selH].tolist())), "zmin": round(float(vH[tH[selH]][:, :, 2].min()), 2), "zmax": round(float(vH[tH[selH]][:, :, 2].max()), 2)}
print("H5:", out["H5"])'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched")
