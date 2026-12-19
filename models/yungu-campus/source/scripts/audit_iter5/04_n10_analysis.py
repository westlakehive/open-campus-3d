# -*- coding: utf-8 -*-
"""N10 options analysis: F16 stub geometry, connectivity north/east of F16, reroute length estimate, OSM context."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import geo_common
from geo_common import DATA, load_osm, osm_coords_to_blend, fit_affine, rasterize_xy

RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]


def mask(name):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


ROAD = np.zeros((GH, GW), bool)
for n in ROADS:
    ROAD |= mask(n)
BLD = mask("27 Dining halls")


def comp_at(mask, px, py):
    ix = int((px - GX0) / RES); iy = int((GY1 - py) / RES)
    m = mask.copy(); H, W = m.shape
    if not m[iy, ix]:
        # search nearest true pixel within 10 px
        found = False
        for r in range(1, 12):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if 0 <= iy + dy < H and 0 <= ix + dx < W and m[iy + dy, ix + dx]:
                        iy += dy; ix += dx; found = True; break
                if found: break
            if found: break
    if not m[iy, ix]:
        return None
    stack = [(iy, ix)]; m[iy, ix] = False
    n = 0; sxs = sysx = 0; minx = maxx = ix; miny = maxy = iy
    while stack:
        cy, cx = stack.pop(); n += 1; sxs += cx; sysx += cy
        minx = min(minx, cx); maxx = max(maxx, cx); miny = min(miny, cy); maxy = max(maxy, cy)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                m[ny, nx] = False; stack.append((ny, nx))
    return {"area_m2": round(n * CELL, 1), "center": [round(GX0 + (sxs / n) * RES, 1), round(GY1 - (sysx / n) * RES, 1)],
            "bbox": [round(GX0 + minx * RES, 1), round(GY1 - maxy * RES, 1), round(GX0 + (maxx + 1) * RES, 1), round(GY1 - miny * RES, 1)]}


out = {}
stub = comp_at(ROAD, -300.2, 186.7)
out["stub"] = stub
print("stub comp:", stub)
# what road cells exist just north of F16 (y 210.5..216) near x -310..-285?
def road_frac(x0, x1, y0, y1):
    ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
    return round(float(ROAD[iy0:iy1, ix0:ix1].mean()), 3)
out["road_frac"] = {"north_of_F16_x300_y212_218": road_frac(-310, -285, 212, 218),
                    "east_of_F16_x293_285_y195_210": road_frac(-293, -285, 195, 210),
                    "west_of_F16_x372_365_y195_210": road_frac(-372, -365, 195, 210),
                    "south_of_stub_x303_297_y183_186": road_frac(-303, -297, 183, 186)}
# nearest road north of F16 from stub head
ys, xs = np.nonzero(ROAD)
pts = np.c_[GX0 + xs * RES, GY1 - ys * RES]
if stub:
    bx0, by0, bx1, by1 = stub["bbox"]
    out["stub_head_north_gap"] = {"head_y": by1, "F16_north_wall": 210.25,
                                  "north_gap_m": round(210.25 - by1, 1)}
    north = pts[(pts[:, 1] > 210.5) & (pts[:, 0] > -320) & (pts[:, 0] < -280)]
    if len(north):
        d = np.hypot(north[:, 0] + 300.2, north[:, 1] - by1)
        k = int(d.argmin())
        out["nearest_north_road"] = {"point": [round(float(north[k, 0]), 1), round(float(north[k, 1]), 1)],
                                    "dist_from_stub_head": round(float(d[k]), 1)}
# F16 geometry
b = mask("27 Dining halls")
ys, xs = np.nonzero(b)
out["dining_mask_note"] = "27 Dining halls includes all its islands; F16 bbox from metrics_buildings"
BLD16 = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
for r in BLD16:
    if r["object"] == "27 Dining halls" and r["best_osm"] and str(r["best_osm"]["id"]) == "1087909154":
        out["F16"] = {"bbox": r["bbox"], "center": r["center"]}
# OSM roads near F16
fit = fit_affine(); osm = load_osm()
roads = []
for f in osm:
    if f.get("kind") != "road":
        continue
    xy = osm_coords_to_blend(f["coords"], fit)
    if xy[:, 0].max() < -330 or xy[:, 0].min() > -250 or xy[:, 1].max() < 150 or xy[:, 1].min() > 240:
        continue
    t = f["tags"]
    roads.append({"id": f["id"], "hw": t.get("highway"), "name": t.get("name"),
                  "bbox": [round(float(xy[:, 0].min()), 1), round(float(xy[:, 1].min()), 1), round(float(xy[:, 0].max()), 1), round(float(xy[:, 1].max()), 1)]})
out["osm_roads_near_F16"] = roads
json.dump(out, open(os.path.join(DATA, "n10_analysis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("osm_roads_near_F16",)}, ensure_ascii=False)[:1200])
print("OSM roads near F16:", len(roads))
for r in roads[:12]:
    print("  ", r)
