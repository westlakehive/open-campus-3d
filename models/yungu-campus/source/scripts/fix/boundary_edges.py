# -*- coding: utf-8 -*-
"""Print boundary edges of a mesh (from npz) inside a bbox, as coordinate pairs."""
import json, sys, os
import numpy as np

DATA = r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))

def boundary_edges(v, t):
    # edges appearing exactly once
    e = np.concatenate([t[:, [0,1]], t[:, [1,2]], t[:, [2,0]]], axis=0)
    e = np.sort(e, axis=1)
    uniq, cnt = np.unique(e, axis=0, return_counts=True)
    be = uniq[cnt == 1]
    return be

def show(objname, x0, y0, x1, y1):
    o = [x for x in meta["objects"] if x["name"] == objname][0]
    v = npz[o["key"]+"_v"].astype(np.float64)
    t = npz[o["key"]+"_t"]
    be = boundary_edges(v, t)
    a = v[be[:,0], :2]; b = v[be[:,1], :2]
    sel = ((a[:,0]>=x0)&(a[:,0]<=x1)&(a[:,1]>=y0)&(a[:,1]<=y1)) | ((b[:,0]>=x0)&(b[:,0]<=x1)&(b[:,1]>=y0)&(b[:,1]<=y1))
    be = be[sel]
    print("boundary edges in box:", len(be))
    # chain them
    adj = {}
    for i, (p, q) in enumerate(be):
        adj.setdefault(int(p), []).append((int(q), i))
        adj.setdefault(int(q), []).append((int(p), i))
    used = set()
    chains = []
    for start in sorted(adj.keys()):
        if all(i in used for _, i in adj[start]): continue
        chain = [start]
        cur = start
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
        pts = v[ch, :2]
        L = np.hypot(np.diff(pts[:,0]), np.diff(pts[:,1])).sum()
        print("chain n=%d len=%.1f" % (len(ch), L))
        print("  ", " ".join("(%.2f,%.2f)" % (p[0], p[1]) for p in pts))

if __name__ == "__main__":
    obj = sys.argv[1]
    x0, y0, x1, y1 = [float(x) for x in sys.argv[2:6]]
    show(obj, x0, y0, x1, y1)
