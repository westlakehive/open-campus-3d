# -*- coding: utf-8 -*-
"""Precompute N07 flip list: horizontal deck-material faces (asphalt/paving/slate) that are the
topmost surface at their centroid and currently face down (nz<0).
usage: prep_n07.py <workdir> <out.json>"""
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw

workdir, outjson = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(workdir, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(workdir, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
DECK = {"asphalt", "paving", "slate"}
BRIDGES = [5, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]  # 24 already fixed in step01
RES = 0.5
out = {}
for n in BRIDGES:
    name = "04 Bridges | %02d" % n
    o = objs[name]
    v = npz[o["key"] + "_v"].astype(float); t = npz[o["key"] + "_t"]; tm = npz[o["key"] + "_tm"]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b - a, c - a)
    ar = 0.5 * np.linalg.norm(nn, axis=1)
    nz = np.where(ar > 1e-12, nn[:, 2] / (2 * ar + 1e-12), 0.0)
    cen = (a + b + c) / 3.0
    mats = np.array([o["slots"][int(i)] if int(i) < len(o["slots"]) else "" for i in tm])
    sel = np.isin(mats, list(DECK)) & (np.abs(nz) > 0.5) & (ar > 0.03)
    idx = np.nonzero(sel)[0]
    if len(idx) == 0:
        out[str(n)] = []
        continue
    xs = v[:, 0]; ys = v[:, 1]
    x0 = xs.min() - 1; y0 = ys.min() - 1
    W = int(math.ceil((xs.max() - x0) / RES)) + 2; H = int(math.ceil((ys.max() - y0) / RES)) + 2
    im = Image.new("F", (W, H), -1000.0); d = ImageDraw.Draw(im)
    order = idx[np.argsort(cen[idx, 2])]
    for i in order:
        p = [((v[vi, 0] - x0) / RES, (v[vi, 1] - y0) / RES) for vi in t[i]]
        d.polygon(p, fill=float(cen[i, 2]))
    top = np.array(im, dtype=np.float32)
    flips = []
    cnt_down = 0
    for i in idx:
        if nz[i] >= 0:
            continue
        cnt_down += 1
        ix = int((cen[i, 0] - x0) / RES); iy = int((cen[i, 1] - y0) / RES)
        if 0 <= ix < W and 0 <= iy < H:
            tz = top[iy, ix]
            if tz - cen[i, 2] <= 0.2:
                flips.append([round(float(cen[i, 0]), 2), round(float(cen[i, 1]), 2), round(float(cen[i, 2]), 2)])
    out[str(n)] = flips
    print("%02d: horiz deck faces %4d  down %4d  -> flip(top) %4d" % (n, len(idx), cnt_down, len(flips)))
json.dump(out, open(outjson, "w", encoding="utf-8"))
print("WROTE", outjson)
