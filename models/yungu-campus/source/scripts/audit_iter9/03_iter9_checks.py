# -*- coding: utf-8 -*-
"""iter9 checks: R01 water cells/slab/columns & road overlap; R02 H1 road overlap; regressions."""
import json, os, sys
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter7", "data")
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
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


def ccl(mask_, min_px=12):
    m = mask_.copy(); H, W = m.shape; out_ = []
    ys, xs = np.nonzero(m)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if not m[sy, sx]: continue
        st = [(sy, sx)]; m[sy, sx] = False; n = 0; sxs = sysx = 0; x0 = x1 = sx; y0 = y1 = sy
        while st:
            cy, cx = st.pop(); n += 1; sxs += cx; sysx += cy
            x0 = min(x0, cx); x1 = max(x1, cx); y0 = min(y0, cy); y1 = max(y1, cy)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False; st.append((ny, nx))
        if n >= min_px:
            out_.append({"m2": round(n * CELL, 1), "center": [round(float(GX0 + sxs / n * RES), 1), round(float(GY1 - sysx / n * RES), 1)],
                         "bbox": [round(float(GX0 + x0 * RES), 1), round(float(GY1 - y1 * RES), 1), round(float(GX0 + (x1 + 1) * RES), 1), round(float(GY1 - y0 * RES), 1)]})
    out_.sort(key=lambda c: -c["m2"])
    return out_


# water masks
w7 = mask(objs, npz, "01 Water | design pool and revetments", {"water"})
w0 = mask(objs0, npz0, "01 Water | design pool and revetments", {"water"})
new_w = w7 & ~w0; lost_w = w0 & ~w7
out["water"] = {"iter7_m2": round(float(w0.sum()) * CELL, 1), "iter9_m2": round(float(w7.sum()) * CELL, 1),
                "new_m2": round(float(new_w.sum()) * CELL, 1), "lost_m2": round(float(lost_w.sum()) * CELL, 1),
                "new_clusters": ccl(new_w, 12)[:14], "lost_clusters": ccl(lost_w, 12)[:14]}
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
road = np.zeros((GH, GW), bool); road0 = np.zeros((GH, GW), bool)
for n in ROADS:
    road |= mask(objs, npz, n)
    if n in objs0:
        road0 |= mask(objs0, npz0, n)
out["road_water"] = {"iter7": round(float((road0 & w0).sum()) * CELL, 1), "iter9": round(float((road & w7).sum()) * CELL, 1)}
# by object/material
byobj = []
for n in ROADS:
    o = objs[n]
    for mat in set(m for m in o["slots"] if m):
        mm = mask(objs, npz, n, {mat})
        a = float((mm & w7).sum()) * CELL
        if a > 0.5:
            byobj.append({"object": n, "material": mat, "m2": round(a, 1), "clusters": [(c["m2"], c["center"]) for c in ccl(mm & w7, 10)[:5]]})
out["road_water_by"] = byobj
print("water:", out["water"]["iter7_m2"], "->", out["water"]["iter9_m2"], "new", out["water"]["new_m2"], "lost", out["water"]["lost_m2"])
print("road∩water:", out["road_water"])
for b in byobj:
    print("  ", b["object"], b["material"], b["m2"], b["clusters"][:3])

# new geometry in 03 Streets (vs baseline) — slabs/columns
v0 = npz0[objs0["03 Streets and paths"]["key"] + "_v"].astype(float); t0 = npz0[objs0["03 Streets and paths"]["key"] + "_t"].astype(int)
v = npz[objs["03 Streets and paths"]["key"] + "_v"].astype(float); t = npz[objs["03 Streets and paths"]["key"] + "_t"].astype(int)
set0 = set(map(tuple, np.round(v0, 3).tolist()))
newv = np.array([i for i in range(v.shape[0]) if tuple(np.round(v[i], 3).tolist()) not in set0])
newset = set(newv.tolist())
newf = np.array([f for f in t if all(int(x) in newset for x in f)]) if len(newv) else np.empty((0, 3), int)
print("streets new verts", len(newv), "new faces", len(newf))
chg = {"objects": "03 Streets and paths", "verts_before": int(v0.shape[0]), "verts_after": int(v.shape[0]), "faces_before": int(t0.shape[0]), "faces_after": int(t.shape[0])}
if len(newf):
    sl = objs["03 Streets and paths"]["slots"]
    a, b, c = v[newf[:, 0]], v[newf[:, 1]], v[newf[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    tm = npz[objs["03 Streets and paths"]["key"] + "_tm"]
    mats = [sl[int(np.asarray(tm[i]).ravel()[0])] if int(np.asarray(tm[i]).ravel()[0]) < len(sl) else "?" for i in newf]
    chg["new_area_m2"] = round(float(area.sum()), 1)
    chg["mats"] = dict(Counter(mats))
    pts = v[np.unique(newf)]
    chg["zrange"] = [round(float(pts[:, 2].min()), 2), round(float(pts[:, 2].max()), 2)]
    # clusters of new faces by 12 m grid (xy)
    cells = {}
    for i in range(len(newf)):
        cx = (a[i, 0] + b[i, 0] + c[i, 0]) / 3; cy = (a[i, 1] + b[i, 1] + c[i, 1]) / 3
        k = (int(cx // 12), int(cy // 12))
        s = cells.setdefault(k, {"area": 0.0, "zmin": 9, "zmax": -9, "mats": Counter(), "n": 0})
        s["area"] += float(area[i]); s["zmin"] = min(s["zmin"], float(v[newf[i], 2].min())); s["zmax"] = max(s["zmax"], float(v[newf[i], 2].max()))
        s["mats"][mats[i]] += 1; s["n"] += 1
    cl = sorted([{"cell": [k[0] * 12, k[1] * 12], "area": round(s["area"], 1), "n": s["n"], "zrange": [round(s["zmin"], 2), round(s["zmax"], 2)], "mats": dict(s["mats"])}
                 for k, s in cells.items()], key=lambda c: -c["area"])[:14]
    chg["clusters"] = cl
    for c_ in cl[:8]:
        print("  new streets cluster", c_)
out["streets_new"] = chg

# road z over the slab areas
RZ = np.load(os.path.join(DATA, "road_ztop_iter6.npy"))
def zstat(x0, x1, y0, y1):
    ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
    sub = RZ[iy0:iy1, ix0:ix1]; sub = sub[sub > -100]
    if sub.size == 0: return None
    return {"min": round(float(sub.min()), 2), "max": round(float(sub.max()), 2), "median": round(float(np.median(sub)), 2), "n": int(sub.size)}
out["road_z_slabs"] = {"M02_slab": zstat(-177.8, -167.8, -236.0, -231.8), "M08_slab": zstat(-237.5, -229.4, -158.0, -145.8)}
print("road z over slabs:", out["road_z_slabs"])
json.dump(out, open(os.path.join(DATA, "iter9_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE iter9_checks.json")
