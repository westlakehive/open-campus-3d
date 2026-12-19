# -*- coding: utf-8 -*-
"""iter6 refinements: underpass clearance (exclude end zones), level points in water, C17/H5 material composition."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
TA = json.load(open(os.path.join(DATA, "terrain_audit.json"), encoding="utf-8"))
MC = json.load(open(os.path.join(DATA, "more_checks.json"), encoding="utf-8"))
M = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
RZ = np.load(os.path.join(DATA, "road_ztop_iter6.npy"))
out = {}

# level points in blend water
bw = []
for r in MC["bank_water_points"]:
    bw.append((r["role"], r["x"], r["y"], r["diff_m"], r["in_blend_water"]))
out["bank_water_points"] = bw
print("level pts (role,x,y,diff,inWater):", bw)

# C17 / 27 Dining halls island #1: material & z  (faces within bbox x -180..-134, y -306..-261)
o = objs["27 Dining halls"]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]; sl = o["slots"]
a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
cx = (a[:, 0] + b[:, 0] + c[:, 0]) / 3; cy = (a[:, 1] + b[:, 1] + c[:, 1]) / 3
sel = (cx > -182) & (cx < -132) & (cy > -308) & (cy < -259)
mats = np.array([sl[int(i)] for i in tm])
from collections import Counter
out["C17"] = {"faces": int(sel.sum()), "mats": dict(Counter(mats[sel].tolist())), "zmin": round(float(v[t[sel]][:, :, 2].min()), 2), "zmax": round(float(v[t[sel]][:, :, 2].max()), 2)}
print("C17:", out["C17"])
# H5 island: x 269..316 y 249..303  (in "21 North | colleges")
oH = objs["21 North | colleges"]; vH = npz[oH["key"] + "_v"].astype(float); tH = npz[oH["key"] + "_t"]; tmH = npz[oH["key"] + "_tm"]; slH = oH["slots"]
aH, bH, cH = vH[tH[:, 0]], vH[tH[:, 1]], vH[tH[:, 2]]
cxH = (aH[:, 0] + bH[:, 0] + cH[:, 0]) / 3; cyH = (aH[:, 1] + bH[:, 1] + cH[:, 1]) / 3
selH = (cxH > 267) & (cxH < 318) & (cyH > 247) & (cyH < 305)
mH = np.array([slH[int(i)] for i in tmH])
out["H5"] = {"faces": int(selH.sum()), "mats": dict(Counter(mH[selH].tolist())), "zmin": round(float(vH[tH[selH]][:, :, 2].min()), 2), "zmax": round(float(vH[tH[selH]][:, :, 2].max()), 2)}
print("H5:", out["H5"])
# J1 stadium: x 342..456 y -84..-11
sel = (cx > 340) & (cx < 458) & (cy > -86) & (cy < -9)
o2 = objs["30 Stadium"]; v2 = npz[o2["key"] + "_v"].astype(float); t2 = npz[o2["key"] + "_t"]; tm2 = npz[o2["key"] + "_tm"]; sl2 = o2["slots"]
m2 = np.array([sl2[int(i)] for i in tm2])
out["J1"] = {"faces": int(len(t2)), "mats": dict(Counter(m2.tolist())), "zmin": round(float(v2[:, 2].min()), 2), "zmax": round(float(v2[:, 2].max()), 2)}
print("J1:", out["J1"])

# underpass clearance refined: road pixels inside bridge footprint, excluding those within 5 m of either end along the axis
def mask_of(name):
    from PIL import Image, ImageDraw
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
    p = np.stack([x, y], 1)
    for tri in p[t]:
        d.polygon([(float(tri[0, 0]), float(tri[0, 1])), (float(tri[1, 0]), float(tri[1, 1])), (float(tri[2, 0]), float(tri[2, 1]))], fill=1)
    return np.array(im, dtype=bool)

out["unpass"] = []
for i in range(1, 25):
    n = "04 Bridges | %02d" % i
    bm = mask_of(n)
    rp = bm & (RZ > -100)
    ys, xs = np.nonzero(rp)
    if len(xs) == 0:
        continue
    eA = np.array(M[i]["endA"]); eB = np.array(M[i]["endB"])
    d = eB - eA; L = float(np.hypot(*d)); d = d / L
    px = GX0 + xs * RES + 0.5 * RES; py = GY1 - ys * RES - 0.5 * RES
    tt = (px - eA[0]) * d[0] + (py - eA[1]) * d[1]
    keep = (tt > 5.0) & (tt < L - 5.0)
    if keep.sum() == 0:
        continue
    o = objs[n]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    sel = (nz < -0.4) & (ar > 0.02)
    ft = sorted([(zc[j], a[j], b[j], c[j]) for j in np.nonzero(sel)[0]], key=lambda w: w[0])
    kk = np.nonzero(keep)[0]
    idx = np.random.RandomState(1).choice(len(kk), size=min(len(kk), 300), replace=False)
    mins = []
    for k in idx:
        q = kk[k]; zp = float(RZ[ys[q], xs[q]]); pxx = px[q]; pyy = py[q]
        best = None
        for z, A, B, C in ft:
            if z <= zp + 0.15: continue
            v0x, v0y = B[0] - A[0], B[1] - A[1]; v1x, v1y = C[0] - A[0], C[1] - A[1]
            v2x, v2y = pxx - A[0], pyy - A[1]
            d00 = v0x * v0x + v0y * v0y + 1e-12; d01 = v0x * v1x + v0y * v1y; d11 = v1x * v1x + v1y * v1y + 1e-12
            d20 = v2x * v0x + v2y * v0y; d21 = v2x * v1x + v2y * v1y
            den = d00 * d11 - d01 * d01
            u = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
            if u >= -0.03 and w >= -0.03 and u + w <= 1.03:
                if best is None or z < best: best = z
        if best is not None:
            mins.append(best - zp)
    if mins:
        mins = np.array(mins)
        rec = {"bridge": i, "mid_path_px": int(keep.sum()), "samples": len(mins), "clear_min": round(float(mins.min()), 2),
               "clear_p05": round(float(np.percentile(mins, 5)), 2), "clear_median": round(float(np.median(mins)), 2)}
        out["unpass"].append(rec)
        print("underpass", rec)
json.dump(out, open(os.path.join(DATA, "refine_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE refine_checks.json")
