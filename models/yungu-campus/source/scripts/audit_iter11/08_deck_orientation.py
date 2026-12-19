# -*- coding: utf-8 -*-
"""Deck orientation (min-area box of horizontal deck-material faces) vs OSM bridge-route bearing."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
BR = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
DECK_MATS = {"asphalt", "paving", "slate"}


def box_deg(pts):
    best = None
    for deg in np.arange(0.0, 180.0, 0.5):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        u = pts[:, 0] * c + pts[:, 1] * s
        v = -pts[:, 0] * s + pts[:, 1] * c
        area = (u.max() - u.min()) * (v.max() - v.min())
        if best is None or area < best[0]:
            best = (area, deg, u.max() - u.min(), v.max() - v.min())
    return best


out = {}
for n in range(1, 25):
    name = "04 Bridges | %02d" % n
    o = objs[name]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]; sl = o["slots"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nrm = np.cross(b - a, c - a)
    ar = 0.5 * np.linalg.norm(nrm, axis=1)
    nz = np.where(ar > 1e-12, nrm[:, 2] / (2 * ar + 1e-12), 0.0)
    mats = np.array([sl[int(i)] if int(i) < len(sl) else "" for i in tm])
    sel = np.isin(mats, list(DECK_MATS)) & (np.abs(nz) > 0.6) & (ar > 0.05)
    if sel.sum() < 2:
        out[n] = {"error": "no deck faces", "mats": sorted(set(mats))}
        continue
    pts = np.vstack([a[sel][:, :2], b[sel][:, :2], c[sel][:, :2]])
    area, deg, du, dv = box_deg(pts)
    long_is_u = du >= dv
    # box angle -> compass bearing of long axis
    ang = math.degrees(math.atan2(0.5 * math.sin(2 * math.radians(deg)), 0)) if False else deg
    # axis direction: (cos deg, sin deg) if long is u else (-sin, cos)
    dx, dy = (math.cos(math.radians(deg)), math.sin(math.radians(deg))) if long_is_u else (-math.sin(math.radians(deg)), math.cos(math.radians(deg)))
    bearing = (math.degrees(math.atan2(dx, dy)) + 360) % 360
    rb = BR[n]["route_bearing"]
    diff = None
    if rb is not None:
        d = abs((bearing - rb + 180) % 360 - 180)
        diff = min(d, 180 - d)
    out[n] = {"deck_box_deg": round(float(deg), 1), "long_axis_bearing": round(bearing, 1),
              "route_bearing": rb, "angle_diff_to_route_deg": None if diff is None else round(float(diff), 1),
              "deck_uv_m": [round(float(du), 1), round(float(dv), 1)], "deck_faces": int(sel.sum()),
              "deck_area_m2": round(float(ar[sel].sum()), 1)}
    print("%02d | deck box deg %5.1f | long bearing %5.1f | route bear %s | diff %s | deck %.1f x %.1f m (%d faces, %.1f m2)" % (
        n, deg, bearing, rb, out[n]["angle_diff_to_route_deg"], du, dv, sel.sum(), out[n]["deck_area_m2"]), flush=True)

json.dump(out, open(os.path.join(DATA, "deck_orientation.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
