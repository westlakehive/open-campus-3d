# -*- coding: utf-8 -*-
"""iter7 regression checks: terrain dig / water patches, moved buildings overlaps, new add-ons."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, fit_affine, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter6", "data")
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
objs0 = {o["name"]: o for o in json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))["objects"]}
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
TA = json.load(open(os.path.join(DATA, "terrain_audit.json"), encoding="utf-8"))
out = {}


def mask(objs_, npz_, name, mats=None):
    o = objs_[name]; v = npz_[o["key"] + "_v"]; t = npz_[o["key"] + "_t"]
    if mats is not None:
        tm = npz_[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


# ---- water changes
w_f = mask(objs, npz, "01 Water | design pool and revetments", {"water"})
w_0 = mask(objs0, npz0, "01 Water | design pool and revetments", {"water"})
new_w = w_f & ~w_0
lost_w = w_0 & ~w_f
out["water"] = {"new_px": int(new_w.sum()), "new_m2": round(float(new_w.sum()) * CELL, 1), "lost_m2": round(float(lost_w.sum()) * CELL, 1)}
# cluster new water
ys, xs = np.nonzero(new_w)
if len(xs):
    cells = {}
    for y, x in zip(ys.tolist(), xs.tolist()):
        k = (x // 40, y // 40)
        cells.setdefault(k, []).append((x, y))
    cl = []
    for k, v in cells.items():
        xx = np.array([q[0] for q in v]); yy = np.array([q[1] for q in v])
        cl.append({"n": len(v), "m2": round(len(v) * CELL, 1), "center": [round(float(GX0 + xx.mean() * RES), 1), round(float(GY1 - yy.mean() * RES), 1)]})
    cl.sort(key=lambda c: -c["n"])
    out["water"]["clusters"] = cl[:12]

# roads/buildings/bridges masks
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
road_f = np.zeros((GH, GW), bool); road_0 = np.zeros((GH, GW), bool)
for n in ROADS:
    road_f |= mask(objs, npz, n)
    if n in objs0:
        road_0 |= mask(objs0, npz0, n)
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BLDS = [o["name"] for o in meta["objects"] if any(c in COLL_B for c in o["collections"]) or o["name"] == "30 Stadium"]
bld_f = np.zeros((GH, GW), bool)
for n in BLDS:
    bld_f |= mask(objs, npz, n)
out["water"]["overlap_road_m2"] = round(float((new_w & road_f).sum()) * CELL, 1)
out["water"]["overlap_bldg_m2"] = round(float((new_w & bld_f).sum()) * CELL, 1)
out["road_water_totals"] = {"roads_blend_water_iter6": round(float((road_0 & w_0).sum()) * CELL, 1),
                            "roads_blend_water_iter7": round(float((road_f & w_f).sum()) * CELL, 1)}

# ---- terrain around the 5 fixed points
TZ = np.load(os.path.join(DATA, "terrain_ztop_terrain.npy"))
def tstat(x, y, r=12.0):
    ix0 = int((x - r - GX0) / RES); ix1 = int((x + r - GX0) / RES); iy0 = int((GY1 - (y + r)) / RES); iy1 = int((GY1 - (y - r)) / RES)
    sub = TZ[max(0, iy0):iy1, max(0, ix0):ix1]
    sub = sub[sub > -100]
    # exclude water? no; report min/max/frac below -3.21
    return {"min": round(float(sub.min()), 2), "max": round(float(sub.max()), 2),
            "below_water_frac": round(float((sub < -3.21).mean()), 3), "n": int(sub.size)}
DIG = {"M02_id63": (-174.1, -234.2), "M03_id40": (-249.0, -145.2), "M06_id55": (-219.8, -206.2), "M07_id75": (-101.3, -292.8), "M08_id45": (-231.3, -151.0)}
out["terrain_around"] = {k: tstat(*v) for k, v in DIG.items()}
out["terrain_final_global"] = {"cells": int((TZ > -100).sum()), "below_-3.21_m2": round(float((TZ < -3.21).sum()) * CELL, 1),
                               "below_-3.5_m2": round(float((TZ < -3.5).sum()) * CELL, 1), "min": round(float(TZ[TZ > -100].min()), 2)}

# ---- moved buildings: overlaps (roads / other buildings / water) and OSM metrics
M7 = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
M6 = json.load(open(os.path.join(BASE, "metrics_buildings.json"), encoding="utf-8"))
targets = [("20 NE | colleges", "1086146163", "H1"), ("23 NW | housing", "1087909143", "F2"),
           ("26 West court", "1421667892", "West#8"), ("27 Dining halls", "1086861448", "Dining#2"),
           ("21 North | colleges", "1089412880", "H5"), ("27 Dining halls", "1087909163", "F17"),
           ("21 North | colleges", "1089412873", "G2"), ("27 Dining halls", "1084290027", "C17")]
def find(L, o, i):
    for r in L:
        if r["object"] == o and r["best_osm"] and str(r["best_osm"]["id"]) == str(i):
            return r
    return None
mv = []
for o, i, tag in targets:
    r7 = find(M7, o, i); r6 = find(M6, o, i)
    if r7 is None:
        print("missing", tag); continue
    rec = {"tag": tag, "object": o, "osm_id": i,
           "r6": None if r6 is None else {"center": r6["center"], "iou": r6["union_iou"], "off": r6["offset_m"], "area": r6["area_m2"], "anom": r6["anom_m"]},
           "r7": {"center": r7["center"], "iou": r7["union_iou"], "off": r7["offset_m"], "area": r7["area_m2"], "anom": r7["anom_m"]}}
    # overlaps for the island bbox region of r7: road / other buildings / water
    bb = r7["bbox"]; ix0 = int((bb[0] - GX0) / RES); ix1 = int((bb[2] - GX0) / RES); iy0 = int((GY1 - bb[3]) / RES); iy1 = int((GY1 - bb[1]) / RES)
    objm = mask(objs, npz, o)
    sub = objm[iy0:iy1, ix0:ix1]
    rec["road_overlap_m2"] = round(float((sub & road_f[iy0:iy1, ix0:ix1]).sum()) * CELL, 1)
    rec["water_overlap_m2"] = round(float((sub & w_f[iy0:iy1, ix0:ix1]).sum()) * CELL, 1)
    rec["other_bldg_overlap_m2"] = round(float((sub & (bld_f[iy0:iy1, ix0:ix1] & ~sub)).sum()) * CELL, 1)
    mv.append(rec)
    print(tag, rec["r6"], "->", rec["r7"], "road", rec["road_overlap_m2"], "water", rec["water_overlap_m2"], "otherbld", rec["other_bldg_overlap_m2"])
out["moved_buildings"] = mv

# ---- degenerate / normal checks for objects changed in iter6 fixes (C17/H5/G2/F16/F17/H1/F2/West#8/Dining#2 etc.)
def mesh_stats(name):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    return {"tris": int(len(t)), "zero_area": int((ar < 1e-8).sum()), "min_area": float(ar.min())}
out["mesh_stats"] = {n: mesh_stats(n) for n in ["27 Dining halls", "21 North | colleges", "20 NE | colleges", "23 NW | housing", "26 West court", "02 Terrain", "01 Water | design pool and revetments"]}
print("water:", out["water"]); print("roads/blend water:", out["road_water_totals"]); print("terrain around:", out["terrain_around"]); print("terrain global:", out["terrain_final_global"]); print("mesh:", out["mesh_stats"])
json.dump(out, open(os.path.join(DATA, "iter7_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE iter7_checks.json")
