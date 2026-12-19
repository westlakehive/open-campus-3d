# -*- coding: utf-8 -*-
"""iter13: wedge top face-centroids vs road triangle plane (interior deviation)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA
ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter11", "data")   # iter10 final exports
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
meta0 = json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
objs0 = {o["name"]: o for o in meta0["objects"]}

road = []
for n in [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]:
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    m = np.array([o["slots"][int(i)] if int(i) < len(o["slots"]) else "" for i in tm])
    for i in np.nonzero(np.array([mm != "stone" for mm in m]))[0]:
        road.append((v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]))


def road_at(x, y):
    zs = []
    for A, B, C in road:
        if x < min(A[0], B[0], C[0]) - 0.01 or x > max(A[0], B[0], C[0]) + 0.01 or y < min(A[1], B[1], C[1]) - 0.01 or y > max(A[1], B[1], C[1]) + 0.01:
            continue
        v0x, v0y = B[0] - A[0], B[1] - A[1]; v1x, v1y = C[0] - A[0], C[1] - A[1]
        v2x, v2y = x - A[0], y - A[1]
        d00 = v0x * v0x + v0y * v0y; d01 = v0x * v1x + v0y * v1y; d11 = v1x * v1x + v1y * v1y
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-12: continue
        u = (d11 * (v2x * v0x + v2y * v0y) - d01 * (v2x * v1x + v2y * v1y)) / den
        w = (d00 * (v2x * v1x + v2y * v1y) - d01 * (v2x * v0x + v2y * v0y)) / den
        if u >= -0.01 and w >= -0.01 and u + w <= 1.01:
            zs.append(float(A[2] + u * (B[2] - A[2]) + w * (C[2] - A[2])))
    return max(zs) if zs else None


key = objs["03 Streets and paths"]["key"]; sl = objs["03 Streets and paths"]["slots"]
v = npz[key + "_v"].astype(float); t = npz[key + "_t"].astype(int); tm = npz[key + "_tm"]
v0 = npz0[objs0["03 Streets and paths"]["key"] + "_v"].astype(float)
set0 = set(map(tuple, np.round(v0, 3).tolist()))
newv = np.array([i for i in range(v.shape[0]) if tuple(np.round(v[i], 3).tolist()) not in set0])
newset = set(newv.tolist())
newf = np.array([f for f in t if all(int(x) in newset for x in f)])
a, b, c = v[newf[:, 0]], v[newf[:, 1]], v[newf[:, 2]]
ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
nz = np.cross(b - a, c - a)[:, 2] / (2 * ar + 1e-12)
cen = (a + b + c) / 3
out = {}
for tag, (x0, x1, y0, y1) in {"M02": (-180, -165, -238, -230), "M08": (-240, -228, -160, -144)}.items():
    sel = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1) & (nz > 0.5)
    dd = []
    nobj = 0
    for fi in np.nonzero(sel)[0]:
        rz = road_at(float(cen[fi, 0]), float(cen[fi, 1]))
        if rz is not None:
            dd.append(float(cen[fi, 2]) - rz)
        else:
            nobj += 1
    dd = np.array(dd)
    out[tag] = {"faces_top": int(sel.sum()), "no_road_face": nobj, "n": int(len(dd)),
                "min": round(float(dd.min()), 3), "max": round(float(dd.max()), 3), "median": round(float(np.median(dd)), 3),
                "le_0p03": round(float((np.abs(dd) <= 0.03).mean()), 3), "gt_0p02": int((dd > 0.02).sum()), "gt_0p05": int((dd > 0.05).sum()),
                "lt_m0p05": int((dd < -0.05).sum())}
    print(tag, out[tag])
json.dump(out, open(os.path.join(DATA, "wedge_centroid.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE wedge_centroid.json")
