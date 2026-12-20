# -*- coding: utf-8 -*-
"""iter14: plan inspection around bridge 15 (library north bridge) & bridge 12."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES


def mask(name, mats=None):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t], GW, GH)


# terrain ztop raster (up faces)
def ztop(name, nz_min=0.05):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    keep = (nz > nz_min) & (ar > 0.02)
    idx = np.nonzero(keep)[0]; idx = idx[np.argsort(zc[idx])]
    im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
    for i in idx:
        pts = [((float(v[t[i, k], 0]) - GX0) / RES, (GY1 - float(v[t[i, k], 1])) / RES) for k in range(3)]
        d.polygon(pts, fill=float(zc[i]))
    return np.array(im, dtype=np.float32)


print("rasterizing ...", flush=True)
TZ = ztop("02 Terrain")
W = mask("01 Water | design pool and revetments", {"water"})
br15 = mask("04 Bridges | 15"); br12 = mask("04 Bridges | 12")
PROM = mask("03 Library | north seats and island promenade")
ROADS = np.zeros((GH, GW), bool)
for n in [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]:
    ROADS |= mask(n)
np.save(os.path.join(DATA, "terrain_ztop_iter14.npy"), TZ)

# ---- region crop
x0, x1, y0, y1 = -170.0, -70.0, 235.0, 305.0
ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
sub = {k: v[iy0:iy1, ix0:ix1] for k, v in {"TZ": TZ, "W": W, "b15": br15, "b12": br12, "prom": PROM, "road": ROADS}.items()}
img = np.zeros(sub["TZ"].shape + (3,), dtype=np.uint8)
tz = sub["TZ"]; land = tz > -100
img[land] = (90, 150, 80)
img[sub["W"]] = (30, 90, 130)
img[sub["road"]] = (150, 150, 150)
img[sub["prom"]] = (200, 180, 120)
img[sub["b15"]] = (230, 230, 230); img[sub["b12"]] = (200, 220, 255)
# terrain band -3.2..-2.2 (low bank cut) in yellow overlay
low = land & (tz < -2.2) & (tz > -3.25)
img[low & ~sub["W"]] = (230, 200, 60)
im = Image.fromarray(img)
im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
d = ImageDraw.Draw(im)
# grid labels every 10m
for gx in range(int(x0 // 10 * 10), int(x1) + 1, 10):
    px = (gx - x0) / RES * 3
    d.line([(px, 0), (px, im.height)], fill=(0, 0, 0), width=1)
    d.text((px + 2, 2), str(gx), fill=(255, 255, 0))
for gy in range(int(y0 // 10 * 10), int(y1) + 1, 10):
    py = (y1 - gy) / RES * 3
    d.line([(0, py), (im.width, py)], fill=(0, 0, 0), width=1)
    d.text((2, py + 2), str(gy), fill=(255, 255, 0))
im.save(os.path.join(ROOT, "audit_iter14", "overlays", "plan_b15_b12.png"))
print("saved plan", im.size)

# ---- stats near bridge 15 ends
def blob(x, y, r=4.0):
    a = int((x - r - GX0) / RES); b = int((x + r - GX0) / RES); c = int((GY1 - (y + r)) / RES); e = int((GY1 - (y - r)) / RES)
    t = TZ[c:e, a:b]; w = W[c:e, a:b]
    tt = t[t > -100]
    return {"n": int(tt.size), "tmin": round(float(tt.min()), 2) if tt.size else None, "tmax": round(float(tt.max()), 2) if tt.size else None,
            "t_lt_m3p2": round(float((tt < -3.2).mean()), 3) if tt.size else None,
            "water_frac": round(float(w.mean()), 3)}
print("b15 east end blob", blob(-108.08, 276.67))
print("b15 west end blob", blob(-131.17, 275.83))
print("b15 mid blob", blob(-119.6, 276.2))
print("b12 east end blob", blob(-124.5, 232.25))
print("b12 west end blob", blob(-175.75, 232.25))

# terrain "holes": cells where terrain missing inside a small box near the bridge 15 east end
for (xa, xb, ya, yb, tag) in [(-118, -98, 265, 290, "b15_east"), (-145, -120, 265, 290, "b15_west"), (-160, -115, 222, 245, "b12")]:
    a = int((xa - GX0) / RES); b = int((xb - GX0) / RES); c = int((GY1 - yb) / RES); e = int((GY1 - ya) / RES)
    t = TZ[c:e, a:b]; w = W[c:e, a:b]; pr = PROM[c:e, a:b]; rd = ROADS[c:e, a:b]
    land = t > -100
    hole = (~land) & (~w) & (~pr)
    print(tag, "cells", int(land.sum()), "land", int(land.sum()), "water", int(w.sum()), "prom", int(pr.sum()), "road", int(rd.sum()),
          "no-terrain-no-water", int(hole.sum()), "m2", round(float(hole.sum()) * CELL, 1))
