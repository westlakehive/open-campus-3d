# -*- coding: utf-8 -*-
"""Raw satellite crops + light outline-only overlays for close inspection."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, OVERLAYS, Raster, fit_affine, rasterize_xy, mask_boundary, paint

fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
r = Raster("z19", fit)
base = r.img()

BR = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
BL = sorted([o["name"] for o in meta["objects"] if any(c in ("04 学术区", "05 入口与公共建筑", "06 生活区") for c in o["collections"]) or o["name"] == "30 Stadium"])
RD = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]

def tris(names, mat_filter=None):
    out = []
    for n in names:
        o = objs[n]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
        if mat_filter is not None:
            tm = npz[o["key"] + "_tm"]; slots = o["slots"]
            t = t[np.array([slots[int(i)] in mat_filter for i in tm])]
        px, py = r.xy_to_px(v[:, 0], v[:, 1]); out.append(np.stack([px, py], 1)[t])
    return np.concatenate(out)

W, H = r.W, r.H
mb = rasterize_xy(tris(BR), W, H)
mro = rasterize_xy(tris(RD), W, H)
mbd = rasterize_xy(tris(BL), W, H)
mw = rasterize_xy(tris(["01 Water | design pool and revetments"], {"water"}), W, H)

def crop(im, x0, y0, x1, y1, out_w=1300):
    px, py = r.xy_to_px(np.array([x0, x1]), np.array([y1, y0]))
    box = (int(np.clip(px[0], 0, W - 1)), int(np.clip(py[0], 0, H - 1)),
           int(np.clip(px[1], 1, W)), int(np.clip(py[1], 1, H)))
    if box[2] - box[0] < 10 or box[3] - box[1] < 10:
        return Image.new("RGB", (10, 10))
    c = im.crop(box)
    s = out_w / c.width
    return c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)

REGIONS = {
    "eng_raw": (110, -300, 290, -140),
    "teaching_raw": (140, 145, 340, 320),
    "axis_raw": (-80, 130, 80, 370),
    "core_raw": (-160, -60, 175, 260),
    "stadium_raw": (310, -125, 510, 40),
    "north_raw": (-150, 330, 80, 530),
}

for name, (x0, y0, x1, y1) in REGIONS.items():
    crop(base, x0, y0, x1, y1, 1300).save(os.path.join(OVERLAYS, "raw_%s.jpg" % name), quality=92)

# outline-only (no fill), so raw satellite stays readable
arr = np.array(base)
# bridges: red outline, roads: thin yellow, buildings: thin blue
paint(arr, mask_boundary(mb, 2), (255, 30, 30), 1.0)
paint(arr, mask_boundary(mro, 1), (255, 220, 0), 0.7)
paint(arr, mask_boundary(mbd, 1), (70, 150, 255), 0.8)
im = Image.fromarray(arr)
for name, (x0, y0, x1, y1) in REGIONS.items():
    crop(im, x0, y0, x1, y1, 1300).save(os.path.join(OVERLAYS, "outline_%s.jpg" % name), quality=92)
print("ok")
