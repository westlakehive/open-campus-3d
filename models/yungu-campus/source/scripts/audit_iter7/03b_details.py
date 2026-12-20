# -*- coding: utf-8 -*-
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
BASE = os.path.join(ROOT, "audit_iter6", "data")
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
objs0 = {o["name"]: o for o in json.load(open(os.path.join(BASE, "blend_meta.json"), encoding="utf-8"))["objects"]}
npz0 = np.load(os.path.join(BASE, "blend_meshes.npz"))


def mask(objs_, npz_, name, mats=None):
    o = objs_[name]; v = npz_[o["key"] + "_v"]; t = npz_[o["key"] + "_t"]
    if mats is not None:
        tm = npz_[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    x = (v[:, 0] - GX0) / RES; y = (GY1 - v[:, 1]) / RES
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


def ccl(mask_, min_px=20):
    m = mask_.copy(); H, W = m.shape; out = []
    ys, xs = np.nonzero(m)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if not m[sy, sx]: continue
        st = [(sy, sx)]; m[sy, sx] = False; n = 0; sxs = sysx = 0; x0 = x1 = sx; y0 = y1 = sy
        while st:
            cy, cx = st.pop(); n += 1; sxs += cx; sysx += cy
            x0 = min(x0, cx); x1 = max(x1, cx); y0 = min(y0, cy); y1 = max(y1, cy)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False; st.append((ny, nx))
        if n >= min_px:
            out.append({"m2": round(n * CELL, 1), "center": [round(float(GX0 + sxs / n * RES), 1), round(float(GY1 - sysx / n * RES), 1)],
                        "bbox": [round(float(GX0 + x0 * RES), 1), round(float(GY1 - y1 * RES), 1), round(float(GX0 + (x1 + 1) * RES), 1), round(float(GY1 - y0 * RES), 1)]})
    out.sort(key=lambda c: -c["m2"])
    return out


w_f = mask(objs, npz, "01 Water | design pool and revetments", {"water"})
w_0 = mask(objs0, npz0, "01 Water | design pool and revetments", {"water"})
new_w = w_f & ~w_0
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
road_f = np.zeros((GH, GW), bool)
for n in ROADS:
    road_f |= mask(objs, npz, n)
print("new water ∩ roads clusters:")
for c in ccl(new_w & road_f, 20)[:15]:
    print("  ", c)
# per object & material
for n in ROADS:
    o = objs[n]
    for mat in o["slots"]:
        if mat is None: continue
        try:
            mm = mask(objs, npz, n, {mat})
        except Exception as e:
            continue
        a = float((new_w & mm).sum()) * CELL
        if a > 0.5:
            print("   water∩", n, mat, round(a, 1), "m2; clusters", [(c["m2"], c["center"]) for c in ccl(new_w & mm, 10)[:4]])

# H1 road overlap
h1 = mask(objs, npz, "20 NE | colleges")
# isolate H1 island bbox from metrics
M7 = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
r7 = [r for r in M7 if r["object"] == "20 NE | colleges" and r["best_osm"] and str(r["best_osm"]["id"]) == "1086146163"][0]
bb = r7["bbox"]; ix0 = int((bb[0] - GX0) / RES); ix1 = int((bb[2] - GX0) / RES); iy0 = int((GY1 - bb[3]) / RES); iy1 = int((GY1 - bb[1]) / RES)
sub = h1[iy0:iy1, ix0:ix1] & road_f[iy0:iy1, ix0:ix1]
print("H1 bbox", bb, "road overlap clusters:")
cl = ccl(sub, 20)
for c in cl[:8]:
    print("  ", c)
for n in ROADS:
    o = objs[n]
    for mat in o["slots"]:
        if mat is None: continue
        mm = mask(objs, npz, n, {mat})[iy0:iy1, ix0:ix1]
        a = float((h1[iy0:iy1, ix0:ix1] & mm).sum()) * CELL
        if a > 0.5:
            print("   H1∩", n, mat, round(a, 1))
# H5 terraces road overlap
h5 = mask(objs, npz, "21 North | colleges")
r5 = [r for r in M7 if r["object"] == "21 North | colleges" and r["best_osm"] and str(r["best_osm"]["id"]) == "1089412880"][0]
bb = r5["bbox"]; ix0 = int((bb[0] - GX0) / RES); ix1 = int((bb[2] - GX0) / RES); iy0 = int((GY1 - bb[3]) / RES); iy1 = int((GY1 - bb[1]) / RES)
sub = h5[iy0:iy1, ix0:ix1] & road_f[iy0:iy1, ix0:ix1]
print("H5 bbox", bb, "road overlap:", round(float(sub.sum()) * CELL, 1), [(c["m2"], c["center"]) for c in ccl(sub, 10)[:6]])
