# -*- coding: utf-8 -*-
"""iter6 terrain audit: 标高表(yungu_levels.csv, 134 pts) vs terrain z; design-class vertex check;
slope breaks / cliff clusters; water-edge continuity."""
import csv, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
LEVELS = r"G:\CodexOffload\Documents-Codex\2026-12-16\new-chat\work\paper-plane\tools\yungu_levels.csv"


def px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def ztop(name, nz_min=0.05, step=1):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(n, axis=1)
    nz = np.where(ar > 1e-12, n[:, 2] / (2 * ar + 1e-12), 0.0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3.0
    keep = (nz > nz_min) & (ar > 0.02)
    idx = np.nonzero(keep)[0]
    idx = idx[np.argsort(zc[idx])]
    im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
    for i in idx:
        x, y = px(np.array([a[i, 0], b[i, 0], c[i, 0]]), np.array([a[i, 1], b[i, 1], c[i, 1]]))
        d.polygon([(float(x[0]), float(y[0])), (float(x[1]), float(y[1])), (float(x[2]), float(y[2]))], fill=float(zc[i]))
    return np.array(im, dtype=np.float32)


print("terrain ztop ...", flush=True)
TZ = ztop("02 Terrain")
np.save(os.path.join(DATA, "terrain_ztop_terrain.npy"), TZ)


def samp(img, x, y, r=1):
    ix = int(round((x - GX0) / RES)); iy = int(round((GY1 - y) / RES))
    if ix < r or iy < r or ix >= GW - r or iy >= GH - r:
        return None
    v = float(img[iy, ix])
    if v < -100:
        sub = img[iy - 2:iy + 3, ix - 2:ix + 3]
        sub = sub[sub > -100]
        return float(np.median(sub)) if sub.size else None
    return v


# 1) level table
rows = list(csv.DictReader(open(LEVELS, encoding="utf-8")))
out = {"levels": [], "summary": {}}
diffs = []
for r in rows:
    x = float(r["game_x"]); y = -float(r["game_z"]); exp = float(r["elevation_m"]) - 5.70
    got = samp(TZ, x, y)
    if got is None:
        continue
    d = got - exp
    rec = {"id": int(r["id"]), "x": round(x, 1), "y": round(y, 1), "expected_z": round(exp, 2), "terrain_z": round(got, 2),
           "diff_m": round(d, 3), "role": r["role"], "elevation_m": float(r["elevation_m"])}
    out["levels"].append(rec); diffs.append(rec)
allad = np.array([abs(r["diff_m"]) for r in diffs])
out["summary"]["levels_n"] = len(diffs)
out["summary"]["mean_abs"] = round(float(allad.mean()), 3)
out["summary"]["max_abs"] = round(float(allad.max()), 3)
out["summary"]["gt_0p2"] = int((allad > 0.2).sum())
out["summary"]["gt_0p5"] = int((allad > 0.5).sum())
byrole = {}
for r in diffs:
    byrole.setdefault(r["role"], []).append(abs(r["diff_m"]))
out["summary"]["by_role"] = {k: {"n": len(v), "mean_abs": round(float(np.mean(v)), 3), "max": round(float(np.max(v)), 3)} for k, v in byrole.items()}
print("levels:", out["summary"])

# 2) water object levels
o = objs["01 Water | design pool and revetments"]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]; sl = o["slots"]
mats = np.array([sl[int(i)] for i in tm])
a, b, c = v[t[:, 0]].astype(float), v[t[:, 1]].astype(float), v[t[:, 2]].astype(float)
zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
wz = zc[mats == "water"]; bz = zc[mats == "bank"]
out["water_obj"] = {"water_z_min": round(float(wz.min()), 2), "water_z_max": round(float(wz.max()), 2),
                    "water_z_median": round(float(np.median(wz)), 2), "bank_z_min": round(float(bz.min()), 2), "bank_z_max": round(float(bz.max()), 2)}

# 3) slope breaks in terrain (adjacent cell z diffs)
sz = np.where(TZ > -100, TZ, np.nan)
dx = np.abs(np.diff(sz, axis=1)); dy = np.abs(np.diff(sz, axis=0))
# coarse flag: > 0.9 m per 0.25 m cell
flag = np.zeros((GH, GW), bool)
flag[:, :-1] |= dx > 0.9
flag[:-1, :] |= dy > 0.9
ys, xs = np.nonzero(flag)
print("cliff cells:", len(xs))
clusters = []
if len(xs):
    m = flag.copy()
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if not m[sy, sx]:
            continue
        st = [(sy, sx)]; m[sy, sx] = False; n = 0; sxs = sysx = 0; minx = maxx = sx; miny = maxy = sy
        while st:
            cy, cx = st.pop(); n += 1; sxs += cx; sysx += cy
            minx = min(minx, cx); maxx = max(maxx, cx); miny = min(miny, cy); maxy = max(maxy, cy)
            for ddy in (-1, 0, 1):
                for ddx in (-1, 0, 1):
                    ny, nx = cy + ddy, cx + ddx
                    if 0 <= ny < GH and 0 <= nx < GW and m[ny, nx]:
                        m[ny, nx] = False; st.append((ny, nx))
        if n >= 12:
            cx0 = GX0 + sxs / n * RES; cy0 = GY1 - sysx / n * RES
            clusters.append({"cells": n, "center": [round(cx0, 1), round(cy0, 1)],
                             "bbox": [round(GX0 + minx * RES, 1), round(GY1 - maxy * RES, 1), round(GX0 + maxx * RES, 1), round(GY1 - miny * RES, 1)]})
    clusters.sort(key=lambda c: -c["cells"])
out["cliffs"] = clusters[:25]
print("cliff clusters:", [(c["cells"], c["center"]) for c in clusters[:10]])

# 4) water edge vs terrain: blend water boundary -> terrain z there
w = objs["01 Water | design pool and revetments"]; wv = npz[w["key"] + "_v"]; wt = npz[w["key"] + "_t"]; wtm = npz[w["key"] + "_tm"]
wm = np.array([w["slots"][int(i)] for i in wtm])
x, y = px(wv[:, 0], wv[:, 1])
im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
for tri in np.stack([x, y], 1)[wt[wm == "water"]]:
    d.polygon([(float(tri[0, 0]), float(tri[0, 1])), (float(tri[1, 0]), float(tri[1, 1])), (float(tri[2, 0]), float(tri[2, 1]))], fill=1)
WM = np.array(im, dtype=bool)
er = WM.copy()
for ddy in (-1, 0, 1):
    for ddx in (-1, 0, 1):
        if ddx == 0 and ddy == 0: continue
        er &= np.roll(np.roll(WM, ddy, 0), ddx, 1)
by, bx = np.nonzero(WM & ~er)
tzb = TZ[by, bx]
tzb = tzb[tzb > -100]
out["water_edge_terrain"] = {"n": int(tzb.size), "median": round(float(np.median(tzb)), 2), "p05": round(float(np.percentile(tzb, 5)), 2),
                             "p95": round(float(np.percentile(tzb, 95)), 2),
                             "frac_above_-3.0": round(float((tzb > -3.0).mean()), 3),
                             "frac_above_-2.0": round(float((tzb > -2.0).mean()), 3)}
print("water edge terrain:", out["water_edge_terrain"])
json.dump(out, open(os.path.join(DATA, "terrain_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE terrain_audit.json")
