# -*- coding: utf-8 -*-
"""iter14: quantify the terrain sawtooth near bridge 15 and find other sawtooth/shore anomalies around the library island."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
o = objs["02 Terrain"]; v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"].astype(int)
a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
zr = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) - np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
tooth = zr > 0.8
print("terrain teeth (z-range>0.8):", int(tooth.sum()), "area", round(float(ar[tooth].sum()), 1))
cen = (a + b + c) / 3
# region of library island (x -200..-10, y 150..330)
sel = tooth & (cen[:, 0] > -200) & (cen[:, 0] < -10) & (cen[:, 1] > 150) & (cen[:, 1] < 330)
print("library island zone teeth:", int(sel.sum()), "area", round(float(ar[sel].sum()), 1))
cells = {}
for i in np.nonzero(sel)[0]:
    k = (int(cen[i, 0] // 8), int(cen[i, 1] // 8))
    s = cells.setdefault(k, {"n": 0, "area": 0.0})
    s["n"] += 1; s["area"] += float(ar[i])
cl = sorted([{"cell": [k[0] * 8, k[1] * 8], "n": s["n"], "area": round(s["area"], 1)} for k, s in cells.items()], key=lambda x: -x["n"])[:20]
print("teeth clusters (8m):", cl[:12])
# boundary length estimate: number of boundary edges between tooth vertices and non-tooth (approx by count)
# list vertices z levels in the island zone
iz = (cen[:, 0] > -200) & (cen[:, 0] < -10) & (cen[:, 1] > 150) & (cen[:, 1] < 330)
vi = np.unique(t[iz])
zs = v[vi][:, 2]
print("island zone verts", len(vi), "z min/max", round(float(zs.min()), 2), round(float(zs.max()), 2),
      "frac at -3.2..-3.21:", round(float(((zs < -3.1) & (zs > -3.3)).mean()), 3))
# exact teeth near bridge 15
nb = sel & (cen[:, 0] > -140) & (cen[:, 0] < -90) & (cen[:, 1] > 265) & (cen[:, 1] < 295)
print("near b15 teeth:", int(nb.sum()), "area", round(float(ar[nb].sum()), 1), "bbox",
      [round(float(v[np.unique(t[nb])][:, 0].min()), 1), round(float(v[np.unique(t[nb])][:, 1].min()), 1),
       round(float(v[np.unique(t[nb])][:, 0].max()), 1), round(float(v[np.unique(t[nb])][:, 1].max()), 1)])
# bridge 15 vertical values from iter13 vertical_audit
V = json.load(open(r"G:\workplace\westlake\yungu_blend_project\audit_iter13\data\vertical_audit.json", encoding="utf-8"))
for bb in V:
    if bb["bridge"] in (12, 15):
        print(bb["bridge"], [(e["end"], e["centre"], e["deck_z"], e["road_z"], e["step_m"], e["end_face_road_cov"], e["road_gap_m"]) for e in bb["ends"]], "zmin", bb.get("zmin_all"))
