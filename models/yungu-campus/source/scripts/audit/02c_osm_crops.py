# -*- coding: utf-8 -*-
"""High-zoom OSM-vector + outline crops for specific bridges."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (DATA, OVERLAYS, Raster, fit_affine, rasterize_xy, mask_boundary,
                        paint, load_osm, osm_coords_to_blend)

fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()

r = Raster("z19", fit)
W, H = r.W, r.H

def tris(names, mat_filter=None):
    out = []
    for n in names:
        o = objs[n]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
        if mat_filter is not None:
            tm = npz[o["key"] + "_tm"]; slots = o["slots"]
            t = t[np.array([slots[int(i)] in mat_filter for i in tm])]
        px, py = r.xy_to_px(v[:, 0], v[:, 1]); out.append(np.stack([px, py], 1)[t])
    return np.concatenate(out)

BR = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
mb = rasterize_xy(tris(BR), W, H)
mw = rasterize_xy(tris(["01 Water | design pool and revetments"], {"water"}), W, H)
mro = rasterize_xy(tris([o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]), W, H)

arr = np.array(r.img())
arr = (arr.astype(np.float32) * 0.9).astype(np.uint8)
paint(arr, mask_boundary(mw, 1), (0, 230, 255), 0.9)      # blend water = cyan
paint(arr, mask_boundary(mros := mro, 1), (255, 220, 0), 0.55)  # blend roads = yellow
paint(arr, mask_boundary(mb, 2), (255, 30, 30), 1.0)      # blend bridges = red
im = Image.fromarray(arr)
d = ImageDraw.Draw(im)
for f in osm:
    if f.get("kind") != "water":
        continue
    xy = osm_coords_to_blend(f["coords"], fit)
    px, py = r.xy_to_px(xy[:, 0], xy[:, 1])
    pts = list(zip(px.tolist(), py.tolist()))
    if len(pts) > 1:
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=2)
im.save(os.path.join(OVERLAYS, "ref_z19_osmwater_blendoutline.jpg"), quality=90)

def crop(im, x0, y0, x1, y1, out_w=1400):
    px, py = r.xy_to_px(np.array([x0, x1]), np.array([y1, y0]))
    box = (int(np.clip(px[0], 0, W - 1)), int(np.clip(py[0], 0, H - 1)),
           int(np.clip(px[1], 1, W)), int(np.clip(py[1], 1, H)))
    c = im.crop(box)
    s = out_w / c.width
    return c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)

REG = {
    "eng_05_24": (140, -270, 240, -170),
    "teaching_02_03": (150, 160, 320, 300),
    "axis_01": (-50, 200, 50, 350),
}
for name, (x0, y0, x1, y1) in REG.items():
    crop(im, x0, y0, x1, y1, 1400).save(os.path.join(OVERLAYS, "zoom_%s_osmwater.jpg" % name), quality=92)
print("ok")
