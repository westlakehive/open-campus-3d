# -*- coding: utf-8 -*-
"""iter18: road/paving fold & step detection (fast version - arrays cached)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
NAMES = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
out = {"objects": {}, "steps": [], "slivers": [], "normals": []}
pxy = []; pz = []
for n in NAMES:
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    e = np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], 1)
    ratio = e.max(1) / (e.min(1) + 1e-9)
    zr = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) - np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    sl = (ratio > 18) & (ar > 0.02)
    cen = (a + b + c) / 3
    if sl.sum():
        d = {}
        for i in np.nonzero(sl)[0]:
            k = (int(cen[i, 0] // 8), int(cen[i, 1] // 8)); s = d.setdefault(k, [0, 0.0, 0.0]); s[0] += 1; s[1] += ar[i]; s[2] = max(s[2], ratio[i])
        for k, s in sorted(d.items(), key=lambda kv: -kv[1][1])[:6]:
            out["slivers"].append({"obj": n[:26], "cell": [k[0] * 8, k[1] * 8], "n": s[0], "area": round(float(s[1]), 1), "max_ratio": round(float(s[2]), 1)})
    dn = (nz < -0.5) & (ar > 0.1)
    if dn.sum():
        d = {}
        for i in np.nonzero(dn)[0]:
            k = (int(cen[i, 0] // 12), int(cen[i, 1] // 12)); s = d.setdefault(k, [0, 0.0]); s[0] += 1; s[1] += ar[i]
        for k, s in sorted(d.items(), key=lambda kv: -kv[1][1])[:5]:
            out["normals"].append({"obj": n[:26], "cell": [k[0] * 12, k[1] * 12], "n": s[0], "area": round(float(s[1]), 1)})
    keep = (nz > 0.05) & (ar > 0.02) & (zr < 6)
    ki = np.nonzero(keep)[0]
    pxy.append(np.stack([(a[ki, 0] - GX0) / RES, (GY1 - a[ki, 1]) / RES, (b[ki, 0] - GX0) / RES, (GY1 - b[ki, 1]) / RES,
                         (c[ki, 0] - GX0) / RES, (GY1 - c[ki, 1]) / RES], 1))
    pz.append(cen[ki, 2])
    out["objects"][n] = {"tris": int(len(t)), "down_faces": int(dn.sum()), "sliver_faces": int(sl.sum()),
                         "max_zr": round(float(zr.max()), 2), "steep_low_nz": int(((nz > 0.05) & (nz < 0.35) & (ar > 0.1)).sum())}
pxy = np.vstack(pxy); pz = np.concatenate(pz)
order = np.argsort(pz)
im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
p = pxy[order]; zz = pz[order]
for i in range(len(p)):
    d.polygon([(float(p[i, 0]), float(p[i, 1])), (float(p[i, 2]), float(p[i, 3])), (float(p[i, 4]), float(p[i, 5]))], fill=float(zz[i]))
RZ = np.array(im, dtype=np.float32)
np.save(os.path.join(DATA, "paving_ztop_iter18.npy"), RZ)
z = np.where(RZ > -100, RZ, np.nan)
dzx = np.abs(np.diff(z, axis=1)); dzy = np.abs(np.diff(z, axis=0))
thr = 0.09
fx = np.zeros((GH, GW), bool); fy = np.zeros((GH, GW), bool)
fx[:, :-1] = dzx > thr; fy[:-1, :] = dzy > thr
f = fx | fy
print("step cells (|dz|>0.09 per 0.25m):", int(f.sum()), "area", round(float(f.sum()) * CELL, 1))
ys, xs = np.nonzero(f)
d = {}
for y, x in zip(ys.tolist(), xs.tolist()):
    k = (x // 16, y // 16)
    v = d.setdefault(k, [0, 0.0]); v[0] += 1
    m = 0.0
    if x < GW - 1: m = max(m, float(dzx[y, x]))
    if y < GH - 1: m = max(m, float(dzy[y, x]))
    v[1] = max(v[1], m)
cl = sorted([{"cell_xy": [round(GX0 + k[0] * 16 * RES, 1), round(GY1 - (k[1] * 16 + 16) * RES, 1)], "px": v[0], "m2": round(v[0] * CELL, 1), "max_dz": round(v[1], 2)} for k, v in d.items()], key=lambda x: -x["m2"])[:40]
out["steps"] = cl
for c in cl[:14]:
    print("  step", c)
json.dump(out, open(os.path.join(DATA, "road_folds.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE road_folds.json")
