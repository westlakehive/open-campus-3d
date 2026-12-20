# -*- coding: utf-8 -*-
"""Quantitative misalignment metrics on a 0.25 m/px campus grid (blend coords x east, y north).
Outputs data/metrics_bridges.json, metrics_buildings.json, metrics_roads.json."""
import json
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (DATA, fit_affine, rasterize_xy, blend_to_lonlat,
                        bearing_deg, compass_zh, load_osm, osm_coords_to_blend,
                        convex_hull)

RES = 0.25
GX0, GX1 = -490.0, 530.0
GY0, GY1 = -470.0, 530.0
GW = int(round((GX1 - GX0) / RES))
GH = int(round((GY1 - GY0) / RES))
CELL = RES * RES

fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()

BRIDGES = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BUILDINGS = sorted([o["name"] for o in meta["objects"]
                    if any(c in COLL_B for c in o["collections"]) or o["name"] == "30 Stadium"])


def px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def gxy(ix, iy):
    return GX0 + ix * RES, GY1 - iy * RES


def raster_obj(name, mats=None):
    o = objs[name]
    v = npz[o["key"] + "_v"]
    t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]
        slots = o["slots"]
        t = t[np.array([slots[int(i)] in mats for i in tm], dtype=bool)]
    x, y = px(v[:, 0], v[:, 1])
    p = np.stack([x, y], axis=1)
    return rasterize_xy(p[t], GW, GH)


def crop_bbox(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1


def mask_centroid(mask, x0i, y0i):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    cx = GX0 + (xs.mean() + x0i) * RES
    cy = GY1 - (ys.mean() + y0i) * RES
    return float(cx), float(cy)


def mask_boundary_pts(mask):
    m = mask
    er = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            er &= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    ys, xs = np.nonzero(m & ~er)
    return xs, ys


def dist_to_mask(x, y, mask, maxr=100.0):
    ix, iy = px(x, y)
    ix, iy = int(round(float(ix))), int(round(float(iy)))
    rpx = int(maxr / RES)
    x0, x1 = max(0, ix - rpx), min(GW, ix + rpx + 1)
    y0, y1 = max(0, iy - rpx), min(GH, iy + rpx + 1)
    sub = mask[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    if len(xs) == 0:
        return None
    d = np.hypot((xs + x0 - ix) * RES, (ys + y0 - iy) * RES)
    return float(d.min())


def ccl(mask, min_px=8):
    m = mask.copy()
    H, W = m.shape
    out = []
    ys0, xs0 = np.nonzero(m)
    for sy, sx in zip(ys0.tolist(), xs0.tolist()):
        if not m[sy, sx]:
            continue
        stack = [(sy, sx)]
        m[sy, sx] = False
        n = 0
        sxs = sysx = 0
        minx = maxx = sx
        miny = maxy = sy
        while stack:
            cy, cx = stack.pop()
            n += 1
            sxs += cx
            sysx += cy
            minx = min(minx, cx); maxx = max(maxx, cx)
            miny = min(miny, cy); maxy = max(maxy, cy)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False
                    stack.append((ny, nx))
        if n >= min_px:
            out.append((n, sxs / n, sysx / n, (minx, miny, maxx, maxy)))
    out.sort(key=lambda t: -t[0])
    return out


def segments_from_features(features):
    segs = []
    for f in features:
        xy = f["_xy"]
        for i in range(len(xy) - 1):
            segs.append((xy[i][0], xy[i][1], xy[i + 1][0], xy[i + 1][1]))
    return np.array(segs) if segs else np.zeros((0, 4))


def dist_point_to_segments(x, y, segs):
    if len(segs) == 0:
        return None
    x1, y1, x2, y2 = segs[:, 0], segs[:, 1], segs[:, 2], segs[:, 3]
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    L2[L2 == 0] = 1e-9
    t = ((x - x1) * dx + (y - y1) * dy) / L2
    t = np.clip(t, 0, 1)
    qx, qy = x1 + t * dx, y1 + t * dy
    return float(np.hypot(x - qx, y - qy).min())


def sample_polyline(xy, step=0.5):
    out = []
    for i in range(len(xy) - 1):
        a, b = xy[i], xy[i + 1]
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        n = max(1, int(math.ceil(L / step)))
        for j in range(n):
            t = j / n
            out.append(a + (b - a) * t)
    out.append(xy[-1])
    return np.array(out)


for f in osm:
    try:
        f["_xy"] = osm_coords_to_blend(f["coords"], fit)
    except Exception:
        f["_xy"] = np.zeros((0, 2))


def osm_mask(kind):
    im = Image.new("1", (GW, GH), 0)
    d = ImageDraw.Draw(im)
    for f in osm:
        if f.get("kind") != kind:
            continue
        if kind == "water" and f.get("tags", {}).get("natural") != "water":
            # waterway=stream/canal are centerlines, not polygons; filling them would be wrong
            continue
        xy = f["_xy"]
        if len(xy) < 3:
            continue
        x, y = px(xy[:, 0], xy[:, 1])
        d.polygon(list(zip(x.tolist(), y.tolist())), fill=1)
    return np.array(im, dtype=bool)


t0 = time.time()
OSM_WATER = osm_mask("water")
OSM_BLDG = osm_mask("building")
print("osm masks", round(time.time() - t0, 1), flush=True)

BLEND_WATER = raster_obj("01 Water | design pool and revetments", mats={"water"})
BLEND_ROAD = np.zeros((GH, GW), dtype=bool)
for n in ROADS:
    BLEND_ROAD |= raster_obj(n)
BLEND_ROAD_ONLY = np.zeros((GH, GW), dtype=bool)
for n in ROADS[:2]:
    BLEND_ROAD_ONLY |= raster_obj(n)
BLEND_BLDG = np.zeros((GH, GW), dtype=bool)
for n in BUILDINGS:
    BLEND_BLDG |= raster_obj(n)
print("blend unions", round(time.time() - t0, 1), flush=True)

OSM_BLDS = []
for f in osm:
    if f.get("kind") != "building":
        continue
    xy = f["_xy"]
    if len(xy) < 3:
        continue
    bb = (xy[:, 0].min(), xy[:, 1].min(), xy[:, 0].max(), xy[:, 1].max())
    t = f["tags"]
    OSM_BLDS.append({"id": f["id"], "name": t.get("name") or t.get("ref") or "",
                     "tags": t, "xy": xy, "bb": bb})

import csv
ANCH = []
for row in csv.DictReader(open(r"G:\CodexOffload\Documents-Codex\2026-12-16\new-chat\work\paper-plane\tools\yungu_alignment.csv", encoding="utf-8")):
    ANCH.append((float(row["game_x"]), -float(row["game_z"]),
                 float(row["residual_east_m"]), -float(row["residual_south_m"])))


def field_at(x, y, radius=220.0):
    wsum = dxs = dys = 0.0
    for ax, ay, rx, ry in ANCH:
        d = max(1.0, math.hypot(x - ax, y - ay))
        if d > radius:
            continue
        w = 1.0 / (d * d)
        wsum += w
        dxs += w * rx
        dys += w * ry
    if wsum == 0:
        best = min(ANCH, key=lambda a: math.hypot(x - a[0], y - a[1]))
        return {"dx": best[2], "dy": best[3]}
    return {"dx": dxs / wsum, "dy": dys / wsum}


BRIDGE_TO_OSM = {
    1: [1467716347], 2: [1421667864, 1421667863], 3: [1089412877, 1421667866],
    4: [1467502031], 5: [1421667856], 6: [1421667859], 7: [1392543554],
    8: [1087634260], 9: [1087634259], 10: [1421667888], 11: [1467716366],
    12: [1467716332], 13: [1421667868], 14: [1467502016], 15: [1467716354],
    16: [1467502018], 17: [1467502014], 18: [1246212994], 19: [1421667857],
    20: [1467502021], 21: [1467502029], 22: [1421667869], 23: [1246212998, 1246213000],
    24: [1421667861],
}
OSM_BY_ID = {f["id"]: f for f in osm}
all_hw = [f for f in osm if f.get("kind") == "road"]
HW_SEGS = segments_from_features(all_hw)

print("bridge analysis", flush=True)
bridge_out = []


def min_area_axis(hull):
    best = None
    for deg in np.arange(0.0, 180.0, 0.5):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        u = hull[:, 0] * c + hull[:, 1] * s
        v = -hull[:, 0] * s + hull[:, 1] * c
        ar = (u.max() - u.min()) * (v.max() - v.min())
        if best is None or ar < best[0]:
            best = (ar, deg, c, s, u, v)
    ar, deg, c, s, u, v = best
    if (u.max() - u.min()) >= (v.max() - v.min()):
        axis = np.array([c, s])
        proj = u
    else:
        axis = np.array([-s, c])
        proj = v
    lo = np.where(proj <= proj.min() + 0.3)[0]
    hi = np.where(proj >= proj.max() - 0.3)[0]
    eA = hull[lo].mean(axis=0)
    eB = hull[hi].mean(axis=0)
    if eA[1] < eB[1]:
        eA, eB = eB, eA
    return eA, eB


for bn in BRIDGES:
    num = int(bn.split("|")[-1])
    m = raster_obj(bn)
    bb = crop_bbox(m)
    if bb is None:
        continue
    ix0, ix1, iy0, iy1 = bb
    sub = m[iy0:iy1, ix0:ix1]
    area = float(sub.sum()) * CELL
    bxs, bys = mask_boundary_pts(m)
    hx = GX0 + bxs * RES
    hy = GY1 - bys * RES
    pts = np.c_[hx, hy]
    if len(pts) > 4000:
        pts = pts[:: max(1, len(pts) // 4000)]
    hull = np.array(convex_hull(pts))
    eA, eB = min_area_axis(hull)
    length = float(np.hypot(*(eB - eA)))
    axis = (eB - eA) / max(1e-9, np.hypot(*(eB - eA)))
    bearing = bearing_deg(axis[0], axis[1])

    def inter_area(other):
        return float((sub & other[iy0:iy1, ix0:ix1]).sum()) * CELL
    a_osm_water = inter_area(OSM_WATER)
    a_bl_water = inter_area(BLEND_WATER)
    a_osm_bldg = inter_area(OSM_BLDG)
    a_bl_bldg = inter_area(BLEND_BLDG)
    a_road = inter_area(BLEND_ROAD)
    dA_road = dist_to_mask(eA[0], eA[1], BLEND_ROAD, maxr=80)
    dB_road = dist_to_mask(eB[0], eB[1], BLEND_ROAD, maxr=80)
    d_bridge_road = None
    step = max(1, len(pts) // 800)
    for q in pts[::step][:800]:
        dd = dist_to_mask(q[0], q[1], BLEND_ROAD, maxr=30)
        if dd is not None and (d_bridge_road is None or dd < d_bridge_road):
            d_bridge_road = dd
            if dd <= RES:
                break
    n = max(2, int(round(length / 0.25)) + 1)
    ts = np.linspace(0, 1, n)
    sp = eA[None, :] + ts[:, None] * (eB - eA)[None, :]
    sx, sy = px(sp[:, 0], sp[:, 1])
    sx = np.clip(np.round(sx).astype(int), 0, GW - 1)
    sy = np.clip(np.round(sy).astype(int), 0, GH - 1)
    w_osm = OSM_WATER[sy, sx]
    w_bl = BLEND_WATER[sy, sx]

    def runs(v, tvals):
        out = []
        start = None
        for k, val in enumerate(v):
            if val and start is None:
                start = k
            if not val and start is not None:
                out.append((float(tvals[start]), float(tvals[k - 1])))
                start = None
        if start is not None:
            out.append((float(tvals[start]), float(tvals[-1])))
        return out
    runs_osm = runs(w_osm, ts * length)
    runs_bl = runs(w_bl, ts * length)

    ids = BRIDGE_TO_OSM.get(num, [])
    osm_routes = []
    for oid in ids:
        f = OSM_BY_ID.get(oid)
        if f is None:
            continue
        xy = f["_xy"]
        osm_routes.append({"id": oid, "pts": np.round(xy, 2).tolist(),
                           "len": float(np.hypot(*np.diff(xy, axis=0).T).sum()),
                           "bridge": f["tags"].get("bridge"), "highway": f["tags"].get("highway")})
    cov = lat_med = lat_max = None
    if osm_routes:
        allpts = []
        for oid in ids:
            f = OSM_BY_ID.get(oid)
            if f is not None and len(f["_xy"]) >= 2:
                allpts.append(sample_polyline(f["_xy"], 0.5))
        allpts = np.concatenate(allpts)
        qx, qy = px(allpts[:, 0], allpts[:, 1])
        qx = np.clip(np.round(qx).astype(int), 0, GW - 1)
        qy = np.clip(np.round(qy).astype(int), 0, GH - 1)
        inside = m[qy, qx]
        cov = float(inside.mean())
        outs = allpts[~inside]
        if len(outs) > 0:
            ds = []
            stepk = max(1, len(outs) // 60)
            for q in outs[::stepk]:
                dd = dist_to_mask(q[0], q[1], m, maxr=40)
                if dd is not None:
                    ds.append(dd)
            if ds:
                lat_med = float(np.median(ds)); lat_max = float(np.max(ds))
    route_bearing = angle_diff = None
    route_pts = None
    lat_stats = None
    route_water_runs_osm = None
    if ids:
        # order the polyline fragments greedily so consecutive fragments share an endpoint
        frags = []
        for oid in ids:
            f = OSM_BY_ID.get(oid)
            if f is not None and len(f["_xy"]) >= 2:
                frags.append(f["_xy"])
        chain = []
        if frags:
            chain.append(frags[0])
            rest = frags[1:]
            while rest:
                end = chain[-1][-1]
                bestk, bestrev, bestd = None, False, 1e9
                for k, fr in enumerate(rest):
                    d0 = np.hypot(*(fr[0] - end)); d1 = np.hypot(*(fr[-1] - end))
                    if d0 < bestd:
                        bestd, bestk, bestrev = d0, k, False
                    if d1 < bestd:
                        bestd, bestk, bestrev = d1, k, True
                fr = rest.pop(bestk)
                if bestrev:
                    fr = fr[::-1]
                chain.append(fr)
            route_xy = np.vstack(chain)
            route_pts = sample_polyline(route_xy, 0.5)
            p0, p1 = route_xy[0], route_xy[-1]
            route_bearing = bearing_deg(p1[0] - p0[0], p1[1] - p0[1])
            d = abs((bearing - route_bearing + 180) % 360 - 180)
            angle_diff = 180 - d if d > 90 else d
            # lateral extents of the blend bridge relative to the OSM route
            los, his = [], []
            for k in range(2, len(route_pts) - 2, max(1, len(route_pts) // 60)):
                p = route_pts[k]
                t = route_pts[k + 2] - route_pts[k - 2]
                L = np.hypot(*t)
                if L < 1e-6:
                    continue
                t = t / L
                nrm = np.array([t[1], -t[0]])
                offs = np.arange(-25.0, 25.001, 0.25)
                qx, qy = px(p[0] + offs * nrm[0], p[1] + offs * nrm[1])
                qx = np.clip(np.round(qx).astype(int), 0, GW - 1)
                qy = np.clip(np.round(qy).astype(int), 0, GH - 1)
                hits = np.nonzero(m[qy, qx])[0]
                if len(hits):
                    los.append(offs[hits[0]]); his.append(offs[hits[-1]])
            if los:
                lat_stats = {"lo_median": round(float(np.median(los)), 2),
                             "hi_median": round(float(np.median(his)), 2),
                             "center_offset_median": round(float(np.median([(a + b) / 2 for a, b in zip(los, his)])), 2),
                             "width_median": round(float(np.median([b - a for a, b in zip(los, his)])), 2)}
            # water runs along the OSM route
            qx, qy = px(route_pts[:, 0], route_pts[:, 1])
            qx = np.clip(np.round(qx).astype(int), 0, GW - 1)
            qy = np.clip(np.round(qy).astype(int), 0, GH - 1)
            rw = OSM_WATER[qy, qx]
            rr = np.arange(len(route_pts)) * 0.5
            route_water_runs_osm = [[round(float(a), 1), round(float(b), 1)] for a, b in runs(rw, rr)]
    center = mask_centroid(sub, ix0, iy0)
    fl = field_at(*center)
    ll = blend_to_lonlat(center[0], center[1], fit)
    bridge_out.append({
        "id": num, "name": bn, "center": [round(center[0], 2), round(center[1], 2)],
        "lon_lat": [round(float(ll[0]), 6), round(float(ll[1]), 6)],
        "bbox": [round(float(GX0 + ix0 * RES), 1), round(float(GY1 - iy1 * RES), 1),
                 round(float(GX0 + ix1 * RES), 1), round(float(GY1 - iy0 * RES), 1)],
        "area_m2": round(area, 1), "axis_len_m": round(length, 2),
        "endA": [round(float(eA[0]), 2), round(float(eA[1]), 2)],
        "endB": [round(float(eB[0]), 2), round(float(eB[1]), 2)],
        "bearing": round(bearing, 1),
        "osm_water_m2": round(a_osm_water, 1), "osm_water_frac": round(a_osm_water / area, 3),
        "blend_water_m2": round(a_bl_water, 1), "blend_water_frac": round(a_bl_water / area, 3),
        "osm_bldg_overlap_m2": round(a_osm_bldg, 1), "blend_bldg_overlap_m2": round(a_bl_bldg, 1),
        "blend_road_overlap_m2": round(a_road, 1),
        "endA_road_dist_m": None if dA_road is None else round(dA_road, 2),
        "endB_road_dist_m": None if dB_road is None else round(dB_road, 2),
        "bridge_to_road_min_dist_m": None if d_bridge_road is None else round(d_bridge_road, 2),
        "axis_water_runs_osm_m": [[round(a, 1), round(b, 1)] for a, b in runs_osm],
        "axis_water_runs_blend_m": [[round(a, 1), round(b, 1)] for a, b in runs_bl],
        "axis_water_frac_osm": round(float(w_osm.mean()), 3),
        "axis_water_frac_blend": round(float(w_bl.mean()), 3),
        "osm_routes": osm_routes,
        "osm_route_inside_frac": None if cov is None else round(cov, 3),
        "osm_route_lat_median_m": None if lat_med is None else round(lat_med, 2),
        "osm_route_lat_max_m": None if lat_max is None else round(lat_max, 2),
        "route_bearing": None if route_bearing is None else round(route_bearing, 1),
        "angle_diff_deg": None if angle_diff is None else round(angle_diff, 1),
        "route_lateral": lat_stats,
        "route_water_runs_osm": route_water_runs_osm,
        "field": {"dx": round(fl["dx"], 2), "dy": round(fl["dy"], 2)},
    })
    print(num, "len", round(length, 1), "area", round(area, 0),
          "osmW%.2f" % (a_osm_water / area), "blW%.2f" % (a_bl_water / area),
          "routeCov", None if cov is None else round(cov, 2), "latMed", lat_med,
          "ends", bridge_out[-1]["endA_road_dist_m"], bridge_out[-1]["endB_road_dist_m"],
          "angDiff", angle_diff, flush=True)

json.dump(bridge_out, open(os.path.join(DATA, "metrics_bridges.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("WROTE bridges", flush=True)
