# -*- coding: utf-8 -*-
"""Metrics for one exported blend state (npz+meta dir).
usage: fix_metrics.py <workdir> <out.json> [bridge_numbers_comma] [buildings_objects_sep_by_bar]
"""
import csv, json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw

AUDIT = r"G:\workplace\westlake\yungu_blend_project\audit"
sys.path.insert(0, os.path.join(AUDIT, "scripts"))
from geo_common import (fit_affine, rasterize_xy, blend_to_lonlat, bearing_deg, compass_zh,
                        load_osm, osm_coords_to_blend, convex_hull, BASE, Raster)

RES = 0.25
GX0, GX1 = -490.0, 530.0
GY0, GY1 = -470.0, 530.0
GW = int(round((GX1 - GX0) / RES)); GH = int(round((GY1 - GY0) / RES)); CELL = RES * RES
fit = fit_affine(save=False)
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)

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
COLL_B = ("04 学术区", "05 入口与公共建筑", "06 生活区")


def px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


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


class State:
    def __init__(self, workdir):
        self.meta = json.load(open(os.path.join(workdir, "blend_meta.json"), encoding="utf-8"))
        self.npz = np.load(os.path.join(workdir, "blend_meshes.npz"))
        self.objs = {o["name"]: o for o in self.meta["objects"]}
        self._water = None; self._blwater = None; self._road = None; self._bldg = None

    def obj(self, name):
        o = self.objs[name]
        return (o, self.npz[o["key"] + "_v"].astype(np.float64),
                self.npz[o["key"] + "_t"], self.npz[o["key"] + "_tm"])

    def mask(self, name, mats=None):
        o, v, t, tm = self.obj(name)
        if mats is not None:
            keep = np.array([o["slots"][int(i)] in mats for i in tm], dtype=bool)
            t = t[keep]
        x, y = px(v[:, 0], v[:, 1])
        return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)

    def osm_mask(self, kind):
        im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
        for f in osm:
            if f.get("kind") != kind: continue
            if kind == "water" and f.get("tags", {}).get("natural") != "water": continue
            xy = f["_xy"]
            if len(xy) < 3: continue
            x, y = px(xy[:, 0], xy[:, 1])
            d.polygon(list(zip(x.tolist(), y.tolist())), fill=1)
        return np.array(im, dtype=bool)

    @property
    def osm_water(self):
        if self._water is None: self._water = self.osm_mask("water")
        return self._water

    @property
    def blend_water(self):
        if self._blwater is None:
            self._blwater = self.mask("01 Water | design pool and revetments", mats={"water"})
        return self._blwater

    @property
    def blend_road(self):
        if self._road is None:
            m = np.zeros((GH, GW), bool)
            for n, o in self.objs.items():
                if "02 道路与广场" in o["collections"]:
                    m |= self.mask(n)
            self._road = m
        return self._road

    @property
    def streets(self):
        return self.mask("03 Streets and paths")

    @property
    def blend_bldg(self):
        if self._bldg is None:
            m = np.zeros((GH, GW), bool)
            for n, o in self.objs.items():
                if any(c in COLL_B for c in o["collections"]) or n == "30 Stadium":
                    m |= self.mask(n)
            self._bldg = m
        return self._bldg


def ccl_labels(mask, min_px=8):
    m = mask.copy(); H, W = m.shape
    labels = np.zeros((H, W), np.int32)
    comps = []
    lab = 0
    ys0, xs0 = np.nonzero(m)
    for sy, sx in zip(ys0.tolist(), xs0.tolist()):
        if not m[sy, sx]: continue
        lab += 1
        stack = [(sy, sx)]; m[sy, sx] = False
        pix = []
        while stack:
            cy, cx = stack.pop(); pix.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False; stack.append((ny, nx))
        if len(pix) >= min_px:
            ys = np.array([p[0] for p in pix]); xs = np.array([p[1] for p in pix])
            labels[ys, xs] = lab
            comps.append({"label": lab, "n": len(pix), "cx": float(xs.mean()), "cy": float(ys.mean()),
                          "bbox": (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)})
    comps.sort(key=lambda c: -c["n"])
    return labels, comps


def dist_to_mask(mask, x, y, maxr=80.0):
    ix, iy = px(x, y)
    ix, iy = int(round(float(ix))), int(round(float(iy)))
    rpx = int(maxr / RES)
    x0, x1 = max(0, ix - rpx), min(GW, ix + rpx + 1)
    y0, y1 = max(0, iy - rpx), min(GH, iy + rpx + 1)
    if x1 <= x0 or y1 <= y0: return None
    sub = mask[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    if len(xs) == 0: return None
    return float(np.hypot((xs + x0 - ix) * RES, (ys + y0 - iy) * RES).min())


def min_area_axis(hull):
    best = None
    for deg in np.arange(0.0, 180.0, 0.5):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        u = hull[:, 0] * c + hull[:, 1] * s
        v = -hull[:, 0] * s + hull[:, 1] * c
        ar = (u.max() - u.min()) * (v.max() - v.min())
        if best is None or ar < best[0]: best = (ar, deg, c, s, u, v)
    ar, deg, c, s, u, v = best
    if (u.max() - u.min()) >= (v.max() - v.min()): axis = np.array([c, s]); proj = u
    else: axis = np.array([-s, c]); proj = v
    lo = np.where(proj <= proj.min() + 0.3)[0]; hi = np.where(proj >= proj.max() - 0.3)[0]
    eA = hull[lo].mean(axis=0); eB = hull[hi].mean(axis=0)
    if eA[1] < eB[1]: eA, eB = eB, eA
    return eA, eB


def bridge_metrics(st, num):
    name = "04 Bridges | %02d" % num
    m = st.mask(name)
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return None
    ix0, ix1, iy0, iy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sub = m[iy0:iy1, ix0:ix1]
    area = float(sub.sum()) * CELL
    er = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0: continue
            er &= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    bys, bxs = np.nonzero(m & ~er)
    pts = np.c_[GX0 + bxs * RES, GY1 - bys * RES]
    if len(pts) > 4000: pts = pts[:: max(1, len(pts) // 4000)]
    hull = np.array(convex_hull(pts))
    eA, eB = min_area_axis(hull)
    length = float(np.hypot(*(eB - eA)))
    axis = (eB - eA) / max(1e-9, np.hypot(*(eB - eA)))
    bearing = bearing_deg(axis[0], axis[1])
    ow = int((sub & st.osm_water[iy0:iy1, ix0:ix1]).sum()) * CELL
    bw = int((sub & st.blend_water[iy0:iy1, ix0:ix1]).sum()) * CELL
    ob = int((sub & st.osm_mask("building")[iy0:iy1, ix0:ix1]).sum()) * CELL
    bb = int((sub & st.blend_bldg[iy0:iy1, ix0:ix1]).sum()) * CELL
    br = int((sub & st.blend_road[iy0:iy1, ix0:ix1]).sum()) * CELL
    dA = dist_to_mask(st.blend_road, eA[0], eA[1])
    dB = dist_to_mask(st.blend_road, eB[0], eB[1])
    ids = BRIDGE_TO_OSM.get(num, [])
    cov = lat_med = lat_max = angle_diff = route_bearing = None
    allpts = []
    for oid in ids:
        f = OSM_BY_ID.get(oid)
        if f is not None and len(f["_xy"]) >= 2:
            allpts.append(sample_polyline(f["_xy"], 0.5))
    if allpts:
        ap = np.concatenate(allpts)
        qx, qy = px(ap[:, 0], ap[:, 1])
        qx = np.clip(np.round(qx).astype(int), 0, GW - 1); qy = np.clip(np.round(qy).astype(int), 0, GH - 1)
        inside = m[qy, qx]
        cov = float(inside.mean())
        outs = ap[~inside]
        if len(outs) > 0:
            ds = []
            for q in outs[::max(1, len(outs) // 60)]:
                dd = dist_to_mask(m, q[0], q[1], maxr=40)
                if dd is not None: ds.append(dd)
            if ds: lat_med = float(np.median(ds)); lat_max = float(np.max(ds))
        route_xy = allpts[0]
        p0, p1 = route_xy[0], route_xy[-1]
        route_bearing = bearing_deg(p1[0] - p0[0], p1[1] - p0[1])
        d = abs((bearing - route_bearing + 180) % 360 - 180)
        angle_diff = 180 - d if d > 90 else d
    cx = GX0 + xs.mean() * RES; cy = GY1 - ys.mean() * RES
    return {
        "id": num, "name": name,
        "center": [round(float(cx), 2), round(float(cy), 2)],
        "bbox": [round(GX0 + ix0 * RES, 2), round(GY1 - iy1 * RES, 2),
                 round(GX0 + ix1 * RES, 2), round(GY1 - iy0 * RES, 2)],
        "area_m2": round(area, 1), "axis_len_m": round(length, 2), "bearing": round(bearing, 1),
        "endA": [round(float(eA[0]), 2), round(float(eA[1]), 2)],
        "endB": [round(float(eB[0]), 2), round(float(eB[1]), 2)],
        "osm_route_inside_frac": None if cov is None else round(cov, 3),
        "osm_route_lat_median_m": None if lat_med is None else round(lat_med, 2),
        "osm_route_lat_max_m": None if lat_max is None else round(lat_max, 2),
        "route_bearing": None if route_bearing is None else round(route_bearing, 1),
        "angle_diff_deg": None if angle_diff is None else round(angle_diff, 1),
        "osm_water_frac": round(ow / area, 3), "blend_water_frac": round(bw / area, 3),
        "osm_bldg_overlap_m2": round(ob, 1), "blend_bldg_overlap_m2": round(bb, 1),
        "blend_road_overlap_m2": round(br, 1),
        "endA_road_dist_m": None if dA is None else round(dA, 2),
        "endB_road_dist_m": None if dB is None else round(dB, 2),
    }


def road_water_clusters(st, min_px=30):
    inter = st.streets & st.osm_water
    _, comps = ccl_labels(inter, min_px=min_px)
    out = []
    for c in comps[:20]:
        x0, y0, x1, y1 = c["bbox"]
        out.append({"area_m2": round(c["n"] * CELL, 1),
                    "center": [round(GX0 + c["cx"] * RES, 1), round(GY1 - c["cy"] * RES, 1)],
                    "bbox": [round(GX0 + x0 * RES, 1), round(GY1 - (y1 + 1) * RES, 1),
                             round(GX0 + (x1 + 1) * RES, 1), round(GY1 - y0 * RES, 1)]})
    return {"total_m2": round(float(inter.sum()) * CELL, 1), "clusters": out}


def building_islands(st, name, min_px=40):
    m = st.mask(name)
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return []
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sub = m[by0:by1, bx0:bx1]
    labels, comps = ccl_labels(sub, min_px=min_px)
    osm_b = []
    for f in osm:
        if f.get("kind") != "building": continue
        xy = f["_xy"]
        if len(xy) < 3: continue
        osm_b.append((f, xy, (xy[:, 0].min(), xy[:, 1].min(), xy[:, 0].max(), xy[:, 1].max())))
    out = []
    for ci, c in enumerate(comps):
        area = c["n"] * CELL
        if area < 30: continue
        lx0, ly0, lx1, ly1 = c["bbox"]
        gx0, gy0, gx1, gy1 = bx0 + lx0, by0 + ly0, bx0 + lx1, by0 + ly1
        ictr = (GX0 + (bx0 + c["cx"]) * RES, GY1 - (by0 + c["cy"]) * RES)
        ibb = (GX0 + gx0 * RES, GY1 - gy1 * RES, GX0 + gx1 * RES, GY1 - gy0 * RES)
        cands = [(f, xy, bb) for f, xy, bb in osm_b
                 if not (bb[2] < ibb[0] - 30 or bb[0] > ibb[2] + 30 or bb[3] < ibb[1] - 30 or bb[1] > ibb[3] + 30)]
        if not cands:
            out.append({"idx": ci, "area_m2": round(area, 1), "center": [round(ictr[0], 2), round(ictr[1], 2)],
                        "bbox": [round(v, 2) for v in ibb], "union_iou": None, "area_ratio": None,
                        "offset_dx": None, "offset_dy": None, "osm_union": None, "osmb_ids": []})
            continue
        ex0 = min([ibb[0]] + [b[0] for _, _, b in cands]) - 6
        ey0 = min([ibb[1]] + [b[1] for _, _, b in cands]) - 6
        ex1 = max([ibb[2]] + [b[2] for _, _, b in cands]) + 6
        ey1 = max([ibb[3]] + [b[3] for _, _, b in cands]) + 6
        ix0 = max(0, int(math.floor((ex0 - GX0) / RES))); ix1 = min(GW, int(math.ceil((ex1 - GX0) / RES)))
        iy0 = max(0, int(math.floor((GY1 - ey1) / RES))); iy1 = min(GH, int(math.ceil((GY1 - ey0) / RES)))
        w, h = ix1 - ix0, iy1 - iy0
        isl = np.zeros((h, w), bool)
        sl = labels[ly0:ly1, lx0:lx1] == c["label"]
        isl[gy0 - iy0:gy1 - iy0, gx0 - ix0:gx1 - ix0] = sl
        def poly_mask(xy):
            im = Image.new("1", (w, h), 0); d = ImageDraw.Draw(im)
            X, Y = px(xy[:, 0], xy[:, 1])
            d.polygon(list(zip((X - ix0).tolist(), (Y - iy0).tolist())), fill=1)
            return np.array(im, dtype=bool)
        ov = []; best = None
        for f, xy, bb in cands:
            pm = poly_mask(xy)
            inter = int((isl & pm).sum()); uni = int((isl | pm).sum())
            iou = inter / uni if uni else 0.0
            ca = int(pm.sum()) * CELL
            if inter * CELL > 0.5 and (inter * CELL > 0.5 * ca or inter * CELL > 0.5 * area):
                ov.append((f, xy, bb))
            if inter * CELL > 0.5 and (best is None or iou > best[0]):
                best = (iou, f, xy)
        if best is not None and not any(f["id"] == best[1]["id"] for f, _, _ in ov):
            ov.append((best[1], best[2], None))
        if ov:
            um = np.zeros((h, w), bool)
            for f, xy, bb in ov: um |= poly_mask(xy)
            iou = int((isl & um).sum()) / max(1, int((isl | um).sum()))
            ua = int(um.sum()) * CELL
            uy, ux = np.nonzero(um)
            uc = (GX0 + (ux.mean() + ix0) * RES, GY1 - (uy.mean() + iy0) * RES)
            out.append({"idx": ci, "area_m2": round(area, 1), "center": [round(ictr[0], 2), round(ictr[1], 2)],
                        "bbox": [round(v, 2) for v in ibb], "union_iou": round(iou, 3),
                        "area_ratio": round(area / ua, 3),
                        "offset_dx": round(ictr[0] - uc[0], 2), "offset_dy": round(ictr[1] - uc[1], 2),
                        "offset_m": round(math.hypot(ictr[0] - uc[0], ictr[1] - uc[1]), 2),
                        "osm_union": [round(uc[0], 2), round(uc[1], 2)],
                        "osmb_ids": [f["id"] for f, _, _ in ov]})
        else:
            out.append({"idx": ci, "area_m2": round(area, 1), "center": [round(ictr[0], 2), round(ictr[1], 2)],
                        "bbox": [round(v, 2) for v in ibb], "union_iou": None, "area_ratio": None,
                        "offset_dx": None, "offset_dy": None, "osm_union": None, "osmb_ids": []})
    return out


def main():
    workdir, outjson = sys.argv[1], sys.argv[2]
    bridges = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    blds = sys.argv[4].split("@@") if len(sys.argv) > 4 and sys.argv[4] else []
    t0 = time.time()
    st = State(workdir)
    res = {"workdir": workdir, "bridges": {}, "roads": None, "buildings": {}}
    for num in bridges:
        res["bridges"][str(num)] = bridge_metrics(st, num)
        print("bridge", num, json.dumps(res["bridges"][str(num)], ensure_ascii=False), flush=True)
    res["roads"] = road_water_clusters(st)
    print("roads water total", res["roads"]["total_m2"], flush=True)
    for c in res["roads"]["clusters"][:8]: print("  cluster", c, flush=True)
    for name in blds:
        islands = building_islands(st, name)
        res["buildings"][name] = islands
        print("building", name, len(islands), flush=True)
        for it in islands: print("   ", json.dumps(it, ensure_ascii=False), flush=True)
    json.dump(res, open(outjson, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", outjson, "t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
