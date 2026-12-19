# -*- coding: utf-8 -*-
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter18", "data")   # fix_iter18 export (iter20 baseline)
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
meta0 = json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))
objs0 = {o["name"]: o for o in meta0["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
out = {}


def wstat(npz_, objs_):
    o = objs_["01 Water | design pool and revetments"]; v = npz_[o["key"] + "_v"].astype(float); t = npz_[o["key"] + "_t"].astype(int); tm = npz_[o["key"] + "_tm"]
    sl = o["slots"]
    m = np.array([sl[int(i)] for i in tm])
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    nz = np.cross(b - a, c - a)[:, 2] / (2 * ar + 1e-12)
    sel = m == "water"
    return {"verts": int(len(v)), "tris": int(len(t)), "water_tris": int(sel.sum()), "water_area_m2": round(float(ar[sel].sum()), 1),
            "water_z_min": round(float(v[np.unique(t[sel])][:, 2].min()), 3), "water_z_max": round(float(v[np.unique(t[sel])][:, 2].max()), 3),
            "water_down_faces": int(((nz < -0.5) & sel).sum()), "water_zero_area": int(((ar < 1e-9) & sel).sum()), "obj_zero_area": int((ar < 1e-9).sum())}, v, t, sel


w1, v1, t1, s1 = wstat(npz, objs)
w0, v0, t0, s0 = wstat(npz0, objs0)
out["water_iter20"] = w0; out["water_iter21"] = w1
print("water iter20:", w0); print("water iter21:", w1)

# boundary stats in M02/M08 boxes
def mask_from(v, t, sel):
    return rasterize_xy(np.stack([(v[t[sel][:, 0], 0] - GX0) / RES, (GY1 - v[t[sel][:, 0], 1]) / RES], 1) if False else
                        np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t[sel]], GW, GH)

W1 = mask_from(v1, t1, s1); W0 = mask_from(v0, t0, s0)
out["water_area_raster_iter20"] = round(float(W0.sum()) * CELL, 1); out["water_area_raster_iter21"] = round(float(W1.sum()) * CELL, 1)
box = {"M02": (-186, -162, -243, -225), "M08": (-246, -220, -166, -139)}
jb = {}
for tag, (x0, x1, y0, y1) in box.items():
    ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
    for ac, W in (("iter20", W0), ("iter21", W1)):
        sub = W[iy0:iy1, ix0:ix1]
        er = sub.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                er &= np.roll(np.roll(sub, dy, 0), dx, 1)
        rows = np.diff(sub.astype(int), axis=1); cols = np.diff(sub.astype(int), axis=0)
        jb.setdefault(tag, {})[ac] = {"water_m2": round(float(sub.sum()) * CELL, 1), "boundary_cells": int((sub & ~er).sum()),
                                      "row_transitions": int((np.abs(rows) > 0).sum()), "col_transitions": int((np.abs(cols) > 0).sum())}
print("jag:", jb)
out["jag"] = jb

# water vs road / stone / building / terrain
def mask_of(objs_, npz_, name, mats=None):
    o = objs_[name]; v = npz_[o["key"] + "_v"]; t = npz_[o["key"] + "_t"]
    if mats is not None:
        tm = npz_[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t], GW, GH)

ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
RD = np.zeros((GH, GW), bool)
for n in ROADS: RD |= mask_of(objs, npz, n)
ST = mask_of(objs, npz, "03 Streets and paths", {"stone"})
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BLD = np.zeros((GH, GW), bool)
for o in meta["objects"]:
    if any(c in COLL_B for c in o.get("collections", [])) or o["name"] == "30 Stadium":
        BLD |= mask_of(objs, npz, o["name"])
out["overlaps"] = {"water_road_m2": round(float((W1 & RD).sum()) * CELL, 1), "water_stone_m2": round(float((W1 & ST).sum()) * CELL, 1),
                   "water_bldg_m2": round(float((W1 & BLD).sum()) * CELL, 1)}
# terrain above water inside water mask
TZ = np.load(os.path.join(ROOT, "audit_iter20", "data", "terrain_ztop_iter18.npy")) if os.path.exists(os.path.join(ROOT, "audit_iter20", "data", "terrain_ztop_iter18.npy")) else None
if TZ is not None:
    out["terrain_above_water_in_water_mask_m2"] = round(float(((TZ > -3.15) & W1 & (TZ > -100)).sum()) * CELL, 1)
print("overlaps:", out["overlaps"], "terrain>water inside water mask:", out.get("terrain_above_water_in_water_mask_m2"))
# new water px vs removed px
new = W1 & ~W0; lost = W0 & ~W1
out["new_water_m2"] = round(float(new.sum()) * CELL, 1); out["lost_water_m2"] = round(float(lost.sum()) * CELL, 1)
print("new water", out["new_water_m2"], "lost", out["lost_water_m2"])
json.dump(out, open(os.path.join(DATA, "iter21_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print("WROTE iter21_checks.json")
