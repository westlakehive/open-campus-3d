# -*- coding: utf-8 -*-
"""Dedicated zoom crops (satellite + blend outlines + OSM outlines) for key-object review."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (DATA, OVERLAYS, Raster, fit_affine, rasterize_xy, mask_boundary, paint,
                        load_osm, osm_coords_to_blend)

fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)

BR = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
BL = sorted([o["name"] for o in meta["objects"] if any(c in ("04 学术区", "05 入口与公共建筑", "06 生活区") for c in o["collections"]) or o["name"] == "30 Stadium"])
RD = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]


def mask_on(r, names, mat_filter=None):
    out = []
    for n in names:
        o = objs[n]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
        if mat_filter is not None:
            tm = npz[o["key"] + "_tm"]; slots = o["slots"]
            t = t[np.array([slots[int(i)] in mat_filter for i in tm])]
        px, py = r.xy_to_px(v[:, 0], v[:, 1]); out.append(np.stack([px, py], 1)[t])
    return rasterize_xy(np.concatenate(out), r.W, r.H)


def make(name, x0, y0, x1, y1, key="z19", out_w=1300, osm_b=True):
    r = Raster(key, fit)
    W, H = r.W, r.H
    arr = (np.array(r.img()).astype(np.float32) * 0.9).astype(np.uint8)
    mb_b = mask_on(r, BL); mb_bridge = mask_on(r, BR); mb_road = mask_on(r, RD)
    paint(arr, mask_boundary(mb_road, 1), (255, 220, 0), 0.55)
    paint(arr, mask_boundary(mb_b, 1), (70, 150, 255), 0.95)
    paint(arr, mask_boundary(mb_bridge, 2), (255, 30, 30), 1.0)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    if osm_b:
        for f in osm:
            k = f.get("kind")
            if k not in ("building", "road", "water"):
                continue
            xy = f["_xy"]
            if len(xy) < 2:
                continue
            if xy[:, 0].max() < x0 - 5 or xy[:, 0].min() > x1 + 5 or xy[:, 1].max() < y0 - 5 or xy[:, 1].min() > y1 + 5:
                continue
            px, py = r.xy_to_px(xy[:, 0], xy[:, 1])
            pts = list(zip(px.tolist(), py.tolist()))
            if k == "building":
                d.line(pts + [pts[0]], fill=(255, 160, 40), width=2)
            elif k == "road":
                d.line(pts, fill=(0, 230, 130), width=1)
            else:
                d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
    px, py = r.xy_to_px(np.array([x0, x1]), np.array([y1, y0]))
    box = (int(np.clip(px[0], 0, W - 1)), int(np.clip(py[0], 0, H - 1)),
           int(np.clip(px[1], 1, W)), int(np.clip(py[1], 1, H)))
    c = im.crop(box)
    s = out_w / c.width
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    dd = ImageDraw.Draw(c)
    label = "%s | %s | blue=blend bldg red=blend bridge yellow=blend road orange=OSM bldg green=OSM road white=OSM water" % (name, key)
    try:
        font = ImageFont.load_default(size=14)
    except Exception:
        font = ImageFont.load_default()
    dd.rectangle([0, 0, min(c.width, 8 * len(label) + 12), 22], fill=(0, 0, 0))
    dd.text((5, 4), label, fill=(255, 255, 255), font=font)
    path = os.path.join(OVERLAYS, "key_%s.jpg" % name)
    c.save(path, quality=92)
    print("saved", path, c.size, flush=True)


if __name__ == "__main__":
    make("library_tower", -150, 125, 0, 245, "z19")
    make("academic_hall_ring", -150, -150, 150, 100, "z19")
    make("e4_engineering", 55, -205, 215, -25, "z19")
    make("e13_teaching", 20, 125, 155, 240, "z19")
    make("g2_g3_northwest", -330, 400, -220, 495, "z18")
    make("east_annex", 320, -450, 490, -340, "z18")
    make("f16_f17", -380, 150, -150, 325, "z19")
    make("stadium_area", 330, -100, 480, 20, "z18")
    make("south_gate_area", -80, -465, 80, -315, "z18")
    make("north_gate_area", -140, 330, 70, 520, "z18")
    make("h5_court", 250, 220, 360, 320, "z19")
    make("library_north_island", -180, 15, 285, 300, "z19")
    make("recheck_g2_g1", -340, 395, -140, 495, "z18")
    make("recheck_f16_f17", -380, 150, -150, 325, "z19")
    make("recheck_e4_north", 100, -90, 215, -30, "z19")
