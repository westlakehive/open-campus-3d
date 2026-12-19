# -*- coding: utf-8 -*-
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA
ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter11", "data")
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
objs0 = {o["name"]: o for o in json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))["objects"]}
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))

road = []
for n in [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]:
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    m = np.array([o["slots"][int(i)] if int(i) < len(o["slots"]) else "" for i in tm])
    for i in np.nonzero(np.array([mm != "stone" for mm in m]))[0]:
        A, B, C = v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]
        road.append((n, m[i], A, B, C))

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


def road_at(x, y):
    zs = []
    for n, mat, A, B, C in road:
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
            zs.append((round(float(A[2] + u * (B[2] - A[2]) + w * (C[2] - A[2])), 3), n, mat))
    return sorted(zs, reverse=True)


for tag, (x0, x1, y0, y1) in {"M02": (-180, -165, -238, -230), "M08": (-240, -228, -160, -144)}.items():
    sel = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1) & (nz > 0.5)
    rows = []
    for fi in np.nonzero(sel)[0]:
        for j in newf[fi]:
            zs = road_at(float(v[j, 0]), float(v[j, 1]))
            if zs:
                rows.append((float(v[j, 0]), float(v[j, 1]), float(v[j, 2]), zs[0][0], zs[0][1], zs[0][2], round(float(v[j, 2] - zs[0][0]), 3)))
    rows.sort(key=lambda r: -r[6])
    print(tag, "n", len(rows), "pos>0.05:", sum(1 for r in rows if r[6] > 0.05), "neg<-0.05:", sum(1 for r in rows if r[6] < -0.05))
    for r in rows[:6]:
        print("   ", [round(q, 2) for q in r[:3]], "road", r[3], r[4], r[5], "diff", r[6])
    # distribution by y
    import collections
    ys = collections.Counter(int(r[1] // 2) * 2 for r in rows if r[6] > 0.05)
    print("   pos>0.05 by y:", dict(sorted(ys.items())))
    ys2 = collections.Counter(int(r[1] // 2) * 2 for r in rows if r[6] < -0.05)
    print("   neg<-0.05 by y:", dict(sorted(ys2.items())))
