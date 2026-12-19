# -*- coding: utf-8 -*-
"""iter14: (a) bridge end summary; (b) red-path z profile along walk; (c) path endpoints at water; (d) what is at frames 210/251/256."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000; CELL = RES * RES

# (a) bridges from iter13 vertical audit
V = json.load(open(os.path.join(ROOT, "audit_iter13", "data", "vertical_audit.json"), encoding="utf-8"))
vs = [(b["bridge"], [(e["end"], round(e["step_m"], 3), round(e["end_face_road_cov"], 2), e["deck_z"]) for e in b["ends"]]) for b in V]
print("bridge steps/cov:")
for x in vs:
    print("  ", x)

# (b) walkway z profile
cams = json.load(open(os.path.join(DATA, "walk_cams.json"), encoding="utf-8"))["cams"]
print("\nwalk profile (seg: nwp, z min/max):")
byseg = {}
for c in cams:
    byseg.setdefault(c["seg"], []).append(c["p"][2])
for s, zs in byseg.items():
    print("  seg", s, len(zs), round(min(zs), 2), round(max(zs), 2), "flags:", [i for i, z in enumerate(zs) if i > 0 and i < len(zs) - 1 and z > zs[i - 1] + 0.4 and z > zs[i + 1] + 0.4])

# (c) red/paving mask endpoints near water
W = np.zeros((GH, GW), bool)
o = objs["01 Water | design pool and revetments"]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]
sel = np.array([o["slots"][int(i)] == "water" for i in tm])
W = rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t[sel]], GW, GH)

def m_of(name, mats):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]
    sl = o["slots"]
    t2 = t[np.array([sl[int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t2], GW, GH)

P = m_of("03 Streets and paths", {"red"}) | m_of("03 Library | north seats and island promenade", {"paving", "red"})
# erosion-like: path cells whose 5x5 neighbourhood has < 12 path cells -> narrow ends
from numpy.lib.stride_tricks import sliding_window_view
k = 5
pad = np.pad(P.astype(np.int16), k // 2, mode="constant")
cnt = np.zeros_like(P, dtype=np.int16)
for dy in range(k):
    for dx in range(k):
        cnt += pad[dy:dy + GH, dx:dx + GW]
end = P & (cnt < 14)
ys, xs = np.nonzero(end)
print("\npath narrow-end cells:", len(xs))
# cluster & near water?
if len(xs):
    d = {}
    for y, x in zip(ys.tolist(), xs.tolist()):
        d.setdefault((x // 24, y // 24), []).append((x, y))
    for kk, vv in list(d.items())[:30]:
        xx = int(np.mean([p[0] for p in vv])); yy = int(np.mean([p[1] for p in vv]))
        near = W[max(0, yy - 8):yy + 8, max(0, xx - 8):xx + 8].any()
        if near:
            print("  end near water at", [round(GX0 + xx * RES, 1), round(GY1 - yy * RES, 1)], "cells", len(vv))

# (d) frames 210/251/256 positions
for i in (210, 251, 256):
    c = cams[i]
    print("\nframe", i, c["p"])
    px_, py_ = c["p"][0], c["p"][1]
    for n, oo in objs.items():
        if "collections" in oo and any("04" in cc or "05" in cc or "06" in cc or "10" in cc for cc in oo["collections"]):
            pass
    # building bboxes from metrics
    M = json.load(open(os.path.join(DATA, "metrics_buildings.json"), encoding="utf-8"))
    hits = [r["object"] for r in M if r["bbox"][0] <= px_ <= r["bbox"][2] and r["bbox"][1] <= py_ <= r["bbox"][3]]
    print("  in building bbox:", hits)
