"""Build the home set (no render) and write an object-ID preview per camera (ray casts), plus geometry facts.
usage: python -I idcheck.py -- outdir [--cast] [cams...]"""
import sys, os, math, colorsys, time
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import numpy as np
import setkit as sk
a = sys.argv[sys.argv.index("--") + 1:]
outdir = a[0]
cast = "--cast" in a
cams = [x for x in a[1:] if not x.startswith("--")]
t0 = time.time()
sk.reset()
import home
home.build(cast=cast)
bpy.context.view_layer.update()
print("BUILD", round(time.time() - t0, 1), "s")
os.makedirs(outdir, exist_ok=True)

def group(ob):
    o = ob
    while o.parent is not None:
        o = o.parent
    return o.name

def facts():
    for n in ("chair_head", "chair_n2", "chair_s2", "dining-table", "chair_foot"):
        h = bpy.data.objects.get(n)
        if h is None:
            continue
        pts = []
        dg = bpy.context.evaluated_depsgraph_get()
        for o in [h] + list(h.children_recursive):
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
            pts += [mw @ v.co for v in me.vertices]
            ev.to_mesh_clear()
        lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
        print("FACT", n, "lo", [round(v, 3) for v in lo], "hi", [round(v, 3) for v in hi])
        if n in ("chair_head", "dining-table"):
            feet = [p for p in pts if p.z < 0.02]
            # cluster feet
            cl = []
            for p in feet:
                for c in cl:
                    if (c[0] - p).length < 0.08:
                        c[1].append(p); break
                else:
                    cl.append([p.copy(), [p]])
            for c in cl:
                cc = sum(c[1], Vector()) / len(c[1])
                print("   foot", n, tuple(round(v, 3) for v in cc), "n", len(c[1]), "r", round(max((q - cc).length for q in c[1]), 3))
            if n == "dining-table":
                ap = [p for p in pts if 0.3 < p.z < 0.7]
                print("   table under-top z range of parts 0.3-0.7: x", round(min(p.x for p in ap), 3), round(max(p.x for p in ap), 3), "y", round(min(p.y for p in ap), 3), round(max(p.y for p in ap), 3))
                top = [p for p in pts if p.z > 0.6]
                print("   table top z min", round(min(p.z for p in top), 3), "max", round(max(p.z for p in top), 3))
facts()

def idpass(name, W=320, H=180):
    c = home.CAMERAS[name]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    bpy.context.view_layer.update()
    fr = cam.data.view_frame(scene=sc)  # tr, br, bl, tl in camera space
    tr, br, bl, tl = [Vector(v) for v in fr]
    mw = cam.matrix_world
    org = mw.translation
    dg = bpy.context.evaluated_depsgraph_get()
    skip = lambda ob: "haze" in ob.name or "glass" in ob.name.lower()
    ids = {}
    buf = np.zeros((H, W), dtype=np.int32)
    depth = np.zeros((H, W), dtype=np.float32)
    names = []
    for j in range(H):
        v = (j + 0.5) / H
        for i in range(W):
            u = (i + 0.5) / W
            p = tl + (tr - tl) * u + (bl - tl) * v
            d = (mw.to_3x3() @ p).normalized()
            o = org.copy()
            gname = "none"
            for k in range(8):
                hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, d)
                if not hit:
                    break
                if skip(ob):
                    o = loc + d * 0.003
                    continue
                gname = group(ob)
                depth[j, i] = (loc - org).length
                break
            if gname not in ids:
                ids[gname] = len(names); names.append(gname)
            buf[j, i] = ids[gname]
    # colour image
    img = np.zeros((H, W, 3), dtype=np.float32)
    rng = np.random.RandomState(3)
    cols = {}
    for k, n in enumerate(names):
        h = (k * 0.6180339) % 1.0
        cols[k] = colorsys.hsv_to_rgb(h, 0.65, 0.95)
    for k in range(len(names)):
        img[buf == k] = cols[k]
    shade = np.clip(1.4 - depth / 8.0, 0.35, 1.0)[..., None]
    img *= shade
    im = bpy.data.images.new(f"id_{name}", W, H, float_buffer=False)
    im.pixels = np.concatenate([img[::-1], np.ones((H, W, 1), np.float32)], axis=2).ravel().tolist()
    im.filepath_raw = os.path.join(outdir, f"id_{name}.png"); im.file_format = "PNG"; im.save()
    # stats: per group pixel bbox (in 1280x720 px)
    sx, sy = 1280 / W, 720 / H
    stats = []
    for k, n in enumerate(names):
        ys, xs = np.nonzero(buf == k)
        if len(xs) == 0: continue
        stats.append((len(xs) / (W * H), n, int(xs.min() * sx), int(xs.max() * sx + sx), int(ys.min() * sy), int(ys.max() * sy + sy)))
    stats.sort(reverse=True)
    print(f"IDPASS {name}: legend (colour index order):")
    for k, n in enumerate(names):
        print(f"   {k:2d} {n} rgb {tuple(round(x, 2) for x in cols[k])}")
    for f, n, x0, x1, y0, y1 in stats[:40]:
        print(f"   {n:24s} {f * 100:5.1f}%  x {x0:4d}-{x1:4d}  y {y0:4d}-{y1:4d}")
    np.save(os.path.join(outdir, f"id_{name}.npy"), buf)
    # chairs: min pixel gap between the head chair and every other chair (1280 px units)
    hk = ids.get("chair_head")
    if hk is not None:
        hy_, hx_ = np.nonzero(buf == hk)
        hp = np.stack([hx_ * sx, hy_ * sy], 1)
        for n in names:
            if n.startswith("chair_") and n != "chair_head" or n == "dining-table":
                ky_, kx_ = np.nonzero(buf == ids[n])
                kp = np.stack([kx_ * sx, ky_ * sy], 1)
                dmin = np.sqrt(((hp[:, None, :] - kp[None, :, :]) ** 2).sum(-1)).min() if len(kp) and len(hp) else -1
                print(f"   GAP chair_head - {n}: {dmin:.0f} px")
    # the street light: which visible surfaces it reaches, which lie in the head chair's shadow
    sp = bpy.data.objects.get("street")
    if sp is not None and name in ("dining", "chair"):
        src = sp.matrix_world.translation
        sh = np.zeros((H, W, 3), np.float32)
        cnt = {"lit": 0, "chair_shadow": 0}
        for j in range(H):
            v = (j + 0.5) / H
            for i in range(W):
                if depth[j, i] <= 0:
                    continue
                u = (i + 0.5) / W
                pnt = tl + (tr - tl) * u + (bl - tl) * v
                d = (mw.to_3x3() @ pnt).normalized()
                hitp = org + d * depth[j, i]
                g = names[buf[j, i]]
                if g == "chair_head":
                    sh[j, i] = (0.2, 0.8, 0.2)
                    continue
                o2 = hitp + (src - hitp).normalized() * 0.002
                dd = (src - hitp).normalized()
                blk = None
                for k in range(10):
                    hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o2, dd)
                    if not hit:
                        break
                    if skip(ob) or "night" in ob.name:
                        o2 = loc + dd * 0.003
                        continue
                    blk = group(ob)
                    break
                if blk is None:
                    sh[j, i] = (1, 1, 1); cnt["lit"] += 1
                elif blk == "chair_head":
                    sh[j, i] = (0.9, 0.15, 0.1); cnt["chair_shadow"] += 1
                else:
                    sh[j, i] = (0.18, 0.18, 0.2)
        im = bpy.data.images.new(f"sh_{name}", W, H, float_buffer=False)
        im.pixels = np.concatenate([sh[::-1], np.ones((H, W, 1), np.float32)], axis=2).ravel().tolist()
        im.filepath_raw = os.path.join(outdir, f"sh_{name}.png"); im.file_format = "PNG"; im.save()
        print(f"   STREET {name}: {cnt}")
    with open(os.path.join(outdir, f"id_{name}.txt"), "w") as fh:
        fh.write("\n".join(names))
    return buf, names

for cname in (cams or list(home.CAMERAS)):
    idpass(cname)
print("DONE", round(time.time() - t0, 1), "s")
