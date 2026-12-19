# -*- coding: utf-8 -*-
"""iter14 scan: paving/red path vs water (over-water faces, submerged faces), road-edge-to-water contacts,
walk-waypoint sampling along the red/water-side paths."""
import json, os, sys
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
out = {"over_water": [], "under_water": [], "road_edge_water": []}

W = np.zeros((GH, GW), bool)
o = objs["01 Water | design pool and revetments"]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]
sel = np.array([o["slots"][int(i)] == "water" for i in tm])
W = rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t[sel]], GW, GH)

for n in [o2["name"] for o2 in meta["objects"] if "02 道路与广场" in o2["collections"]]:
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    sl = o["slots"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    nz = np.cross(b - a, c - a)[:, 2] / (2 * ar + 1e-12)
    cen = (a + b + c) / 3
    ix = ((cen[:, 0] - GX0) / RES).astype(int); iy = ((GY1 - cen[:, 1]) / RES).astype(int)
    ok = (ix >= 0) & (ix < GW) & (iy >= 0) & (iy < GH)
    inw = np.zeros(len(t), bool); inw[ok] = W[iy[ok], ix[ok]]
    up = nz > 0.5
    for i in np.nonzero(up & inw)[0]:
        mat = sl[int(tm[i])] if int(tm[i]) < len(sl) else "?"
        z = cen[i, 2]
        rec = {"obj": n, "mat": mat, "x": round(float(cen[i, 0]), 1), "y": round(float(cen[i, 1]), 1), "z": round(float(z), 2), "area": round(float(ar[i]), 2)}
        if z > -3.05:
            out["over_water"].append(rec)
        else:
            out["under_water"].append(rec)
# cluster over_water by 6 m cells
def cluster(recs, cell=6.0):
    d = {}
    for r in recs:
        k = (int(r["x"] // cell), int(r["y"] // cell))
        s = d.setdefault(k, {"n": 0, "area": 0.0, "zmin": 9, "zmax": -9, "mats": Counter(), "obj": set()})
        s["n"] += 1; s["area"] += r["area"]; s["zmin"] = min(s["zmin"], r["z"]); s["zmax"] = max(s["zmax"], r["z"]); s["mats"][r["mat"]] += 1; s["obj"].add(r["obj"])
    cl = sorted([{"cell": [k[0] * cell, k[1] * cell], "n": s["n"], "area": round(s["area"], 1), "z": [round(s["zmin"], 2), round(s["zmax"], 2)],
                  "mats": dict(s["mats"]), "obj": sorted(s["obj"])} for k, s in d.items()], key=lambda x: -x["area"])
    return cl
out["over_water_clusters"] = cluster(out["over_water"], 6.0)
out["under_water_clusters"] = cluster(out["under_water"], 6.0)
print("over-water paving faces:", len(out["over_water"]), "area", round(sum(r["area"] for r in out["over_water"]), 1))
for c in out["over_water_clusters"][:16]:
    print("  OW", c)
print("under-water(<-3.05) paving faces:", len(out["under_water"]), "area", round(sum(r["area"] for r in out["under_water"]), 1))

# walk sampling: take red material faces of 03 Streets + paving faces of 03 Library promenade + 03 Science terraces
walkpts = []
for n, mats in (("03 Streets and paths", {"red"}), ("03 Library | north seats and island promenade", {"paving", "red"}), ("03 Science | waterside terraces", {"paving", "red"})):
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    sl = o["slots"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    cen = (a + b + c) / 3
    for i in range(len(t)):
        if int(tm[i]) < len(sl) and sl[int(tm[i])] in mats and ar[i] > 0.05:
            walkpts.append((float(cen[i, 0]), float(cen[i, 1]), float(cen[i, 2]), n[:24]))
print("walk candidate tri-centroids:", len(walkpts))
# grid-sample to ~2m spacing
grid = {}
for x, y, z, n in walkpts:
    grid.setdefault((int(round(x / 2.0)), int(round(y / 2.0))), []).append((x, y, z, n))
pts = [(np.mean([p[0] for p in vs]), np.mean([p[1] for p in vs]), np.mean([p[2] for p in vs])) for vs in grid.values()]
pts = np.array(sorted(pts, key=lambda p: (p[1], p[0])))
print("walk grid pts (2m):", len(pts))
np.save(os.path.join(DATA, "walk_pts.npy"), pts)
# simple nearest-neighbour ordering starting from the most north-east point
order = []
used = np.zeros(len(pts), bool)
cur = int(np.argmax(pts[:, 0] * 0.5 + pts[:, 1]))
for _ in range(len(pts)):
    used[cur] = True; order.append(pts[cur])
    d = np.hypot(pts[:, 0] - pts[cur, 0], pts[:, 1] - pts[cur, 1])
    d[used] = 1e9
    nxt = int(np.argmin(d))
    if d[nxt] > 30:   # jump to another (isolated) path: pick nearest unused
        d2 = np.hypot(pts[:, 0] - pts[cur, 0], pts[:, 1] - pts[cur, 1]); d2[used] = 1e9
        nxt = int(np.argmin(d2))
    cur = nxt
order = np.array(order)
np.save(os.path.join(DATA, "walk_order.npy"), order)
# waypoints every ~15 m along the ordered walk
wp = []
last = None; dist = 0
for p in order:
    if last is None:
        wp.append(p); last = p; continue
    dist += float(np.hypot(p[0] - last[0], p[1] - last[1])); last = p
    if dist >= 15.0:
        wp.append(p); dist = 0
# tangent & camera setup
cams = []
for i, p in enumerate(wp):
    j = min(i + 1, len(wp) - 1); k = max(i - 1, 0)
    dx = wp[j][0] - wp[k][0]; dy = wp[j][1] - wp[k][1]
    L = np.hypot(dx, dy) + 1e-9
    # if consecutive waypoints are far apart (path jump), use local tangent from order index
    cams.append({"i": i, "p": [round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2]), 2)],
                 "dir": [round(float(dx / L), 3), round(float(dy / L), 3)], "cam": [round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2] + 1.6), 2)],
                 "tgt": [round(float(p[0] + dx / L * 10), 1), round(float(p[1] + dy / L * 10), 1), round(float(p[2] + 1.3), 2)]})
out["walk_waypoints"] = len(wp)
json.dump({"cams": cams, "n_wp": len(wp)}, open(os.path.join(DATA, "walk_cams.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("waypoints:", len(wp))
json.dump(out, open(os.path.join(DATA, "scan_water.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE scan_water.json / walk_cams.json")
