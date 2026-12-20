# -*- coding: utf-8 -*-
"""Z01: build smooth water polygons for M02/M08.
mask = (terrain z < -3.05 | existing 1 m cells) - road(0.5 m dilated), 0.25 m grid
-> contour loops -> Douglas-Peucker (tol 0.6 m) -> regularise polygons (drop interior loops) -> JSON"""
import json, sys, math
import numpy as np
sys.path.insert(0, r'G:\workplace\westlake\yungu_blend_project\fix_iter20\scripts')
W = r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\base'
meta = json.load(open(W + r'\blend_meta.json', encoding='utf-8'))
npz = np.load(W + r'\blend_meshes.npz')
objs = {o['name']: o for o in meta['objects']}
RES = 0.25
CENTERS = {'M02': (-174.1, -234.2), 'M08': (-231.3, -151.0)}
box = {'M02': (-190.0, -250.0, -158.0, -218.0), 'M08': (-247.0, -167.0, -216.0, -135.0)}
RMAX = 12.0

road_m = {}
for tag, (x0, y0, x1, y1) in box.items():
    w = int((x1 - x0) / RES); h = int((y1 - y0) / RES)
    m = np.zeros((h, w), bool)
    for name, o in objs.items():
        if '02 道路与广场' not in o['collections']: continue
        v = npz[o['key'] + '_v'].astype(float); t = npz[o['key'] + '_t']
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        cen = (a + b + c) / 3
        s = (cen[:, 0] > x0 - 1) & (cen[:, 0] < x1 + 1) & (cen[:, 1] > y0 - 1) & (cen[:, 1] < y1 + 1)
        for tri in t[s]:
            P = [((v[vi, 0] - x0) / RES, (v[vi, 1] - y0) / RES) for vi in tri]
            xs = [p[0] for p in P]; ys = [p[1] for p in P]
            ix0 = max(0, int(min(xs))); ix1 = min(w, int(max(xs)) + 2)
            iy0 = max(0, int(min(ys))); iy1 = min(h, int(max(ys)) + 2)
            if ix1 <= ix0 or iy1 <= iy0: continue
            X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
            A, B, C = P
            d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
            if abs(d) < 1e-12: continue
            u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
            ww = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
            m[iy0:iy1, ix0:ix1] |= (u >= -1e-9) & (ww >= -1e-9) & (u + ww <= 1 + 1e-9)
    for _ in range(2):
        d = m.copy()
        d[1:, :] |= m[:-1, :]; d[:-1, :] |= m[1:, :]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
        m = d
    road_m[tag] = m

ter_m = {}
tv = npz[objs['02 Terrain']['key'] + '_v'].astype(float); tt = npz[objs['02 Terrain']['key'] + '_t']
for tag, (x0, y0, x1, y1) in box.items():
    w = int((x1 - x0) / RES); h = int((y1 - y0) / RES)
    zt = np.full((h, w), -1e9)
    a, b, c = tv[tt[:, 0]], tv[tt[:, 1]], tv[tt[:, 2]]
    cen = (a + b + c) / 3
    s = (cen[:, 0] > x0 - 1) & (cen[:, 0] < x1 + 1) & (cen[:, 1] > y0 - 1) & (cen[:, 1] < y1 + 1)
    for tri, zc in zip(tt[s], cen[s, 2]):
        P = [((tv[vi, 0] - x0) / RES, (tv[vi, 1] - y0) / RES) for vi in tri]
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        ix0 = max(0, int(min(xs))); ix1 = min(w, int(max(xs)) + 2)
        iy0 = max(0, int(min(ys))); iy1 = min(h, int(max(ys)) + 2)
        if ix1 <= ix0 or iy1 <= iy0: continue
        X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
        A, B, C = P
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12: continue
        u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        ww = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        ins = (u >= -1e-9) & (ww >= -1e-9) & (u + ww <= 1 + 1e-9)
        sub = zt[iy0:iy1, ix0:ix1]; sub[ins] = np.maximum(sub[ins], zc)
    ter_m[tag] = zt

wm = npz[objs[[k for k in objs if k.startswith('01 Water')][0]]['key'] + '_t']
cell_m = {}
wv = npz[objs[[k for k in objs if k.startswith('01 Water')][0]]['key'] + '_v'].astype(float)
wtm = npz[objs[[k for k in objs if k.startswith('01 Water')][0]]['key'] + '_tm']
wslots = objs[[k for k in objs if k.startswith('01 Water')][0]]['slots']
wmi = [i for i, s in enumerate(wslots) if s == 'water']
pa, pb, pc = wv[wm[:, 0]], wv[wm[:, 1]], wv[wm[:, 2]]
parea = 0.5 * np.linalg.norm(np.cross(pb - pa, pc - pa), axis=1)
pcen = (pa + pb + pc) / 3
for tag, (cx, cy) in CENTERS.items():
    x0, y0, x1, y1 = box[tag]
    w = int((x1 - x0) / RES); h = int((y1 - y0) / RES)
    m = np.zeros((h, w), bool)
    s = np.isin(wtm, wmi) & (np.abs(parea - 0.5) < 0.05) & (np.abs(pcen[:, 2] + 3.2) < 0.01) & (np.hypot(pcen[:, 0] - cx, pcen[:, 1] - cy) < 10)
    for tri in wm[s]:
        P = [((wv[vi, 0] - x0) / RES, (wv[vi, 1] - y0) / RES) for vi in tri]
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        ix0 = max(0, int(min(xs))); ix1 = min(w, int(max(xs)) + 2)
        iy0 = max(0, int(min(ys))); iy1 = min(h, int(max(ys)) + 2)
        if ix1 <= ix0 or iy1 <= iy0: continue
        X, Y = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
        A, B, C = P
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12: continue
        u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        ww = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        m[iy0:iy1, ix0:ix1] |= (u >= -1e-9) & (ww >= -1e-9) & (u + ww <= 1 + 1e-9)
    cell_m[tag] = m

# ---- contour loops of the region mask (grid edges between inside/outside), 0.25 m
def contours(mask, x0, y0):
    h, w = mask.shape
    pad = np.zeros((h + 2, w + 2), bool); pad[1:-1, 1:-1] = mask
    edges = {}
    def add(a, b):
        edges.setdefault(a, []).append(b)
    for j in range(1, h + 1):
        for i in range(1, w + 1):
            if not pad[j, i]: continue
            # cell index (i-1, j-1) corners in world
            xa = x0 + (i - 1) * RES; xb = x0 + i * RES
            ya = y0 + (j - 1) * RES; yb = y0 + j * RES
            if not pad[j - 1, i]: add((i - 1, j - 1), (i, j - 1))   # bottom
            if not pad[j + 1, i]: add((i, j), (i - 1, j))           # top
            if not pad[j, i - 1]: add((i - 1, j), (i - 1, j - 1))   # left
            if not pad[j, i + 1]: add((i, j - 1), (i, j))           # right
    loops = []
    used = set()
    for a in list(edges.keys()):
        for b in edges[a]:
            if (a, b) in used: continue
            loop = [a]; used.add((a, b)); cur = b
            while cur != a and cur in edges:
                loop.append(cur)
                nxt = None
                for nb in edges[cur]:
                    if (cur, nb) not in used:
                        nxt = nb; used.add((cur, nb)); break
                if nxt is None: break
                cur = nxt
            if len(loop) >= 4:
                loops.append([(x0 + p[0] * RES, y0 + p[1] * RES) for p in loop])
    return loops

def dp(pts, tol):
    if len(pts) < 4: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1: continue
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
        best = (-1, 0)
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs((px - ax) * dy - (py - ay) * dx) / L
            if d > best[0]: best = (d, i)
        if best[0] > tol:
            keep[best[1]] = True
            stack.append((a, best[1])); stack.append((best[1], b))
    return [p for p, k in zip(pts, keep) if k]

def poly_area(pts):
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))

out = {}
for tag, (cx, cy) in CENTERS.items():
    x0, y0, x1, y1 = box[tag]
    region = ((ter_m[tag] < -3.05) | cell_m[tag]) & (~road_m[tag])
    loops = contours(region, x0, y0)
    polys = []
    for Lp in loops:
        if len(Lp) < 6: continue
        # keep loops near the patch (within 12 m of centre)
        if any(math.hypot(pp[0] - cx, pp[1] - cy) < 11.5 for pp in Lp):
            pts = Lp
            j = max(range(len(pts)), key=lambda k: (pts[k][0] - pts[0][0]) ** 2 + (pts[k][1] - pts[0][1]) ** 2)
            a1 = dp(pts[:j + 1], 0.6)
            a2 = dp(pts[j:] + [pts[0]], 0.6)
            sp = a1[:-1] + a2[:-1]
            if len(sp) > 3:
                a = poly_area(sp)
                if a > 1.5:
                    polys.append({"pts": [[round(pp[0], 2), round(pp[1], 2)] for pp in sp], "area": round(a, 2)})
    polys.sort(key=lambda p: -p["area"])
    out[tag] = {"polys": polys}
    print(tag, 'loops', len(loops), 'polys', [(len(p["pts"]), p["area"]) for p in polys])
json.dump(out, open(r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\water_polys.json', 'w'))
print('WROTE water_polys.json')
