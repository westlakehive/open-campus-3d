# -*- coding: utf-8 -*-
"""iter14 walk: waypoints along red walkway + library promenade + science terraces; z-profile; contact sheet builder."""
import json, os, sys
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}

pts_by = {}
for n, mats in (("03 Streets and paths", {"red"}), ("03 Library | north seats and island promenade", {"paving", "red"}),
                ("03 Science | waterside terraces", {"paving", "red", "stone"})):
    o = objs[n]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int); tm = npz[o["key"] + "_tm"]
    sl = o["slots"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    cen = (a + b + c) / 3
    sel = np.array([(int(tm[i]) < len(sl)) and (sl[int(tm[i])] in mats) for i in range(len(t))]) & (ar > 0.05)
    pts_by[n] = cen[sel][:, :3]
for k, p in pts_by.items():
    print(k, len(p), "area approx", round(len(p) * 0.0, 1))

allpts = np.vstack([pts_by["03 Streets and paths"], pts_by["03 Library | north seats and island promenade"], pts_by["03 Science | waterside terraces"]])
print("all tri-centroids", len(allpts))
grid = {}
for p in allpts:
    grid.setdefault((int(round(p[0] / 3.0)), int(round(p[1] / 3.0))), []).append(p)
pts = np.array([np.mean(v, axis=0) for v in grid.values()])
print("grid pts (3m):", len(pts))
# NN order starting from the north-east-most
used = np.zeros(len(pts), bool); cur = int(np.argmax(pts[:, 0] + pts[:, 1])); order = []
for _ in range(len(pts)):
    used[cur] = True; order.append(pts[cur])
    d = np.hypot(pts[:, 0] - pts[cur, 0], pts[:, 1] - pts[cur, 1]); d[used] = 1e9
    cur = int(np.argmin(d))
order = np.array(order)
# segments: split where step > 12 m
segs = []; curseg = [order[0]]
for i in range(1, len(order)):
    if np.hypot(*(order[i, :2] - order[i - 1, :2])) > 12.0:
        segs.append(np.array(curseg)); curseg = []
    curseg.append(order[i])
segs.append(np.array(curseg))
segs = [s for s in segs if len(s) >= 5]
print("segments:", len(segs), "lengths", [round(float(np.sum(np.hypot(*np.diff(s[:, :2], axis=0).T))), 0) for s in segs])
# waypoints every 22 m per segment
cams = []; wp_all = []
for si, s in enumerate(segs):
    acc = 0.0; last = s[0]; wps = [s[0]]
    for p in s[1:]:
        acc += float(np.hypot(*(p[:2] - last[:2]))); last = p
        if acc >= 22.0:
            wps.append(p); acc = 0.0
    wps = np.array(wps)
    for k, p in enumerate(wps):
        k0 = max(k - 1, 0); k1 = min(k + 1, len(wps) - 1)
        dx, dy = wps[k1][0] - wps[k0][0], wps[k1][1] - wps[k0][1]
        L = np.hypot(dx, dy) + 1e-9
        cams.append({"i": len(cams), "seg": si, "p": [round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2]), 2)],
                     "cam": [round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2] + 1.6), 2)],
                     "tgt": [round(float(p[0] + dx / L * 12), 1), round(float(p[1] + dy / L * 12), 1), round(float(p[2] + 1.2), 2)]})
        wp_all.append([round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2]), 2), si])
print("waypoints:", len(cams))
json.dump({"cams": cams}, open(os.path.join(DATA, "walk_cams.json"), "w", encoding="utf-8"), ensure_ascii=False)
np.save(os.path.join(DATA, "walk_waypoints.npy"), np.array(wp_all))
# z profile: for each waypoint pair, print z stats along segments (riverside low: z<-0.5)
z = np.array([w[2] for w in wp_all])
print("z range", round(float(z.min()), 2), round(float(z.max()), 2))
low = np.array([w[2] < -0.5 for w in wp_all])
print("low-z waypoints:", int(low.sum()), "of", len(wp_all))
