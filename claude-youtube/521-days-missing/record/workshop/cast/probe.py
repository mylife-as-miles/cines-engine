"""Cheap geometry probe: ray-cast a clay-shaded image of the scene's meshes (no Cycles), for iterating shapes.

    import probe
    probe.shade(dict(loc=..., aim=..., lens=50), "out.png", res=(480, 270))
"""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _tris(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, tris, owner, vnorm = [], [], [], []
    for oi, o in enumerate(objs):
        ev = o.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except RuntimeError:
            continue
        if me is None:
            continue
        me.calc_loop_triangles()
        mw = ev.matrix_world
        m3 = mw.to_3x3().inverted().transposed()
        base = len(verts)
        verts += [mw @ v.co for v in me.vertices]
        vnorm += [(m3 @ v.normal).normalized() for v in me.vertices]
        for t in me.loop_triangles:
            tris.append(tuple(base + i for i in t.vertices))
            owner.append(oi)
        ev.to_mesh_clear()
    return verts, tris, owner, vnorm


def shade(cam, path, res=(480, 270), objs=None, key=(-0.5, -0.6, 0.8), rim=(0.6, 0.8, 0.3), tint=None):
    """Clay render: key + rim Lambert, smooth normals. `tint` maps an object-name substring to a grey value."""
    if objs is None:
        objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_get()]
    verts, tris, owner, vnorm = _tris(objs)
    bvh = BVHTree.FromPolygons(verts, tris)
    loc, aim = Vector(cam["loc"]), Vector(cam["aim"])
    fwd = (aim - loc).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd)
    W, H = res
    half = math.tan(math.atan(18.0 / cam.get("lens", 35)))
    key, rim = Vector(key).normalized(), Vector(rim).normalized()
    img = np.zeros((H, W, 3), np.float32)
    names = [o.name for o in objs]
    grey = []
    for n in names:
        g = 0.75
        for k, v in (tint or {}).items():
            if k in n:
                g = v
        grey.append(g)
    for j in range(H):
        for i in range(W):
            x = (2 * (i + 0.5) / W - 1) * half
            y = (1 - 2 * (j + 0.5) / H) * half * H / W
            d = (fwd + right * x + up * y).normalized()
            hit, n, idx, dist = bvh.ray_cast(loc, d)
            if hit is None:
                img[j, i] = (0.05, 0.05, 0.06)
                continue
            a, b, c = (verts[k] for k in tris[idx])
            # barycentric smooth normal
            v0, v1, v2 = b - a, c - a, hit - a
            d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
            d20, d21 = v2.dot(v0), v2.dot(v1)
            den = d00 * d11 - d01 * d01 or 1e-12
            bv = (d11 * d20 - d01 * d21) / den
            bw = (d00 * d21 - d01 * d20) / den
            bu = 1 - bv - bw
            ia, ib, ic = tris[idx]
            sn = (vnorm[ia] * bu + vnorm[ib] * bv + vnorm[ic] * bw)
            if sn.length < 1e-6:
                sn = n
            sn.normalize()
            if sn.dot(d) > 0:
                sn = -sn
            g = grey[owner[idx]]
            lam = 0.12 + 0.75 * max(0.0, sn.dot(key)) + 0.45 * max(0.0, sn.dot(rim)) ** 2
            fres = (1 - abs(sn.dot(d))) ** 3 * 0.25
            v = g * lam + fres
            img[j, i] = (v, v, v * 1.03)
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    out = bpy.data.images.new("probe", W, H)
    rgba = np.concatenate([img[::-1], np.ones((H, W, 1), np.float32)], axis=2)
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    print("PROBE wrote", path, flush=True)
