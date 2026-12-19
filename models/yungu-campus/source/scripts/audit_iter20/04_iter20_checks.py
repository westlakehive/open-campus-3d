# -*- coding: utf-8 -*-
"""iter20: bridge-approach 2m |dz|, cluster profiles, promenade components, M02/M08 water-cell boundary stats."""
import json, os, sys
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
MB = {b["id"]: b for b in json.load(open(os.path.join(DATA, "metrics_bridges.json"), encoding="utf-8"))}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
RZ = np.load(os.path.join(DATA, "paving_ztop_iter18.npy")) if os.path.exists(os.path.join(DATA, "paving_ztop_iter18.npy")) else None
if RZ is None:
    RZ = np.load(os.path.join(DATA, "streets_ztop_iter19.npy"))
out = {}


def q(rz, x, y):
    ix = int((x - GX0) / RES); iy = int((GY1 - y) / RES)
    if not (0 <= ix < GW and 0 <= iy < GH):
        return None
    v = float(rz[iy, ix]); return None if v < -100 else v

# (1) bridge approach bands: along the bridge axis extended 2 m outward from each end; max |dz| per 0.25 & mean slope
appr = []
for i in range(1, 25):
    eA = np.array(MB[i]["endA"]); eB = np.array(MB[i]["endB"]); d = (eB - eA) / (np.hypot(*(eB - eA)) + 1e-9)
    for tag, e, s in (("A", eA, -1), ("B", eB, 1)):
        zs = []
        for t in np.arange(0.25, 2.01, 0.25):
            p = e + s * d * t
            z = q(RZ, p[0], p[1])
            zs.append(None if z is None else float(z))
        zz = np.array([np.nan if z is None else z for z in zs], dtype=float)
        fin = zz[np.isfinite(zz)]
        if len(fin) < 3:
            continue
        dz = np.abs(np.diff(fin))
        appr.append({"bridge": i, "end": tag, "n": int(len(fin)), "max_dz_0p25": round(float(dz.max()), 3), "mean_slope_pct": round(float(np.mean(np.abs(np.diff(fin)) / 0.25 * 100)), 1),
                     "first": round(float(fin[0]), 2), "last": round(float(fin[-1]), 2)})
appr.sort(key=lambda r: -r["max_dz_0p25"])
out["approach_bands"] = appr
print("approach top:", appr[:10])

# (2) cluster profiles (x or y lines through the cluster)
prof = {}
for tag, (cx, cy, axis) in {"A_-438_-90": (-438, -90, "y"), "B_506_-258": (506, -258, "y"), "C_478_-290": (478, -290, "x"), "D_-206_-158": (-206, -158, "x"), "E_-438_-88_x": (-438, -88, "x")}.items():
    if axis == "y":
        pts = [(cx, y) for y in np.arange(cy - 6, cy + 6.01, 0.5)]
    else:
        pts = [(x, cy) for x in np.arange(cx - 6, cx + 6.01, 0.5)]
    seq = [(round(p[0], 1), round(p[1], 1), None if q(RZ, p[0], p[1]) is None else round(q(RZ, p[0], p[1]), 3)) for p in pts]
    fin = [s[2] for s in seq if s[2] is not None]
    prof[tag] = {"seq": seq, "max_dz_0p5": round(float(np.max(np.abs(np.diff(fin)))), 3) if len(fin) > 1 else None}
    print(tag, "max dz/0.5:", prof[tag]["max_dz_0p5"], [s[2] for s in seq])
out["cluster_profiles"] = prof

# (3) promenade components
def mask(name, mats=None):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t], GW, GH)
for nam in ("03 Library | north seats and island promenade", "03 Science | waterside terraces", "03 South | reflecting pool and square"):
    M = mask(nam); m = M.copy(); comps = []
    ys, xs = np.nonzero(m)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if not m[sy, sx]: continue
        st = [(sy, sx)]; m[sy, sx] = False; n = 0; sxs = sysx = 0
        while st:
            cy2, cx2 = st.pop(); n += 1; sxs += cx2; sysx += cy2
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy2 + dy, cx2 + dx
                if 0 <= ny < GH and 0 <= nx < GW and m[ny, nx]: m[ny, nx] = False; st.append((ny, nx))
        if n >= 4:
            comps.append((round(n * CELL, 1), round(float(GX0 + sxs / n * RES), 1), round(float(GY1 - sysx / n * RES), 1)))
    comps.sort(reverse=True)
    out["components_" + nam] = {"n": len(comps), "top": comps[:8], "tiny": sum(1 for c in comps if c[0] < 2.0)}
    print(nam, "components", len(comps), comps[:5], "tiny(<2m2):", sum(1 for c in comps if c[0] < 2.0))

# (4) M02/M08 water cells boundary stats
o = objs["01 Water | design pool and revetments"]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]
sel = np.array([o["slots"][int(i)] == "water" for i in tm])
W = rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t[sel]], GW, GH)
box = {"M02": (-185, -163, -242, -226), "M08": (-245, -220, -165, -140)}
wout = {}
for tag, (x0, x1, y0, y1) in box.items():
    ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
    sub = W[iy0:iy1, ix0:ix1]
    er = sub.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0: continue
            er &= np.roll(np.roll(sub, dy, 0), dx, 1)
    bnd = int((sub & ~er).sum())
    # 1m-cell pattern: count runs on boundary rows (steps)
    rows = np.diff(sub.astype(int), axis=1); cols = np.diff(sub.astype(int), axis=0)
    wout[tag] = {"water_m2_in_box": round(float(sub.sum()) * CELL, 1), "boundary_cells": bnd, "boundary_m": round(bnd * RES, 1),
                 "row_edge_transitions": int((np.abs(rows) > 0).sum()), "col_edge_transitions": int((np.abs(cols) > 0).sum())}
    print(tag, wout[tag])
out["water_jag"] = wout
json.dump(out, open(os.path.join(DATA, "iter20_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print("WROTE iter20_checks.json")
