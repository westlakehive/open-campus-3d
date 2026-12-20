# -*- coding: utf-8 -*-
"""iter6 overlays: terrain level-deviation map (screenshot-style z18) + building renders."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, OVERLAYS, Raster, fit_affine

TA = json.load(open(os.path.join(DATA, "terrain_audit.json"), encoding="utf-8"))
fit = fit_affine()
r = Raster("z18", fit)
im = r.img()
d = ImageDraw.Draw(im)
for rr in TA["levels"]:
    px, py = r.xy_to_px(np.array([rr["x"]]), np.array([rr["y"]]))
    if not (0 <= px[0] < r.W and 0 <= py[0] < r.H):
        continue
    ad = abs(rr["diff_m"])
    col = (255, 0, 0) if ad > 0.5 else ((255, 160, 0) if ad > 0.2 else (255, 255, 255))
    rad = 6 if ad > 0.5 else (4 if ad > 0.2 else 2)
    d.ellipse([px[0] - rad, py[0] - rad, px[0] + rad, py[0] + rad], outline=col, width=2)
    if ad > 0.5:
        d.text((px[0] + 8, py[0] - 8), "%s %+.1f" % (rr["role"], rr["diff_m"]), fill=(255, 255, 0))
# legend
try:
    font = ImageFont.load_default(size=18)
except Exception:
    font = ImageFont.load_default()
d.rectangle([0, 0, 760, 30], fill=(0, 0, 0))
d.text((6, 5), "terrain vs level table (134 pts): red |d|>0.5 m, orange >0.2 m, white ok", fill=(255, 255, 255), font=font)
# crop campus core
x0, x1, y0, y1 = -480, 480, -470, 470
cx0, cy0 = r.xy_to_px(np.array([x0]), np.array([y1]))
cx1, cy1 = r.xy_to_px(np.array([x1]), np.array([y0]))
c = im.crop((int(cx0[0]), int(cy0[0]), int(cx1[0]), int(cy1[0])))
c = c.resize((int(c.width * 1400 / c.width), int(c.height * 1400 / c.width)), Image.LANCZOS)
c.save(os.path.join(OVERLAYS, "terrain_levels_map.jpg"), quality=90)
print("saved terrain_levels_map.jpg", c.size)
# crop worst bank area (-200..-150, -250..-215)
x0, x1, y0, y1 = -230, -120, -280, -200
cx0, cy0 = r.xy_to_px(np.array([x0]), np.array([y1]))
cx1, cy1 = r.xy_to_px(np.array([x1]), np.array([y0]))
c = im.crop((int(cx0[0]), int(cy0[0]), int(cx1[0]), int(cy1[0])))
c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
c.save(os.path.join(OVERLAYS, "terrain_levels_bank_crop.jpg"), quality=92)
print("saved bank crop", c.size)

# shoreline diff map: blend water boundary (cyan) vs OSM water boundary (white) from z19; reuse simple approach: draw on z19
r19 = Raster("z19", fit)
print("z19 ok")
