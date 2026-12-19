# -*- coding: utf-8 -*-
import json, os, sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
X0, X1, Y0, Y1 = -118.0, -95.0, 268.0, 290.0
res = {}
for n, o in objs.items():
    if o.get("type", "MESH") != "MESH" and "type" in o:
        pass
    if "v" not in o and (o["key"] + "_v") not in npz:
        continue
    v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int)
    tm = npz[o["key"] + "_tm"]
    sl = o.get("slots") or []
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    cen = (a + b + c) / 3
    sel = (cen[:, 0] > X0) & (cen[:, 0] < X1) & (cen[:, 1] > Y0) & (cen[:, 1] < Y1)
    if not sel.sum():
        continue
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    nz_ = np.cross(b - a, c - a)[:, 2] / (2 * ar + 1e-12)
    mats = Counter()
    for i in np.nonzero(sel)[0]:
        mi = int(np.asarray(tm[i]).ravel()[0]) if len(np.shape(tm[i])) else int(tm[i])
        mats[sl[mi] if mi < len(sl) else "?"] += 1
    zs = v[np.unique(t[sel])][:, 2]
    res[n] = {"faces": int(sel.sum()), "area": round(float(ar[sel].sum()), 1), "zmin": round(float(zs.min()), 2), "zmax": round(float(zs.max()), 2),
              "mats": dict(mats), "down": int((nz_[sel] < -0.3).sum())}
for k, v in sorted(res.items(), key=lambda kv: -kv[1]["area"]):
    print(k, v)

# terrain vertices in the notch zone: z distribution & triangle pattern
o = objs["02 Terrain"]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int)
a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
cen = (a + b + c) / 3
sel = (cen[:, 0] > -114) & (cen[:, 0] < -100) & (cen[:, 1] > 270) & (cen[:, 1] < 284)
print("terrain tris in zone", int(sel.sum()))
tri = np.sort(np.round(v[t[sel]][:, :, 2], 2), axis=1)
print("z-triangle patterns (top counts):", Counter(map(tuple, tri.tolist())).most_common(12))
vt = v[np.unique(t[sel])]
print("verts z range", round(float(vt[:, 2].min()), 2), round(float(vt[:, 2].max()), 2), "n", len(vt))
# vertices that are low (< -2.2) vs high
print("low verts:", int((vt[:, 2] < -2.2).sum()), "high:", int((vt[:, 2] >= -2.2).sum()))
# print a few low vertices coords
lv = vt[vt[:, 2] < -2.2]
print("sample low verts:", np.round(lv[np.argsort(lv[:, 0])][:14], 2).tolist())
