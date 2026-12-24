"""A colour estimate of a frame by ray casts (no render): cprobe.py cam[,cam] W out.png [key=value ...]
Base colours are read from the node trees (textures at their mean), one sun ray, a few sky rays, the haze, the film grade.
keys: sun=az,alt,power  col=r,g,b  fill=r,g,b  skyk=0.1  ev=-0.3  ao=3  loc=x,y,z az= pitch= lens= shift=  crop=x0,y0,x1,y1 (0..1)"""
import sys, time, math, os
S = os.environ["S"]
R = S + "/dev/scenes/stages"
RT = os.environ["ROOT"]
sys.path[:0] = [R, RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit", S]
cams, W, out = sys.argv[1].split(","), int(sys.argv[2]), sys.argv[3]
opt = dict(a.split("=", 1) for a in sys.argv[4:])
os.environ.setdefault("TIME", "dawn")
sys.argv = ["x", "--", "lake_town", ",".join(cams), "x"]
import bpy, numpy as np
from mathutils import Vector
import setkit as sk
import lutq
sk.reset()
import lake_town as lt
import lake_town_mats as mt
t = time.time(); lt.build(); print("BUILD", round(time.time() - t, 1), flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
H = W * 9 // 16
TIME = os.environ["TIME"]
fl = lambda k, d: np.array([float(v) for v in opt[k].split(",")]) if k in opt else np.array(d, float)
sky = mt.SKYS[TIME]

def u32(x): return x & 0xFFFFFFFF
def rot(x, k): return u32((x << k) | (x >> (32 - k)))
def objrand(name):
    i = 0
    for c in name.encode(): i = u32(i * 37 + c)
    a = b = c = u32(0xdeadbeef + (2 << 2) + 13)
    a = u32(a + i)
    for (p, q, r) in (("c", "b", 14), ("a", "c", 11), ("b", "a", 25), ("c", "b", 16), ("a", "c", 4), ("b", "a", 14), ("c", "b", 24)):
        v = dict(a=a, b=b, c=c); x = u32((v[p] ^ v[q]) - rot(v[q], r))
        if p == "a": a = x
        elif p == "b": b = x
        else: c = x
    return c / 0xFFFFFFFF

def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
class Ev:
    """expected value of a socket"""
    def __init__(s, pos, rnd, loc): s.pos, s.rnd, s.loc, s.memo = np.array(pos), rnd, np.array(loc), {}
    def sock(s, k):
        if k.is_linked:
            l = k.links[0]; return s.out(l.from_node, l.from_socket)
        v = getattr(k, "default_value", 0.5)
        try: return np.array(v)[:3].astype(float)
        except Exception: return float(v)
    def f(s, k):
        v = s.sock(k); return float(np.mean(v)) if isinstance(v, np.ndarray) else float(v)
    def out(s, n, o):
        key = (n.name, o.identifier)
        if key not in s.memo: s.memo[key] = s._out(n, o)
        return s.memo[key]
    def _out(s, n, o):
        t = n.type; I = n.inputs
        if t == "MIX":
            ty = "RGBA" if n.data_type == "RGBA" else "VALUE"
            fa = [i for i in I if i.name == "Factor" and i.type == "VALUE"][0]; A = [i for i in I if i.name == "A" and i.type == ty][0]; B = [i for i in I if i.name == "B" and i.type == ty][0]
            f = min(1, max(0, s.f(fa))); a, b = s.sock(A), s.sock(B)
            if ty == "VALUE": a, b = float(np.mean(a)), float(np.mean(b))
            m = n.blend_type if ty == "RGBA" else "MIX"
            return a * (1 - f) + b * f if m == "MIX" else a * (1 - f) + a * b * f if m == "MULTIPLY" else a + b * f
        if t == "MAP_RANGE":
            v, a, b, c, d = (s.f(I[k]) for k in ("Value", "From Min", "From Max", "To Min", "To Max"))
            q = (v - a) / (b - a) if b != a else 0.0; q = min(1, max(0, q))
            if n.interpolation_type != "LINEAR": q = smooth(q)
            return c + (d - c) * q
        if t == "MATH":
            a, b = s.f(I[0]), s.f(I[1]); op = n.operation
            r = dict(ADD=lambda: a + b, SUBTRACT=lambda: a - b, MULTIPLY=lambda: a * b, DIVIDE=lambda: a / b if b else 0, POWER=lambda: max(a, 0) ** b, ABSOLUTE=lambda: abs(a), FRACT=lambda: a - math.floor(a),
                     GREATER_THAN=lambda: float(a > b), LESS_THAN=lambda: float(a < b), MAXIMUM=lambda: max(a, b), MINIMUM=lambda: min(a, b), SINE=lambda: math.sin(a), COSINE=lambda: math.cos(a), EXPONENT=lambda: math.exp(min(50, a)),
                     SQRT=lambda: math.sqrt(max(a, 0)), FLOOR=lambda: math.floor(a), ROUND=lambda: round(a), MODULO=lambda: math.fmod(a, b) if b else 0, ARCTAN2=lambda: math.atan2(a, b), SMOOTH_MIN=lambda: min(a, b)).get(op, lambda: 0.5)()
            return min(1, max(0, r)) if n.use_clamp else r
        if t == "TEX_NOISE": return 0.5
        if t == "TEX_VORONOI": return np.array((.5, .5, .5)) if o.name in ("Color", "Position") else 0.4
        if t == "TEX_BRICK": return (s.sock(I["Color1"]) + s.sock(I["Color2"])) / 2 if o.name == "Color" else 0.0
        if t == "TEX_WHITE_NOISE": return 0.5
        if t == "ATTRIBUTE": return 0.5 if o.name == "Fac" else np.array((.5, .5, .5))
        if t == "OBJECT_INFO": return s.rnd if o.name == "Random" else np.zeros(3)
        if t == "NEW_GEOMETRY": return s.pos if o.name == "Position" else np.array((0, 0, 1.0)) if o.type == "VECTOR" else 0.0
        if t == "TEX_COORD": return s.loc if o.name == "Object" else np.array((.3, .3, 0))
        if t == "SEPXYZ": v = s.sock(I[0]); v = v if isinstance(v, np.ndarray) else np.full(3, v); return float(v["XYZ".index(o.name)])
        if t == "SEPARATE_COLOR": v = s.sock(I[0]); v = v if isinstance(v, np.ndarray) else np.full(3, v); return float(v[[x.name for x in n.outputs].index(o.name)])
        if t in ("COMBXYZ", "COMBINE_COLOR"): return np.array([s.f(i) for i in I[:3]])
        if t == "VECT_MATH":
            a = s.sock(I[0]); a = a if isinstance(a, np.ndarray) else np.full(3, a)
            b = s.sock(I[1]) if len(I) > 1 else np.zeros(3); b = b if isinstance(b, np.ndarray) else np.full(3, float(b)); op = n.operation
            if op == "SCALE": return a * s.f(I["Scale"])
            if op == "DOT_PRODUCT": return float(a @ b)
            return dict(ADD=a + b, SUBTRACT=a - b, MULTIPLY=a * b).get(op, a / (np.linalg.norm(a) + 1e-9) if op == "NORMALIZE" else a)
        if t == "MAPPING": return s.sock(I["Vector"])
        if t == "VALTORGB": 
            v = s.f(I[0]); return np.array(n.color_ramp.evaluate(v)[:3])
        if t == "RGB": return np.array(n.outputs[0].default_value[:3])
        if t == "GAMMA": return np.maximum(s.sock(I[0]), 0) ** s.f(I[1])
        if t == "HUE_SAT": return s.sock(I["Color"])
        if t == "BRIGHTCONTRAST": return s.sock(I["Color"])
        if t == "LIGHT_PATH": return 1.0 if o.name == "Is Camera Ray" else 0.0
        if t == "LAYER_WEIGHT": return 0.3
        if t == "BUMP": return np.array((0, 0, 1.0))
        return 0.5
EMIT = {}
def base(m, ob, p, loc, fi):
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        e = next((n for n in nt.nodes if n.type == "EMISSION"), None)
        if e is not None and m.get("emitter"):
            ev = Ev(p, RND(ob), loc); return np.zeros(3), np.array(ev.sock(e.inputs["Color"])) * ev.f(e.inputs["Strength"]), 0, 1.0
        c = next((n for n in nt.nodes if n.type.startswith("BSDF") and "Color" in n.inputs), None)
        return (np.array(c.inputs["Color"].default_value[:3]) if c else np.full(3, .3)) * (0.04 if "glass" in m.name else 0.6), np.zeros(3), (1.0 if "glass" in m.name else 0), 1.0
    ev = Ev(p, RND(ob), loc); c = ev.sock(b.inputs["Base Color"])
    ro = ev.f(b.inputs["Roughness"]); me = ev.f(b.inputs["Metallic"])
    return np.array(c) if isinstance(c, np.ndarray) else np.full(3, c), np.zeros(3), (1.0 if ro < 0.13 else 0.0), me
_r = {}
def RND(ob):
    if ob.name not in _r: _r[ob.name] = objrand(ob.name)
    return _r[ob.name]

def skycol(d):
    d = np.asarray(d, float); z = max(0.0, d[2]); s = sky
    mr = lambda v, a, b, c, e, sm=False: c + (e - c) * (smooth((v - a) / (b - a)) if sm else min(1, max(0, (v - a) / (b - a))))
    mix = lambda f, a, b: np.array(a) * (1 - f) + np.array(b) * f
    c = mix(mr(z, s["top"] * .3, s["top"], 1, 0, True), s["zenith"], s["mid"])
    c = mix(mr(z, 0, s["top"] * .62, 1, 0) ** 1.5, c, s["horizon"])
    a = math.radians(s["glow_az"]); h = math.hypot(d[0], d[1]) + 1e-9
    dt = (d[0] * math.sin(a) + d[1] * math.cos(a)) / h
    near = smooth((dt - math.cos(math.radians(s["glow_w"]))) / (1 - math.cos(math.radians(s["glow_w"]))))
    lift = mr(z, 0, s["glow_h"], 1, 0, True) ** 1.4
    return c + np.array(s["glow"]) * near * lift
hz = mt.HAZE[TIME]
def haze(col, O, D, L, p):
    fog = skycol((D[0], D[1], .05)) * np.array(hz["tint"]); d = max(0, L - hz["d0"])
    zc, zp = max(0, O[2]), max(0, p[2]); ec, ep = math.exp(-zc / hz["H"]), math.exp(-zp / hz["H"])
    mean = ec if abs(zp - zc) < .05 else (ec - ep) * hz["H"] / (zp - zc)
    f = (1 - math.exp(-(d / hz["dd"] + d * hz["rho"] * mean))) * hz["k"]
    return col * (1 - f) + fog * f
rs = np.random.RandomState(1)
for cam in cams:
    c = dict(lt.CAMERAS[cam])
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    if "loc" in opt or "az" in opt:
        loc = tuple(fl("loc", c["loc"])); k = lt._cam(loc, float(opt.get("az", 0)), float(opt.get("lens", c["lens"])), pitch=float(opt.get("pitch", 0)))
        c.update(loc=loc, aim=k["aim"], lens=k["lens"])
    co = sk.camera(c["loc"], c["aim"], c["lens"]); co["stage_camera"] = cam
    lt.apply_camera(lt.which_camera() or cam)
    if "shift" in opt: co.data.shift_y = float(opt["shift"])
    for cc in sc.collection.children: cc.hide_viewport = cc.hide_render
    for o in bpy.data.objects:
        if "halo" in o.name or o.name.startswith("quad_prop") and "props" not in opt: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    li = next((l["ob"] for l in lt.g.LIGHTS if l["group"] == "moon"), None)
    Ls = li.matrix_world.to_3x3() @ Vector((0, 0, 1)); pw, scol = li.data.energy, np.array(li.data.color[:3])
    if "sun" in opt:
        a, al, pw = fl("sun", 0); a, al = math.radians(a), math.radians(al); Ls = Vector((math.sin(a) * math.cos(al), math.cos(a) * math.cos(al), math.sin(al)))
    scol = fl("col", scol); fill = fl("fill", sky["fill"]); skyk = float(opt.get("skyk", sky.get("diffuse", 1.0))); ev_ = float(opt.get("ev", c.get("exposure", 0)))
    if "norange" not in opt and "nofill" in opt: fill = fill * 0
    M_ = np.array(co.matrix_world); tr, br, bl, tl = [np.array(v) for v in co.data.view_frame(scene=sc)]
    x0, y0, x1, y1 = fl("crop", (0, 0, 1, 1)); w_, h_ = W, int(W * (y1 - y0) / (x1 - x0) * 9 / 16)
    img = np.zeros((h_, w_, 3)); O = Vector(M_[:3, 3]); cache = {}; n_ao = int(opt.get("ao", 3)); t = time.time()
    # mean light of the sky on a horizontal and a vertical face (for the report)
    qs = rs.normal(size=(4000, 3)); qs /= np.linalg.norm(qs, axis=1)[:, None]
    up = np.mean([skycol(q) * max(0, q[2]) * 4 for q in qs[:1500] if q[2] > 0], 0) / 2 
    print("AMBIENT on a level surface (radiance units): sky", (up * skyk).round(3), "+ fill", np.round(fill, 3), " sun on level", (scol * pw * max(0, Ls.z) / math.pi).round(3), "facing", (scol * pw / math.pi).round(3))
    LL = []
    for l in lt.g.LIGHTS:
        o = l["ob"]
        if o.data.type in ("POINT", "SPOT") and o.data.energy > 0 and not (o.users_collection and o.users_collection[0].hide_render):
            rc = o.light_linking.receiver_collection
            LL.append((o.matrix_world.translation.copy(), o.data.energy / (4 * math.pi ** 2), np.array(o.data.color[:3]), (o.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized() if o.data.type == "SPOT" else None,
                       math.cos(o.data.spot_size / 2) if o.data.type == "SPOT" else -1, set(x.name for x in rc.objects) if rc else None))
    RC = sc
    if "bvh" in opt:
        import bvhcast
        if "_RC" not in globals(): globals()["_RC"] = bvhcast.Caster(sc)
        RC = globals()["_RC"]
    glass_ = {x.name for x in bpy.data.objects if "glass" in x.name or "globe" in x.name or "bulb" in x.name}
    seen = {}
    def shade(O, D, depth=0):
        hit, p, n, fi, ob, mw = RC.ray_cast(dg, O, D)
        if not hit: return skycol(D)
        L = (p - O).length
        if n.dot(D) > 0: n = -n
        try: m = ob.material_slots[ob.data.polygons[fi].material_index].material
        except Exception: m = ob.material_slots[0].material if ob.material_slots else None
        if m is None: return np.full(3, .1)
        if depth == 0: seen[(ob.name if ob.name[:2] not in ("at", "la") else ob.name[:2], m.name)] = seen.get((ob.name if ob.name[:2] not in ("at", "la") else ob.name[:2], m.name), 0) + 1
        k = (m.name, ob.name) if len(cache) < 60000 else (m.name, "")
        big = m.name in ("town ground", "canyon range", "river bank", "river", "lots from the air", "lawn soil")
        if big: q_ = 45 if m.name == "canyon range" else 6; k = (m.name, ob.name, int(p.x // q_), int(p.y // q_), int(p.z // q_))
        if k not in cache: cache[k] = base(m, ob, p, mw.inverted() @ p, fi)
        bc, em, mir, metal = cache[k]
        s = np.zeros(3); d = n.dot(Ls)
        P = p + n * 0.006
        if d > 0:
            J = Vector(rs.normal(0, 0.012, 3))
            if not RC.ray_cast(dg, P, (Ls + J).normalized())[0]: s = s + scol * pw / math.pi * d
        for lp_, li_, lc_, ld_, lk_, rc_ in LL:
            v = lp_ - p; dd = v.length
            if dd > 70 or (rc_ is not None and ob.name not in rc_): continue
            v /= dd; q = n.dot(v)
            if q <= 0: continue
            e_ = li_ / dd ** 2 * q
            if e_ < 0.002: continue
            if ld_ is not None:
                k_ = -v.dot(ld_)
                if k_ < lk_: continue
                e_ *= smooth((k_ - lk_) / max(1e-3, (1 - lk_) * 0.5))
            h3 = RC.ray_cast(dg, P, v, distance=max(0.01, dd - 0.45))
            if h3[0]: continue
            s = s + lc_ * e_
        am = np.zeros(3)
        for q in range(n_ao):
            v = Vector(rs.normal(size=3)).normalized(); v = (n + v * 0.999).normalized()
            h2 = RC.ray_cast(dg, P, v, distance=40)
            if not h2[0]: am = am + (skycol(v) * skyk + fill)
            else: am = am + np.array((.10, .10, .11)) * (1 if h2[1].z > 0.5 else 1.3) 
        c_ = bc * (s + am / max(1, n_ao)) + em
        fr = 0.04 + 0.96 * (1 - abs(n.dot(D))) ** 5
        if mir and depth == 0:
            r = D - 2 * D.dot(n) * n; c_ = c_ * (1 - fr) + shade(P, r, 1) * fr
        if m.name.startswith("asphalt street") and depth == 0 and TIME == "night":
            r = (D - 2 * D.dot(n) * n + Vector((rs.normal(0, .03), rs.normal(0, .03), rs.normal(0, .06)))).normalized()
            if r.z < 0: r.z = -r.z
            f0 = 0.03 + 0.97 * (1 - abs(n.dot(D))) ** 5; c_ = c_ * (1 - f0) + shade(P, r, 1) * f0
        if metal > 0.5 and depth == 0: c_ = bc * shade(P, (D - 2 * D.dot(n) * n + Vector(rs.normal(0, .1, 3))).normalized(), 1) + 0.3 * c_
        if not m.get("emitter"): c_ = haze(c_, O, D, L, p)
        return c_
    for y in range(h_):
        for x in range(w_):
            u, v = x0 + (x + .5) / w_ * (x1 - x0), y0 + (y + .5) / h_ * (y1 - y0)
            d = tl + (tr - tl) * u + (bl - tl) * v; D = Vector(M_[:3, :3] @ d).normalized()
            img[y, x] = shade(O + D * 0.03, D)
    g_ = np.stack([np.clip(img, 0, 60)], 0)[0]
    pic = np.array([[lutq.fwd(px, ev_) for px in row] for row in g_]) if W * h_ < 9000 else None
    if pic is None:
        la, P3, ax = lutq.la, lutq.P, lutq.ax
        q = np.interp(np.log2(np.maximum(g_ * 2 ** ev_, 2 ** -9.4)), la, np.arange(len(la))); i = np.minimum(q.astype(int), len(la) - 2); f = q - i; pic = 0
        for a in (0, 1):
            for b in (0, 1):
                for e in (0, 1):
                    wgt = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if e else 1 - f[..., 2])
                    pic = pic + wgt[..., None] * P3[i[..., 0] + a, i[..., 1] + b, i[..., 2] + e]
    lu = pic @ np.array((.2126, .7152, .0722))
    print("CPROBE", cam, "ev", ev_, "mean %.0f p10 %.0f p50 %.0f p90 %.0f p99 %.0f" % (lu.mean(), *np.percentile(lu, (10, 50, 90, 99))), round(time.time() - t, 1), "s")
    print("SEEN", [(k[0], k[1], round(v / w_ / h_ * 100, 1)) for k, v in sorted(seen.items(), key=lambda a: -a[1])[:int(opt.get("seen", 14))]])
    im = bpy.data.images.new(cam, w_, h_); a = np.ones((h_, w_, 4), np.float32); a[..., :3] = np.clip(pic[::-1] / 255.0, 0, 1)
    im.pixels.foreach_set(a.ravel()); im.filepath_raw = out.replace(".png", f"_{cam}.png"); im.file_format = "PNG"; im.save()
    print("WROTE", im.filepath_raw, flush=True)
