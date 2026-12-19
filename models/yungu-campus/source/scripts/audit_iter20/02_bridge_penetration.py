# -*- coding: utf-8 -*-
"""iter18: 24-bridge interpenetration vs 02 Terrain (and road/water plan overlap)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
MB = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
V15 = {b["bridge"]: b for b in json.load(open(os.path.join(DATA, "vertical_audit.json"), encoding="utf-8"))}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES


def ztop(name, nz_min=0.05):
    o = objs[name]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    keep = (nz > nz_min) & (ar > 0.02) & (zc < 3.5)   # terrain top only (exclude hero spikes)
    idx = np.nonzero(keep)[0]; idx = idx[np.argsort(zc[idx])]
    im = Image.new("F", (GW, GH), -1000.0); d = ImageDraw.Draw(im)
    for i in idx:
        pts = [((float(v[t[i, k], 0]) - GX0) / RES, (GY1 - float(v[t[i, k], 1])) / RES) for k in range(3)]
        d.polygon(pts, fill=float(zc[i]))
    return np.array(im, dtype=np.float32)


print("terrain raster ...", flush=True)
TZ = ztop("02 Terrain")


def bstat(i):
    o = objs["04 Bridges | %02d" % i]; v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"].astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    nz = np.cross(b - a, c - a)[:, 2] / (2 * ar + 1e-12)
    # footprint mask
    im = Image.new("1", (GW, GH), 0); d = ImageDraw.Draw(im)
    for j in range(len(t)):
        pts = [((float(v[t[j, k], 0]) - GX0) / RES, (GY1 - float(v[t[j, k], 1])) / RES) for k in range(3)]
        d.polygon(pts, fill=1)
    M = np.array(im, dtype=bool)
    ys, xs = np.nonzero(M)
    if len(xs) == 0:
        return None
    px = GX0 + xs * RES + 0.5 * RES; py = GY1 - ys * RES - 0.5 * RES
    tz = TZ[ys, xs]
    ok = tz > -100
    pxx, pyy, tzz = px[ok], py[ok], tz[ok]
    rec = {"bridge": i, "footprint_m2": round(float(len(xs)) * CELL, 1), "footprint_cells": int(len(xs)), "terrain_cells": int(ok.sum())}
    eA = np.array(MB[i]["endA"]); eB = np.array(MB[i]["endB"]); L = float(np.hypot(*(eB - eA))); dvec = (eB - eA) / L
    tt = np.abs((pxx - eA[0]) * dvec[0] + (pyy - eA[1]) * dvec[1])
    tt = np.minimum(tt, L - tt)   # distance to nearest end along axis
    span = tt > 2.5
    deck = float(np.mean([e["deck_z"] for e in V15[i]["ends"]]))
    rec["deck_z"] = round(deck, 2)
    rec["L_m"] = round(L, 1)
    if ok.sum():
        rec["T_min"] = round(float(tzz.min()), 2); rec["T_max"] = round(float(tzz.max()), 2)
        rec["T_median"] = round(float(np.median(tzz)), 2)
    # terrain above deck top (anywhere in footprint)
    a_deck = float((tzz > deck + 0.02).sum()) * CELL
    rec["T_gt_deck_m2"] = round(a_deck, 1)
    # span: terrain above soffit
    # soffit raster: down-facing horizontal faces of the bridge (min z per cell)
    im2 = Image.new("F", (GW, GH), 1000.0); d2 = ImageDraw.Draw(im2)
    zc_all = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    sel = (nz < -0.3) & (ar > 0.02) & (zc_all > deck - 1.30)
    sel_idx = np.nonzero(sel)[0]
    sel_idx = sel_idx[np.argsort(-((a[sel_idx, 2] + b[sel_idx, 2] + c[sel_idx, 2]) / 3))]
    for j in sel_idx:
        zc = float((a[j, 2] + b[j, 2] + c[j, 2]) / 3)
        pts = [((float(v[t[j, k], 0]) - GX0) / RES, (GY1 - float(v[t[j, k], 1])) / RES) for k in range(3)]
        d2.polygon(pts, fill=zc)
    SOF = np.array(im2, dtype=np.float32)
    # (sorted-desc draw gives min z per cell)
    sof = SOF[ys, xs][ok]
    has = sof < 900
    if has.sum():
        pen = tzz[has] - sof[has]
        sp = span[has]
        interior = sp & (pen > 0.05)
        rec["span_pen_cells"] = int(interior.sum()); rec["span_pen_m2"] = round(float(interior.sum()) * CELL, 1)
        if interior.sum():
            rec["span_pen_max_m"] = round(float(pen[interior].max()), 2)
            k = np.argsort(-pen[interior])[0:30]
            pts = np.round(np.c_[pxx[has][interior][k], pyy[has][interior][k], tzz[has][interior][k], sof[has][interior][k]], 1)
            rec["span_pen_top"] = pts.tolist()[:8]
        # end zone: terrain above the bridge lowest z (abutment buried) — quantify buried depth at the very ends
        endm = (~span[has])
        if endm.sum():
            rec["end_zone_deck_minus_T_max"] = round(float((deck - tzz[has][endm]).max()), 2) if endm.sum() else None
    # plan overlap with road & water from metrics
    rec["road_overlap_m2"] = MB[i].get("blend_road_overlap_m2"); rec["water_overlap_m2"] = MB[i].get("blend_water_m2")
    return rec


out = []
for i in range(1, 25):
    r = bstat(i)
    if r:
        out.append(r)
        print(r["bridge"], "deck", r.get("deck_z"), "T", r.get("T_min"), r.get("T_max"), "| T>deck", r.get("T_gt_deck_m2"), "| span pen", r.get("span_pen_m2"), "max", r.get("span_pen_max_m"), "| end", r.get("end_zone_deck_minus_T_max"), flush=True)
json.dump(out, open(os.path.join(DATA, "bridge_penetration.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE bridge_penetration.json")
