# -*- coding: utf-8 -*-
"""Building outline overlay: satellite + blend object silhouette (blue) + OSM building outlines (orange).
usage: overlay_bldg.py <workdir> <out.png> x0 y0 x1 y1 res <object name> [title]"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw

AUDIT = r"G:\workplace\westlake\yungu_blend_project\audit"
sys.path.insert(0, os.path.join(AUDIT, "scripts"))
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend, rasterize_xy, mask_boundary, paint

fit = fit_affine(save=False)
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)


def main():
    workdir, out = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]
    res = float(sys.argv[7])
    objname = sys.argv[8]
    title = sys.argv[9] if len(sys.argv) > 9 else ""
    W = int(round((x1 - x0) / res)); H = int(round((y1 - y0) / res))
    xs = x0 + (np.arange(W) + 0.5) * res; ys = y1 - (np.arange(H) + 0.5) * res
    X, Y = np.meshgrid(xs, ys)
    use19 = True
    try:
        r19 = Raster("z19", fit)
        px, py = r19.xy_to_px(X, Y)
        use19 = px.min() > 0 and px.max() < r19.W and py.min() > 0 and py.max() < r19.H
    except Exception:
        use19 = False
    r = r19 if use19 else Raster("z18", fit)
    base = np.array(r.img())
    px, py = r.xy_to_px(X, Y)
    arr = (base[np.clip(py.astype(int), 0, r.H - 1), np.clip(px.astype(int), 0, r.W - 1)].astype(np.float32) * 0.92)
    meta = json.load(open(os.path.join(workdir, "blend_meta.json"), encoding="utf-8"))
    npz = np.load(os.path.join(workdir, "blend_meshes.npz"))
    o = [q for q in meta["objects"] if q["name"] == objname][0]
    v = npz[o["key"] + "_v"].astype(np.float64); t = npz[o["key"] + "_t"]
    mask = rasterize_xy(np.stack([(v[:, 0] - x0) / res, (y1 - v[:, 1]) / res], 1)[t], W, H)
    paint(arr, mask, (60, 120, 255), 0.22)
    paint(arr, mask_boundary(mask, 1), (90, 160, 255), 0.95)
    im = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for f in osm:
        if f.get("kind") != "building": continue
        xy = f["_xy"]
        if xy[:, 0].max() < x0 or xy[:, 0].min() > x1 or xy[:, 1].max() < y0 or xy[:, 1].min() > y1: continue
        pts = [((p[0] - x0) / res, (y1 - p[1]) / res) for p in xy]
        d.line(pts + [pts[0]], fill=(255, 150, 60), width=2)
    step = 5 if max(x1 - x0, y1 - y0) <= 100 else 10
    for gx in range(int(np.ceil(x0 / step)) * step, int(x1) + 1, step):
        d.line([((gx - x0) / res, 0), ((gx - x0) / res, H)], fill=(80, 80, 80), width=1)
        d.text(((gx - x0) / res + 2, 2), str(gx), fill=(240, 240, 240))
    for gy in range(int(np.ceil(y0 / step)) * step, int(y1) + 1, step):
        d.line([(0, (y1 - gy) / res), (W, (y1 - gy) / res)], fill=(80, 80, 80), width=1)
        d.text((2, (y1 - gy) / res + 2), str(gy), fill=(240, 240, 240))
    if title:
        d.rectangle([0, H - 20, min(W, 14 * len(title) + 10), H], fill=(0, 0, 0))
        d.text((4, H - 18), title, fill=(255, 255, 255))
    im.save(out)
    print("wrote", out, im.size, "z19" if use19 else "z18")


main()
