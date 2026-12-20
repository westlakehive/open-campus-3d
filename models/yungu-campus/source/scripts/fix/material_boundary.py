# -*- coding: utf-8 -*-
"""Print boundary chains of a material-filtered sub-mesh of 03 Streets and paths in a bbox."""
import json, sys, os
import numpy as np

DATA = r"G:\workplace\westlake\yungu_blend_project\fix\work\orig"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
o = [x for x in meta["objects"] if x["name"] == "03 Streets and paths"][0]
v = npz[o["key"] + "_v"].astype(np.float64)
t = npz[o["key"] + "_t"]
tm = npz[o["key"] + "_tm"]
slots = o["slots"]

def dump(mat, x0, y0, x1, y1):
    mi = slots.index(mat)
    tt = t[tm == mi]
    cen = v[tt].mean(axis=1)
    # keep triangles connected to the region: those whose centroid in expanded box
    sel = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1)
    sub = tt[sel]
    e = np.concatenate([sub[:, [0, 1]], sub[:, [1, 2]], sub[:, [2, 0]]], axis=0)
    e = np.sort(e, axis=1)
    uniq, cnt = np.unique(e, axis=0, return_counts=True)
    be = uniq[cnt == 1]
    adj = {}
    for i, (p, q) in enumerate(be):
        adj.setdefault(int(p), []).append((int(q), i))
        adj.setdefault(int(q), []).append((int(p), i))
    used = set(); chains = []
    for start in sorted(adj.keys()):
        if all(i in used for _, i in adj[start]): continue
        chain = [start]; cur = start
        while True:
            nxt = None
            for q, i in adj[cur]:
                if i not in used:
                    used.add(i); nxt = q; break
            if nxt is None: break
            chain.append(nxt); cur = nxt
        chains.append(chain)
    for ch in chains:
        if len(ch) < 2: continue
        pts = v[ch, :2]; zs = v[ch, 2]
        L = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])).sum()
        print("mat=%s n=%d len=%.1f z=%.3f..%.3f" % (mat, len(ch), L, zs.min(), zs.max()))
        print("   ", " ".join("(%.2f,%.2f,%.2f)" % (p[0], p[1], z) for p, z in zip(pts, zs)))

if __name__ == "__main__":
    mat = sys.argv[1]
    x0, y0, x1, y1 = [float(x) for x in sys.argv[2:6]]
    dump(mat, x0, y0, x1, y1)
