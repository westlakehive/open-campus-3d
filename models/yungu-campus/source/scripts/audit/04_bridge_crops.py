# -*- coding: utf-8 -*-
"""Per-bridge close-up: satellite + blend bridge outline + blend road/water + OSM bridge route."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, OVERLAYS, Raster, fit_affine, rasterize_xy, mask_boundary, paint, load_osm, osm_coords_to_blend

fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)
OSM_BY_ID = {f["id"]: f for f in osm}
BRIDGE_TO_OSM = {
    1: [1467716347], 2: [1421667864, 1421667863], 3: [1089412877, 1421667866],
    4: [1467502031], 5: [1421667856], 6: [1421667859], 7: [1392543554],
    8: [1087634260], 9: [1087634259], 10: [1421667888], 11: [1467716366],
    12: [1467716332], 13: [1421667868], 14: [1467502016], 15: [1467716354],
    16: [1467502018], 17: [1467502014], 18: [1246212994], 19: [1421667857],
    20: [1467502021], 21: [1467502029], 22: [1421667869], 23: [1246212998, 1246213000],
    24: [1421667861],
}
BRIDGES = sorted([o["name"] for o in meta["objects"] if "04 Bridges" in o["name"]])
ROADS = [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]

# z19 blend-coordinate coverage (from Raster.px_to_xy corners)
r19 = Raster("z19", fit)
x0, y1 = r19.px_to_xy(0, 0); x1, y0 = r19.px_to_xy(r19.W, r19.H)
print("z19 blend extent x %.1f..%.1f y %.1f..%.1f" % (x0, x1, y0, y1))

def obj_mask_on(r, names, mat_filter=None):
    out = []
    for n in names:
        o = objs[n]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
        if mat_filter is not None:
            tm = npz[o["key"] + "_tm"]; slots = o["slots"]
            t = t[np.array([slots[int(i)] in mat_filter for i in tm])]
        px, py = r.xy_to_px(v[:, 0], v[:, 1])
        out.append(np.stack([px, py], 1)[t])
    return np.concatenate(out)

for bn in BRIDGES:
    num = int(bn.split("|")[-1])
    o = objs[bn]
    bb = o["min"], o["max"]
    pad = 28
    bx0, bx1 = bb[0][0] - pad, bb[1][0] + pad
    by0, by1 = bb[0][1] - pad, bb[1][1] + pad
    use19 = (bx0 >= x0 + 1 and bx1 <= x1 - 1 and by0 >= y0 + 1 and by1 <= y1 - 1)
    r = r19 if use19 else Raster("z18", fit)
    W, H = r.W, r.H
    arr = (np.array(r.img()).astype(np.float32) * 0.92).astype(np.uint8)
    mb = rasterize_xy(obj_mask_on(r, [bn]), W, H)
    mro = rasterize_xy(obj_mask_on(r, ROADS), W, H)
    mw = rasterize_xy(obj_mask_on(r, ["01 Water | design pool and revetments"], {"water"}), W, H)
    paint(arr, mask_boundary(mw, 1), (0, 230, 255), 0.85)
    paint(arr, mask_boundary(mro, 1), (255, 220, 0), 0.5)
    paint(arr, mask_boundary(mb, 2), (255, 30, 30), 1.0)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    # OSM water thin white
    for f in osm:
        if f.get("kind") != "water":
            continue
        xy = f["_xy"]
        if len(xy) < 3:
            continue
        if xy[:, 0].max() < bx0 - 20 or xy[:, 0].min() > bx1 + 20 or xy[:, 1].max() < by0 - 20 or xy[:, 1].min() > by1 + 20:
            continue
        px, py = r.xy_to_px(xy[:, 0], xy[:, 1])
        pts = list(zip(px.tolist(), py.tolist()))
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
    # all OSM highways thin green
    for f in osm:
        if f.get("kind") != "road":
            continue
        xy = f["_xy"]
        if xy[:, 0].max() < bx0 - 20 or xy[:, 0].min() > bx1 + 20 or xy[:, 1].max() < by0 - 20 or xy[:, 1].min() > by1 + 20:
            continue
        px, py = r.xy_to_px(xy[:, 0], xy[:, 1])
        pts = list(zip(px.tolist(), py.tolist()))
        if len(pts) > 1:
            d.line(pts, fill=(0, 210, 120), width=1)
    # mapped OSM bridge route(s) thick green
    for oid in BRIDGE_TO_OSM.get(num, []):
        f = OSM_BY_ID.get(oid)
        if f is None:
            continue
        px, py = r.xy_to_px(f["_xy"][:, 0], f["_xy"][:, 1])
        pts = list(zip(px.tolist(), py.tolist()))
        if len(pts) > 1:
            d.line(pts, fill=(0, 255, 80), width=3)
    # crop
    cx0, cy0 = r.xy_to_px(np.array([bx0]), np.array([by1]))
    cx1, cy1 = r.xy_to_px(np.array([bx1]), np.array([by0]))
    box = (int(np.clip(cx0[0], 0, W - 1)), int(np.clip(cy0[0], 0, H - 1)),
           int(np.clip(cx1[0], 1, W)), int(np.clip(cy1[0], 1, H)))
    c = im.crop(box)
    s = 1000 / max(1, c.width)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    dd = ImageDraw.Draw(c)
    label = "Bridge %02d | %s | red=blend bridge yellow=blend road cyan=blend water green=OSM bridge route | %.1f m/px" % (
        num, "z19" if use19 else "z18", r.m_per_px / (s if s < 1 else 1))
    try:
        font = ImageFont.load_default(size=16)
    except Exception:
        font = ImageFont.load_default()
    dd.rectangle([0, 0, min(c.width, 9 * len(label) + 12), 26], fill=(0, 0, 0))
    dd.text((6, 4), label, fill=(255, 255, 255), font=font)
    c.save(os.path.join(OVERLAYS, "bridge_%02d_%s.jpg" % (num, "z19" if use19 else "z18")), quality=92)
    print("saved", num, "z19" if use19 else "z18", flush=True)
