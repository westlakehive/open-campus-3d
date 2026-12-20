# -*- coding: utf-8 -*-
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import DATA, rasterize_xy

ROOT = r"G:\workplace\westlake\yungu_blend_project"
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
RES = 0.25; GX0 = -490.0; GY1 = 530.0; GW = 4080; GH = 4000


def mask(name, mats=None):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    if mats is not None:
        tm = npz[o["key"] + "_tm"]
        t = t[np.array([o["slots"][int(i)] in mats for i in tm])]
    return rasterize_xy(np.stack([(v[:, 0] - GX0) / RES, (GY1 - v[:, 1]) / RES], 1)[t], GW, GH)

W = mask("01 Water | design pool and revetments", {"water"})
TZ = np.load(os.path.join(DATA, "terrain_ztop_iter18.npy")) if os.path.exists(os.path.join(DATA, "terrain_ztop_iter18.npy")) else None
ST = mask("03 Streets and paths", {"stone"})
RD = np.zeros((GH, GW), bool)
for n in [o["name"] for o in meta["objects"] if "02 道路与广场" in o["collections"]]:
    if n != "03 Streets and paths":
        continue
    RD = mask(n)
for tag, (x0, x1, y0, y1) in {"m02": (-186, -162, -243, -225), "m08": (-246, -220, -166, -139)}.items():
    ix0 = int((x0 - GX0) / RES); ix1 = int((x1 - GX0) / RES); iy0 = int((GY1 - y1) / RES); iy1 = int((GY1 - y0) / RES)
    sub = {"W": W[iy0:iy1, ix0:ix1], "ST": ST[iy0:iy1, ix0:ix1], "RD": RD[iy0:iy1, ix0:ix1]}
    if TZ is not None:
        sub["TZ"] = TZ[iy0:iy1, ix0:ix1]
    img = np.zeros((sub["W"].shape[0], sub["W"].shape[1], 3), dtype=np.uint8)
    img[:] = (60, 60, 60)
    if "TZ" in sub:
        tz = sub["TZ"]; land = tz > -100
        img[land] = (90, 140, 80)
        low = land & (tz < -2.2)
        img[low] = (120, 160, 90)
    img[sub["RD"]] = (150, 150, 150)
    img[sub["ST"]] = (220, 220, 220)
    img[sub["W"]] = (40, 110, 170)
    im = Image.fromarray(img).resize((img.shape[1] * 5, img.shape[0] * 5), Image.NEAREST)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 420, 22], fill=(0, 0, 0))
    d.text((4, 4), "%s: blue=water(1m cells) grey=road white=stone slab green=terrain" % tag.upper(), fill=(255, 255, 0))
    # grid lines every 1 m to show cell pattern
    for gx in range(int(x0), int(x1) + 1, 1):
        px = (gx - x0) / RES * 5
        d.line([(px, 0), (px, im.height)], fill=(0, 0, 0), width=1)
    for gy in range(int(y0), int(y1) + 1, 1):
        py = (y1 - gy) / RES * 5
        d.line([(0, py), (im.width, py)], fill=(0, 0, 0), width=1)
    im.save(os.path.join(ROOT, "audit_iter20", "overlays", "plan_%s_watercells.png" % tag))
    print("saved", tag, im.size)
