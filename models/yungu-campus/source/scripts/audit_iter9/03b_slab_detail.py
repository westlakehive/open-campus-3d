# -*- coding: utf-8 -*-
"""iter9: slab/column geometry detail + road thickness at M02/M08 crossings."""
import json, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter7", "data")
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
meta0 = json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
objs0 = {o["name"]: o for o in meta0["objects"]}
out = {}

key = objs["03 Streets and paths"]["key"]; sl = objs["03 Streets and paths"]["slots"]
v = npz[key + "_v"].astype(float); t = npz[key + "_t"].astype(int); tm = npz[key + "_tm"]
v0 = npz0[objs0["03 Streets and paths"]["key"] + "_v"].astype(float); t0 = npz0[objs0["03 Streets and paths"]["key"] + "_t"].astype(int)
set0 = set(map(tuple, np.round(v0, 3).tolist()))
newv = np.array([i for i in range(v.shape[0]) if tuple(np.round(v[i], 3).tolist()) not in set0])
newset = set(newv.tolist())
newf = np.array([f for f in t if all(int(x) in newset for x in f)])
a, b, c = v[newf[:, 0]], v[newf[:, 1]], v[newf[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
cen = (a + b + c) / 3
mats = [sl[int(np.asarray(tm[i]).ravel()[0])] for i in newf]
print("new faces", len(newf), "mats", Counter(mats), "area", round(float(area.sum()), 1))
for tag, (x0, x1, y0, y1) in {"M02": (-182, -164, -240, -228), "M08": (-242, -226, -162, -142)}.items():
    sel = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1)
    if sel.sum():
        pts = v[np.unique(newf[sel])]
        # per-face normal z to split horizontal slab vs vertical column sides
        nz = (np.cross(b - a, c - a)[:, 2] / (2 * area + 1e-12))
        hor = sel & (np.abs(nz) > 0.8); ver = sel & (np.abs(nz) <= 0.8)
        rec = {"faces": int(sel.sum()), "area": round(float(area[sel].sum()), 1),
               "bbox": [round(float(pts[:, 0].min()), 2), round(float(pts[:, 1].min()), 2), round(float(pts[:, 2].min()), 2),
                        round(float(pts[:, 0].max()), 2), round(float(pts[:, 1].max()), 2), round(float(pts[:, 2].max()), 2)],
               "horiz_area": round(float(area[hor].sum()), 1), "vert_area": round(float(area[ver].sum()), 1)}
        # horizontal face z levels
        zs = np.round(cen[hor][:, 2], 2)
        rec["horiz_z_levels"] = dict(Counter(zs.tolist()).most_common(6))
        # columns: vertical faces with low z
        if ver.sum():
            rec["col_zmin"] = round(float(v[newf[ver]][:, :, 2].min()), 2)
        out[tag + "_new"] = rec
        print(tag, rec)

# road surface thickness: faces of 03 Streets & 03 Science (red/asphalt) at the crossing points
for tag, (x, y) in {"M02": (-174.3, -233.6), "M08": (-233.2, -150.9), "M03": (-249.0, -145.2)}.items():
    zs = []
    for name in ["03 Streets and paths"]:
        o = objs[name]; vv = npz[o["key"] + "_v"].astype(float); tt = npz[o["key"] + "_t"].astype(int)
        m = np.array([o["slots"][int(np.asarray(npz[o["key"] + "_tm"][i]).ravel()[0])] for i in range(len(tt))])
        A, B, C = vv[tt[:, 0]], vv[tt[:, 1]], vv[tt[:, 2]]
        # point-in-triangle in xy for faces whose bbox contains the point
        inb = (np.minimum(np.minimum(A[:, 0], B[:, 0]), C[:, 0]) - 0.5 < x) & (np.maximum(np.maximum(A[:, 0], B[:, 0]), C[:, 0]) + 0.5 > x) & \
              (np.minimum(np.minimum(A[:, 1], B[:, 1]), C[:, 1]) - 0.5 < y) & (np.maximum(np.maximum(A[:, 1], B[:, 1]), C[:, 1]) + 0.5 > y)
        for i in np.nonzero(inb)[0]:
            z3 = [A[i, 2], B[i, 2], C[i, 2]]
            zs.append((m[i], round(min(z3), 2), round(max(z3), 2)))
    zs = sorted(zs, key=lambda q: q[2], reverse=True)
    out[tag + "_road_faces_near"] = zs[:10]
    print(tag, "road faces near crossing (mat, zmin, zmax):", zs[:10])
json.dump(out, open(os.path.join(DATA, "slab_detail.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE slab_detail.json")
