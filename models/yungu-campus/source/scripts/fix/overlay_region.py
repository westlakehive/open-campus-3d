# -*- coding: utf-8 -*-
"""Overlay crop for one exported blend state.
usage: overlay_region.py <workdir> <out.png> x0 y0 x1 y1 [res=0.25] [bridge=14] [title_extra]
Draws: satellite + blend road(yellow outline) + bridge(red) + OSM water(white) + OSM road(green) + OSM buildings(orange)
"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AUDIT = r"G:\workplace\westlake\yungu_blend_project\audit"
sys.path.insert(0, os.path.join(AUDIT, "scripts"))
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend, rasterize_xy, mask_boundary, paint

fit = fit_affine(save=False)
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)


def mask_of(st, name, mats=None):
    o = st["objs"][name]
    v = st["npz"][o["key"] + "_v"].astype(np.float64)
    t = st["npz"][o["key"] + "_t"]
    tm = st["npz"][o["key"] + "_tm"]
    if mats is not None:
        keep = np.array([o["slots"][int(i)] in mats for i in tm], dtype=bool)
        t = t[keep]
    return v, t


def main():
    workdir, out = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]
    res = float(sys.argv[7]) if len(sys.argv) > 7 else 0.25
    try:
        bn = int(sys.argv[8]) if len(sys.argv) > 8 else None
    except ValueError:
        bn = None
    extra = sys.argv[9] if len(sys.argv) > 9 else ""
    W = int(round((x1 - x0) / res)); H = int(round((y1 - y0) / res))
    xs = x0 + (np.arange(W) + 0.5) * res
    ys = y1 - (np.arange(H) + 0.5) * res
    X, Y = np.meshgrid(xs, ys)
    # pick z19 if the whole box is inside z19, else z18
    in19 = True
    try:
        r19 = Raster("z19", fit)
        px, py = r19.xy_to_px(X, Y)
        in19 = (px.min() > 0) and (px.max() < r19.W) and (py.min() > 0) and (py.max() < r19.H)
    except Exception:
        in19 = False
    r = r19 if in19 else Raster("z18", fit)
    base = np.array(r.img())
    px, py = r.xy_to_px(X, Y)
    xi = np.clip(px.astype(int), 0, r.W - 1); yi = np.clip(py.astype(int), 0, r.H - 1)
    arr = (base[yi, xi].astype(np.float32) * 0.9)

    meta = json.load(open(os.path.join(workdir, "blend_meta.json"), encoding="utf-8"))
    npz = np.load(os.path.join(workdir, "blend_meshes.npz"))
    st = {"objs": {o["name"]: o for o in meta["objects"]}, "npz": npz}

    def rast(name, mats=None):
        v, t = mask_of(st, name, mats)
        p = np.stack([(v[:, 0] - x0) / res, (y1 - v[:, 1]) / res], 1)
        return rasterize_xy(p[t], W, H)

    road = rast("03 Streets and paths")
    paint(arr, mask_boundary(road, 1), (255, 220, 0), 0.95)
    if bn is not None:
        br = rast("04 Bridges | %02d" % bn)
        paint(arr, br, (255, 40, 40), 0.35)
        paint(arr, mask_boundary(br, 2), (255, 40, 40), 1.0)
        # bridge axis endpoints
        ys_, xs_ = np.nonzero(br)
        if len(xs_):
            pass
    im = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for feat in osm:
        k = feat.get("kind")
        if k not in ("road", "water", "building"): continue
        xy = feat["_xy"]
        if xy[:, 0].max() < x0 or xy[:, 0].min() > x1 or xy[:, 1].max() < y0 or xy[:, 1].min() > y1: continue
        pts = [((p[0] - x0) / res, (y1 - p[1]) / res) for p in xy]
        if k == "road":
            d.line(pts, fill=(0, 255, 140), width=2)
            mid = pts[len(pts) // 3]
            d.text((mid[0] + 3, mid[1] + 2), str(feat["id"]), fill=(0, 255, 140))
        elif k == "water":
            d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
        else:
            d.polygon(pts, outline=(255, 150, 60))
    # grid
    step = 5 if max(x1 - x0, y1 - y0) <= 80 else 10
    for gx in range(int(np.ceil(x0 / step)) * step, int(x1) + 1, step):
        d.line([((gx - x0) / res, 0), ((gx - x0) / res, H)], fill=(80, 80, 80), width=1)
        d.text(((gx - x0) / res + 2, 2), str(gx), fill=(230, 230, 230))
    for gy in range(int(np.ceil(y0 / step)) * step, int(y1) + 1, step):
        d.line([(0, (y1 - gy) / res), (W, (y1 - gy) / res)], fill=(80, 80, 80), width=1)
        d.text((2, (y1 - gy) / res + 2), str(gy), fill=(230, 230, 230))
    # scale bar
    bar_m = 10 if max(x1 - x0, y1 - y0) <= 120 else 20
    bx = W - 12
    d.line([(bx - bar_m / res, H - 14), (bx, H - 14)], fill=(255, 255, 255), width=3)
    d.text((bx - bar_m / res, H - 28), "%d m" % bar_m, fill=(255, 255, 255))
    title = ("before" if "before" in out else ("after" if "after" in out else "")) + " " + extra
    if title.strip():
        d.rectangle([0, H - 20, 260, H], fill=(0, 0, 0))
        d.text((4, H - 18), title.strip(), fill=(255, 255, 255))
    im.save(out)
    print("wrote", out, im.size, "base", "z19" if in19 else "z18")


main()
