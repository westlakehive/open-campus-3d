# -*- coding: utf-8 -*-
"""Road / plaza checks: overlap with water and buildings, alignment vs OSM highway lines."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (DATA, fit_affine, rasterize_xy, load_osm, osm_coords_to_blend)

RES = 0.25
GX0, GX1 = -490.0, 530.0
GY0, GY1 = -470.0, 530.0
GW = int(round((GX1 - GX0) / RES)); GH = int(round((GY1 - GY0) / RES)); CELL = RES * RES
fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)

ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BUILDINGS = sorted([o["name"] for o in meta["objects"]
                    if any(c in COLL_B for c in o["collections"]) or o["name"] == "30 Stadium"])


def to_px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def raster_obj(name, mats=None):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]; slots = o["slots"]
        t = t[np.array([slots[int(i)] in mats for i in tm], dtype=bool)]
    x, y = to_px(v[:, 0], v[:, 1])
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


def osm_poly_mask(kind):
    im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
    for f in osm:
        if f.get("kind") != kind: continue
        if kind == "water" and f.get("tags", {}).get("natural") != "water":
            continue
        xy = f["_xy"]
        if len(xy) < 3: continue
        x, y = to_px(xy[:, 0], xy[:, 1])
        d.polygon(list(zip(x.tolist(), y.tolist())), fill=1)
    return np.array(im, dtype=bool)


OSM_WATER = osm_poly_mask("water")
OSM_BLDG = osm_poly_mask("building")
BLEND_WATER = raster_obj("01 Water | design pool and revetments", mats={"water"})
BLEND_BLDG = np.zeros((GH, GW), dtype=bool)
for n in BUILDINGS:
    BLEND_BLDG |= raster_obj(n)
BLEND_ROAD = np.zeros((GH, GW), dtype=bool)
for n in ROADS:
    BLEND_ROAD |= raster_obj(n)


def ccl(mask, min_px=16, ox=0, oy=0):
    m = mask.copy(); H, W = m.shape; out = []
    ys0, xs0 = np.nonzero(m)
    for sy, sx in zip(ys0.tolist(), xs0.tolist()):
        if not m[sy, sx]: continue
        stack = [(sy, sx)]; m[sy, sx] = False
        n = 0; sxs = sysx = 0; minx = maxx = sx; miny = maxy = sy
        while stack:
            cy, cx = stack.pop(); n += 1; sxs += cx; sysx += cy
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False; stack.append((ny, nx))
        if n >= min_px:
            cx = GX0 + (sxs / n + ox) * RES; cy = GY1 - (sysx / n + oy) * RES
            out.append({"area_m2": round(n * CELL, 1), "center": [round(cx, 1), round(cy, 1)],
                        "bbox": [round(GX0 + (minx + ox) * RES, 1), round(GY1 - (maxy + oy) * RES, 1),
                                 round(GX0 + (maxx + ox) * RES, 1), round(GY1 - (miny + oy) * RES, 1)]})
    out.sort(key=lambda t: -t["area_m2"])
    return out


out = {"objects": {}, "osm_highway_vs_blend": {}}
for name in ROADS:
    m = raster_obj(name)
    area = float(m.sum()) * CELL
    mats = objs[name]["slots"]
    rec = {"area_m2": round(area, 1), "materials": mats,
           "water_osm_m2": round(float((m & OSM_WATER).sum()) * CELL, 1),
           "water_blend_m2": round(float((m & BLEND_WATER).sum()) * CELL, 1),
           "bldg_osm_m2": round(float((m & OSM_BLDG).sum()) * CELL, 1),
           "bldg_blend_m2": round(float((m & BLEND_BLDG).sum()) * CELL, 1),
           "mat_stats": {}, "clusters_water": [], "clusters_bldg": []}
    for mat in mats:
        if mat is None:
            continue
        mm = raster_obj(name, mats={mat})
        a = float(mm.sum()) * CELL
        if a <= 0:
            continue
        rec["mat_stats"][mat] = {
            "area_m2": round(a, 1),
            "water_osm_m2": round(float((mm & OSM_WATER).sum()) * CELL, 1),
            "water_blend_m2": round(float((mm & BLEND_WATER).sum()) * CELL, 1),
            "bldg_osm_m2": round(float((mm & OSM_BLDG).sum()) * CELL, 1),
            "bldg_blend_m2": round(float((mm & BLEND_BLDG).sum()) * CELL, 1),
        }
    # clusters only for walkable surface materials
    walk = {"asphalt", "paving", "red", "slate", "stone"}
    wm = raster_obj(name, mats=walk) if any(x in walk for x in mats) else m
    # crop to bbox to speed up clustering
    ws = np.argwhere(wm & OSM_WATER)
    if len(ws):
        iy0, iy1 = ws[:, 0].min(), ws[:, 0].max() + 1
        ix0, ix1 = ws[:, 1].min(), ws[:, 1].max() + 1
        sub = (wm & OSM_WATER)[iy0:iy1, ix0:ix1]
        cl = ccl(sub, 16, ix0, iy0)
        for c in cl:
            # c centers are in global coords already (ccl used GX0/GY1)
            pass
        rec["clusters_water"] = cl[:25]
    ws = np.argwhere(wm & OSM_BLDG)
    if len(ws):
        iy0, iy1 = ws[:, 0].min(), ws[:, 0].max() + 1
        ix0, ix1 = ws[:, 1].min(), ws[:, 1].max() + 1
        sub = (wm & OSM_BLDG)[iy0:iy1, ix0:ix1]
        rec["clusters_bldg"] = ccl(sub, 16, ix0, iy0)[:25]
    out["objects"][name] = rec
    print(name, "area", rec["area_m2"], "waterOSM", rec["water_osm_m2"], "waterBlend", rec["water_blend_m2"],
          "bldgOSM", rec["bldg_osm_m2"], "bldgBlend", rec["bldg_blend_m2"], flush=True)
    for mat, s in rec["mat_stats"].items():
        print("   ", mat, s, flush=True)
    print("   water clusters:", [(c["area_m2"], c["center"]) for c in rec["clusters_water"][:8]], flush=True)
    print("   bldg clusters:", [(c["area_m2"], c["center"]) for c in rec["clusters_bldg"][:8]], flush=True)

# OSM highway vs blend road coverage
def sample_polyline(xy, step=2.0):
    out = []
    for i in range(len(xy) - 1):
        a, b = xy[i], xy[i + 1]
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        n = max(1, int(math.ceil(L / step)))
        for j in range(n):
            out.append(a + (b - a) * (j / n))
    out.append(xy[-1])
    return np.array(out)


def dist_to_mask(x, y, mask, maxr=60.0):
    ix, iy = to_px(x, y)
    ix, iy = int(round(float(ix))), int(round(float(iy)))
    rpx = int(maxr / RES)
    x0, x1 = max(0, ix - rpx), min(GW, ix + rpx + 1)
    y0, y1 = max(0, iy - rpx), min(GH, iy + rpx + 1)
    sub = mask[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    if len(xs) == 0:
        return None
    return float(np.hypot((xs + x0 - ix) * RES, (ys + y0 - iy) * RES).min())


# use only highway types that exist inside the campus extent
pts_all = []
by_type = {}
for f in osm:
    if f.get("kind") != "road":
        continue
    t = f["tags"]
    hw = t.get("highway", "")
    xy = f["_xy"]
    if len(xy) < 2:
        continue
    if xy[:, 0].max() < -480 or xy[:, 0].min() > 520 or xy[:, 1].max() < -460 or xy[:, 1].min() > 520:
        continue
    if hw in ("motorway", "motorway_link", "trunk", "trunk_link"):
        continue
    p = sample_polyline(xy, 2.0)
    pts_all.append(p)
    by_type.setdefault(hw, []).append(p)
pts_all = np.concatenate(pts_all)
print("OSM highway sample points:", len(pts_all))
ds = []
for q in pts_all:
    d = dist_to_mask(q[0], q[1], BLEND_ROAD, maxr=60)
    ds.append(999.0 if d is None else d)
ds = np.array(ds)
out["osm_highway_vs_blend"] = {
    "n_samples": int(len(ds)),
    "within_1m": round(float((ds <= 1.0).mean()), 3),
    "within_3m": round(float((ds <= 3.0).mean()), 3),
    "within_5m": round(float((ds <= 5.0).mean()), 3),
    "within_10m": round(float((ds <= 10.0).mean()), 3),
    "median_m": round(float(np.median(ds)), 2),
    "p90_m": round(float(np.percentile(ds, 90)), 2),
    "p99_m": round(float(np.percentile(ds, 99)), 2),
    "over_10m": round(float((ds > 10.0).mean()), 3),
    "over_20m": round(float((ds > 20.0).mean()), 3),
}
# cluster OSM points far from blend roads (on a 20 m grid)
far = pts_all[ds > 15.0]
cells = {}
for q in far:
    key = (int(q[0] // 30) * 30, int(q[1] // 30) * 30)
    cells.setdefault(key, []).append(q)
cl = []
for (ox, oy), qs in cells.items():
    qs = np.array(qs)
    cl.append({"cell_30m": [ox, oy], "n": len(qs),
               "center": [round(float(qs[:, 0].mean()), 1), round(float(qs[:, 1].mean()), 1)]})
cl.sort(key=lambda c: -c["n"])
out["osm_highway_vs_blend"]["far_cells"] = cl[:40]

json.dump(out, open(os.path.join(DATA, "metrics_roads.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE roads; summary", out["osm_highway_vs_blend"]["within_10m"], out["osm_highway_vs_blend"]["median_m"])
print("far cells:", cl[:15])
