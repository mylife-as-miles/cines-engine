"""Quick look at posed figures without rendering: z-buffered point splats of the evaluated meshes.

A working check for poses, fits and hands (no lights, no materials beyond a flat colour per object), cheap enough
to run outside the shared render lock. Real looks come from sheet.py through the render lock.
"""
import math

import bpy  # noqa: F401
import numpy as np


def _mesh_arrays(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = len(me.loop_triangles)
    me.calc_loop_triangles()
    tri = len(me.loop_triangles)
    idx = np.empty(tri * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", idx)
    idx = idx.reshape(-1, 3)
    ev.to_mesh_clear()
    mw = np.array(obj.matrix_world, np.float32)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    return co, idx


def splat(objs, path, yaw=0.0, pitch=0.0, size=(480, 720), colors=None, frame=None, zoom=1.0, center=None,
          extra_points=None, center_world=None):
    """objs: meshes; yaw: degrees, 0 = camera in front of a figure facing -Y; 180 = from behind.
    colors: {obj.name: (r,g,b) 0..1}. frame: (xmin, xmax, zmin, zmax) in view units, else auto."""
    pts, nrm, col = [], [], []
    for o in objs:
        if o.type not in ("MESH", "CURVES") or o.hide_render:
            continue
        if o.type == "CURVES":
            dg = bpy.context.evaluated_depsgraph_get()
            ev = o.evaluated_get(dg)
            pos = np.array([p.position for p in ev.data.points], np.float32) if hasattr(ev.data, "points") else None
            if pos is None or not len(pos):
                continue
            mw = np.array(o.matrix_world, np.float32)
            pos = pos @ mw[:3, :3].T + mw[:3, 3]
            pts.append(pos)
            nrm.append(np.tile([[0, 0, 1]], (len(pos), 1)).astype(np.float32))
            col.append(np.tile([(colors or {}).get(o.name, (0.25, 0.2, 0.18))], (len(pos), 1)))
            continue
        co, idx = _mesh_arrays(o)
        if not len(idx):
            continue
        a, b, c = co[idx[:, 0]], co[idx[:, 1]], co[idx[:, 2]]
        fn = np.cross(b - a, c - a)
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        # barycentric grids dense enough for ~1.5 mm spacing on every triangle (hole-free splats)
        edge = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1)),
                          np.linalg.norm(a - c, axis=1))
        nsub = np.clip(np.ceil(edge / 0.0015), 1, 24).astype(int)
        for k in np.unique(nsub):
            sel = nsub == k
            uu, vv = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
            m = (uu + vv) <= k
            uu, vv = uu[m] / k, vv[m] / k
            A, B, Cc = a[sel], b[sel], c[sel]
            smp = (A[:, None, :] * (1 - uu - vv)[None, :, None] + B[:, None, :] * uu[None, :, None]
                   + Cc[:, None, :] * vv[None, :, None]).reshape(-1, 3)
            pts.append(smp)
            nrm.append(np.repeat(fn[sel], len(uu), axis=0))
            col.append(np.tile([(colors or {}).get(o.name, (0.7, 0.7, 0.7))], (len(smp), 1)))
    if extra_points is not None:
        for p, c in extra_points:
            p = np.asarray(p, np.float32).reshape(-1, 3)
            pts.append(p)
            nrm.append(np.tile([[0, -1, 0]], (len(p), 1)).astype(np.float32))
            col.append(np.tile([c], (len(p), 1)))
    P = np.concatenate(pts)
    N = np.concatenate(nrm)
    C = np.concatenate(col).astype(np.float32)
    # camera basis: looking along d (from the camera toward the scene)
    y, p = math.radians(yaw), math.radians(pitch)
    d = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), -math.sin(p)], np.float32)  # yaw 0 looks +Y
    right = np.cross(d, [0, 0, 1]).astype(np.float32)
    right /= np.linalg.norm(right)
    up = np.cross(right, d)
    u, v, depth = P @ right, P @ up, P @ d
    if center_world is not None:
        cw = np.asarray(center_world, np.float32)
        center = (float(cw @ right), float(cw @ up))
    if frame is None:
        cu = (u.min() + u.max()) / 2 if center is None else center[0]
        cv = (v.min() + v.max()) / 2 if center is None else center[1]
        half = max(u.max() - u.min(), (v.max() - v.min()) * size[0] / size[1]) / 2 * 1.08 / zoom
        hv = half * size[1] / size[0]
        frame = (cu - half, cu + half, cv - hv, cv + hv)
    W, H = size
    px = ((u - frame[0]) / (frame[1] - frame[0]) * (W - 1)).astype(np.int32)
    py = ((frame[3] - v) / (frame[3] - frame[2]) * (H - 1)).astype(np.int32)
    ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    px, py, depth, N, C = px[ok], py[ok], depth[ok], N[ok], C[ok]
    key = py * W + px
    order = np.lexsort((depth, key))
    key_sorted = key[order]
    first = np.ones(len(order), bool)
    first[1:] = key_sorted[1:] != key_sorted[:-1]
    sel = order[first]
    light = np.array([-0.4, 0.5, 0.75], np.float32)
    light = light - d * 0.0
    light /= np.linalg.norm(light)
    facing = -(N[sel] @ d)
    nn = N[sel] * np.sign(facing)[:, None]
    shade = 0.25 + 0.75 * np.clip(nn @ (light * np.array([1, -1, 1], np.float32) if yaw == 0 else light), 0, 1)
    shade = 0.3 + 0.7 * np.clip(np.abs(facing), 0, 1) * 0.6 + 0.4 * np.clip(nn @ light, 0, 1) * 0.5
    img = np.full((H * W, 3), 0.45, np.float32)
    img[key[sel]] = np.clip(C[sel] * shade[:, None], 0, 1)
    save_png(img.reshape(H, W, 3), path)
    return frame


def save_png(rgb, path):
    """Write an HxWx3 float array (0..1, top row first) as a PNG through Blender's image API."""
    H, W = rgb.shape[:2]
    im = bpy.data.images.new("_preview", W, H, alpha=False)
    rgba = np.ones((H, W, 4), np.float32)
    rgba[..., :3] = rgb[::-1]
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
