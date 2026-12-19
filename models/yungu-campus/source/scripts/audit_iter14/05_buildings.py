# -*- coding: utf-8 -*-
"""Building footprints vs OSM building polygons, on the 0.25 m/px campus grid."""
import csv, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from geo_common import (DATA, fit_affine, rasterize_xy, blend_to_lonlat, bearing_deg,
                        compass_zh, load_osm, osm_coords_to_blend)

RES = 0.25
GX0, GX1 = -490.0, 530.0
GY0, GY1 = -470.0, 530.0
GW = int(round((GX1 - GX0) / RES)); GH = int(round((GY1 - GY0) / RES)); CELL = RES * RES
fit = fit_affine()
meta = json.load(open(os.path.join(DATA, "blend_meta.json"), encoding="utf-8"))
npz = np.load(os.path.join(DATA, "blend_meshes.npz"))
objs = {o["name"]: o for o in meta["objects"]}
osm = load_osm()
for f in osm:
    f["_xy"] = osm_coords_to_blend(f["coords"], fit)

ANCH = []
for row in csv.DictReader(open(r"G:\CodexOffload\Documents-Codex\2026-12-16\new-chat\work\paper-plane\tools\yungu_alignment.csv", encoding="utf-8")):
    ANCH.append((float(row["game_x"]), -float(row["game_z"]),
                 float(row["residual_east_m"]), -float(row["residual_south_m"])))


def field_at(x, y, radius=220.0):
    wsum = dxs = dys = 0.0
    for ax, ay, rx, ry in ANCH:
        d = max(1.0, math.hypot(x - ax, y - ay))
        if d > radius:
            continue
        w = 1.0 / (d * d); wsum += w; dxs += w * rx; dys += w * ry
    if wsum == 0:
        best = min(ANCH, key=lambda a: math.hypot(x - a[0], y - a[1]))
        return best[2], best[3]
    return dxs / wsum, dys / wsum


def to_px(x, y):
    return (np.asarray(x, dtype=np.float64) - GX0) / RES, (GY1 - np.asarray(y, dtype=np.float64)) / RES


def global_idx(x, y):
    return int(math.floor((x - GX0) / RES)), int(math.floor((GY1 - y) / RES))


def raster_obj(name):
    o = objs[name]; v = npz[o["key"] + "_v"]; t = npz[o["key"] + "_t"]
    x, y = to_px(v[:, 0], v[:, 1])
    return rasterize_xy(np.stack([x, y], 1)[t], GW, GH)


def ccl_labels(mask, min_px=12):
    """4-connected labels on a bool mask. Returns (labels int32, comps list)."""
    m = mask.copy(); H, W = m.shape
    labels = np.zeros((H, W), dtype=np.int32)
    comps = []
    lab = 0
    ys0, xs0 = np.nonzero(m)
    for sy, sx in zip(ys0.tolist(), xs0.tolist()):
        if not m[sy, sx]:
            continue
        lab += 1
        stack = [(sy, sx)]; m[sy, sx] = False
        pix = []
        while stack:
            cy, cx = stack.pop()
            pix.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                    m[ny, nx] = False; stack.append((ny, nx))
        if len(pix) >= min_px:
            ys = np.array([p[0] for p in pix]); xs = np.array([p[1] for p in pix])
            labels[ys, xs] = lab
            comps.append({"label": lab, "n": len(pix), "cx": float(xs.mean()), "cy": float(ys.mean()),
                          "bbox": (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)})
    comps.sort(key=lambda c: -c["n"])
    return labels, comps


def extent_for(bb, pad=30.0):
    x0, y0, x1, y1 = bb
    ix0, iy0 = global_idx(x0 - pad, y1 + pad)
    ix1, iy1 = global_idx(x1 + pad, y0 - pad)
    ix0 = max(0, ix0); iy0 = max(0, iy0); ix1 = min(GW, ix1 + 1); iy1 = min(GH, iy1 + 1)
    return ix0, ix1, iy0, iy1


def slice_bbox(ix0, ix1, iy0, iy1):
    return (GX0 + ix0 * RES, GY1 - iy1 * RES, GX0 + ix1 * RES, GY1 - iy0 * RES)


def raster_poly_on(xy, ix0, iy0, ix1, iy1):
    w, h = ix1 - ix0, iy1 - iy0
    im = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(im)
    x, y = to_px(xy[:, 0], xy[:, 1])
    pts = list(zip((x - ix0).tolist(), (y - iy0).tolist()))
    if len(pts) >= 3:
        d.polygon(pts, fill=1)
    return np.array(im, dtype=bool)


OSM_B = []
for f in osm:
    if f.get("kind") != "building":
        continue
    xy = f["_xy"]
    if len(xy) < 3:
        continue
    t = f["tags"]
    OSM_B.append({"id": f["id"], "name": t.get("name") or t.get("ref") or "",
                  "ref": t.get("ref") or "", "xy": xy,
                  "bb": (float(xy[:, 0].min()), float(xy[:, 1].min()),
                         float(xy[:, 0].max()), float(xy[:, 1].max()))})

MAIN = [
    "10 E1 | Medicine", "10 E2 | Life Sciences", "10 E3 | Science", "10 E4 | Engineering",
    "11 Academic Loop | terraces", "12 Academic Hall", "13 Library", "14 Pen Tower | 108 m",
    "15 Research and teaching centres", "16 Administration", "16 Student Service",
    "17 South portal and plaza", "17 South | entrance stone", "18 Conference centre",
    "20 NE | colleges", "21 North | colleges", "22 North | gate", "23 NW | housing",
    "24 West | residences", "25 West | apartments", "26 West court", "27 Dining halls",
    "28 East | annex", "30 Stadium", "31 Track and sports courts",
]

out = []
for name in MAIN:
    if name not in objs:
        print("MISSING", name); continue
    m = raster_obj(name)
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        continue
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sub = m[by0:by1, bx0:bx1]
    labels, comps = ccl_labels(sub, min_px=40)
    print("== %s | islands %d" % (name, len(comps)), flush=True)
    for ci, comp in enumerate(comps):
        n = comp["n"]; area = n * CELL
        if area < 30:
            continue
        # island global bbox & mask
        lx0, ly0, lx1, ly1 = comp["bbox"]
        gx0, gy0, gx1, gy1 = bx0 + lx0, by0 + ly0, bx0 + lx1, by0 + ly1
        island_bb = slice_bbox(gx0, gx1, gy0, gy1)
        icx = GX0 + (bx0 + comp["cx"]) * RES
        icy = GY1 - (by0 + comp["cy"]) * RES
        # candidates overlapping bbox+30m
        cands = []
        for b in OSM_B:
            bx = b["bb"]
            if bx[2] < island_bb[0] - 30 or bx[0] > island_bb[2] + 30 or \
               bx[3] < island_bb[1] - 30 or bx[1] > island_bb[3] + 30:
                continue
            cands.append(b)
        overl = []
        best = None
        for b in cands:
            eb = (min(island_bb[0], b["bb"][0]) - 6, min(island_bb[1], b["bb"][1]) - 6,
                  max(island_bb[2], b["bb"][2]) + 6, max(island_bb[3], b["bb"][3]) + 6)
            ix0, ix1, iy0, iy1 = extent_for(eb, pad=0.0)
            w, h = ix1 - ix0, iy1 - iy0
            isl = np.zeros((h, w), dtype=bool)
            isl[gy0 - iy0:gy1 - iy0, gx0 - ix0:gx1 - ix0] = (labels[ly0:ly1, lx0:lx1] == comp["label"])
            cm = raster_poly_on(b["xy"], ix0, iy0, ix1, iy1)
            inter = int((isl & cm).sum()); uni = int((isl | cm).sum())
            iou = inter / uni if uni else 0.0
            cand_area = int(cm.sum()) * CELL
            # a genuine multi-part match: candidate overlaps most of itself or half the island;
            # this keeps a big surrounding ring building from hijacking the union centroid
            if inter * CELL > 0.5 and (inter * CELL > 0.5 * cand_area or inter * CELL > 0.5 * area):
                overl.append(b)
            if inter * CELL > 0.5 and (best is None or iou > best[0]):
                best = (iou, b, inter * CELL)
        if best is not None and not any(b["id"] == best[1]["id"] for b in overl):
            overl.append(best[1])
        # union of overlapping candidates
        union_iou = None; union_bb = None; union_area = None; union_centroid = None
        if overl:
            eb = (island_bb[0], island_bb[1], island_bb[2], island_bb[3])
            for b in overl:
                eb = (min(eb[0], b["bb"][0]), min(eb[1], b["bb"][1]),
                      max(eb[2], b["bb"][2]), max(eb[3], b["bb"][3]))
            ix0, ix1, iy0, iy1 = extent_for(eb, pad=4.0)
            w, h = ix1 - ix0, iy1 - iy0
            isl = np.zeros((h, w), dtype=bool)
            isl[gy0 - iy0:gy1 - iy0, gx0 - ix0:gx1 - ix0] = (labels[ly0:ly1, lx0:lx1] == comp["label"])
            um = np.zeros((h, w), dtype=bool)
            for b in overl:
                um |= raster_poly_on(b["xy"], ix0, iy0, ix1, iy1)
            inter = int((isl & um).sum()); uni = int((isl | um).sum())
            union_iou = inter / uni if uni else 0.0
            union_area = int(um.sum()) * CELL
            uy, ux = np.nonzero(um)
            union_centroid = (GX0 + (ux.mean() + ix0) * RES, GY1 - (uy.mean() + iy0) * RES)
            union_bb = slice_bbox(ix0, ix1, iy0, iy1)
        # blend island centroid (area centroid)
        dx = dy = dist = None; bearing = None
        if union_centroid is not None:
            dx = icx - union_centroid[0]; dy = icy - union_centroid[1]
            dist = math.hypot(dx, dy)
            bearing = bearing_deg(dx, dy)
        elif best is not None:
            # fallback: polygon vertex mean of the best OSM candidate
            union_centroid = (float(best[1]["xy"][:, 0].mean()), float(best[1]["xy"][:, 1].mean()))
            dx = icx - union_centroid[0]; dy = icy - union_centroid[1]
            dist = math.hypot(dx, dy); bearing = bearing_deg(dx, dy)
        fdx, fdy = field_at(icx, icy)
        rec = {
            "object": name, "island": ci, "area_m2": round(area, 1),
            "center": [round(icx, 2), round(icy, 2)],
            "lon_lat": [round(float(blend_to_lonlat(icx, icy, fit)[0]), 6),
                        round(float(blend_to_lonlat(icx, icy, fit)[1]), 6)],
            "bbox": [round(v, 2) for v in island_bb],
            "n_osm_overlap": len(overl),
            "best_iou": None if best is None else round(best[0], 3),
            "best_osm": None if best is None else {"id": best[1]["id"], "name": best[1]["name"], "ref": best[1]["ref"]},
            "union_iou": None if union_iou is None else round(union_iou, 3),
            "union_area_m2": None if union_area is None else round(union_area, 1),
            "osm_union": None if union_centroid is None else [round(union_centroid[0], 2), round(union_centroid[1], 2)],
            "offset_dx": None if dx is None else round(dx, 2),
            "offset_dy": None if dy is None else round(dy, 2),
            "offset_m": None if dist is None else round(dist, 2),
            "offset_bearing": None if bearing is None else round(bearing, 0),
            "offset_dir": None if bearing is None else compass_zh(bearing),
            "field_dx": round(fdx, 2), "field_dy": round(fdy, 2),
            "anom_dx": None if dx is None else round(dx - fdx, 2),
            "anom_dy": None if dy is None else round(dy - fdy, 2),
            "anom_m": None if dx is None else round(math.hypot(dx - fdx, dy - fdy), 2),
            "area_ratio": None if union_area is None else round(area / union_area, 3),
        }
        out.append(rec)
        print("  #%d area %7.1f c=(%7.1f,%7.1f) iou %s unionIoU %s off %s m %s%s" % (
            ci, area, icx, icy, rec["best_iou"], rec["union_iou"], rec["offset_m"], rec["offset_dir"], rec["best_osm"]))

json.dump(out, open(os.path.join(DATA, "metrics_buildings.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("WROTE", len(out))
