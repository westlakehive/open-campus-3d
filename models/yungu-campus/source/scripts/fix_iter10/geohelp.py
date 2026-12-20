# -*- coding: utf-8 -*-
"""bmesh helpers for iter4 fixes (stairs, quads, flips). Run inside Blender."""
import bpy, bmesh, json, math


def new_bm(objname):
    obj = bpy.data.objects[objname]
    me = obj.data
    slots = [s.material.name if s.material else None for s in obj.material_slots]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    return obj, me, bm, slots


def finish_bm(obj, me, bm):
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    bpy.context.view_layer.update()


def face(bm, pts, mat_index):
    vs = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(vs)
    except ValueError:
        return None
    f.material_index = mat_index
    f.smooth = False
    return f


def _segs(v_start, direction, z_top, z_bottom, tread, riser, landing):
    n_steps = max(1, int(math.ceil((z_top - z_bottom) / riser)))
    dz = (z_top - z_bottom) / n_steps
    segs = []
    a = v_start; b = v_start + direction * landing
    segs.append((min(a, b), max(a, b), z_top))
    cur = b; z = z_top
    for i in range(n_steps):
        z = max(z_top - dz * (i + 1), z_bottom)
        nv = cur + direction * tread
        segs.append((min(cur, nv), max(cur, nv), z))
        cur = nv
    return segs


def stair_along_x(bm, mat_index, x_start, direction, y0, y1, z_top, z_bottom, tread=0.42, riser=0.17, landing=0.55):
    """Stair descending from x_start in `direction` (-1 west / +1 east)."""
    segs = _segs(x_start, direction, z_top, z_bottom, tread, riser, landing)
    for (a, b, z) in segs:
        face(bm, [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], mat_index)
    for i in range(len(segs) - 1):
        a0, b0, z0 = segs[i]; a1, b1, z1 = segs[i + 1]
        if abs(z0 - z1) < 1e-6:
            continue
        if direction < 0:
            xr = a1
            face(bm, [(xr, y0, z1), (xr, y0, z0), (xr, y1, z0), (xr, y1, z1)], mat_index)
        else:
            xr = b1
            face(bm, [(xr, y0, z0), (xr, y0, z1), (xr, y1, z1), (xr, y1, z0)], mat_index)
    for (a, b, z) in segs:
        face(bm, [(a, y0, z_bottom), (b, y0, z_bottom), (b, y0, z), (a, y0, z)], mat_index)
        face(bm, [(a, y1, z), (b, y1, z), (b, y1, z_bottom), (a, y1, z_bottom)], mat_index)
    return len(segs)


def stair_along_y(bm, mat_index, y_start, direction, x0, x1, z_top, z_bottom, tread=0.42, riser=0.17, landing=0.55):
    """Stair descending from y_start in `direction` (+1 north / -1 south)."""
    segs = _segs(y_start, direction, z_top, z_bottom, tread, riser, landing)
    for (a, b, z) in segs:
        face(bm, [(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)], mat_index)
    for i in range(len(segs) - 1):
        a0, b0, z0 = segs[i]; a1, b1, z1 = segs[i + 1]
        if abs(z0 - z1) < 1e-6:
            continue
        if direction > 0:
            yr = a1
            face(bm, [(x0, yr, z1), (x1, yr, z1), (x1, yr, z0), (x0, yr, z0)], mat_index)
        else:
            yr = b1
            face(bm, [(x0, yr, z0), (x1, yr, z0), (x1, yr, z1), (x0, yr, z1)], mat_index)
    for (a, b, z) in segs:
        face(bm, [(x0, a, z_bottom), (x0, a, z), (x0, b, z), (x0, b, z_bottom)], mat_index)
        face(bm, [(x1, a, z), (x1, a, z_bottom), (x1, b, z_bottom), (x1, b, z)], mat_index)
    return len(segs)
