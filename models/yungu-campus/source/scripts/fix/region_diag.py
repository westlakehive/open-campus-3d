# -*- coding: utf-8 -*-
"""Region diagnostics: satellite + blend meshes (by material) + OSM, at given bbox.
usage: region_diag.py out.png x0 y0 x1 y1 [scale_px_per_m] [objfilter]"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit\scripts")
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend, rasterize_xy, mask_boundary, paint

DATA = r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
fit = fit_affine(save=False)

def region_origin(x0, y0, x1, y1, res):
    W = int(round((x1-x0)/res)); H = int(round((y1-y0)/res))
    xs = x0 + (np.arange(W)+0.5)*res
    ys = y1 - (np.arange(H)+0.5)*res
    return W, H, xs, ys

def tris_of(name):
    o = [x for x in meta["objects"] if x["name"] == name][0]
    return o, npz[o["key"]+"_v"].astype(np.float64), npz[o["key"]+"_t"], npz[o["key"]+"_tm"]

def rast(v, t, W, H, x0, y1, res, mask_tri=None):
    if mask_tri is not None:
        t = t[mask_tri]
    if len(t) == 0: return np.zeros((H, W), bool)
    px = (v[:,0]-x0)/res - 0.5
    py = (y1-v[:,1])/res - 0.5
    from PIL import Image as I, ImageDraw as D
    im = I.new("1", (W, H), 0)
    d = D.Draw(im)
    for tri in t:
        d.polygon([(px[tri[0]], py[tri[0]]), (px[tri[1]], py[tri[1]]), (px[tri[2]], py[tri[2]])], fill=1)
    return np.array(im, dtype=bool)

def main():
    out = sys.argv[1]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]]
    res = float(sys.argv[6]) if len(sys.argv) > 6 else 0.25
    W, H, xs, ys = region_origin(x0, y0, x1, y1, res)
    r = Raster("z18", fit)
    base = r.img()
    # sample satellite into our grid
    X, Y = np.meshgrid(xs, ys)
    # use z19 where possible for sharpness
    r19 = Raster("z19", fit)
    px18, py18 = r.xy_to_px(X, Y)
    b18 = np.array(base)
    arr = np.zeros((H, W, 3), np.uint8)
    xi = np.clip(px18.astype(int), 0, r.W-1); yi = np.clip(py18.astype(int), 0, r.H-1)
    arr[:] = b18[yi, xi]
    img = Image.fromarray(arr)
    im = np.array(img).astype(np.float32)*0.85

    # road
    o, v, t, tm = tris_of("03 Streets and paths")
    slots = o["slots"]
    road_mask = rast(v, t, W, H, x0, y1, res)
    paint(im, mask_boundary(road_mask, 1), (255, 220, 0), 0.95)
    # each material
    for mi, s in enumerate(slots):
        if s not in ("asphalt", "red", "paving", "stone"):
            continue
        m = rast(v, t, W, H, x0, y1, res, tm == mi)
        col = {"asphalt": (120,120,255), "red": (255,80,80), "paving": (255,200,80), "stone": (180,255,180)}[s]
        paint(im, m, col, 0.18)
    # bridges
    for o in meta["objects"]:
        if "04 Bridges" not in o["name"]: continue
        v = npz[o["key"]+"_v"].astype(np.float64)
        if v[:,0].max() < x0-40 or v[:,0].min() > x1+40 or v[:,1].max() < y0-40 or v[:,1].min() > y1+40: continue
        t = npz[o["key"]+"_t"]
        m = rast(v, t, W, H, x0, y1, res)
        paint(im, m, (0,255,0), 0.25)
        paint(im, mask_boundary(m, 2), (0,255,0), 1.0)
        print("bridge in view:", o["name"], np.round(v[:,:2].min(axis=0),1), np.round(v[:,:2].max(axis=0),1))
    out_im = Image.fromarray(im.astype(np.uint8))
    d = ImageDraw.Draw(out_im)
    # OSM watermark/white, roads green, building orange
    for feat in load_osm():
        k = feat.get("kind")
        if k not in ("road", "water", "building"): continue
        xy = osm_coords_to_blend(feat["coords"], fit)
        if xy[:,0].max() < x0 or xy[:,0].min() > x1 or xy[:,1].max() < y0 or xy[:,1].min() > y1: continue
        pts = [((p[0]-x0)/res, (y1-p[1])/res) for p in xy]
        cols = {"road": (0,255,150), "water": (255,255,255), "building": (255,150,60)}
        if k == "building":
            d.polygon(pts, outline=cols[k])
        else:
            d.line(pts + ([pts[0]] if k == "water" else []), fill=cols[k], width=2)
            if k == "road":
                mid = pts[len(pts)//2]
                d.text((mid[0]+3, mid[1]+3), str(feat["id"]), fill=(0,255,150))
    # grid every 10 m
    for gx in range(int(np.ceil(x0/10))*10, int(x1)+1, 10):
        d.line([((gx-x0)/res,0), ((gx-x0)/res,H)], fill=(90,90,90), width=1)
        d.text(((gx-x0)/res+2, 2), str(gx), fill=(220,220,220))
    for gy in range(int(np.ceil(y0/10))*10, int(y1)+1, 10):
        d.line([(0,(y1-gy)/res), (W,(y1-gy)/res)], fill=(90,90,90), width=1)
        d.text((2,(y1-gy)/res+2), str(gy), fill=(220,220,220))
    out_im.save(out)
    print("wrote", out, out_im.size)

main()
