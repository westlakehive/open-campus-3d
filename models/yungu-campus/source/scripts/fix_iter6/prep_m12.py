# -*- coding: utf-8 -*-
"""M12 prep: for the 5 target islands find the best OSM building polygon + translation (IoU scan ±8 m)."""
import sys, json, os, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, r'G:\workplace\westlake\yungu_blend_project\fix_iter6\scripts')
import fix_metrics as FM

WORK = r'G:\workplace\westlake\yungu_blend_project\fix_iter6\work\step03'
OUT = r'G:\workplace\westlake\yungu_blend_project\fix_iter6\work\m12_prep.json'
TARGETS = [('27 Dining halls', 2, 164.11, -277.12), ('20 NE | colleges', 1, 401.89, 347.78),
           ('23 NW | housing', 1, -331.57, 98.38), ('26 West court', 8, -414.92, 14.01),
           ('21 North | colleges', 7, -416.75, 470.12)]
st = FM.State(WORK)
osm_b = []
for f in FM.osm:
    if f.get('kind') != 'building': continue
    xy = np.array(f['_xy'])
    if len(xy) < 3: continue
    osm_b.append((f['id'], xy, (xy[:, 0].min(), xy[:, 1].min(), xy[:, 0].max(), xy[:, 1].max())))
RES = FM.RES; GX0 = FM.GX0; GY1 = FM.GY1


def poly_mask(xy, x0, y0, w, h):
    im = Image.new('1', (w, h), 0); d = ImageDraw.Draw(im)
    px = (xy[:, 0] - x0) / RES; py = (y0 - xy[:, 1]) / RES
    d.polygon(list(zip(px.tolist(), py.tolist())), fill=1)
    return np.array(im, dtype=bool)


out = []
for objname, idx, cx, cy in TARGETS:
    m = st.mask(objname)
    labs, comps = FM.ccl_labels(m, 8)
    # pick the component whose centroid is nearest to (cx,cy)
    best_c = min(comps, key=lambda c: math.hypot(GX0 + c['cx'] * RES - cx, GY1 - c['cy'] * RES - cy))
    x0, y0, x1, y1 = best_c['bbox']
    # local grid padded by 20 m
    pad = int(22 / RES)
    lx0 = x0 - pad; ly0 = y0 - pad; w = (x1 - x0) + 2 * pad; h = (y1 - y0) + 2 * pad
    isl = (labs[ly0:ly0 + h, lx0:lx0 + w] == best_c['label'])
    wx0 = GX0 + lx0 * RES; wy0 = GY1 - ly0 * RES
    # candidate OSM polygons overlapping the padded island bbox
    ibb = (GX0 + (lx0) * RES, GY1 - (ly0 + h) * RES, GX0 + (lx0 + w) * RES, GY1 - ly0 * RES)
    rec = {'object': objname, 'island': idx, 'island_centroid': [round(GX0 + best_c['cx'] * RES, 2), round(GY1 - best_c['cy'] * RES, 2)],
           'island_area': round(best_c['n'] * FM.CELL, 1), 'candidates': []}
    for bid, xy, bb in osm_b:
        if bb[2] < ibb[0] or bb[0] > ibb[2] or bb[3] < ibb[1] or bb[1] > ibb[3]:
            continue
        pm = poly_mask(xy, wx0, wy0, w, h)
        if pm.sum() < 20:
            continue
        inter0 = int((isl & pm).sum()); uni0 = int((isl | pm).sum())
        iou0 = inter0 / max(1, uni0)
        best = (iou0, 0, 0)
        # shift the ISLAND (dx,dy) in meters, step 1 m, +-8
        for dy in range(-8, 9, 2):
            for dx in range(-8, 9, 2):
                # shift island mask by (dx,dy): px shift = dx/RES, row shift = -dy/RES
                sxi = int(round(dx / RES)); syi = int(round(-dy / RES))
                shifted = np.zeros_like(isl)
                ys0 = max(0, syi); ys1 = min(h, h + syi); xs0 = max(0, sxi); xs1 = min(w, w + sxi)
                shifted[ys0:ys1, xs0:xs1] = isl[ys0 - syi:ys1 - syi, xs0 - sxi:xs1 - sxi]
                iou = int((shifted & pm).sum()) / max(1, int((shifted | pm).sum()))
                if iou > best[0] + 1e-6:
                    best = (iou, dx, dy)
        rec['candidates'].append({'osm_id': bid, 'iou0': round(iou0, 3), 'best_iou': round(best[0], 3), 'dx': best[1], 'dy': best[2],
                                  'osm_area': round(float(pm.sum()) * FM.CELL, 1)})
    rec['candidates'].sort(key=lambda c: -c['best_iou'])
    out.append(rec)
    print(objname, idx, rec['island_centroid'], rec['island_area'], '->', rec['candidates'][:2])
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('WROTE', OUT)
