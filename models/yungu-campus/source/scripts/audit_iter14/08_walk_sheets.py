# -*- coding: utf-8 -*-
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = r"G:\workplace\westlake\yungu_blend_project\audit_iter14"
W = os.path.join(ROOT, "overlays", "walk")
cams = json.load(open(os.path.join(ROOT, "data", "walk_cams.json"), encoding="utf-8"))["cams"]
wp = np.load(os.path.join(ROOT, "data", "walk_waypoints.npy"))
per = 30; cols = 6; rows = 5; tw, th = 384, 256
n = len(cams)
for s in range(0, n, per):
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (15, 15, 15))
    d = ImageDraw.Draw(sheet)
    for k in range(per):
        i = s + k
        if i >= n: break
        p = os.path.join(W, "w_%03d.png" % i)
        if not os.path.exists(p): continue
        im = Image.open(p).convert("RGB")
        x = (k % cols) * tw; y = (k // cols) * (th + 18)
        sheet.paste(im, (x, y + 18))
        c = cams[i]
        d.text((x + 3, y + 2), "#%03d seg%d (%.0f,%.0f) z%.1f" % (i, c["seg"], c["p"][0], c["p"][1], c["p"][2]), fill=(255, 255, 0))
    sheet.save(os.path.join(ROOT, "overlays", "walk_sheet_%02d.jpg" % (s // per)), quality=85)
print("sheets:", (n + per - 1) // per)
