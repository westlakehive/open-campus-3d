# -*- coding: utf-8 -*-
"""Inspect connected islands of 03 Streets and paths near given regions."""
import json, sys, os
import numpy as np

DATA = r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))

def components(v, t, min_verts=3):
    nv = len(v)
    parent = np.arange(nv, dtype=np.int64)
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in t:
        ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
        if rb != ra: parent[rb] = ra
        if rc != ra: parent[rc] = ra
    for i in range(nv): parent[i] = find(i)
    roots, inv = np.unique(parent, return_inverse=True)
    tri_root = inv[t[:, 0]]
    out = []
    for r in range(len(roots)):
        tsel = t[tri_root == r]
        if len(tsel) < 2: continue
        vsel = np.unique(tsel)
        if len(vsel) < min_verts: continue
        out.append((r, v[vsel], tsel, vsel))
    return out

def tri_area(v, t):
    a = v[t[:, 0]]; b = v[t[:, 1]]; c = v[t[:, 2]]
    return 0.5 * np.abs((b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1]) - (c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]))

def report(objname, region=None):
    o = [x for x in meta["objects"] if x["name"] == objname][0]
    v = npz[o["key"] + "_v"].astype(np.float64)
    t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]
    slots = o["slots"]
    comps = components(v, t)
    print("OBJECT", objname, "islands", len(comps), "verts", len(v), "tris", len(t))
    for i, (r, vv, tt, vsel) in enumerate(comps):
        mn = vv[:, :2].min(axis=0); mx = vv[:, :2].max(axis=0)
        ar = tri_area(v, tt).sum()
        mats = {}
        for m in tm[np.isin(t[:, 0], vsel)]:
            nm = slots[int(m)] if int(m) < len(slots) else str(m)
            mats[nm] = mats.get(nm, 0) + 1
        if region is not None:
            x0, y0, x1, y1 = region
            if mx[0] < x0 or mn[0] > x1 or mx[1] < y0 or mn[1] > y1:
                continue
        print("  isl %3d verts %6d tris %6d bbox x %.1f..%.1f y %.1f..%.1f area %.1f mats %s" % (
            i, len(vsel), len(tt), mn[0], mx[0], mn[1], mx[1], ar, mats))

if __name__ == "__main__":
    regions = {
        "b14": (-335, -130, -285, -80),
        "b11": (-260, 130, -180, 160),
        "b13": (335, 45, 370, 140),
        "b12": (-185, 220, -115, 250),
        "b24": (160, -255, 210, -225),
        "b15": (-140, 265, -100, 295),
        "b04": (255, 10, 320, 35),
        "b17": (-145, 465, -60, 490),
    }
    which = sys.argv[1] if len(sys.argv) > 1 else None
    if which:
        report("03 Streets and paths", regions[which])
    else:
        for k, rg in regions.items():
            print("=== REGION", k, rg)
            report("03 Streets and paths", rg)
