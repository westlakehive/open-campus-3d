# -*- coding: utf-8 -*-
"""Build satellite overlays: blend silhouettes vs Esri z18/z19, plus OSM reference lines.
Run with the bundled python (numpy + PIL)."""
import json
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (BASE, DATA, OVERLAYS, Raster, fit_affine, rasterize_xy,
                        mask_boundary, paint, load_osm, osm_coords_to_blend)

os.makedirs(OVERLAYS, exist_ok=True)
fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))

objs = {o["name"]: o for o in meta["objects"]}
BRIDGES = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
COLL_BUILDING = ("04 学术区", "05 入口与公共建筑", "06 生活区")
BUILDINGS = sorted([o["name"] for o in meta["objects"]
                    if any(c in COLL_BUILDING for c in o["collections"]) or o["name"] == "30 Stadium"])
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]
WATER = ["01 Water | design pool and revetments"]
SPORT = ["31 Track and sports courts"]


def object_tris_px(names, r, mat_filter=None):
    out = []
    for n in names:
        o = objs[n]
        v = npz[o["key"] + "_v"]
        t = npz[o["key"] + "_t"]
        if mat_filter is not None:
            tm = npz[o["key"] + "_tm"]
            slots = o["slots"]
            keep = np.array([slots[int(i)] in mat_filter for i in tm], dtype=bool)
            t = t[keep]
        px, py = r.xy_to_px(v[:, 0], v[:, 1])
        p = np.stack([px, py], axis=1)
        out.append(p[t])
    return np.concatenate(out, axis=0) if out else np.zeros((0, 3, 2))


def make_masks(r):
    W, H = r.W, r.H
    t0 = time.time()
    masks = {}
    masks["bridge"] = rasterize_xy(object_tris_px(BRIDGES, r), W, H)
    print("bridge", round(time.time() - t0, 1), flush=True)
    masks["building"] = rasterize_xy(object_tris_px(BUILDINGS, r), W, H)
    print("building", round(time.time() - t0, 1), flush=True)
    masks["road"] = rasterize_xy(object_tris_px(ROADS, r), W, H)
    print("road", round(time.time() - t0, 1), flush=True)
    masks["water"] = rasterize_xy(object_tris_px(WATER, r, mat_filter={"water"}), W, H)
    print("water", round(time.time() - t0, 1), flush=True)
    masks["sport"] = rasterize_xy(object_tris_px(SPORT, r), W, H)
    print("sport", round(time.time() - t0, 1), flush=True)
    return masks


def compose(r, masks, osm=False, title=""):
    base = np.array(r.img()).astype(np.uint8)
    # slight darken so the lines read
    base = (base.astype(np.float32) * 0.82).astype(np.uint8)
    arr = base.copy()
    paint(arr, masks["water"], (0, 220, 255), 0.28)
    paint(arr, mask_boundary(masks["water"], 1), (0, 230, 255), 0.95)
    paint(arr, masks["sport"], (120, 255, 120), 0.15)
    paint(arr, mask_boundary(masks["sport"], 1), (120, 255, 120), 0.9)
    paint(arr, masks["road"], (255, 220, 0), 0.16)
    paint(arr, mask_boundary(masks["road"], 1), (255, 220, 0), 0.95)
    paint(arr, masks["building"], (60, 120, 255), 0.22)
    paint(arr, mask_boundary(masks["building"], 1), (70, 150, 255), 0.95)
    paint(arr, masks["bridge"], (255, 40, 40), 0.32)
    paint(arr, mask_boundary(masks["bridge"], 2), (255, 40, 40), 1.0)
    im = Image.fromarray(arr)
    if osm:
        d = ImageDraw.Draw(im)
        osm_f = load_osm()
        for f in osm_f:
            k = f.get("kind")
            if k not in ("building", "road", "water"):
                continue
            xy = osm_coords_to_blend(f["coords"], fit)
            px, py = r.xy_to_px(xy[:, 0], xy[:, 1])
            pts = list(zip(px.tolist(), py.tolist()))
            if k == "building":
                d.line(pts + [pts[0]], fill=(255, 170, 60), width=2)
            elif k == "road":
                d.line(pts, fill=(0, 255, 150), width=2)
            elif k == "water":
                d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
    if title:
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.load_default(size=max(18, r.W // 70))
        except Exception:
            font = ImageFont.load_default()
        d.rectangle([0, 0, min(r.W, 14 * len(title) + 20), 34], fill=(0, 0, 0))
        d.text((8, 6), title, fill=(255, 255, 255), font=font)
    return im


def crop_zoom(im, r, xmin, ymin, xmax, ymax, out_w=1200, label=""):
    px0, py0 = r.xy_to_px(np.array([xmin, xmax]), np.array([ymax, ymin]))
    x0, x1 = int(max(0, min(px0))), int(min(r.W, max(px0)))
    y0, y1 = int(max(0, min(py0))), int(min(r.H, max(py0)))
    c = im.crop((x0, y0, x1, y1))
    scale = out_w / max(1, c.width)
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    if label:
        d = ImageDraw.Draw(c)
        try:
            font = ImageFont.load_default(size=20)
        except Exception:
            font = ImageFont.load_default()
        d.rectangle([0, 0, min(c.width, 12 * len(label) + 12), 30], fill=(0, 0, 0))
        d.text((6, 4), label, fill=(255, 255, 255), font=font)
    return c


ZOOMS = [
    ("engineering_bend", 120, -292, 280, -150),
    ("teaching_bridges", 140, 145, 330, 315),
    ("library_axis_north", -75, 130, 75, 365),
    ("academic_core", -150, -45, 165, 250),
    ("stadium_east", 320, -115, 500, 35),
    ("south_gate", -70, -470, 70, -300),
    ("north_gate", -140, 330, 70, 520),
    ("west_living", -470, 70, -180, 500),
    ("sw_bridge_08", -215, -300, -50, -160),
]


if __name__ == "__main__":
    for key in ("z18", "z19"):
        r = Raster(key, fit)
        masks = make_masks(r)
        im = compose(r, masks, title="%s | blend: blue=building red=bridge yellow=road cyan=water green=sport" % key)
        im.save(os.path.join(OVERLAYS, "full_%s_blend.jpg" % key), quality=88)
        im2 = compose(r, masks, osm=True, title="%s | blend + OSM: orange=OSM building green=OSM road white=OSM water" % key)
        im2.save(os.path.join(OVERLAYS, "full_%s_blend_osm.jpg" % key), quality=88)
        for name, x0, y0, x1, y1 in ZOOMS:
            # z19 only covers the core; skip zooms mostly outside it
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            lon, lat = r.xy_to_px(np.array([cx]), np.array([cy]))
            inb = 0 <= lon[0] < r.W and 0 <= lat[0] < r.H
            if key == "z18" or inb:
                crop_zoom(im, r, x0, y0, x1, y1, 1200, name + " | blend").save(
                    os.path.join(OVERLAYS, "zoom_%s_%s_blend.jpg" % (name, key)), quality=90)
                crop_zoom(im2, r, x0, y0, x1, y1, 1200, name + " | blend vs OSM").save(
                    os.path.join(OVERLAYS, "zoom_%s_%s_osm.jpg" % (name, key)), quality=90)
            print("done", key, name, flush=True)
