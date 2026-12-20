# -*- coding: utf-8 -*-
"""iter11: M02/M08 wedge slab top vs road z; new geometry; zero-area/normals; totals."""
import json, os, sys
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter11", "data")
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
meta0 = json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
objs0 = {o["name"]: o for o in meta0["objects"]}
out = {}


def mask(objs_, npz_, name, mats=None):
    o = objs_[name]; v = npz_[o["key"] + "_v"]; t = npz_[o["key"] + "_t"]
    if mats is not None:
        tm = npz_[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(np.asarray(tm[i]).ravel()[0])] in mats for i in tm])]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


# ---- build road ztop excluding stone (true road surface)
tris = []
for n in [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]:
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    m = np.array([o["slots"][int(np.asarray(tm[i]).ravel()[0])] if int(np.asarray(tm[i]).ravel()[0]) < len(o["slots"]) else "" for i in range(len(t))])
    keep = (nz > 0.05) & (ar > 0.02) & (m != "stone")
    for i in np.nonzero(keep)[0]:
        tris.append((float(zc[i]), a[i], b[i], c[i]))
tris.sort(key=lambda w: w[0])
im = Image.new("F", (GW, GH), -1000.0); dr = ImageDraw.Draw(im)
for z, A, B, C in tris:
    x = [(A[0] - GX0) / RES, (B[0] - GX0) / RES, (C[0] - GX0) / RES]
    y = [(GY1 - A[1]) / RES, (GY1 - B[1]) / RES, (GY1 - C[1]) / RES]
    dr.polygon(list(zip(x, y)), fill=z)
RZ = np.array(im, dtype=np.float32)
np.save(os.path.join(DATA, "road_ztop_nostone.npy"), RZ)
print("road ztop (no stone) built", flush=True)

# ---- new geometry vs baseline_iter8
key = objs["03 Streets and paths"]["key"]; sl = objs["03 Streets and paths"]["slots"]
v = npz[key + "_v"].astype(float); t = npz[key + "_t"].astype(int); tm = npz[key + "_tm"]
v0 = npz0[objs0["03 Streets and paths"]["key"] + "_v"].astype(float); t0 = npz0[objs0["03 Streets and paths"]["key"] + "_t"].astype(int)
set0 = set(map(tuple, np.round(v0, 3).tolist()))
newv = np.array([i for i in range(v.shape[0]) if tuple(np.round(v[i], 3).tolist()) not in set0])
newset = set(newv.tolist())
newf = np.array([f for f in t if all(int(x) in newset for x in f)])
a, b, c = v[newf[:, 0]], v[newf[:, 1]], v[newf[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
nrm = np.cross(b - a, c - a)
nz = np.where(area > 1e-12, nrm[:, 2] / (2 * area + 1e-12), 0)
cen = (a + b + c) / 3
mats = [sl[int(np.asarray(tm[i]).ravel()[0])] for i in newf]
out["new_geom"] = {"verts": int(len(newv)), "faces": int(len(newf)), "area_m2": round(float(area.sum()), 1), "mats": dict(Counter(mats)),
                   "zero_area": int((area < 1e-9).sum()), "down_faces": int((nz < -0.5).sum()), "up_faces": int((nz > 0.5).sum())}
print("new geom:", out["new_geom"])

# per-region: M02 / M08
for tag, (x0, x1, y0, y1) in {"M02": (-180, -165, -238, -230), "M08": (-240, -228, -160, -144)}.items():
    sel = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1)
    if sel.sum() == 0: continue
    pts = v[np.unique(newf[sel])]
    rec = {"faces": int(sel.sum()), "area": round(float(area[sel].sum()), 1), "zero": int((area[sel] < 1e-9).sum()),
           "zmin": round(float(pts[:, 2].min()), 2), "zmax": round(float(pts[:, 2].max()), 2),
           "horiz": int((np.abs(nz[sel]) > 0.8).sum()), "vert": int((np.abs(nz[sel]) <= 0.8).sum()),
           "down": int((nz[sel] < -0.5).sum())}
    # top faces: up-facing new faces -> for each vertex z compare road ztop
    topsel = sel & (nz > 0.5)
    diffs = []
    for fi in np.nonzero(topsel)[0]:
        for j in newf[fi]:
            ix = int(round((v[j, 0] - GX0) / RES)); iy = int(round((GY1 - v[j, 1]) / RES))
            r = float(RZ[iy, ix])
            if r > -100:
                diffs.append(round(float(v[j, 2]) - r, 3))
    if diffs:
        dd = np.array(diffs)
        rec["top_vs_road"] = {"n": int(len(dd)), "min": round(float(dd.min()), 3), "max": round(float(dd.max()), 3), "median": round(float(np.median(dd)), 3),
                              "within_0p03_frac": round(float((np.abs(dd) <= 0.03).mean()), 3)}
    # underside / columns of this region (from whole streets geometry, not only new): min z & bottom faces
    out[tag + "_new"] = rec
    print(tag, rec)

# zero-area / normal for changed object + water/terrain unchanged checks
for n in ["03 Streets and paths", "01 Water | design pool and revetments", "02 Terrain"]:
    o = objs[n]; vv = npz[o["key"] + "_v"].astype(float); tt = npz[o["key"] + "_t"].astype(int)
    A, B, C = vv[tt[:, 0]], vv[tt[:, 1]], vv[tt[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    out.setdefault("zero_area", {})[n] = {"tris": int(len(tt)), "zero": int((ar < 1e-9).sum())}
print("zero:", out["zero_area"])

# road/water & road/bldg totals
R9 = json.load(open(os.path.join(BASE, "metrics_roads.json"), encoding="utf-8"))["objects"]
w = mask(objs, npz, "01 Water | design pool and revetments", {"water"})
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
road = np.zeros((GH, GW), bool)
for n in ROADS:
    road |= mask(objs, npz, n)
out["road_water_union"] = round(float((road & w).sum()) * CELL, 1)
print("road∩water union:", out["road_water_union"])
json.dump(out, open(os.path.join(DATA, "iter11_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE iter11_checks.json")
