# -*- coding: utf-8 -*-
"""iter18: b15 & b24 detail (terrain-above-deck clusters, axis vs road direction, approach profiles)."""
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
TZ = np.load(r"G:\workplace\westlake\yungu_blend_project\audit_iter20\data\terrain_ztop_iter14.npy") if os.path.exists(r"G:\workplace\westlake\yungu_blend_project\audit_iter20\data\terrain_ztop_iter14.npy") else None


def mask(name, mats=None):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t], GW, GH)


def ztop(name, zmin=-200):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    keep = (nz > 0.05) & (ar > 0.02)
    idx = np.nonzero(keep)[0]; idx = idx[np.argsort(zc[idx])]
    im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
    for i in idx:
        pts = [((float(v[t[i, k], 0]) - GX0) / RES, (GY1 - float(v[t[i, k], 1])) / RES) for k in range(3)]
        d.polygon(pts, fill=float(zc[i]))
    return np.array(im, dtype=np.float32)


TZT = ztop("02 Terrain")
np.save(os.path.join(DATA, "terrain_ztop_iter18.npy"), TZT)
RZ = ztop("03 Streets and paths")
np.save(os.path.join(DATA, "streets_ztop_iter18.npy"), RZ)
PZ = ztop("03 Library | north seats and island promenade")
out = {}

for bid, deck in ((15, -1.65), (24, 0.652)):
    M = mask("04 Bridges | %02d" % bid)
    ys, xs = np.nonzero(M)
    px = GX0 + xs * RES + 0.5 * RES; py = GY1 - ys * RES - 0.5 * RES
    tz = TZT[ys, xs]
    ok = tz > -100
    above = ok & (tz > deck + 0.02)
    rec = {"bridge": bid, "deck": deck, "footprint_m2": round(len(xs) * CELL, 1), "Tmax_in_footprint": round(float(tz[ok].max()), 2),
           "above_deck_m2": round(float(above.sum()) * CELL, 1), "above_deck_max": round(float((tz[above] - deck).max()), 2) if above.sum() else None}
    if above.sum():
        rec["above_deck_bbox"] = [round(float(px[above].min()), 1), round(float(py[above].min()), 1), round(float(px[above].max()), 1), round(float(py[above].max()), 1)]
        # 4 m clusters
        d = {}
        for x, y, z in zip(px[above], py[above], tz[above]):
            k = (int(x // 4), int(y // 4)); s = d.setdefault(k, [0, 0.0, -9])
            s[0] += 1; s[1] = max(s[1], z); s[2] = max(s[2], z - deck)
        rec["above_deck_clusters"] = [[round(k[0] * 4, 1), round(k[1] * 4, 1), v[0], round(v[1], 2), round(v[2], 2)] for k, v in sorted(d.items(), key=lambda kv: -kv[1][0])[:8]]
    out["b%d" % bid] = rec
    print("B%d" % bid, rec, flush=True)

# axis vs road band: PCA of road cells near ends
def road_dir(cx, cy, r=10.0):
    a0 = int((cx - r - GX0) / RES); a1 = int((cx + r - GX0) / RES); b0 = int((GY1 - (cy + r)) / RES); b1 = int((GY1 - (cy - r)) / RES)
    sub = RZ[b0:b1, a0:a1] > -100
    yy, xx = np.nonzero(sub)
    if len(xx) < 30:
        return None
    xs_ = GX0 + (xx + a0) * RES; ys_ = GY1 - (yy + b0) * RES
    X = np.c_[xs_, ys_]; X = X - X.mean(0)
    w, v = np.linalg.eigh(X.T @ X)
    d = v[:, 1]  # principal
    ang = np.degrees(np.arctan2(d[0], d[1])) % 180.0
    return {"angle_axis_vs_deg": round(float(ang), 1), "n": int(len(xx))}

MB = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
for bid in (15, 24, 11, 14, 4, 3, 22):
    eA = MB[bid]["endA"]; eB = MB[bid]["endB"]
    ax = np.degrees(np.arctan2(eB[0] - eA[0], eB[1] - eA[1])) % 180.0
    da = road_dir(*MB[bid]["endA"]); db = road_dir(*MB[bid]["endB"])
    out["axis_%d" % bid] = {"axis_deg": round(float(ax), 1), "endA_road": da, "endB_road": db}
    print("axis", bid, round(float(ax), 1), da, db, flush=True)

# road approach profiles for b24 & b15
def prof(pts):
    res = []
    for x, y in pts:
        ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
        v = float(RZ[iy, ix]) if 0 <= ix < GW and 0 <= iy < GH else -1000
        res.append((round(x, 1), round(y, 1), None if v < -100 else round(v, 3)))
    return res
out["b24_profile_west_y-241"] = prof([(x, -241.0) for x in np.arange(148, 168, 1.0)])
out["b24_profile_east_y-241"] = prof([(x, -241.0) for x in np.arange(202, 216, 1.0)])
out["b15_profile_x-119"] = prof([(-119.0, y) for y in np.arange(268, 286, 1.0)])
json.dump(out, open(os.path.join(DATA, "b15_b24_detail.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print("WROTE b15_b24_detail.json")
