# -*- coding: utf-8 -*-
"""Draw road-island closeup around a region from the audit npz, with OSM route/water lines."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit\scripts")
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend

DATA = r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
fit = fit_affine(save=False)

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
    tri_root = inv[t[:, 0]]
    return inv, tri_root

COLORS = [(255,80,80),(80,255,80),(80,160,255),(255,255,80),(255,80,255),(80,255,255),
          (255,160,80),(160,80,255),(160,255,160),(255,200,200),(200,200,255),(255,255,255)]

def draw_region(objname, region, outpath, scale=6.0, title=""):
    x0, y0, x1, y1 = region
    W = int((x1-x0)*scale); H = int((y1-y0)*scale)
    im = Image.new("RGB", (W, H), (25, 25, 30))
    d = ImageDraw.Draw(im)
    # satellite background
    try:
        r = Raster("z19", fit)
        base = r.img()
        px0, py1 = r.xy_to_px(np.array([x0]), np.array([y0]))
        px1, py0 = r.xy_to_px(np.array([x1]), np.array([y1]))
        bx0, by0, bx1, by1 = int(max(0, min(px0))), int(max(0, min(py0))), int(min(r.W, max(px1))), int(min(r.H, max(py1)))
        if bx1 > bx0 and by1 > by0:
            crop = base.crop((bx0, by0, bx1, by1)).resize((W, H), Image.LANCZOS)
            im.paste(crop)
            im = Image.blend(im, Image.new("RGB", (W, H), (25, 25, 30)), 0.35)
            d = ImageDraw.Draw(im)
    except Exception as e:
        print("bg fail", e)
    o = [x for x in meta["objects"] if x["name"] == objname][0]
    v = npz[o["key"] + "_v"].astype(np.float64)
    t = npz[o["key"] + "_t"]
    tm = npz[o["key"] + "_tm"]
    slots = o["slots"]
    inv, tri_root = components(v, t)
    sel = (v[:, 0] >= x0-2) & (v[:, 0] <= x1+2) & (v[:, 1] >= y0-2) & (v[:, 1] <= y1+2)
    used = np.unique(tri_root[sel[t[:, 0]] | sel[t[:, 1]] | sel[t[:, 2]]])
    legend = []
    for r_ in used:
        tt = t[tri_root == r_]
        for tri in tt:
            pts = []
            for vi in tri:
                pts.append(((v[vi, 0]-x0)*scale, (y1-v[vi, 1])*scale))
            m = slots[int(tm[len(tt)-1])] if False else None
            d.polygon(pts, outline=None, fill=None)
        # draw edges of triangles as lines is heavy; draw wireframe faint
        for tri in tt:
            pts = [((v[vi,0]-x0)*scale, (y1-v[vi,1])*scale) for vi in tri]
            d.polygon(pts, outline=COLORS[int(r_) % len(COLORS)])
        vs = np.unique(tt)
        mn = v[vs][:, :2].min(axis=0); mx = v[vs][:, :2].max(axis=0)
        legend.append((int(r_), mn[0], mx[0], mn[1], mx[1]))
    # OSM overlay
    f = load_osm()
    for feat in f:
        k = feat.get("kind")
        if k not in ("road", "water", "building"):
            continue
        xy = osm_coords_to_blend(feat["coords"], fit)
        if xy[:,0].max() < x0 or xy[:,0].min() > x1 or xy[:,1].max() < y0 or xy[:,1].min() > y1:
            continue
        pts = [((p[0]-x0)*scale, (y1-p[1])*scale) for p in xy]
        cols = {"road": (0, 255, 0), "water": (255, 255, 255), "building": (255, 170, 0)}
        d.line(pts + ([pts[0]] if k != "road" else []), fill=cols[k], width=2)
    for i, (r_, a, b, c, e) in enumerate(legend):
        d.text((8, 8 + i*16), "isl %d x %.1f..%.1f y %.1f..%.1f col %s" % (r_, a, b, c, e, COLORS[r_ % len(COLORS)]), fill=COLORS[r_ % len(COLORS)])
    if title:
        d.rectangle([0, 0, 12*len(title)+16, 22], fill=(0,0,0))
        d.text((6, 4), title, fill=(255,255,255))
    im.save(outpath, quality=92)
    print("wrote", outpath, "islands", [l[0] for l in legend])

if __name__ == "__main__":
    regions = {
        "b14": (-335, -125, -285, -80),
        "b11": (-260, 130, -180, 160),
        "b13": (335, 45, 370, 140),
        "b12": (-185, 220, -115, 250),
        "b24": (160, -255, 210, -225),
        "b15": (-140, 265, -100, 295),
        "b04": (255, 5, 320, 40),
        "b17": (-145, 465, -60, 490),
    }
    which = sys.argv[1]
    out = r"G:\workplace\westlake\yungu_blend_project\fix\overlays\islands_%s.png" % which
    draw_region("03 Streets and paths", regions[which], out, scale=10.0, title="road islands %s" % which)
