# -*- coding: utf-8 -*-
"""Z01 prep: build smooth polar water polygons for M02/M08 from (terrain< -3.05 | current water cells) - road(0.5 m)."""
import json, sys, math
import numpy as np
sys.path.insert(0, r'G:\workplace\westlake\yungu_blend_project\fix_iter20\scripts')
W = r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\base'
meta = json.load(open(W + r'\blend_meta.json', encoding='utf-8'))
npz = np.load(W + r'\blend_meshes.npz')
objs = {o['name']: o for o in meta['objects']}
RES = 0.25
CENTERS = {'M02': (-174.1, -234.2), 'M08': (-231.3, -151.0)}
RMAX = 12.0

# ---- road mask over the two boxes (0.25 m)
box = {'M02': (-190.0, -250.0, -158.0, -218.0), 'M08': (-247.0, -167.0, -216.0, -135.0)}
road = {}
for tag, (x0, y0, x1, y1) in box.items():
    w = int((x1 - x0) / RES); h = int((y1 - y0) / RES)
    m = np.zeros((h, w), bool)
    for name, o in objs.items():
        if '02 道路与广场' not in o['collections']:
            continue
        v = npz[o['key'] + '_v'].astype(float); t = npz[o['key'] + '_t']
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        n = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(n, axis=1)
        cen = (a + b + c) / 3
        s = (cen[:, 0] > x0 - 1) & (cen[:, 0] < x1 + 1) & (cen[:, 1] > y0 - 1) & (cen[:, 1] < y1 + 1) & (ar > 0.02)
        for tri in t[s]:
            pts = [((v[vi, 0] - x0) / RES, (v[vi, 1] - y0) / RES) for vi in tri]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            ix0 = max(0, int(min(xs))); ix1 = min(w, int(max(xs)) + 2)
            iy0 = max(0, int(min(ys))); iy1 = min(h, int(max(ys)) + 2)
            if ix1 <= ix0 or iy1 <= iy0: continue
            X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
            A, B, C = pts
            d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
            if abs(d) < 1e-12: continue
            u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
            ww = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
            ins = (u >= -1e-9) & (ww >= -1e-9) & (u + ww <= 1 + 1e-9)
            m[iy0:iy1, ix0:ix1] |= ins
    # dilate 2 cells (0.5 m)
    for _ in range(2):
        d = m.copy()
        d[1:, :] |= m[:-1, :]; d[:-1, :] |= m[1:, :]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
        m = d
    road[tag] = m
    print(tag, 'road cells', int(m.sum()))

# ---- terrain ztop mask (< -3.05) over the boxes
ter = {}
t_o = objs['02 Terrain']
tv = npz[t_o['key'] + '_v'].astype(float); tt = npz[t_o['key'] + '_t']
for tag, (x0, y0, x1, y1) in box.items():
    w = int((x1 - x0) / RES); h = int((y1 - y0) / RES)
    zt = np.full((h, w), -1e9)
    a, b, c = tv[tt[:, 0]], tv[tt[:, 1]], tv[tt[:, 2]]
    n = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(n, axis=1)
    cen = (a + b + c) / 3
    s = (cen[:, 0] > x0 - 1) & (cen[:, 0] < x1 + 1) & (cen[:, 1] > y0 - 1) & (cen[:, 1] < y1 + 1) & (ar > 0.02)
    for tri, zc in zip(tt[s], cen[s, 2]):
        pts = [((tv[vi, 0] - x0) / RES, (tv[vi, 1] - y0) / RES) for vi in tri]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ix0 = max(0, int(min(xs))); ix1 = min(w, int(max(xs)) + 2)
        iy0 = max(0, int(min(ys))); iy1 = min(h, int(max(ys)) + 2)
        if ix1 <= ix0 or iy1 <= iy0: continue
        X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
        A, B, C = pts
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12: continue
        u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        ww = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        ins = (u >= -1e-9) & (ww >= -1e-9) & (u + ww <= 1 + 1e-9)
        sub = zt[iy0:iy1, ix0:ix1]
        sub[ins] = np.maximum(sub[ins], zc)
    ter[tag] = zt
    print(tag, 'terrain <-3.05 cells', int((zt < -3.05).sum()))

# ---- water cells mask (0.5 m tris at z=-3.2 near center)
w = objs[[k for k in objs if k.startswith('01 Water')][0]]
wv = npz[w['key'] + '_v'].astype(float); wt = npz[w['key'] + '_t']; wtm = npz[w['key'] + '_tm']
wmi = [i for i, s in enumerate(w['slots']) if s == 'water']
aa = wv[wt[:, 0]]; bb = wv[wt[:, 1]]; cc = wv[wt[:, 2]]
ar = 0.5 * np.linalg.norm(np.cross(bb - aa, cc - aa), axis=1)
cen = (aa + bb + cc) / 3
cellmask = {}
for tag, (cx, cy) in CENTERS.items():
    x0, y0, x1, y1 = box[tag]
    ww = int((x1 - x0) / RES); hh = int((y1 - y0) / RES)
    m = np.zeros((hh, ww), bool)
    s = np.isin(wtm, wmi) & (np.abs(ar - 0.5) < 0.05) & (np.abs(cen[:, 2] + 3.2) < 0.01) & (np.hypot(cen[:, 0] - cx, cen[:, 1] - cy) < 10)
    for tri in wt[s]:
        pts = [((wv[vi, 0] - x0) / RES, (wv[vi, 1] - y0) / RES) for vi in tri]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ix0 = max(0, int(min(xs))); ix1 = min(ww, int(max(xs)) + 2)
        iy0 = max(0, int(min(ys))); iy1 = min(hh, int(max(ys)) + 2)
        if ix1 <= ix0 or iy1 <= iy0: continue
        X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
        A, B, C = pts
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12: continue
        u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        ww2 = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        ins = (u >= -1e-9) & (ww2 >= -1e-9) & (u + ww2 <= 1 + 1e-9)
        m[iy0:iy1, ix0:ix1] |= ins
    cellmask[tag] = m
    print(tag, 'cell mask cells', int(m.sum()))

# ---- polar polygon: first exit of (terrain<-3.05 | cells) minus road
out = {}
NANG = 72
for tag, (cx0, cy0) in CENTERS.items():
    x0, y0, x1, y1 = box[tag]
    region = ((ter[tag] < -3.05) | cellmask[tag]) & (~road[tag])
    ys_, xs_ = np.nonzero(cellmask[tag])
    cx = x0 + (xs_.mean() + 0.5) * RES; cy = y0 + (ys_.mean() + 0.5) * RES
    # snap the centre to the nearest region pixel (cell mask & ~road)
    iy_, ix_ = np.nonzero(cellmask[tag] & (~road[tag]) & region)
    if len(ix_):
        j = int(np.argmin((ix_ * RES + x0 - cx) ** 2 + (iy_ * RES + y0 - cy) ** 2))
        cx = x0 + (ix_[j] + 0.5) * RES; cy = y0 + (iy_[j] + 0.5) * RES
    print(tag, 'polar centre (%.2f,%.2f)' % (cx, cy), 'region cells', int(region.sum()))

    hh, ww = region.shape
    rs = []
    for k in range(NANG):
        th = 2 * math.pi * k / NANG
        dx, dy = math.cos(th), math.sin(th)
        r_exit = RMAX
        r = 0.4
        while r < RMAX:
            ix = int((cx + dx * r - x0) / RES); iy = int((cy + dy * r - y0) / RES)
            if not (0 <= ix < ww and 0 <= iy < hh) or not region[iy, ix]:
                r_exit = r; break
            r += 0.05
        rs.append(r_exit)
    rs = np.array(rs)
    # circular smoothing (5 neighbours), clamp to first-exit
    sm = rs.copy()
    for _ in range(3):
        sm2 = (np.roll(sm, 1) + sm + np.roll(sm, -1)) / 3.0
        sm = np.minimum(sm2, rs)
    pts = [(round(cx + math.cos(2 * math.pi * k / NANG) * sm[k], 3), round(cy + math.sin(2 * math.pi * k / NANG) * sm[k], 3)) for k in range(NANG)]
    per = sum(math.hypot(pts[(k + 1) % NANG][0] - pts[k][0], pts[(k + 1) % NANG][1] - pts[k][1]) for k in range(NANG))
    area = 0.5 * abs(sum(pts[k][0] * pts[(k + 1) % NANG][1] - pts[(k + 1) % NANG][0] * pts[k][1] for k in range(NANG)))
    out[tag] = {"centre": [cx, cy], "pts": pts, "r_min": round(float(sm.min()), 2), "r_max": round(float(sm.max()), 2), "perimeter": round(per, 1), "area": round(area, 1)}
    print(tag, 'poly r %.1f..%.1f per %.1f area %.1f' % (sm.min(), sm.max(), per, area))
json.dump(out, open(r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\polar_polys.json', 'w'))
print('WROTE polar_polys.json')
