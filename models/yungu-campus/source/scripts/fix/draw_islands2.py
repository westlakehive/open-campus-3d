# -*- coding: utf-8 -*-
"""Draw filled road-island closeup around a region (no satellite), with OSM lines."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit\scripts")
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend

DATA = r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
fit = fit_affine(save=False)

COLORS = [(255,80,80),(80,255,80),(80,160,255),(255,255,80),(255,80,255),(80,255,255),
          (255,160,80),(160,80,255),(160,255,160),(255,200,200),(200,200,255),(255,255,255)]

def components(v, t):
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
    return inv, inv[t[:, 0]]

def draw(objname, region, outpath, scale=18.0, only=None):
    x0, y0, x1, y1 = region
    W = int((x1-x0)*scale); H = int((y1-y0)*scale)
    im = Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(im)
    o = [x for x in meta["objects"] if x["name"] == objname][0]
    v = npz[o["key"] + "_v"].astype(np.float64)
    t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]
    slots = o["slots"]
    inv, tri_root = components(v, t)
    sel = (v[:, 0] >= x0-3) & (v[:, 0] <= x1+3) & (v[:, 1] >= y0-3) & (v[:, 1] <= y1+3)
    used = np.unique(tri_root[sel[t[:, 0]] | sel[t[:, 1]] | sel[t[:, 2]]])
    info = []
    for r_ in used:
        tt = t[tri_root == r_]
        vs = np.unique(tt)
        mn = v[vs][:, :2].min(axis=0); mx = v[vs][:, :2].max(axis=0)
        mats = {}
        for ti in tt[:0]:
            pass
        col = COLORS[int(r_) % len(COLORS)]
        for tri in tt:
            pts = [((v[vi,0]-x0)*scale, (y1-v[vi,1])*scale) for vi in tri]
            d.polygon(pts, fill=col, outline=None)
        info.append((int(r_), len(tt), mn[0], mx[0], mn[1], mx[1],
                     np.unique(tm[np.searchsorted(tt, tt)]) if False else None))
    # OSM overlay
    f = load_osm()
    for feat in f:
        k = feat.get("kind")
        if k not in ("road", "water"):
            continue
        xy = osm_coords_to_blend(feat["coords"], fit)
        if xy[:,0].max() < x0 or xy[:,0].min() > x1 or xy[:,1].max() < y0 or xy[:,1].min() > y1:
            continue
        pts = [((p[0]-x0)*scale, (y1-p[1])*scale) for p in xy]
        cols = {"road": (0, 255, 0), "water": (255, 255, 255)}
        d.line(pts + ([pts[0]] if k != "road" else []), fill=cols[k], width=2)
    # grid every 5 m
    for gx in range(int(np.ceil(x0/5))*5, int(x1)+1, 5):
        d.line([((gx-x0)*scale, 0), ((gx-x0)*scale, H)], fill=(60,60,60), width=1)
        d.text(((gx-x0)*scale+2, 2), str(gx), fill=(180,180,180))
    for gy in range(int(np.ceil(y0/5))*5, int(y1)+1, 5):
        d.line([(0, (y1-gy)*scale), (W, (y1-gy)*scale)], fill=(60,60,60), width=1)
        d.text((2, (y1-gy)*scale+2), str(gy), fill=(180,180,180))
    for i, (r_, n, a, b, c, e, _m) in enumerate(info):
        d.text((8, 24 + i*15), "isl %d tris %d  x %.1f..%.1f y %.1f..%.1f  %s" % (r_, n, a, b, c, e, COLORS[r_ % len(COLORS)]), fill=COLORS[r_ % len(COLORS)])
    im.save(outpath)
    print("wrote", outpath, [(r_, round(a,1), round(b,1), round(c,1), round(e,1)) for r_, n, a, b, c, e, _ in info])

if __name__ == "__main__":
    region = tuple(float(x) for x in sys.argv[2:6])
    scale = float(sys.argv[6]) if len(sys.argv) > 6 else 18.0
    draw("03 Streets and paths", region, sys.argv[1], scale)
