"""The living map: real land from geo_bake.py, drawn with a flying camera, cloud, sun, borders that light and lift."""
import json, math
import cv2
import moderngl
import numpy as np
import skia
from gl import GL, Camera, HERE, SIGNAL, cl, mixf, ss
from geo_bake import GEO, SHEETS

ROOT = HERE.parent
DATA = json.loads((ROOT / "gfx/data/map_region.json").read_text())
FONT = str(ROOT / "gfx/fonts/archivo/Archivo[wdth,wght].ttf")
AW, AH = 4096, 1024                                         # the word atlas


def place(name): x, y = DATA["places"][name]; return np.array([x, -y])


def face(size, wght=600, wdth=100):
    tf = skia.Typeface.MakeFromFile(FONT)
    tag = lambda s: int.from_bytes(s.encode(), "big")
    C = skia.FontArguments.VariationPosition
    fa = skia.FontArguments().setVariationDesignPosition(C(C.Coordinates([C.Coordinate(tag("wght"), float(wght)), C.Coordinate(tag("wdth"), float(wdth))])))
    return skia.Font(tf.makeClone(fa), size)


def tracked(canvas, text, x, y, font, paint, track=0.0):
    """Draw letters with tracking; returns the end x."""
    g = font.textToGlyphs(text); w = font.getWidths(g)
    for i, ch in enumerate(text):
        canvas.drawString(ch, x, y, font, paint); x += w[i] + track
    return x - track


def atlas(words):
    """Each word on its own row: returns the picture (coverage) and its boxes (u, v, w, h)."""
    n = max(2, len(words)); row = AH // n; surf = skia.Surface(AW, AH); boxes = []
    with surf as c:
        c.clear(skia.ColorBLACK)
        for i, (txt, wght, wdth, track) in enumerate(words):
            f = face(row * .92, wght, wdth); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
            tr = track * row; W = sum(f.getWidths(f.textToGlyphs(txt))) + tr * (len(txt) - 1)
            if W > AW - 40: f.setSize(f.getSize() * (AW - 40) / W); tr *= (AW - 40) / W
            y = i * row + row * .5 + f.getSize() * .35; x1 = tracked(c, txt, 20, y, f, p, tr); cap = f.getSize() * .70
            boxes.append((12 / AW, (y - cap - 14) / AH, (x1 + 8 - 12) / AW, (cap + 28) / AH))
    a = surf.toarray()[..., 0].copy()
    return a, boxes


def cached(name, make):
    """Slow one-off bakes, kept in out/gfx3/geo (delete the .npy to redo one)."""
    f = GEO / f"bake_{name}.npy"
    if not f.exists(): np.save(f, make())
    return np.load(f)


class Land:
    WORDS = [("OREGON", 640, 112, .16), ("UTAH", 640, 112, .16), ("HUNTINGTON", 600, 108, .12)]

    def __init__(s, g, sun_az=248.0, sun_el=17.0, reliefs=(3.0, 15.0), words=None):
        s.g = g; s.words = [tuple(w) for w in (words or s.WORDS)]; c = g.c; a, e = math.radians(sun_az), math.radians(sun_el)
        s.sun = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
        L = lambda n: np.load(GEO / n)
        s.T = {}
        for k in ("wide", "near", "far"):
            for q, ty in (("h", "f2"), ("g", "f2"), ("c", "f1"), ("w", "f1")): s.T[k[0] + q] = g.tex(L(f"{k}_{q}.npy"), ty, aniso=2.0 if q == "c" else 1.0)
        s.box = {k: (d["box"][0], -d["box"][1], d["box"][2] - d["box"][0], d["box"][3] - d["box"][1]) for k, d in SHEETS.items()}
        s.T["noiseT"] = g.tex(s._noise(), repeat=True)
        q = cached("borders", lambda: np.concatenate(s._borders(), -1)); b, p = q[..., :3], q[..., 3:]; s.T["bord"] = g.tex(b, "f2", mip=False); s.T["bordP"] = g.tex(p, "f2", mip=False)
        s.T["bordP"].filter = (moderngl.NEAREST, moderngl.NEAREST)
        at, s.boxes = atlas(s.words); s.T["word"] = g.tex(at, aniso=16.0); s.T["lamps"] = g.tex(cached("lamps", s._lamps))
        src = (HERE / "shaders/land.glsl").read_text().replace("WORDASP", f"{AH / AW:.6f}"); air = (HERE / "shaders/air.glsl").read_text()
        df = lambda src, d: src.replace("#version 450", f"#version 450\n#define {d}", 1)
        quad = g.prog
        s.land = c.program(vertex_shader=df(src, "VERT"), fragment_shader=df(src, "FRAG"))
        s.shad = c.program(vertex_shader="#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}", fragment_shader=df(src, "SHADOW"))
        s.skyp = c.program(vertex_shader="#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,1.,1.);}", fragment_shader=df(air, "SKY"))
        s.cldp = c.program(vertex_shader=df(air, "CLOUDV"), fragment_shader=df(air, "CLOUD"))
        s.vsh, s.vsk = c.vertex_array(s.shad, []), c.vertex_array(s.skyp, [])
        nx, ny = 1000, 800
        gx, gy = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)); P = np.stack([gx, gy], -1).astype("f4").reshape(-1, 2)
        i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
        I = np.stack([i, i + 1, i + nx, i + 1, i + nx + 1, i + nx], -1).astype("u4")
        s.vland = c.vertex_array(s.land, [(c.buffer(P.tobytes()), "2f", "g")], c.buffer(I.tobytes()))
        m = 48; q = np.linspace(-1, 1, m + 1); cq = np.array([(q[a], q[b]) for j in range(m) for i in range(m) for a, b in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "f4")
        s.vcld = c.vertex_array(s.cldp, [(c.buffer(cq.tobytes()), "2f", "g")])
        s.CL = 12; s.cloudT = c.texture_array((1536, 1536, s.CL), 2, dtype="f1"); s.cloudT.repeat_x = s.cloudT.repeat_y = True
        bk = c.program(vertex_shader="#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}", fragment_shader=df(air, "BAKE"))
        def clouds():
            vb = c.vertex_array(bk, []); fb = g.target(1536, 1536, f="f1"); s.bind(bk, s.T); s.put(bk, sun=s.sun); lay = []; c.disable(moderngl.DEPTH_TEST)
            for i in range(s.CL): fb.use(); s.put(bk, lay0=(i + .5) / s.CL); vb.render(moderngl.TRIANGLES, 3); lay.append(np.frombuffer(fb.read(components=2, alignment=1), np.uint8))
            return np.stack(lay)
        key = f"{sun_az:.0f}_{sun_el:.0f}"; s.cloudT.write(cached(f"cloud3_{key}", clouds).tobytes())
        s.cloudT.build_mipmaps(); s.cloudT.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        s.reliefs = reliefs; s.S = {}
        for n, k, r, z, st in (("sh0", "wide", reliefs[0], (2466, 1966), .3), ("sh1", "wide", reliefs[1], (2466, 1966), .3), ("nsh", "near", reliefs[0] * 1.15, (1480, 1380), .05)):
            s.S[n] = g.tex(cached(f"{n}_{key}_{r:.1f}", lambda: s._shadow(k, r, z, st)))

    @staticmethod
    def _noise(n=1024):
        rng = np.random.default_rng(11); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(n)[None] ** 2
        amp = np.where(f > 0, 1 / np.maximum(f, 1e-9) ** .62, 0) * np.exp(-f * 60) * (f > (2.2 / n) ** 2)
        a = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(amp.shape)), s=(n, n)); a = np.argsort(np.argsort(a.ravel())).reshape(n, n) / n ** 2
        return (a * 255).astype(np.uint8)

    @staticmethod
    def rings(name):
        out = []
        for r in DATA["states"][name]:
            pts = []
            for i in r:
                a = np.asarray(DATA["arcs"][i if i >= 0 else ~i], float).reshape(-1, 2); a = a if i >= 0 else a[::-1]; pts += list(a[(1 if pts else 0):])
            out.append(np.array(pts))
        return out

    def _borders(s):
        x0, y0, x1, y1 = SHEETS["wide"]["box"]; km = .3; w, h = int((x1 - x0) / km), int((y1 - y0) / km)
        D, P = [], []
        for nm in ("Oregon", "Utah"):
            r = max(s.rings(nm), key=len); st = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); L = st[-1]
            t = np.linspace(0, L, int(L / .15)); q = np.stack([np.interp(t, st, r[:, 0]), np.interp(t, st, r[:, 1])], -1)
            px = (q - (x0, y0)) / km; ins = np.zeros((h, w), np.uint8); cv2.fillPoly(ins, [np.round(px * 16).astype(np.int32)], 1, 8, 4)
            ed = np.ones((h, w), np.uint8); ix = np.clip(px.astype(int), 0, (w - 1, h - 1)); ed[ix[:, 1], ix[:, 0]] = 0
            d, lab = cv2.distanceTransformWithLabels(ed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            lut = np.zeros(lab.max() + 1, np.float32); lut[lab[ix[:, 1], ix[:, 0]]] = t / L
            D.append(np.where(ins > 0, d, -d) * km / 128 + .5); P.append(lut[lab])
        ed = np.ones((h, w), np.uint8)
        for a in DATA["arcs"]:
            cv2.polylines(ed, [np.round((np.asarray(a, float).reshape(-1, 2) - (x0, y0)) / km * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4)
        D.append(cv2.distanceTransform(ed, cv2.DIST_L2, 5) * km / 64)
        return np.stack(D, -1).astype(np.float16), np.stack(P, -1).astype(np.float16)

    @staticmethod
    def _lamps():
        """Where people live, as light: Natural Earth's populated places, each a soft uneven glow (no roads, no names)."""
        from geo_bake import LCC
        d = json.loads((ROOT / "gfx/data/map_continent.json").read_text()); q = d["proj"]; a, b = LCC(q["lon0"], q["lat0"], q["lat1"], q["lat2"], q["R_km"]), LCC()
        x0, y0, x1, y1 = SHEETS["wide"]["box"]; km = .6; w, h = int((x1 - x0) / km), int((y1 - y0) / km); o = np.zeros((h, w), np.float32); rs = np.random.RandomState(3)
        for p in d["points"]:
            x, y = b.fwd(*a.inv(float(p[0]), float(p[1]))); x, y = (x - x0) / km, (y - y0) / km
            if not (4 < x < w - 4 and 4 < y < h - 4): continue
            r = 3.5 + 9 * rs.rand() ** 3
            for _ in range(26): o[int(np.clip(y + rs.normal(0, r), 0, h - 1)), int(np.clip(x + rs.normal(0, r), 0, w - 1))] += rs.exponential(1.0)
        o = cv2.GaussianBlur(o, (0, 0), 1.3) * 3 + cv2.GaussianBlur(o, (0, 0), 5) * 9; return (np.clip(o, 0, 1) * 255).astype(np.uint8)

    def height(s, p):
        """Height above the sea in km at a map point (near sheet where it reaches)."""
        for k in ("near", "wide"):
            x0, y0, x1, y1 = SHEETS[k]["box"]; km = SHEETS[k]["km"]; x, y = (p[0] - x0) / km, (-p[1] - y0) / km
            if 0 <= x < (x1 - x0) / km and 0 <= y < (y1 - y0) / km: return float(np.load(GEO / f"{k}_h.npy", mmap_mode="r")[int(y), int(x)])
        return 0.0

    def say(s, i, txt):
        """Change word i (the counter). Only its own row of the atlas is drawn again."""
        if s.words[i][0] == txt: return
        s.words[i] = (txt, *s.words[i][1:]); at, bx = atlas(s.words); s.boxes[i] = bx[i]; row = AH // max(2, len(s.words)); s.T["word"].write(np.ascontiguousarray(at[i * row:(i + 1) * row]).tobytes(), viewport=(0, i * row, AW, row)); s.T["word"].build_mipmaps()

    def bind(s, p, tex):
        for i, (k, t) in enumerate(tex.items()):
            if k in p: t.use(i); p[k] = i

    def put(s, p, **kw):
        for k, v in kw.items():
            if k in p: p[k] = tuple(np.asarray(v, float).tolist()) if np.ndim(v) == 1 else v

    def _shadow(s, k, relief, size, step):
        f = s.g.target(*size, f="f1"); f.use(); s.bind(s.shad, s.T)
        s.put(s.shad, sun=s.sun, relief=relief, wbox=s.box["wide"], nbox=s.box["near"], fbox=s.box["far"], box=s.box[k], stepKm=step)
        s.g.c.disable(moderngl.DEPTH_TEST); s.vsh.render(moderngl.TRIANGLES, 3); return np.frombuffer(f.read(components=1, alignment=1), np.uint8).reshape(size[1], size[0])

    def draw(s, fbo, cam, t, jit, relief, A=(0, 1, 0, 0), B=(0, 1, 0, 0), colA=(.25, .95, 1.0), colB=(1.0, .42, .62), words=(), pin=None, pin_col=(1, .95, .85),
             ring=None, ring_col=SIGNAL, trace=None, trace_k=(0, 1, 0), trace_col=(1.0, .9, .7), haze=.0006, cloud=0.0, zc=(16.0, 34.0), exposure=.5, hole=None, airh=60.0, space=0.0, night=0.0, season=(0, 0, 0, 0), sun=None, sh_k=1.0, lamps=0.0):
        g = s.g; c = g.c; asp = g.w / g.h; M = cam.mat(asp, jit).T.astype("f4").tobytes(); fbo.use(); fbo.clear(0, 0, 0, 1, depth=1.0)
        com = dict(space=space, night=night, eye=cam.eye, sun=s.sun, haze=haze, exposure=exposure, time=t, cloudK=cloud, curv=1 / 12742 * (1 + relief * .10))
        c.disable(moderngl.DEPTH_TEST); s.put(s.skyp, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, **com); s.vsk.render(moderngl.TRIANGLES, 3)
        c.enable(moderngl.DEPTH_TEST); p = s.land; s.bind(p, {**s.T, **s.S, "cloudT": s.cloudT}); p["cam"].write(M)
        # the mesh is dense under the look-at point and reaches past the sheet's edge
        fo = cam.at[:2]; span = min(620.0, cam.dist * .62)
        i = [k for k in range(len(words))]; W = [(0, 0, 1, 0)] * 3; Bx = [(0, 0, .1, .1)] * 3; K = [(0.0, 0.0)] * 3; tall = [1.0] * 3
        for k in i:
            w = words[k]; W[k] = (*w["at"], w["half"], math.radians(w.get("turn", 0))); Bx[k] = s.boxes[w["n"]]; K[k] = (w["a"], w.get("in", 1.0)); tall[k] = w.get("tall", 1.0)      # tall: letters drawn out, for a flat view
        p["wordAt"], p["wordBox"], p["wordK"], p["wordT"] = W, Bx, K, tuple(tall)
        tr = np.zeros((16, 4)); tr[:] = 0
        if trace is not None: q = np.asarray(trace); tr = np.concatenate([q[:-1], q[1:]], -1)
        p["trace"] = [tuple(x) for x in tr.tolist()]
        s.put(p, season=season, sunL=s.sun if sun is None else sun, shK=sh_k, lampK=lamps); s.put(p, focus=fo, span=(span, 1650.0), metricK=1 / 550, relief=relief, wbox=s.box["wide"], nbox=s.box["near"], fbox=s.box["far"], airH=airh, cloudH=sum(zc) / 2,
              shMix=cl((relief - s.reliefs[0]) / (s.reliefs[1] - s.reliefs[0])), stA=A, stB=B, colA=colA, colB=colB,
              pin=(*(pin[0] if pin else (0, 0)), pin[1] if pin else 0, pin[2] if pin else 1), pinCol=pin_col, ring=ring or (1, 1, 0, 0), ringCol=ring_col,
              traceK=(*trace_k, 0), traceCol=trace_col, **com)
        s.vland.render(moderngl.TRIANGLES)
        if cloud > 0:
            q = s.cldp; s.bind(q, {"noiseT": s.T["noiseT"], "cloudT": s.cloudT}); q["cam"].write(M); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; fbo.depth_mask = False
            s.put(q, focus=fo, z0=zc[0], z1=zc[1], layers=s.CL, slip=(jit[0] * g.w / 2), size=1500.0, hole=hole or (0, 0, 0, 0), **com); s.vcld.render(moderngl.TRIANGLES, instances=s.CL)
            c.disable(moderngl.BLEND); fbo.depth_mask = True
