# -*- coding: utf-8 -*-
"""iter6: under-bridge clearance, water/level match, shoreline vs OSM, plan anomaly list."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, fit_affine, load_osm, osm_coords_to_blend, rasterize_xy

RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
TA = json.load(open(os.path.join(DATA, "terrain_audit.json"), encoding="utf-8"))
V5 = {b["bridge"]: b for b in json.load(open(os.path.join(DATA, "vertical_audit.json"), encoding="utf-8"))}
fit = fit_affine()


def px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def mask_of(name):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    x, y = px(v[:, 0], v[:, 1])
    im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
    p = np.stack([x, y], 1)
    for tri in p[t]:
        d.polygon([(float(tri[0, 0]), float(tri[0, 1])), (float(tri[1, 0]), float(tri[1, 1])), (float(tri[2, 0]), float(tri[2, 1]))], fill=1)
    return np.array(im, dtype=bool)


ROAD_NAMES = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
out = {}

# ---- road z raster (all 03 objects, horizontal faces top z)
o_road = objs  # placeholder
def ztop_union(names, nz_min=0.05):
    tris = []
    for n in names:
        o = objs[n]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
        nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
        zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
        keep = (nz > nz_min) & (ar > 0.02)
        for i in np.nonzero(keep)[0]:
            tris.append((zc[i], n, i))
    tris.sort(key=lambda w: w[0])
    im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
    cache = {}
    for z, n, i in tris:
        if n not in cache:
            o = objs[n]; cache[n] = (npz[o["key"] + "_v"].astype(np.float64), npz[o["key"] + "_t"])
        v, t = cache[n]
        a, b, c = v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]
        x, y = px(np.array([a[0], b[0], c[0]]), np.array([a[1], b[1], c[1]]))
        d.polygon([(float(x[0]), float(y[0])), (float(x[1]), float(y[1])), (float(x[2]), float(y[2]))], fill=float(z))
    return np.array(im, dtype=np.float32)


print("road ztop ...", flush=True)
RZ = ztop_union(ROAD_NAMES)
np.save(os.path.join(DATA, "road_ztop_iter6.npy"), RZ)

# ---- water mask
W = mask_of("01 Water | design pool and revetments")

# 1) level points: is there water covering the terrain-poking spots?
lev = []
for r in TA["levels"]:
    if r["role"] in ("water", "bank") and abs(r["diff_m"]) > 0.3:
        ix = int((r["x"] - GX0) / RES); iy = int((GY1 - r["y"]) / RES)
        inw = bool(W[iy, ix]) if 0 <= ix < GW and 0 <= iy < GH else False
        lev.append({**r, "in_blend_water": inw})
out["bank_water_points"] = lev
print("bank/water pts >0.3m:", [(r["role"], r["x"], r["y"], r["diff_m"], r["in_blend_water"]) for r in lev])

# 2) under-bridge clearance: road pixels inside bridge footprint vs bridge soffit (lowest down-facing face above path)
BR = ["04 Bridges | %02d" % i for i in range(1, 25)]
clear = []
for i, n in enumerate(BR, 1):
    bm = mask_of(n)
    rp = bm & (RZ > -100)
    ys, xs = np.nonzero(rp)
    if len(xs) == 0:
        clear.append({"bridge": i, "path_pixels": 0})
        continue
    # bridge down-facing faces (soffit candidates): nz<-0.5, area>0.02, z>-1.5 (above low path level)
    o = objs[n]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    sel = (nz < -0.4) & (ar > 0.02)
    # per road pixel, find min soffit z above path z + 0.2 among faces covering the pixel (sample by bbox test)
    face_tris = []
    for j in np.nonzero(sel)[0]:
        A, B, C = a[j], b[j], c[j]
        face_tris.append((zc[j], A, B, C))
    face_tris.sort(key=lambda w: w[0])
    idx = np.random.RandomState(0).choice(len(xs), size=min(len(xs), 400), replace=False)
    mins = []
    for k in idx:
        pxx = GX0 + xs[k] * RES + 0.5 * RES; pyy = GY1 - ys[k] * RES - 0.5 * RES
        zp = float(RZ[ys[k], xs[k]])
        best = None
        for z, A, B, C in face_tris:
            if z <= zp + 0.15:
                continue
            # point in tri (xy)
            v0x, v0y = B[0] - A[0], B[1] - A[1]; v1x, v1y = C[0] - A[0], C[1] - A[1]
            v2x, v2y = pxx - A[0], pyy - A[1]
            d00 = v0x * v0x + v0y * v0y + 1e-12; d01 = v0x * v1x + v0y * v1y; d11 = v1x * v1x + v1y * v1y + 1e-12
            d20 = v2x * v0x + v2y * v0y; d21 = v2x * v1x + v2y * v1y
            den = d00 * d11 - d01 * d01
            u = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
            if u >= -0.03 and w >= -0.03 and u + w <= 1.03:
                if best is None or z < best:
                    best = z
        if best is not None:
            mins.append(best - zp)
    if mins:
        mins = np.array(mins)
        clear.append({"bridge": i, "path_pixels": int(len(xs)), "samples": len(mins),
                      "clear_min": round(float(mins.min()), 2), "clear_p05": round(float(np.percentile(mins, 5)), 2),
                      "clear_median": round(float(np.median(mins)), 2)})
    else:
        clear.append({"bridge": i, "path_pixels": int(len(xs)), "samples": 0})
    print("clearance", clear[-1], flush=True)
out["clearance"] = clear

# 3) shoreline vs OSM water
osm = load_osm()
im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
for f in osm:
    if f.get("kind") != "water":
        continue
    if f.get("tags", {}).get("natural") != "water":
        continue
    xy = osm_coords_to_blend(f["coords"], fit)
    x, y = px(xy[:, 0], xy[:, 1])
    d.polygon(list(zip(x.tolist(), y.tolist())), fill=1)
WM = np.array(im, dtype=bool)
er = W.copy()
for ddy in (-1, 0, 1):
    for ddx in (-1, 0, 1):
        if ddx == 0 and ddy == 0: continue
        er &= np.roll(np.roll(W, ddy, 0), ddx, 1)
by, bx = np.nonzero(W & ~er)
er2 = WM.copy()
for ddy in (-1, 0, 1):
    for ddx in (-1, 0, 1):
        if ddx == 0 and ddy == 0: continue
        er2 &= np.roll(np.roll(WM, ddy, 0), ddx, 1)
oy, ox = np.nonzero(WM & ~er2)
blx = np.c_[bx * RES, by * RES]
olx = np.c_[ox * RES, oy * RES]
sub_b = blx[:: max(1, len(blx) // 1500)]
sub_o = olx[:: max(1, len(olx) // 3000)]
ds = []
for q in sub_o:
    dd = np.hypot(sub_b[:, 0] - q[0], sub_b[:, 1] - q[1]).min() * RES
    ds.append(dd)
ds = np.array(ds)
out["shoreline"] = {"osm_samples": int(len(ds)), "median_m": round(float(np.median(ds)), 2), "p90_m": round(float(np.percentile(ds, 90)), 2),
                    "p99_m": round(float(np.percentile(ds, 99)), 2), "gt5m_frac": round(float((ds > 5).mean()), 3), "gt10m_frac": round(float((ds > 10).mean()), 3)}
# far OSM boundary points clusters (30 m cells)
far = sub_o[ds > 8]
cells = {}
for q in far:
    k = (int((GX0 + q[0] * RES) // 30), int((GY1 - q[1] * RES) // 30))
    cells.setdefault(k, []).append(q)
cl = sorted([{"cell": list(k), "n": len(v)} for k, v in cells.items()], key=lambda c: -c["n"])[:12]
out["shoreline"]["far_cells"] = cl
print("shoreline:", out["shoreline"]["median_m"], out["shoreline"]["p90_m"], out["shoreline"]["p99_m"], out["shoreline"]["gt5m_frac"], "far cells", cl[:8])

# 4) plan anomaly list (anom > 5 from metrics_buildings)
BLD = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
an = [r for r in BLD if r["anom_m"] is not None and r["anom_m"] > 5.0]
out["plan_anom"] = [{"object": r["object"], "island": r["island"], "center": r["center"], "area": r["area_m2"], "anom_m": r["anom_m"],
                     "offset_m": r["offset_m"], "iou": r["union_iou"], "best": r["best_osm"]["name"] if r["best_osm"] else None} for r in an]
an.sort(key=lambda r: -r["anom_m"])
out["plan_anom"].sort(key=lambda r: -r["anom_m"])
for r in out["plan_anom"]:
    print("anom", r["object"], r["island"], r["center"], r["anom_m"], r["offset_m"], r["iou"], r["best"])
json.dump(out, open(os.path.join(DATA, "more_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE more_checks.json")
