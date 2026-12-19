# -*- coding: utf-8 -*-
"""Compute the R01 local y-warp table: for each x (0.25 m), delta_y that moves the
riverside band so its north edge sits >=1.8 m south of the OSM water south boundary.
Output: fix/work/r01_warp.json  {"x0":..., "dx":0.25, "delta":[...]}"""
import sys, json, os
import numpy as np

sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit\scripts")
from geo_common import fit_affine, load_osm, osm_coords_to_blend, point_in_poly

OUT = r"G:\workplace\westlake\yungu_blend_project\fix\work\r01_warp.json"
fit = fit_affine(save=False)
osm = load_osm()
waters = []
for f in osm:
    if f.get("kind") != "water": continue
    if f.get("tags", {}).get("natural") != "water": continue
    xy = osm_coords_to_blend(f["coords"], fit)
    if xy[:, 0].max() < -460 or xy[:, 0].min() > -370: continue
    if xy[:, 1].max() < -130 or xy[:, 1].min() > -90: continue
    waters.append(xy)
print("water polys used:", len(waters))

X0, X1, DX = -452.0, -378.0, 0.25
xs = np.arange(X0, X1 + DX, DX)
ys = np.arange(-125.0, -95.0, 0.05)
shore = np.full(len(xs), np.nan)
for i, x in enumerate(xs):
    mask = np.zeros(len(ys), bool)
    for xy in waters:
        mask |= point_in_poly(np.full(len(ys), x), ys, xy)
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        continue
    # south boundary of the water in the river band: the smallest y that is water
    shore[i] = ys[idx.min()]

# raw target: band north edge (-112.3) must land <= shore - 1.8  -> delta = shore - 1.8 - (-112.3) = shore + 110.5
raw = np.where(np.isnan(shore), np.nan, np.minimum(0.0, shore + 110.5))
# fill nan by nearest previous value
last = np.nan
for i in range(len(raw)):
    if np.isnan(raw[i]):
        raw[i] = last if not np.isnan(last) else 0.0
    last = raw[i]
# x taper: 0 at -448.5 -> 1 at -444.5 ; 1 at -388.5 -> 0 at -382.5
tx = np.clip((xs - (-448.5)) / 4.0, 0, 1)
tx = np.where(xs > -388.5, np.clip(1 - (xs - (-388.5)) / 6.0, 0, 1), tx)
delta = raw * tx
# smooth with a mild moving average (window 3 m)
k = 13
pad = np.pad(delta, k // 2, mode="edge")
delta = np.convolve(pad, np.ones(k) / k, mode="valid")
json.dump({"x0": float(X0), "dx": float(DX), "delta": [round(float(d), 4) for d in delta],
           "shore": [None if np.isnan(s) else round(float(s), 3) for s in shore]},
          open(OUT, "w", encoding="utf-8"))
print("wrote", OUT)
for x in (-448, -446, -444, -442, -440, -436, -430, -426, -422, -418, -410, -400, -392, -388, -386, -384, -382):
    i = int(round((x - X0) / DX))
    print("x=%7.1f shore=%s delta=%.2f" % (x, shore[i], delta[i]))
