# -*- coding: utf-8 -*-
"""Round-4 vertical audit of all 24 bridges (final_all_fixes.blend).
Deck top z at both ends vs nearest road-zone top z; end-face-to-road planar gap;
abutment z-min (grounding); mid-span support. 0.25 m grid, world-space mesh from 01_export_blend."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, fit_affine

RES = 0.25
GX0, GX1 = -490.0, 530.0
GY0, GY1 = -470.0, 530.0
GW = int(round((GX1 - GX0) / RES)); GH = int(round((GY1 - GY0) / RES))
CELL = RES * RES
fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
BRIDGES = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]

WALK_MATS = {"asphalt", "paving", "slate", "stone", "chalk", "red"}


def to_px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def mesh_of(name):
    if name in _MESH_CACHE:
        return _MESH_CACHE[name]
    o = objs[name]
    v = npz[o["key"] + "_v"].astype(np.float64)
    t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]
    _MESH_CACHE[name] = (v, t, tm, o["slots"])
    return _MESH_CACHE[name]


_MESH_CACHE = {}


def tri_geom(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    area = 0.5 * np.linalg.norm(n, axis=1)
    nz = np.where(area > 1e-12, n[:, 2] / np.maximum(1e-12, 2 * area), 0.0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3.0
    return a, b, c, nz, area, zc


def ztop_raster(names, mat_filter=WALK_MATS, extra_ok=None):
    """Max z per cell over horizontal-ish faces of given objects (normal sign ignored)."""
    im = Image.new("F", (GW, GH), -1000.0)
    d = ImageDraw.Draw(im)
    tris = []
    cache = {}
    for name in names:
        v, t, tm, slots = mesh_of(name)
        a, b, c, nz, area, zc = tri_geom(v, t)
        keep = (np.abs(nz) > 0.60) & (area > 0.03)
        if mat_filter is not None:
            mats = np.array([slots[int(i)] if int(i) < len(slots) else "" for i in tm])
            mkeep = np.isin(mats, list(mat_filter))
            if extra_ok:
                mkeep |= np.isin(mats, list(extra_ok))
            keep &= mkeep
        idx = np.nonzero(keep)[0]
        cache[name] = (v, t)
        for i in idx:
            tris.append((zc[i], name, i))
    tris.sort(key=lambda w: w[0])
    for z, name, i in tris:
        v, t = cache[name]
        a, b, c = v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]
        x, y = to_px(np.array([a[0], b[0], c[0]]), np.array([a[1], b[1], c[1]]))
        d.polygon([(float(x[0]), float(y[0])), (float(x[1]), float(y[1])), (float(x[2]), float(y[2]))],
                  fill=float(z))
    return np.array(im, dtype=np.float32)


print("building road z-top raster ...", flush=True)
ROADZ = ztop_raster(ROADS)
print("building terrain z-top raster ...", flush=True)
TERZ = ztop_raster(["02 Terrain"], mat_filter=None)
np.save(os.path.join(DATA, "road_ztop.npy"), ROADZ)
np.save(os.path.join(DATA, "terrain_ztop.npy"), TERZ)


def mask_of(name):
    v, t, tm, slots = mesh_of(name)
    x, y = to_px(v[:, 0], v[:, 1])
    im = Image.new("1", (GW, GH), 0)
    d = ImageDraw.Draw(im)
    p = np.stack([x, y], 1)
    for tri in p[t]:
        d.polygon([(float(tri[0, 0]), float(tri[0, 1])), (float(tri[1, 0]), float(tri[1, 1])),
                   (float(tri[2, 0]), float(tri[2, 1]))], fill=1)
    return np.array(im, dtype=bool)


from geo_common import convex_hull


def min_area_axis(hull):
    best = None
    for deg in np.arange(0.0, 180.0, 0.5):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        u = hull[:, 0] * c + hull[:, 1] * s
        v = -hull[:, 0] * s + hull[:, 1] * c
        ar = (u.max() - u.min()) * (v.max() - v.min())
        if best is None or ar < best[0]:
            best = (ar, deg, c, s, u, v)
    ar, deg, c, s, u, v = best
    if (u.max() - u.min()) >= (v.max() - v.min()):
        axis = np.array([c, s]); proj = u
    else:
        axis = np.array([-s, c]); proj = v
    return axis


def sample_bilinear(img, x, y):
    ix = (x - GX0) / RES; iy = (GY1 - y) / RES
    ix0 = int(math.floor(ix)); iy0 = int(math.floor(iy))
    if ix0 < 0 or iy0 < 0 or ix0 >= GW - 1 or iy0 >= GH - 1:
        return -1000.0
    fx = ix - ix0; fy = iy - iy0
    v00 = img[iy0, ix0]; v10 = img[iy0, ix0 + 1]; v01 = img[iy0 + 1, ix0]; v11 = img[iy0 + 1, ix0 + 1]
    v = (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy
    return float(v)


# local bridge deck z-top per bridge (bbox crop to keep memory low)
out = []
for bn in BRIDGES:
    v, t, tm, slots = mesh_of(bn)
    a, b, c, nz, area, zc = tri_geom(v, t)
    m = mask_of(bn)
    ys, xs = np.nonzero(m)
    ix0, ix1, iy0, iy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    # local deck ztop (walk-ish materials)
    mats = np.array([slots[int(i)] if int(i) < len(slots) else "" for i in tm])
    keep = (np.abs(nz) > 0.60) & (area > 0.03) & np.isin(mats, list(WALK_MATS))
    order = np.argsort(zc)
    w, h = ix1 - ix0, iy1 - iy0
    imz = Image.new("F", (w, h), -1000.0)
    dz = ImageDraw.Draw(imz)
    for i in order[keep[order]]:
        va, vb, vc = v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]
        px, py = to_px(np.array([va[0], vb[0], vc[0]]), np.array([va[1], vb[1], vc[1]]))
        dz.polygon([(float(px[0]) - ix0, float(py[0]) - iy0), (float(px[1]) - ix0, float(py[1]) - iy0),
                    (float(px[2]) - ix0, float(py[2]) - iy0)], fill=float(zc[i]))
    zloc = np.array(imz, dtype=np.float32)
    sub = m[iy0:iy1, ix0:ix1]

    # axis from the convex hull of all mask pixels (boundary == hull; subsample for speed)
    pts = np.c_[GX0 + xs * RES, GY1 - ys * RES]
    if len(pts) > 6000:
        pts = pts[:: max(1, len(pts) // 6000)]
    hull = np.array(convex_hull(pts))
    # same end-point definition as 03_metrics: min-area box extremes (eA/eB), axis = eB - eA
    _best = None
    for deg in np.arange(0.0, 180.0, 0.5):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        _u = hull[:, 0] * c + hull[:, 1] * s
        _v = -hull[:, 0] * s + hull[:, 1] * c
        _ar = (_u.max() - _u.min()) * (_v.max() - _v.min())
        if _best is None or _ar < _best[0]:
            _best = (_ar, deg, c, s, _u, _v)
    _ar, _deg, _c, _s, _u, _v = _best
    if (_u.max() - _u.min()) >= (_v.max() - _v.min()):
        _proj = _u
    else:
        _proj = _v
    _lo = np.where(_proj <= _proj.min() + 0.3)[0]
    _hi = np.where(_proj >= _proj.max() - 0.3)[0]
    _eA = hull[_lo].mean(axis=0); _eB = hull[_hi].mean(axis=0)
    if _eA[1] < _eB[1]:
        _eA, _eB = _eB, _eA
    axis = (_eB - _eA) / max(1e-9, float(np.hypot(*(_eB - _eA))))
    # extremes along axis from mask pixels
    mxs = np.c_[GX0 + (xs + 0.5) * RES, GY1 - (ys + 0.5) * RES]
    proj = mxs @ axis
    lateral = mxs @ np.array([-axis[1], axis[0]])
    pmin, pmax = proj.min(), proj.max()
    step = 3.0  # lateral smoothing for end face extent
    endres = []
    nlat = np.array([-axis[1], axis[0]])
    for tag, p_end, sign in (("A", pmax, 1.0), ("B", pmin, -1.0)):
        # outward direction = sign * axis ; A is the max-projection end
        outd = axis * sign
        band = np.abs(proj - p_end) <= 0.45
        lo, hi = lateral[band].min(), lateral[band].max()
        wdt = hi - lo
        centre_lat = 0.5 * (lo + hi)
        centre = axis * p_end + nlat * centre_lat
        # deck z at end: sample slightly inside (0.4 m inward), central 70% of width
        samples = []
        for f in np.linspace(-0.35, 0.35, 15):
            # 0.4 m inward from the end face, across the central 70% of the width
            p = axis * (p_end - sign * 0.4) + nlat * (centre_lat + f * wdt)
            px = (p[0] - GX0) / RES - ix0; py = (GY1 - p[1]) / RES - iy0
            ix = int(round(px)); iy = int(round(py))
            if 0 <= ix < w and 0 <= iy < h and zloc[iy, ix] > -100:
                samples.append(float(zloc[iy, ix]))
        deck_z = float(np.median(samples)) if samples else None
        # road search: outward 0.25..5.0 m, lateral central +-0.55 w
        best = None
        for dt in np.arange(0.25, 5.01, 0.25):
            for f in np.linspace(-0.55, 0.55, 23):
                p = axis * (p_end + sign * dt) + nlat * (centre_lat + f * wdt)
                ix = int(round((p[0] - GX0) / RES)); iy = int(round((GY1 - p[1]) / RES))
                if 0 <= ix < GW and 0 <= iy < GH and ROADZ[iy, ix] > -100:
                    if best is None or dt < best[0]:
                        best = (dt, float(ROADZ[iy, ix]), p[0], p[1])
        road_gap = None if best is None else float(best[0])
        road_z = None if best is None else float(best[1])
        # end-face coverage: fraction of samples (central 90%) with road within 0.5 m outward
        cov = 0; tot = 0
        for f in np.linspace(-0.45, 0.45, 19):
            tot += 1
            ok = False
            for dt in (0.25, 0.5):
                p = axis * (p_end + sign * dt) + nlat * (centre_lat + f * wdt)
                ix = int(round((p[0] - GX0) / RES)); iy = int(round((GY1 - p[1]) / RES))
                if 0 <= ix < GW and 0 <= iy < GH and ROADZ[iy, ix] > -100:
                    ok = True; break
            cov += 1 if ok else 0
        # terrain z at the end centre
        tz = sample_bilinear(TERZ, centre[0], centre[1])
        # abutment: any bridge triangles with projection within 2.5 m from the end
        ins = proj >= p_end - 2.5 if tag == "A" else proj <= p_end + 2.5
        end_faces = None
        # use tri centroid projection
        ta = v[t[:, 0]]; tb = v[t[:, 1]]; tc = v[t[:, 2]]
        tproj = (((ta + tb + tc) / 3.0)[:, :2]) @ axis
        tsel = (tproj >= p_end - 2.5) if tag == "A" else (tproj <= p_end + 2.5)
        allz = np.concatenate([ta[tsel][:, 2], tb[tsel][:, 2], tc[tsel][:, 2]]) if tsel.any() else np.array([0.0])
        abut_zmin = float(allz.min())
        endres.append({"end": tag, "centre": [round(float(centre[0]), 2), round(float(centre[1]), 2)],
                       "outward": [round(float(outd[0]), 3), round(float(outd[1]), 3)],
                       "width_m": round(float(wdt), 2),
                       "deck_z": None if deck_z is None else round(deck_z, 3),
                       "road_z": None if road_z is None else round(road_z, 3),
                       "step_m": None if (deck_z is None or road_z is None) else round(deck_z - road_z, 3),
                       "road_gap_m": None if road_gap is None else round(road_gap, 2),
                       "end_face_road_cov": round(cov / tot, 2),
                       "terrain_z": None if tz < -100 else round(tz, 3),
                       "abut_zmin": round(abut_zmin, 2)})
    # mid-support: zmin of geometry in the central 2 m band
    midp = 0.5 * (pmin + pmax)
    tproj = (((v[t[:, 0]] + v[t[:, 1]] + v[t[:, 2]]) / 3.0)[:, :2]) @ axis
    msel = np.abs(tproj - midp) <= 1.5
    midz = float(v[t[msel]][:, :, 2].min()) if msel.any() else None
    zmin_all = float(v[:, 2].min())
    out.append({"bridge": int(bn.split("|")[-1]), "name": bn,
                "bbox": [round(float(GX0 + ix0 * RES), 1), round(float(GY1 - iy1 * RES), 1),
                         round(float(GX0 + ix1 * RES), 1), round(float(GY1 - iy0 * RES), 1)],
                "axis": [round(float(axis[0]), 3), round(float(axis[1]), 3)],
                "zmin_all": round(zmin_all, 2), "mid_zmin": None if midz is None else round(midz, 2),
                "ends": endres})
    e0, e1 = endres
    print("%02d | A deck %s road %s step %s gap %s cov %s abut %s | B deck %s road %s step %s gap %s cov %s abut %s | zmin %.2f mid %s" % (
        out[-1]["bridge"], e0["deck_z"], e0["road_z"], e0["step_m"], e0["road_gap_m"], e0["end_face_road_cov"], e0["abut_zmin"],
        e1["deck_z"], e1["road_z"], e1["step_m"], e1["road_gap_m"], e1["end_face_road_cov"], e1["abut_zmin"],
        zmin_all, midz), flush=True)

json.dump(out, open(os.path.join(DATA, "vertical_audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE vertical_audit.json")
