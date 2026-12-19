# -*- coding: utf-8 -*-
"""Detail on bridge 24 / 11 / 14 / 03: road z profiles and approach contact; also leftover checks."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000
roadz = np.load(os.path.join(DATA, "road_ztop.npy"))
terz = np.load(os.path.join(DATA, "terrain_ztop.npy"))
V = {b["bridge"]: b for b in json.load(open(os.path.join(DATA, "vertical_audit.json"), encoding="utf-8"))}
M = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}


def rz(x, y):
    ix = int(round((x - GX0) / RES)); iy = int(round((GY1 - y) / RES))
    if 0 <= ix < GW and 0 <= iy < GH:
        v = float(roadz[iy, ix])
        return None if v < -100 else round(v, 3)
    return None


def tz(x, y):
    ix = int(round((x - GX0) / RES)); iy = int(round((GY1 - y) / RES))
    if 0 <= ix < GW and 0 <= iy < GH:
        v = float(terz[iy, ix])
        return None if v < -100 else round(v, 3)
    return None


out = {}
for n, prof in (("24", "x"), ("11", "x"), ("14", "y"), ("3", "diag")):
    b = V[int(n)]
    ends = {e["end"]: e for e in b["ends"]}
    rec = {"bridge": int(n), "ends": ends, "profile": []}
    if n == "24":
        # west->east along y=-241
        for x in np.arange(150, 212.01, 2.0):
            rec["profile"].append([float(x), rz(x, -241.0), tz(x, -241.0)])
    elif n == "11":
        for x in np.arange(-258, -170.01, 2.0):
            rec["profile"].append([float(x), rz(x, 141.25), tz(x, 141.25)])
    elif n == "14":
        for y in np.arange(-126, -78.01, 2.0):
            rec["profile"].append([float(y), rz(-300.88, y), tz(-300.88, y)])
    else:
        for f in np.arange(-0.05, 1.05, 0.05):
            p = np.array(M[3]["endA"]) * (1 - f) + np.array(M[3]["endB"]) * f
            rec["profile"].append([round(float(f), 2), rz(p[0], p[1]), tz(p[0], p[1])])
    out[n] = rec

# leftover checks on the final baseline
R = json.load(open(os.path.join(DATA, "metrics_roads.json"), encoding="utf-8"))
RF = json.load(open(os.path.join(DATA, "metrics_roads_followup.json"), encoding="utf-8"))
BLD = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
rest = {}
st = R["objects"]["03 Streets and paths"]
rest["roads_osm_water_m2"] = st["water_osm_m2"]
rest["r01_cluster_m2"] = [c for c in st["clusters_water"] if abs(c["center"][0] + 434.2) < 3 and abs(c["center"][1] + 118.6) < 3]
rest["g2_road_overlap_cluster"] = [c for c in RF["03 Streets and paths|asphalt|blend_bldg"] if abs(c["center"][0] + 299.0) < 3 and abs(c["center"][1] - 470.4) < 3]
rest["rg07_clusters"] = [c for c in RF["03 Streets and paths|asphalt|blend_bldg"] if abs(c["center"][0] + 417.9) < 3 or abs(c["center"][0] + 402.4) < 3]
rest["bridge4_endB_road_dist"] = M[4]["endB_road_dist_m"]
rest["bridge13_red_in_proj_m2"] = None
for r in BLD:
    if r["object"].startswith("10 E4") and r["best_osm"] and str(r["best_osm"]["id"]) == "1044735122":
        rest["e4_north"] = {"center": r["center"], "iou": r["union_iou"], "offset_m": r["offset_m"], "area": r["area_m2"]}
json.dump({"profiles": out, "leftovers": rest}, open(os.path.join(DATA, "detail_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in ("24", "11", "14"):
    print("== bridge", n, "profile (coord, road_z, terrain_z):")
    print("  ", [(round(p[0], 1), p[1], p[2]) for p in out[n]["profile"]])
print("== bridge 03 ends:", out["3"]["ends"])
print("leftovers:", rest)
