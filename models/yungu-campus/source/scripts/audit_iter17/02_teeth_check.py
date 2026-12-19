# -*- coding: utf-8 -*-
import json, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter15", "data")
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
meta0 = json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
objs0 = {o["name"]: o for o in meta0["objects"]}
out = {}


def stats(npz_, objs_, tag):
    o = objs_["02 Terrain"]; v = npz_[o["key"] + "_v"].astype(float); t = npz_[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    zr = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) - np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    tooth = zr > 0.8
    cen = (a + b + c) / 3
    d = {"verts": int(v.shape[0]), "tris": int(t.shape[0]), "teeth": int(tooth.sum()), "teeth_area": round(float(ar[tooth].sum()), 1),
         "zero_area": int((ar < 1e-9).sum())}
    isl = tooth & (cen[:, 0] > -200) & (cen[:, 0] < -10) & (cen[:, 1] > 150) & (cen[:, 1] < 330)
    d["island_teeth"] = int(isl.sum()); d["island_teeth_area"] = round(float(ar[isl].sum()), 1)
    # b15 zone
    zve = (v[:, 0] > -114) & (v[:, 0] < -100) & (v[:, 1] > 270) & (v[:, 1] < 284)
    zv = v[zve][:, 2]
    d["b15_zone_verts"] = int(zve.sum()); d["b15_zone_z"] = [round(float(zv.min()), 2), round(float(zv.max()), 2)]
    d["b15_zone_z_counts"] = {str(round(float(k), 2)): int(n) for k, n in Counter(np.round(zv, 2).tolist()).most_common(6)}
    n15 = tooth & (cen[:, 0] > -140) & (cen[:, 0] < -90) & (cen[:, 1] > 265) & (cen[:, 1] < 295)
    d["b15_near_teeth"] = int(n15.sum()); d["b15_near_teeth_area"] = round(float(ar[n15].sum()), 1)
    # global z range
    d["zmin"] = round(float(v[:, 2].min()), 2); d["zmax"] = round(float(v[:, 2].max()), 2)
    # teeth > 1.5 (severe) count
    d["teeth_gt1p5"] = int((zr > 1.5).sum())
    return d, v, t, cen


s1, v1, t1, c1 = stats(npz, objs, "iter15")
s0, v0, t0, c0 = stats(npz0, objs0, "iter14")
out["iter14"] = s0; out["iter15"] = s1
print("iter14:", s0); print("iter15:", s1)

# boundary plan shift: compare the XY footprint of low terrain vertices (z < -3.0) & high (>-1.8)
def lowring(v):
    lo = v[v[:, 2] < -3.0][:, :2]
    return lo
lo0 = lowring(v0); lo1 = lowring(v1)
print("low verts (<-3.0):", len(lo0), "->", len(lo1))
# nearest distance for a subsample of old low verts to new low verts
rng = np.random.RandomState(0)
sub = lo0[rng.choice(len(lo0), size=min(len(lo0), 600), replace=False)]
d = []
for p in sub:
    dd = np.hypot(lo1[:, 0] - p[0], lo1[:, 1] - p[1]).min()
    d.append(dd)
d = np.array(d)
out["lowring_shift"] = {"n": int(len(d)), "median": round(float(np.median(d)), 3), "p95": round(float(np.percentile(d, 95)), 2), "max": round(float(d.max()), 2), "gt0p5_frac": round(float((d > 0.5).mean()), 3)}
print("low-ring vertex shift:", out["lowring_shift"])
# check for new sharp spikes: vertices that are local extrema abnormally high/low (z > -1.5 in the bank zone) — count in island zone
isl = (v1[:, 0] > -200) & (v1[:, 0] < -10) & (v1[:, 1] > 150) & (v1[:, 1] < 330)
out["island_z_top"] = round(float(v1[isl][:, 2].max()), 2)
out["island_high_count"] = int((v1[isl][:, 2] > -1.0).sum())
json.dump(out, open(os.path.join(DATA, "iter15_terrain.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE iter15_terrain.json")
