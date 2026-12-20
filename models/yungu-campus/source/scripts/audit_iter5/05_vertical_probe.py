# -*- coding: utf-8 -*-
"""Explore bridge geometry: up-facing triangle z histogram, to design deck-top extraction."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA

meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
BRIDGES = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])

for bn in BRIDGES:
    o = objs[bn]
    v = npz[o["key"] + "_v"].astype(np.float64)
    t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]
    slots = o["slots"]
    a = v[t[:, 0]]; b = v[t[:, 1]]; c = v[t[:, 2]]
    n = np.cross(b - a, c - a)
    area = 0.5 * np.linalg.norm(n, axis=1)
    nz = np.where(area > 1e-9, n[:, 2] / np.maximum(1e-12, 2 * area), 0.0)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3.0
    up = (nz > 0.75) & (area > 0.05)
    zs = np.round(zc[up], 2)
    vals, cnt = np.unique(zs, return_counts=True)
    order = np.argsort(-cnt)[:6]
    mats = np.array([slots[int(i)] if int(i) < len(slots) else "?" for i in tm])
    print("%-22s upfaces %4d | top z: %s | z all %.2f..%.2f | area_tot %.0f" % (
        bn, int(up.sum()), "; ".join("%.2f(%d)" % (vals[i], cnt[i]) for i in order),
        v[:, 2].min(), v[:, 2].max(), area.sum()))
