# -*- coding: utf-8 -*-
"""High-zoom material-colored road mesh view over satellite."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"G:\workplace\westlake\yungu_blend_project\audit\scripts")
from geo_common import Raster, fit_affine, load_osm, osm_coords_to_blend

DATA = sys.argv[7] if len(sys.argv) > 7 else r"G:\workplace\westlake\yungu_blend_project\audit\data"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
fit = fit_affine(save=False)
MATCOL = {"asphalt": (110,110,255), "paving": (255,200,80), "stone": (150,255,150), "red": (255,80,80),
          "chalk": (255,255,255), "slate": (160,160,200), "silver": (0,255,255)}

def main():
    out = sys.argv[1]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]]
    res = float(sys.argv[6]) if len(sys.argv) > 6 else 0.05
    W = int((x1-x0)/res); H = int((y1-y0)/res)
    r = Raster("z19", fit)
    base = np.array(r.img())
    xs = x0 + (np.arange(W)+0.5)*res; ys = y1 - (np.arange(H)+0.5)*res
    X, Y = np.meshgrid(xs, ys)
    px, py = r.xy_to_px(X, Y)
    xi = np.clip(px.astype(int), 0, r.W-1); yi = np.clip(py.astype(int), 0, r.H-1)
    arr = (base[yi, xi].astype(np.float32)*0.8)
    o = [x for x in meta["objects"] if x["name"] == "03 Streets and paths"][0]
    v = npz[o["key"]+"_v"].astype(np.float64); t = npz[o["key"]+"_t"]; tm = npz[o["key"]+"_tm"]
    slots = o["slots"]
    # per-triangle colour layer (use PIL RGBA overlay)
    lay = Image.new("RGBA", (W, H), (0,0,0,0))
    d = ImageDraw.Draw(lay)
    for ti, tri in enumerate(t):
        mat = slots[int(tm[ti])]
        col = MATCOL.get(mat, (200,200,200))
        pts = [((v[vi,0]-x0)/res, (y1-v[vi,1])/res) for vi in tri]
        d.polygon(pts, fill=(col[0], col[1], col[2], 70), outline=(col[0], col[1], col[2], 160))
    img = Image.alpha_composite(Image.fromarray(arr.astype(np.uint8)).convert("RGBA"), lay).convert("RGB")
    d = ImageDraw.Draw(img)
    # OSM
    for feat in load_osm():
        k = feat.get("kind")
        if k not in ("road", "water"): continue
        xy = osm_coords_to_blend(feat["coords"], fit)
        if xy[:,0].max() < x0 or xy[:,0].min() > x1 or xy[:,1].max() < y0 or xy[:,1].min() > y1: continue
        pts = [((p[0]-x0)/res, (y1-p[1])/res) for p in xy]
        if k == "road":
            d.line(pts, fill=(0,255,120), width=2)
            mid = pts[len(pts)//2]; d.text((mid[0]+3, mid[1]+3), str(feat["id"]), fill=(0,255,120))
        else:
            d.line(pts + [pts[0]], fill=(255,255,255), width=1)
    for gx in range(int(np.ceil(x0/5))*5, int(x1)+1, 5):
        d.line([((gx-x0)/res,0),((gx-x0)/res,H)], fill=(110,110,110), width=1); d.text(((gx-x0)/res+2,2), str(gx), fill=(255,255,255))
    for gy in range(int(np.ceil(y0/5))*5, int(y1)+1, 5):
        d.line([(0,(y1-gy)/res),(W,(y1-gy)/res)], fill=(110,110,110), width=1); d.text((2,(y1-gy)/res+2), str(gy), fill=(255,255,255))
    img.save(out); print("wrote", out, img.size)

main()
