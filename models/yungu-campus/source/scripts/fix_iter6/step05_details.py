# -*- coding: utf-8 -*-
# iter6 step05/06/07 — photo-driven details (light geometry additions, existing materials only)
#   mode M15: glazing bands + entrance canopy on the 4 rebuilt prisms G2/G1/F16/F17
#   mode M13: C17 canteen — deep canopy, column row, orange vertical fins, entrance steps
#   mode M14: H5 student activity centre — 3 east-side terraces
# usage: blender --background --factory-startup --python step05_details.py -- <mode> <src.blend> <dst.blend>
import bpy, bmesh, json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geohelp as G

argv = sys.argv[sys.argv.index("--") + 1:]
MODE, SRC, DST = argv[0], argv[1], argv[2]
FIX = r"G:\workplace\westlake\yungu_blend_project\fix_iter6"
POLYS = json.load(open(r"G:\workplace\westlake\yungu_blend_project\fix\work\osm_polys.json", encoding="utf-8"))
LOG = {"step": {"M15": "05", "M13": "06", "M14": "07"}[MODE], "finding": MODE, "actions": []}
bpy.ops.wm.open_mainfile(filepath=SRC)


def ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def box(bm, x0, y0, x1, y1, z0, z1, mi):
    """axis aligned box faces (top, 4 sides)."""
    X0, X1 = min(x0, x1), max(x0, x1); Y0, Y1 = min(y0, y1), max(y0, y1)
    ps = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    f = G.face(bm, [(p[0], p[1], z1) for p in ps], mi)
    if f is not None and f.normal.z < 0: f.normal_flip()
    for i in range(4):
        a = ps[i]; b = ps[(i + 1) % 4]
        f2 = G.face(bm, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mi)
        if f2 is not None and f2.normal.z > 0.5: pass


if MODE == "M15":
    # glazing bands + canopy on G2/G1 (21 North | colleges) and F16/F17 (27 Dining halls)
    SPEC = [("21 North | colleges", ["1089412873", "1086146160"], 19.84), ("27 Dining halls", ["1087909154", "1087909163"], 15.5)]
    for objname, pids, ztop in SPEC:
        obj, me, bm, slots = G.new_bm(objname)
        gm = slots.index("glass"); sm = slots.index("steel")
        bands = [2.2, 6.0, 9.8] if ztop > 16 else [2.2, 5.6, 9.0]
        nb = 0
        for pid in pids:
            pts = ccw([(p[0], p[1]) for p in POLYS[pid]])
            for i in range(len(pts) - 1):
                a = pts[i]; b = pts[i + 1]
                dx = b[0] - a[0]; dy = b[1] - a[1]
                L = math.hypot(dx, dy)
                if L < 2.0:
                    continue
                nx, ny = dy / L, -dx / L
                ax = a[0] + nx * 0.06; ay = a[1] + ny * 0.06
                bx = b[0] + nx * 0.06; by = b[1] + ny * 0.06
                # inset the band 0.4 m from the corners
                ia = 0.4 / L
                for zb in bands:
                    if zb + 1.4 > ztop: continue
                    p1 = (ax + (bx - ax) * ia, ay + (by - ay) * ia); p2 = (bx + (ax - bx) * ia, by + (ay - by) * ia)
                    f = G.face(bm, [(p1[0], p1[1], zb), (p2[0], p2[1], zb), (p2[0], p2[1], zb + 1.4), (p1[0], p1[1], zb + 1.4)], gm)
                    nb += 1
            # entrance canopy on the longest edge
            best = None
            for i in range(len(pts) - 1):
                a = pts[i]; b = pts[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1])
                if best is None or L > best[0]: best = (L, a, b)
            L, a, b = best
            dx = b[0] - a[0]; dy = b[1] - a[1]
            nx, ny = dy / L, -dx / L
            cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            hw = min(3.5, L / 2 - 1.0)
            ux, uy = dx / L, dy / L
            p0 = (cx - ux * hw, cy - uy * hw); p1 = (cx + ux * hw, cy + uy * hw)
            q0 = (p0[0] + nx * 2.6, p0[1] + ny * 2.6); q1 = (p1[0] + nx * 2.6, p1[1] + ny * 2.6)
            zc = 3.4
            f = G.face(bm, [(p0[0], p0[1], zc + 0.25), (q0[0], q0[1], zc + 0.25), (q1[0], q1[1], zc + 0.25), (p1[0], p1[1], zc + 0.25)], sm)
            if f is not None and f.normal.z < 0: f.normal_flip()
            G.face(bm, [(p0[0], p0[1], zc), (p1[0], p1[1], zc), (q1[0], q1[1], zc), (q0[0], q0[1], zc)], sm)
            G.face(bm, [(q0[0], q0[1], zc), (q1[0], q1[1], zc), (q1[0], q1[1], zc + 0.25), (q0[0], q0[1], zc + 0.25)], sm)
        G.finish_bm(obj, me, bm)
        print(objname, "glazing band faces", nb)
        LOG["actions"].append({"object": objname, "bands": bands, "band_faces": nb, "canopy": True})

elif MODE == "M13":
    obj, me, bm, slots = G.new_bm("27 Dining halls")
    gm = slots.index("steel"); sm = slots.index("stone"); cm = slots.index("copper"); gl = slots.index("glass")
    # C17 island bbox (27 Dining halls #1): x -179..-134.25, y -306..-261, h 15.5
    xmin, xmax, ymin = -179.0, -134.25, -306.0
    xs = [xmin, xmax]; xmid = 0.5 * (xmin + xmax)
    zc = 10.0
    x0 = xmid - 16; x1 = xmid + 12
    f = G.face(bm, [(x0, ymin - 3.5, zc + 0.4), (x1, ymin - 3.5, zc + 0.4), (x1, ymin, zc + 0.4), (x0, ymin, zc + 0.4)], gm)
    if f is not None and f.normal.z < 0: f.normal_flip()
    G.face(bm, [(x0, ymin, zc), (x1, ymin, zc), (x1, ymin - 3.5, zc), (x0, ymin - 3.5, zc)], gm)
    G.face(bm, [(x0, ymin - 3.5, zc), (x0, ymin - 3.5, zc + 0.4), (x1, ymin - 3.5, zc + 0.4), (x1, ymin - 3.5, zc)], gm)
    # column row under the canopy (0.35 m square, z 0.2..10.0), 8 columns
    ncol = 8
    for k in range(ncol):
        cx = x0 + 1.0 + (x1 - x0 - 2.0) * k / (ncol - 1)
        cy = ymin - 3.2
        box(bm, cx - 0.175, cy - 0.175, cx + 0.175, cy + 0.175, 0.2, zc, sm)
    # orange vertical fins on the east part of the south facade (z 0..6), 12 fins
    for k in range(12):
        cx = xmid + 0.5 + k * 0.9
        box(bm, cx - 0.07, ymin - 0.08, cx + 0.07, ymin + 0.5, 0.1, 6.0, cm)
    # 3 entrance steps at the south centre (x xmid-6..xmid+4)
    sx0 = xmid - 6; sx1 = xmid + 4
    for j, (dz, dy) in enumerate(((0.16, -0.5), (0.32, -1.0), (0.48, -1.5))):
        f = G.face(bm, [(sx0, ymin + dy, dz), (sx1, ymin + dy, dz), (sx1, ymin + dy + 0.5, dz), (sx0, ymin + dy + 0.5, dz)], sm)
        if f is not None and f.normal.z < 0: f.normal_flip()
        G.face(bm, [(sx0, ymin + dy, 0.0), (sx1, ymin + dy, 0.0), (sx1, ymin + dy, dz), (sx0, ymin + dy, dz)], sm)
    # glazing bands on the south facade (4 strips) to break the blank wall
    for zb in (2.4, 5.8, 9.0):
        f = G.face(bm, [(min(xs) + 1.0, ymin - 0.06, zb), (max(xs) - 1.0, ymin - 0.06, zb),
                        (max(xs) - 1.0, ymin - 0.06, zb + 1.5), (min(xs) + 1.0, ymin - 0.06, zb + 1.5)], gl)
        if f is not None: pass
    G.finish_bm(obj, me, bm)
    print("C17 details added at ymin %.1f xmid %.1f" % (ymin, xmid))
    LOG["actions"].append({"object": "27 Dining halls", "adds": ["canopy 3.5m", "8 columns", "12 fins", "3 steps", "3 glazing bands"],
                           "ymin": round(ymin, 1), "xmid": round(xmid, 1)})

elif MODE == "M14":
    obj, me, bm, slots = G.new_bm("21 North | colleges")
    sm = slots.index("stone")
    # H5 island: centre (292.25,276.0), bbox x 269.5..315.25, y 249.25..302.5, height 19.84
    ex = 315.25
    terraces = [(2.4, ex, ex + 4.0, 260.0, 292.0), (1.2, ex + 4.0, ex + 7.5, 258.0, 294.0), (0.4, ex + 7.5, ex + 11.0, 256.0, 296.0)]
    for (z, xa, xb, ya, yb) in terraces:
        f = G.face(bm, [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)], sm)
        if f is not None and f.normal.z < 0: f.normal_flip()
        # edge skirts
        G.face(bm, [(xb, ya, 0.0), (xb, yb, 0.0), (xb, yb, z), (xb, ya, z)], sm)
        G.face(bm, [(xa, ya, 0.0), (xb, ya, 0.0), (xb, ya, z), (xa, ya, z)], sm)
        G.face(bm, [(xa, yb, 0.0), (xa, yb, z), (xb, yb, z), (xb, yb, 0.0)], sm)
    G.finish_bm(obj, me, bm)
    print("H5 terraces added", terraces)
    LOG["actions"].append({"object": "21 North | colleges", "terraces": terraces})

bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True)
print("SAVED", DST)
json.dump(LOG, open(FIX + r"\work\step%s_ops.json" % LOG["step"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
