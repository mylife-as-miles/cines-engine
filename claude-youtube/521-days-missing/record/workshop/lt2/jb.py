"""the finished jacket as built, seen by ray casts: jb.py out.png turn[,turn..] [view=cam|top|zoom:cx,cy,w] [W]"""
import sys, time, math, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"
sys.path[:0] = [R, os.environ["ROOT"] + "/scenes", os.environ["ROOT"] + "/../noir-kit"]
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
out, turns = sys.argv[1], [float(v) for v in sys.argv[2].split(",")]
opt = dict(a.split("=") for a in sys.argv[3:])
view, W, H = opt.get("view", "cam"), int(opt.get("W", 760)), int(opt.get("H", 300))
SUN = np.array(eval(opt.get("sun", "(0.79,-0.54,0.29)")), float); SUN /= np.linalg.norm(SUN)
D0, camh = float(opt.get("D", 2.95)), float(opt.get("h", 1.38))
def lin(h):
    h = h.lstrip("#"); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
rows = []
for tdeg in turns:
    sk.reset()
    for k in [m for m in sys.modules if m.startswith("lake_town")]: del sys.modules[k]
    import lake_town_mats as mt, lake_town_geo as g, lake_town_jacket as J
    try:
        mt.M["zip"] = mt.pbr("zip", (.5, .5, .5))
    except Exception as e: print(e)
    t0 = time.time()
    J.build((0, 0), math.radians(tdeg), lambda x, y: 0.0)
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, MI, T, U, N, names, n0 = [], [], [], [], [], [], [], 0
    for ob in list(bpy.context.scene.objects) if not hasattr(g, "ROOTC") else bpy.data.objects:
        if ob.type not in ("MESH", "CURVE"): continue
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        if me is None or not len(me.polygons): continue
        me.calc_loop_triangles()
        nv, nt = len(me.vertices), len(me.loop_triangles)
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
        tr = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tr); tr = tr.reshape(-1, 3)
        tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
        mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", mi)
        cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)
        uv = np.zeros((len(me.loops), 2), np.float32)
        if me.uv_layers: me.uv_layers[0].uv.foreach_get("vector", uv_ := np.empty(len(me.loops) * 2, np.float32)); uv = uv_.reshape(-1, 2)
        tn = np.full(nv, .5, np.float32)
        if "tone" in me.attributes and me.attributes["tone"].domain == "POINT": me.attributes["tone"].data.foreach_get("value", tn)
        V.append(co); F.append(tr + n0); N.append(cn[tl]); U.append(uv[tl]); T.append(tn[tr]); n0 += nv
        ms = [m.name if m else "?" for m in me.materials] or ["?"]
        names += ms; MI.append(np.minimum(mi, len(ms) - 1) + len(names) - len(ms))
        ev.to_mesh_clear()
    V, F, MI, T, U, N = (np.concatenate(a) for a in (V, F, MI, T, U, N))
    print("BUILT turn", tdeg, "faces", len(F), "extent", V.min(0).round(3), V.max(0).round(3), round(time.time() - t0, 1), "s", flush=True)
    bv = BVHTree.FromPolygons(V.tolist(), F.tolist())
    if view == "cam":
        eye, aim, f = np.array((0, -D0, camh)), np.array((0.0, 0, 0.0)), 1280 * float(opt.get("z", 1.0))
        fw = np.array((0, 1.0, 0)); r = np.array((1.0, 0, 0)); u = np.array((0, 0, 1.0)); ycen = -camh / D0 * f
    elif view == "top":
        eye, f = np.array((float(opt.get("cx", 0)), float(opt.get("cy", 0)), 3.0)), W / float(opt.get("w", 1.3)) * 3.0
        fw = np.array((0, 0, -1.0)); r = np.array((1.0, 0, 0)); u = np.array((0, 1.0, 0)); ycen = 0
    else:
        cx, cy, w = (float(opt[k]) for k in ("cx", "cy", "w"))
        eye = np.array((cx, cy - 0.85, 0.75)); a = np.array((cx, cy, 0.03)); fw = (a - eye); L_ = np.linalg.norm(fw); fw /= L_; f = W / w * L_
        r = np.cross(fw, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, fw); ycen = 0
    cols = {}
    D = mt and J.DENIM
    img = np.zeros((H, W, 3), np.float32); Lg = Vector(SUN)
    amb = lambda n: np.array((.16, .21, .34)) * (0.55 + 0.45 * n[2])
    for j in range(H):
        for i in range(W):
            d = fw * f + r * (i - W / 2 + .5) + u * (ycen - (j - H / 2 + .5)); d /= np.linalg.norm(d)
            h = bv.ray_cast(Vector(eye), Vector(d))
            if h[0] is None:
                p = eye + d * (-eye[2] / d[2]); s = bv.ray_cast(Vector(p) + Vector((0, 0, .001)), Lg, 3)
                base = np.array((.30, .285, .265)); img[j, i] = base * ((1.6 * SUN[2] * np.array((1, .76, .5)) if s[0] is None else 0) + amb((0, 0, 1))) * 1.8
                continue
            fi = h[2]; p = np.array(h[0]); a, b, c = V[F[fi]]
            v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; dn = d00 * d11 - d01 * d01 + 1e-20
            B = (d11 * d20 - d01 * d21) / dn; C = (d00 * d21 - d01 * d20) / dn; bc = np.array((1 - B - C, B, C))
            n = bc @ N[fi]; n /= np.linalg.norm(n) + 1e-12
            if n @ d > 0: n = -n
            nm = names[MI[fi]]; t = float(bc @ T[fi]); uv = bc @ U[fi]
            if "denim" in nm:
                k = .88 if "band" in nm else 1.0
                col = lin(D["mid"]) * k
                wn = np.clip((t - .56) / .39, 0, 1); dp = np.clip((.46 - t) / .36, 0, 1)
                col = col * (1 - .85 * wn) + lin(D["worn"]) * k * .85 * wn; col = col * (1 - .7 * dp) + lin(D["deep"]) * k * .7 * dp
            elif "plaid" in nm:
                P_ = 0.062; q = uv / P_ + 40; q = q - np.floor(q); col = lin(D["plaid"]).copy()
                for z in q:
                    if abs(z - .5) < .024 / P_ / 2: col = col * .38 + lin(D["plaid_dark"]) * .62
                for z in q:
                    if abs(z - .10) < .0026 / P_ / 2: col = col * .45 + lin(D["plaid_line"]) * .55
            elif "thread" in nm: col = lin(D["thread"])
            elif "tape" in nm: col = lin(D["tape"])
            else: col = np.array((.55, .54, .52))
            s = bv.ray_cast(h[0] + Vector(n) * 0.0012, Lg, 3)
            l = max(0.0, float(n @ SUN))
            img[j, i] = col * ((1.6 * l * np.array((1, .76, .5)) if s[0] is None else 0) + amb(n)) * 1.8
    rows.append(img)
img = np.concatenate(rows, 0); img = np.clip(img, 0, 1) ** (1 / 2.2)
im = bpy.data.images.new("v", img.shape[1], img.shape[0]); a = np.ones((*img.shape[:2], 4), np.float32); a[..., :3] = img[::-1]
im.pixels.foreach_set(a.ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save(); print("WROTE", out)
