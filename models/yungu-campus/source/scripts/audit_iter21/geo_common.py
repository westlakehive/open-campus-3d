# -*- coding: utf-8 -*-
"""Shared geo/raster helpers for the Yungu blend alignment audit.
Only numpy + PIL (the bundled runtime has no scipy/shapely)."""
import csv
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AUDIT = r"G:\workplace\westlake\yungu_blend_project\audit_iter21"
DATA = os.path.join(AUDIT, "data")
OVERLAYS = os.path.join(AUDIT, "overlays")
REF = r"G:\workplace\westlake_ref"
ALIGN_CSV = r"G:\CodexOffload\Documents-Codex\2026-12-16\new-chat\work\paper-plane\tools\yungu_alignment.csv"

LON0, LAT0 = 120.03182, 30.33612
M_LON = 96150.0      # metres per degree lon (local approximation used by prior round)
M_LAT = 110860.0     # metres per degree lat

BASE = {
    "z18": {"img": os.path.join(REF, "gis", "esri_z18.jpg"),
            "bbox": (30.3300, 120.0218, 30.3425, 120.0388), "size": (3169, 2699)},
    "z19": {"img": os.path.join(REF, "gis", "esri_z19_core.jpg"),
            "bbox": (30.3335, 120.0265, 30.3402, 120.0350), "size": (3169, 2895)},
}


def fit_affine(save=True):
    rows = list(csv.DictReader(open(ALIGN_CSV, encoding="utf-8")))
    lon = np.array([float(r["osm_lon"]) for r in rows])
    lat = np.array([float(r["osm_lat"]) for r in rows])
    gx = np.array([float(r["game_x"]) for r in rows])
    gz = np.array([float(r["game_z"]) for r in rows])
    dlon = (lon - LON0) * M_LON
    dlat = (lat - LAT0) * -M_LAT
    A = np.c_[dlon, dlat, np.ones(len(rows))]
    cx, *_ = np.linalg.lstsq(A, gx, rcond=None)
    cz, *_ = np.linalg.lstsq(A, gz, rcond=None)
    px = A @ cx
    pz = A @ cz
    err = np.hypot(px - gx, pz - gz)
    # blend x = game_x, blend y = -game_z
    fit = {"rows": len(rows),
           # blend x = ax*dlon_m + bx*dlat_m + cx0  (dlon_m relative to LON0)
           "bx_dlon": float(cx[0]), "bx_dlat": float(cx[1]), "bx_c": float(cx[2]),
           # blend y = -game_z = ay*dlon_m + by*dlat_m + cy0
           "by_dlon": float(-cz[0]), "by_dlat": float(-cz[1]), "by_c": float(-cz[2]),
           "rms_m": float(np.sqrt((err ** 2).mean())), "max_m": float(err.max()),
           "max_building": rows[int(err.argmax())]["building"]}
    fit["per_anchor"] = [
        {"building": r["building"], "dx": float(a - float(r["game_x"])),
         "dy": float(-(b) - (-float(r["game_z"]))), "err": float(e)}
        for r, a, b, e in zip(rows, px, pz, err)]
    if save:
        json.dump(fit, open(os.path.join(DATA, "affine_fit.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    return fit


def blend_to_lonlat(bx, by, fit):
    """Invert the affine so blend coords (x east, y north) -> lon/lat."""
    a1, a2, a3 = fit["bx_dlon"], fit["bx_dlat"], fit["bx_c"]
    b1, b2, b3 = fit["by_dlon"], fit["by_dlat"], fit["by_c"]
    det = a1 * b2 - a2 * b1
    bx = np.asarray(bx, dtype=np.float64)
    by = np.asarray(by, dtype=np.float64)
    dlon_m = (b2 * (bx - a3) - a2 * (by - b3)) / det
    dlat_m = (-b1 * (bx - a3) + a1 * (by - b3)) / det
    lon = LON0 + dlon_m / M_LON
    lat = LAT0 - dlat_m / M_LAT
    return lon, lat


class Raster:
    """Maps blend XY to pixel coords of one satellite base."""
    def __init__(self, key, fit):
        b = BASE[key]
        self.key = key
        self.img_path = b["img"]
        self.lat_min, self.lon_min, self.lat_max, self.lon_max = b["bbox"]
        self.W, self.H = b["size"]
        self.fit = fit

    def xy_to_px(self, x, y):
        lon, lat = blend_to_lonlat(x, y, self.fit)
        px = (lon - self.lon_min) / (self.lon_max - self.lon_min) * self.W
        py = (self.lat_max - lat) / (self.lat_max - self.lat_min) * self.H
        return px, py

    def px_to_xy(self, px, py):
        lon = self.lon_min + px / self.W * (self.lon_max - self.lon_min)
        lat = self.lat_max - py / self.H * (self.lat_max - self.lat_min)
        dlon = (lon - LON0) * M_LON
        dlat = (lat - LAT0) * -M_LAT
        f = self.fit
        x = f["bx_dlon"] * dlon + f["bx_dlat"] * dlat + f["bx_c"]
        y = f["by_dlon"] * dlon + f["by_dlat"] * dlat + f["by_c"]
        return x, y

    @property
    def m_per_px(self):
        return (self.lon_max - self.lon_min) * M_LON / self.W

    def img(self):
        return Image.open(self.img_path).convert("RGB")


def rasterize_xy(tris_xy, W, H, fill=1, skip_degenerate=True):
    """Rasterize an (M,3,2) triangle array (already in pixel coords) to a bool mask."""
    im = Image.new("1", (W, H), 0)
    d = ImageDraw.Draw(im)
    t = np.asarray(tris_xy, dtype=np.float64)
    if skip_degenerate:
        a = t[:, 0]; b = t[:, 1]; c = t[:, 2]
        ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        t = t[np.abs(ar) > 1e-9]
    for tri in t:
        d.polygon([(float(tri[0, 0]), float(tri[0, 1])),
                   (float(tri[1, 0]), float(tri[1, 1])),
                   (float(tri[2, 0]), float(tri[2, 1]))], fill=1)
    return np.array(im, dtype=bool)


def mask_boundary(mask, width=2):
    m = mask
    er = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            er &= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    b = m & ~er
    if width > 1:
        im = Image.fromarray((b * 255).astype(np.uint8))
        im = im.filter(ImageFilter.MaxFilter(2 * width - 1))
        b = np.array(im) > 0
    return b


def paint(arr, mask, color, alpha=1.0):
    """arr: HxWx3 uint8/float; mask: bool. Blend color with alpha."""
    c = np.array(color, dtype=np.float32)
    if arr.dtype == np.uint8:
        f = arr.astype(np.float32)
        f[mask] = f[mask] * (1 - alpha) + c * alpha
        arr[:] = f.astype(np.uint8)
    else:
        arr[mask] = arr[mask] * (1 - alpha) + c * alpha


def convex_hull(points):
    pts = sorted(set((float(x), float(y)) for x, y in points))
    if len(pts) <= 1:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def poly_area(xy):
    x = xy[:, 0]; y = xy[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def mask_area_m2(mask, m_per_px):
    return float(mask.sum()) * m_per_px * m_per_px


def components_2d(verts_xy, tris, min_verts=8, cell=1.0):
    """Connected components of mesh triangles via shared vertices.
    Returns list of dict(verts_xy, tris) per island."""
    nv = len(verts_xy)
    parent = np.arange(nv, dtype=np.int64)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in tris:
        ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
        if rb != ra:
            parent[rb] = ra
        if rc != ra:
            parent[rc] = ra
    # path compress
    for i in range(nv):
        parent[i] = find(i)
    roots = np.unique(parent)
    out = []
    tri_root = parent[tris[:, 0]]
    for r in roots:
        tsel = tris[tri_root == r]
        if len(tsel) == 0:
            continue
        vsel = np.unique(tsel)
        if len(vsel) < min_verts:
            continue
        out.append({"v": verts_xy[vsel], "t": tsel})
    return out


def load_osm():
    f = json.load(open(os.path.join(REF, "gis", "osm_campus_features.json"), encoding="utf-8"))
    return f


def osm_coords_to_blend(coords, fit):
    lon = np.array([c[0] for c in coords])
    lat = np.array([c[1] for c in coords])
    dlon = (lon - LON0) * M_LON
    dlat = (lat - LAT0) * -M_LAT
    x = fit["bx_dlon"] * dlon + fit["bx_dlat"] * dlat + fit["bx_c"]
    y = fit["by_dlon"] * dlon + fit["by_dlat"] * dlat + fit["by_c"]
    return np.c_[x, y]


def point_in_poly(x, y, poly):
    """Vectorized ray-casting point-in-polygon. poly Nx2."""
    n = len(poly)
    inside = np.zeros(len(x), dtype=bool)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & \
               (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond
        j = i
    return inside


def bearing_deg(dx, dy):
    """Compass bearing: 0=N, 90=E. dx east, dy north."""
    return (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0


def compass_zh(deg):
    dirs = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    return dirs[int(((deg + 22.5) % 360) // 45)]
