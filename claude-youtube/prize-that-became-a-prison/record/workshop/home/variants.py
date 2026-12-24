"""One nocast build; try chair layouts x dining cameras, print the head chair's size and gaps (no render)."""
import sys, os, math, json, time
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import numpy as np
import setkit as sk
sk.reset()
import home
import home_set as st
home.build(cast=False)
bpy.context.view_layer.update()
sc = bpy.context.scene
outdir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(outdir, exist_ok=True)

def group(ob):
    o = ob
    while o.parent is not None:
        o = o.parent
    return o.name

def place(layout):
    for n, (x, y, t) in layout.items():
        h = bpy.data.objects[n]
        h.location = (x, y, 0); h.rotation_euler = (0, 0, math.radians(t))
    bpy.context.view_layer.update()

def idpass(tag, loc, aim, lens, W=256, H=144, save=False):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(loc, aim, lens=lens)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    bpy.context.view_layer.update()
    tr, br, bl, tl = [Vector(v) for v in cam.data.view_frame(scene=sc)]
    mw = cam.matrix_world; org = mw.translation
    dg = bpy.context.evaluated_depsgraph_get()
    names, ids = [], {}
    buf = np.zeros((H, W), np.int32)
    for j in range(H):
        for i in range(W):
            p = tl + (tr - tl) * ((i + .5) / W) + (bl - tl) * ((j + .5) / H)
            d = (mw.to_3x3() @ p).normalized(); o = org.copy(); g = "none"
            for k in range(8):
                hit, lc, nr, ix, ob, _ = sc.ray_cast(dg, o, d)
                if not hit: break
                if "haze" in ob.name or "glass" in ob.name.lower() or "_ao" in ob.name:
                    o = lc + d * 0.003; continue
                g = group(ob); break
            if g not in ids: ids[g] = len(names); names.append(g)
            buf[j, i] = ids[g]
    sx = 1280 / W
    out = [tag]
    hk = ids.get("chair_head")
    if hk is None:
        print(tag, "head chair not visible"); return
    hy, hx = np.nonzero(buf == hk)
    out.append(f"head x {hx.min()*sx:.0f}-{hx.max()*sx+sx:.0f} y {hy.min()*sx:.0f}-{hy.max()*sx+sx:.0f} h {(hy.max()-hy.min()+1)*sx:.0f}px area {len(hx)/(W*H)*100:.1f}%")
    hp = np.stack([hx, hy], 1) * sx
    for n in names:
        if n.startswith("chair_") and n != "chair_head":
            ky, kx = np.nonzero(buf == ids[n])
            kp = np.stack([kx, ky], 1) * sx
            dmin = np.sqrt(((hp[:, None] - kp[None]) ** 2).sum(-1)).min()
            out.append(f"{n[6:]}:{dmin:.0f}")
    for n in ("d_sb_body", "d_sb_top"):
        if n in ids:
            ky, kx = np.nonzero(buf == ids[n]); out.append(f"{n} x {kx.min()*sx:.0f}-{kx.max()*sx+sx:.0f}")
    # fraction of frame that is end wall / upper walls
    wall = sum((buf == ids[n]).sum() for n in names if n.startswith("d_wall")) / (W * H)
    out.append(f"walls {wall*100:.0f}%")
    print("  ".join(out), flush=True)
    if save:
        import colorsys
        img = np.zeros((H, W, 3), np.float32)
        for k, n in enumerate(names):
            img[buf == k] = colorsys.hsv_to_rgb((k * 0.618) % 1, 0.65, 0.95)
        img[buf == hk] = (1, 1, 1)
        im = bpy.data.images.new(tag, W, H)
        im.pixels = np.concatenate([img[::-1], np.ones((H, W, 1), np.float32)], 2).ravel().tolist()
        im.filepath_raw = os.path.join(outdir, f"{tag}.png"); im.file_format = "PNG"; im.save()

spec = json.load(open(os.path.join(outdir, "spec.json")))
for lname, layout in spec["layouts"].items():
    place({k: tuple(v) for k, v in layout.items()})
    for cname, (loc, aim, lens) in spec["cams"].items():
        idpass(f"{lname}_{cname}", loc, aim, lens, save=spec.get("save", False))
