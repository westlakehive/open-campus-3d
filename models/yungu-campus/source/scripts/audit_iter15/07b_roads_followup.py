# -*- coding: utf-8 -*-
"""Follow-up checks: asphalt vs buildings clusters, OSM highway gaps inside campus."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, fit_affine, rasterize_xy, load_osm, osm_coords_to_blend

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
        if kind == "water" and f.get("tags", {}).get("natural") != "water": continue
        xy = f["_xy"]
        if len(xy) < 3: continue
        x, y = to_px(xy[:, 0], xy[:, 1])
        d.polygon(list(zip(x.tolist(), y.tolist())), fill=1)
    return np.array(im, dtype=bool)


def ccl(mask, min_px=16, ox=0, oy=0):
    m = mask.copy(); H, W = m.shape; out = []
    ys0, xs0 = np.nonzero(m)
    for sy, sx in zip(ys0.tolist(), xs0.tolist()):
        if not m[sy, sx]: continue
        stack = [(sy, sx)]; m[sy, sx] = False
        n = 0; sxs = sysx = 0; minx = maxx = sx; miny = maxy = sy
        while stack:
            cy, cx = stack.pop(); n += 1; sxs += cx; sysx += cy
            minx = min(minx, cx); maxx = max(maxx, cx); miny = min(miny, cy); maxy = max(maxy, cy)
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


COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BLEND_BLDG = np.zeros((GH, GW), dtype=bool)
for o in meta["objects"]:
    if any(c in COLL_B for c in o["collections"]) or o["name"] == "30 Stadium":
        BLEND_BLDG |= raster_obj(o["name"])
OSM_BLDG = osm_poly_mask("building")
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
BLEND_ROAD = np.zeros((GH, GW), dtype=bool)
for n in ROADS:
    BLEND_ROAD |= raster_obj(n)

out = {}
for objn in ROADS:
    for mat in ("asphalt", "red", "slate"):
        if mat not in objs[objn]["slots"]:
            continue
        mm = raster_obj(objn, {mat})
        for tgt, tname in ((BLEND_BLDG, "blend_bldg"), (OSM_BLDG, "osm_bldg")):
            inter = mm & tgt
            ys, xs = np.nonzero(inter)
            if len(xs) == 0:
                continue
            iy0, iy1, ix0, ix1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            cl = ccl(inter[iy0:iy1, ix0:ix1], 20, ix0, iy0)
            out["%s|%s|%s" % (objn, mat, tname)] = cl[:20]
            print(objn, mat, tname, "total", round(len(xs) * CELL, 1), "clusters", [(c["area_m2"], c["center"]) for c in cl[:6]])


def sample_polyline(xy, step=2.0):
    o = []
    for i in range(len(xy) - 1):
        a, b = xy[i], xy[i + 1]
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        n = max(1, int(math.ceil(L / step)))
        for j in range(n):
            o.append(a + (b - a) * (j / n))
    o.append(xy[-1])
    return np.array(o)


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


pts = []
meta_pts = []
for f in osm:
    if f.get("kind") != "road": continue
    t = f["tags"]; hw = t.get("highway", "")
    xy = f["_xy"]
    if len(xy) < 2: continue
    if hw in ("motorway", "motorway_link", "trunk", "trunk_link"): continue
    p = sample_polyline(xy, 2.0)
    for q in p:
        if -460 <= q[0] <= 500 and -460 <= q[1] <= 500:
            meta_pts.append((q, f["id"], hw, t.get("name") or ""))
pts = np.array([m[0] for m in meta_pts])
ds = []
for q in pts:
    d = dist_to_mask(q[0], q[1], BLEND_ROAD, 60)
    ds.append(999.0 if d is None else d)
ds = np.array(ds)
far = [(meta_pts[i], ds[i]) for i in np.argsort(-ds)[:2000]]
cells = {}
for (q, oid, hw, nm), d in far:
    if d <= 12:
        continue
    key = (int(q[0] // 40) * 40, int(q[1] // 40) * 40)
    cells.setdefault(key, []).append((q, oid, hw, nm, d))
cl = []
for k, v in cells.items():
    qs = np.array([x[0] for x in v])
    cl.append({"cell_40m": list(k), "n": len(v), "center": [round(float(qs[:, 0].mean()), 1), round(float(qs[:, 1].mean()), 1)],
               "ids": sorted(set(int(x[1]) for x in v))[:8], "hw": sorted(set(x[2] for x in v)),
               "median_d": round(float(np.median([x[4] for x in v])), 1)})
cl.sort(key=lambda c: -c["n"])
out["osm_far_cells_in_campus"] = cl[:30]
print("campus OSM highway points", len(ds), "within10m", round(float((ds <= 10).mean()), 3), "median", round(float(np.median(ds)), 2))
for c in cl[:15]:
    print(c)
json.dump(out, open(os.path.join(DATA, "metrics_roads_followup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
