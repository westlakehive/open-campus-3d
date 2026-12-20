# -*- coding: utf-8 -*-
"""iter5 regression checks: bridge-road / bridge-bridge / bridge-building overlaps, roads vs water/bldg,
apron faces added in step08 (area, collisions), deck normals centre-top."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import geo_common
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter4", "data")
S7 = os.path.join(ROOT, "fix_iter4", "work", "step07")
S8 = os.path.join(ROOT, "fix_iter4", "work", "step08")
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES


def load(D):
    meta = json.load(open(os.path.join(D, "blend_meta.json"), encoding="utf-8"))
    npz = np.load(os.path.join(D, "blend_meshes.npz"))
    return {o["name"]: o for o in meta["objects"]}, npz


def mask(objs, npz, name):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


objs_f, npz_f = load(DATA)
objs_0, npz_0 = load(BASE)
BR = ["04 Bridges | %02d" % i for i in range(1, 25)]
ROADS = [o["name"] for o in json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))["objects"] if "02 道路与广场" in o["collections"]]
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BLDS = [o["name"] for o in json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))["objects"]
        if any(c in COLL_B for c in o["collections"]) or o["name"] == "30 Stadium"]

out = {"bridge_road": {}, "bridge_pairwise": [], "bridge_bldg": {}, "roads": {}}

# masks final
road_f = np.zeros((GH, GW), bool); road_0 = np.zeros((GH, GW), bool)
for n in ROADS:
    road_f |= mask(objs_f, npz_f, n)
    if n in objs_0:
        road_0 |= mask(objs_0, npz_0, n)
bldg_f = np.zeros((GH, GW), bool)
for n in BLDS:
    bldg_f |= mask(objs_f, npz_f, n)
brm_f = {}; brm_0 = {}
for n in BR:
    brm_f[n] = mask(objs_f, npz_f, n)
    brm_0[n] = mask(objs_0, npz_0, n)

for i, n in enumerate(BR, 1):
    m = brm_f[n]; m0 = brm_0[n]
    out["bridge_road"][i] = {"iter4": round(float((m0 & road_0).sum()) * CELL, 1),
                             "iter5": round(float((m & road_f).sum()) * CELL, 1)}
for i in range(1, 25):
    for j in range(i + 1, 25):
        n = (brm_f[BR[i - 1]] & brm_f[BR[j - 1]]).sum()
        if n > 0:
            out["bridge_pairwise"].append([i, j, round(float(n) * CELL, 2)])
# bridge-building overlaps (per bridge vs union of buildings, final only; baseline from iter4 metrics)
M1 = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
M0 = {b["id"]: b for b in json.load(open(os.path.join(BASE, "metrics_bridges.json"), encoding="utf-8"))}
for i in range(1, 25):
    out["bridge_bldg"][i] = {"iter4": M0[i]["blend_bldg_overlap_m2"], "iter5": M1[i]["blend_bldg_overlap_m2"]}
# roads∩ water / bldg (final). water object v
w_f = mask(objs_f, npz_f, "01 Water | design pool and revetments")
w_0 = mask(objs_0, npz_0, "01 Water | design pool and revetments")
out["roads"] = {"blend_water_iter4": round(float((road_0 & w_0).sum()) * CELL, 1),
                "blend_water_iter5": round(float((road_f & w_f).sum()) * CELL, 1),
                "blend_bldg_iter5": round(float((road_f & bldg_f).sum()) * CELL, 1),
                "road_area_iter4": round(float(road_0.sum()) * CELL, 1),
                "road_area_iter5": round(float(road_f.sum()) * CELL, 1)}

# apron faces added in step08: compare 03 Streets and paths between step07 and step08 exports
o7, z7 = load(S7); o8, z8 = load(S8)
def faces(objs, npz, name):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"]
    return v, t
v7, t7 = faces(o7, z7, "03 Streets and paths"); v8, t8 = faces(o8, z8, "03 Streets and paths")
print("streets step07 v/t", v7.shape[0], t7.shape[0], "| step08", v8.shape[0], t8.shape[0])
# new vertices = those in step08 not in step07 (rounded)
set7 = set(map(tuple, np.round(v7, 3).tolist()))
newv = np.array([i for i in range(v8.shape[0]) if tuple(np.round(v8[i], 3).tolist()) not in set7])
newset = set(newv.tolist())
newf = [f for f in t8 if all(int(x) in newset for x in f)]
print("new verts", len(newv), "new faces (all verts new)", len(newf))
apron = {}
if newf:
    nf = np.array(newf)
    a = v8[nf[:, 0]]; b = v8[nf[:, 1]]; c = v8[nf[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    pts = v8[np.unique(nf)]
    apron = {"verts": int(newv.shape[0]), "faces": len(newf), "area_m2": round(float(area.sum()), 1),
             "bbox": [round(float(pts[:, 0].min()), 1), round(float(pts[:, 1].min()), 1), round(float(pts[:, 0].max()), 1), round(float(pts[:, 1].max()), 1)],
             "zmin": round(float(pts[:, 2].min()), 3), "zmax": round(float(pts[:, 2].max()), 3)}
    # raster of new faces → collisions
    x = (pts[:, 0] - GX0) / RES; y = (GY1 - pts[:, 1]) / RES
    pm = np.zeros((GH, GW), bool)
    im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
    for tri in nf:
        px = (v8[tri, 0] - GX0) / RES; py = (GY1 - v8[tri, 1]) / RES
        d.polygon([(float(px[0]), float(py[0])), (float(px[1]), float(py[1])), (float(px[2]), float(py[2]))], fill=1)
    pm = np.array(im, dtype=bool)
    # per-bridge overlap with apron
    per = {}
    for i, n in enumerate(BR, 1):
        a2 = float((pm & brm_f[n]).sum()) * CELL
        if a2 > 0.1:
            per[i] = round(a2, 1)
    apron["overlap_water_m2"] = round(float((pm & w_f).sum()) * CELL, 1)
    apron["overlap_bldg_m2"] = round(float((pm & bldg_f).sum()) * CELL, 1)
    apron["overlap_bridge_m2"] = per
out["aprons"] = apron

# centre-top face normal per bridge in final + count of down-facing horizontal deck faces
def normal_stats(objs, npz):
    res = {}
    for i, n in enumerate(BR, 1):
        o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]; sl = o["slots"]
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        nrm = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nrm, axis=1)
        nz = np.where(ar > 1e-12, nrm[:, 2] / (2 * ar + 1e-12), 0)
        mats = np.array([sl[int(j)] if int(j) < len(sl) else "" for j in tm])
        sel = np.isin(mats, ["asphalt", "paving", "slate"]) & (np.abs(nz) > 0.6) & (ar > 0.05)
        down = int((sel & (nz < -0.6)).sum()); up = int((sel & (nz > 0.6)).sum())
        cx, cy = M1[i]["center"]
        def inside(row):
            A, Bp, C = a[row], b[row], c[row]
            v0 = Bp - A; v1 = C - A; v2 = np.array([cx - A[0], cy - A[1]])
            d00 = v0[0] * v0[0] + v0[1] * v0[1] + 1e-12; d01 = v0[0] * v1[0] + v0[1] * v1[1]; d11 = v1[0] * v1[0] + v1[1] * v1[1] + 1e-12
            d20 = v2[0] * v0[0] + v2[1] * v0[1]; d21 = v2[0] * v1[0] + v2[1] * v1[1]
            den = d00 * d11 - d01 * d01
            u = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
            return u >= -0.02 and w >= -0.02 and u + w <= 1.02
        cand = [r for r in range(len(t)) if abs(nz[r]) > 0.6 and ar[r] > 0.05 and inside(r)]
        topn = None
        if cand:
            r = max(cand, key=lambda r: (a[r, 2] + b[r, 2] + c[r, 2]) / 3)
            topn = float(nz[r])
        res[i] = {"down_horizontal": down, "up_horizontal": up, "centre_top_nz": None if topn is None else round(topn, 2)}
    return res
out["normals_iter5"] = normal_stats(objs_f, npz_f)
out["normals_iter4"] = normal_stats(objs_0, npz_0)

json.dump(out, open(os.path.join(DATA, "iter5_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("== bridge-road overlap (iter4 -> iter5):")
for i in range(1, 25):
    if abs(out["bridge_road"][i]["iter5"] - out["bridge_road"][i]["iter4"]) > 0.05:
        print("  ", i, out["bridge_road"][i])
print("docs", out["bridge_road"][24], out["bridge_road"][11], out["bridge_road"][14], out["bridge_road"][4], out["bridge_road"][3])
print("pairwise", out["bridge_pairwise"])
print("roads", out["roads"])
print("aprons", apron)
print("normals:")
for i in range(1, 25):
    a, b = out["normals_iter4"][i], out["normals_iter5"][i]
    if a != b:
        print("  ", i, a, "->", b)
