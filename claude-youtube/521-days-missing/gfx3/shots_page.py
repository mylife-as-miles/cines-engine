"""The page (design/GRAPHICS_V3.md): sheets of warm paper the size of buildings, printed with the article cards of
gfx/data/articles.json exactly as gfx/articles.html sets them (page_layout.js asks the page itself for every word's place),
each name and the town a solid black bar. A warm key rakes from one side and violet-blue from the other; a lens focus.

    v2-04-08  the storm: sheets and small lit screens wheel past the lens and settle into a canyon of pages; card A swings
              out of the storm to the front and is read.
    v2-04-09  the minute: one take with the storm (its first frame is the storm's next): the camera goes down the page that
              stood in front and dives into the line that says 9:44 p.m., until the letters stand the height of the frame and the ink is a landscape; the focus runs along the line; dusk comes up through the
              paper behind the time (lamp gold, rose, blue-violet).
    v2-06-05  the words: on card B each spoken phrase (15-year-old, missing, Utah) lifts off the paper with a real shadow;
              in the last 12 frames the letters of Utah open and the land is seen through them.
    v2-06-06  her bar: the headline's name bar is held; on "the girl in the stories" it heats from inside to the signal,
              lights the paper round it, and her line runs from it to the edge of frame; then the same bars on the
              cards behind light, one after the other. The camera keeps a slow push.
    v2-09-01  the canyon again: the camera steps along a wall of pages from date to date, each bar black, then rises to see
              the canyon whole.
    v2-09-02  one page folds light out of itself: thousands of points, people, falling as lights over dark country.
    v2-09-03  threads fan out from the page to the lights, coloured; most fade.
    v2-09-04  one thread is the signal orange: ridden, close, through the lights to one warm window.
    v2-09-05  the same thread ridden back, fast, to the page and to her bar, which glows. Hold.

Card space is the 2D page's pixels (x right, y down); a flat sheet lies in the world as (x, -y, 0), so the world unit is
the card pixel. Word times come from the line's own recording (audio/vo/scratch/v2), placed by design/edit/EDL_v2.json.
"""
import hashlib, json, math, os, subprocess
import cv2
import moderngl
import numpy as np
import skia
from gl import FPS, QUAD, SIGNAL, Camera, HERE, Track, cl, io, mixf, out, ss
from terrain import face, tracked

ROOT = HERE.parent
OUT = ROOT / "out/gfx3/page"
SH = HERE / "shaders"
INTER = str(ROOT / "gfx/fonts/InterDisplay-Regular.otf")
COVS, SDS, RS = 2, 4, 8                          # coverage texels, distance texels, bake pixels per card px
BAKE = "page-bake-3"
EDL = {s["id"]: s for s in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["shots"]}
VOICE = {v["id"]: v for v in json.loads((ROOT / "design/edit/EDL_v2.json").read_text())["voice"]}

# word onsets (s into each line's recording; forced alignment of audio/vo/scratch/v2/<line>.wav)
WORDS = {
    "04.05": {"by": 0.0, "then": 0.16, "stranger": 0.82, "could": 1.22, "go": 1.50, "online": 1.66, "and": 2.16, "read": 2.44, "about": 2.68,
              "that": 2.92, "night": 3.20, "detail": 3.64, "right": 4.70, "down": 4.96, "minute": 5.62, "she": 6.26, "texted": 6.42, "her": 6.78,
              "mother": 7.02, "goodnight": 7.28, "end": 7.915},
    "06.03": {"they": 0.0, "about": 0.26, "15": 0.58, "year": 1.00, "old": 1.24, "whod": 1.54, "gone": 1.90, "missing": 2.04, "in": 2.42, "utah": 2.66, "end": 3.277},
    "06.04": {"the": 1.66, "girl": 1.84, "in": 2.12, "the2": 2.34, "stories": 2.44, "end": 3.144},
    "09.01": {"for": 0.0, "17": 0.16, "months": 0.70, "people": 1.60, "had": 1.86, "looking": 2.18, "for2": 2.42, "girl": 2.82, "who": 3.06,
              "disappeared": 3.34, "from": 3.84, "utah": 4.16, "end": 4.847},
    "09.02": {"usually": 0.0, "when": 0.68, "someone": 0.92, "shares": 1.28, "story": 1.78, "about": 2.08, "missing": 2.58, "child": 2.84,
              "theyre": 3.98, "hoping": 4.20, "itll": 4.50, "reach": 4.88, "somebody": 5.10, "whos": 5.52, "seen": 5.98, "her": 6.16, "end": 6.545},
    "09.03": {"this": 0.0, "time": 0.22, "one": 0.86, "those": 1.16, "stories": 1.32, "reached": 1.66, "family": 2.30, "young": 3.02, "player": 3.24,
              "shed": 3.72, "met": 4.08, "game": 4.62, "end": 5.09},
    "09.04": {"and": 0.0, "girl": 0.32, "looking": 0.88, "for": 1.16, "was": 1.58, "the": 2.04, "one": 2.22, "who": 2.38, "sent": 2.56, "it": 2.84, "end": 3.139},
}


def word(shot, line, w):
    """A word's onset in shot time."""
    return WORDS[line][w] + VOICE[line]["start"] - EDL[shot]["start"]


# ---- the type, from the 2D page ------------------------------------------------------------------------------------
def layout():
    src = [ROOT / "gfx/data/articles.json", ROOT / "gfx/articles.html", HERE / "page_layout.js"]
    f = OUT / "layout.json"; OUT.mkdir(parents=True, exist_ok=True)
    if not f.exists() or f.stat().st_mtime < max(p.stat().st_mtime for p in src):
        env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
        subprocess.run(["node", str(HERE / "page_layout.js"), str(f)], check=True, env=env)
    return respace(json.loads(f.read_text()))


def respace(L):
    """The browser measures a word with its kerning, the ink here is drawn without it and comes out wider, so a long word ran into
    its space (after f and g most of all). Each word of a headline takes the width it is drawn with, each space the plain one."""
    F = fonts()["head"]; sp = F.measureText(" ")
    for c in L["cards"].values():
        rows = {}
        for it in c["items"]:
            if it["st"] == "head": rows.setdefault(round(it["y"]), []).append(it)
        for row in rows.values():
            x = end = None
            for it in sorted(row, key=lambda i: i["x"]):
                x0 = it["x"]; it["x"] = x0 if x is None else x + (sp if x0 - end > 1.5 else 0); end = x0 + it["w"]
                if "text" in it: it["w"] = F.measureText(it["text"])
                x = it["x"] + it["w"]
    return L


def fonts():
    F = {"head": face(44, 500, 100), "date": face(26, 400, 100), "body": skia.Font(skia.Typeface.MakeFromFile(INTER), 27)}
    for f in F.values(): f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); f.setEdging(skia.Font.Edging.kAntiAlias)
    return F


def mask_rect(it, L):
    """A redaction bar exactly where articles.html's drawMask puts it (x0, y0, x1, y1)."""
    s = L["ST"][it["st"]]["size"]; x, y, w = it["x"], it["y"], it["w"]
    return (x + s * .04, y - s * .76, x + w - s * .04, y - s * .76 + s * .94)


def word_rect(it, L):
    """The box a printed word stands in, descenders included (x0, y0, x1, y1)."""
    s = L["ST"][it["st"]]["size"]; return (it["x"] - 3, it["y"] - s * .82, it["x"] + it["w"] + 3, it["y"] + s * .26)


def paint(L, cid, S, box=None):
    """The card's ink at S px per card px: (body and headline, date line) coverage, optionally only inside box (x, y, w, h).
    Only text items are drawn: a name or the town is never set, it is a bar the shader draws."""
    c = L["cards"][cid]; F = fonts(); bx = box or (0, 0, L["CW"], c["h"])
    W, H = int(math.ceil(bx[2] * S)), int(math.ceil(bx[3] * S)); res = []
    for which in ("ink", "date"):
        srf = skia.Surface(W, H)
        with srf as cv:
            cv.clear(skia.ColorBLACK); cv.scale(S, S); cv.translate(-bx[0], -bx[1]); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
            if which == "date":
                st = L["ST"]["date"]; tracked(cv, c["date"], c["dateAt"][0], c["dateAt"][1], F["date"], p, st["size"] * st["track"])
            else:
                for it in c["items"]:
                    if "text" in it and it["x"] < bx[0] + bx[2] + 60 and it["x"] + it["w"] > bx[0] - 60 and bx[1] - 60 < it["y"] < bx[1] + bx[3] + 60:
                        cv.drawString(it["text"], it["x"], it["y"], F[it["st"]], p)
        res.append(srf.toarray()[..., 0].copy())
    return res


def sdf(a, S, clamp=6.0, band=1024):
    """Signed distance to the ink edge in card px (positive in the ink), from coverage at S px per card px, in bands."""
    H = a.shape[0]; pad = int(clamp * S) + 8; outp = np.empty(a.shape, np.float32)
    for y0 in range(0, H, band):
        lo, hi = max(0, y0 - pad), min(H, y0 + band + pad); q = a[lo:hi]; b = (q >= 128).astype(np.uint8)
        din = cv2.distanceTransform(b, cv2.DIST_L2, 5); dout = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5)
        d = np.where(b > 0, din - .5, .5 - dout); d = np.where(np.abs(d) <= .501, q / 255. - .5, d)
        outp[y0:min(H, y0 + band)] = d[y0 - lo:y0 - lo + min(band, H - y0)]
    return np.clip(outp / S, -clamp, clamp)


def key_of(*parts): return hashlib.sha1(json.dumps([BAKE, *parts], sort_keys=True).encode()).hexdigest()[:10]


def bake_card(L, cid):
    c = L["cards"][cid]; f = OUT / f"card_{cid}_{key_of(c)}.npz"
    if not f.exists():
        ink, date = paint(L, cid, RS); W, H = int(round(L["CW"] * COVS)), int(round(c["h"] * COVS))
        cov = np.dstack([cv2.resize(ink, (W, H), interpolation=cv2.INTER_AREA), cv2.resize(date, (W, H), interpolation=cv2.INTER_AREA),
                         np.zeros((H, W), np.uint8), np.full((H, W), 255, np.uint8)])
        Ws, Hs = int(round(L["CW"] * SDS)), int(round(c["h"] * SDS))
        sd = np.dstack([cv2.resize(sdf(ink, RS), (Ws, Hs), interpolation=cv2.INTER_AREA), cv2.resize(sdf(date, RS), (Ws, Hs), interpolation=cv2.INTER_AREA)]).astype(np.float16)
        np.savez(f, cov=cov, sdf=sd)
    z = np.load(f); return z["cov"], z["sdf"]


def bake_close(L, cid, box, S):
    f = OUT / f"close_{cid}_{key_of(L['cards'][cid], box, S)}.npy"
    if not f.exists(): np.save(f, sdf(paint(L, cid, S, box)[0], S).astype(np.float16))
    return np.load(f)


def fibre(N=1024):
    """Paper: fine fibres (r) and the cloudy formation of the sheet (g), both tiling."""
    f = OUT / "fibre_3.npy"
    if f.exists(): return np.load(f)
    rng = np.random.default_rng(11); r = np.zeros((N, N), np.float32)
    for _ in range(30000):                                   # short curling fibres, felted; each drawn across the tile's seams too
        x, y = rng.uniform(0, N, 2); a = rng.normal(.35, .8); v = float(rng.uniform(.15, .5)); pts = []
        for k in range(6): pts.append((x, y)); a += rng.normal(0, .25); st = rng.uniform(3, 9); x += st * math.cos(a); y += st * math.sin(a)
        P0 = np.array(pts)
        for dx in (-N, 0, N):
            for dy in (-N, 0, N):
                q = P0 + (dx, dy)
                if q[:, 0].max() < -3 or q[:, 0].min() > N + 3 or q[:, 1].max() < -3 or q[:, 1].min() > N + 3: continue
                cv2.polylines(r, [(q * 16).astype(np.int32)], False, v, 2, cv2.LINE_AA, shift=4)
    r = cv2.GaussianBlur(np.tile(r, (3, 3)), (0, 0), 1.3)[N:2 * N, N:2 * N]
    k = np.fft.fftfreq(N); kk = k[:, None] ** 2 + k[None, :] ** 2
    gg = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.exp(-kk * (2 * math.pi * 9) ** 2 / 2)))
    nrm = lambda a: np.clip(.5 + (a - a.mean()) / (4 * a.std()), 0, 1)
    out_ = (np.dstack([nrm(r), nrm(gg)]) * 255).astype(np.uint8); np.save(f, out_); return out_


# ---- placing things -----------------------------------------------------------------------------------------------
def grid(c, prog, n, m):
    u, v = np.meshgrid(np.linspace(0, 1, n + 1, dtype=np.float32), np.linspace(0, 1, m + 1, dtype=np.float32))
    i = np.arange((n + 1) * (m + 1), dtype=np.int32).reshape(m + 1, n + 1); a, b, cc, d = i[:-1, :-1], i[:-1, 1:], i[1:, :-1], i[1:, 1:]
    ib = np.stack([a, b, d, a, d, cc], -1).astype(np.int32).ravel()
    return c.vertex_array(prog, [(c.buffer(np.stack([u.ravel(), v.ravel()], -1).tobytes()), "2f", "g")], c.buffer(ib.tobytes()))


def put(p, **kw):
    for k, v in kw.items():
        if k not in p: continue
        if isinstance(v, bytes): p[k].write(v)
        elif isinstance(v, (int, np.integer)) and not isinstance(v, bool): p[k].value = int(v)
        elif np.ndim(v) == 0: p[k].value = float(v)
        else: p[k].value = tuple(float(x) for x in np.ravel(v))


def arr(rows, n):
    a = np.zeros((n, 4), np.float32)
    for i, r in enumerate(list(rows)[:n]): a[i, :len(r)] = r
    return a.tobytes()


def mat4(M): return np.asarray(M, np.float64).T.astype("f4").tobytes()


def flat(x=0., y=0., z=0.):
    """A sheet lying flat with its card origin at world (x, y, z)."""
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def stand(x, y, z, yaw, tilt, s=1.0):
    """A sheet standing up: tilted up by `tilt` degrees about its top edge's axis, then turned by `yaw` about z."""
    a, b = math.radians(yaw), math.radians(tilt)
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Rz @ Rx * s; M[:3, 3] = (x, y, z); return M


def rot(ax, a):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def facing(face, lean=0.0, roll=0.0):
    """Rotation of a standing sheet that faces heading `face` (deg, 0 = north): columns card right, card up, out of the paper.
    `lean` tips its top away from the one reading it, `roll` turns it in its own plane."""
    a = math.radians(face); n = np.array([math.sin(a), math.cos(a), 0.]); up = np.array([0., 0., 1.]); rt = np.cross(-n, up)
    R = np.stack([rt, up, n], 1); R = rot(rt, -math.radians(lean)) @ R; return rot(R[:, 2], math.radians(roll)) @ R


def pose(R, c, size, s=1.0, at=None):
    """Model matrix putting card point `at` (default: the card's centre) at world point c."""
    W, H = size; ax, ay = at if at is not None else (W / 2, H / 2)
    M = np.eye(4); M[:3, :3] = R * s; M[:3, 3] = np.asarray(c, float) - R @ np.array([ax, -ay, 0.]) * s; return M


def look(eye, target, fov, roll=0.0, near=2.0, far=60000.0):
    """A camera at `eye` looking at `target`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float); d = target - eye; D = float(np.linalg.norm(d)); d /= D
    head = math.degrees(math.atan2(d[0], d[1])); pitch = math.degrees(-math.asin(np.clip(d[2], -1, 1)))
    return Camera(target, D, head, pitch, fov, roll, near, far)


def card_pt(M, p, z=0.0):
    """World point of card point p on a sheet with model M."""
    return (M @ np.array([p[0], -p[1], z, 1.0]))[:3]


LIGHT = dict(keyD=(-.84, -.26, .42), keyC=(2.15, 1.50, .92), fillD=(.88, .32, .44), fillC=(.34, .40, 1.05), amb=(.035, .035, .06),
             paperC=(.80, .735, .615), pool=(450, 400, 1e6, 1.0), poolF=(450, 400, 1e6, 1.0), lamp=(0, 0, 0, 0), lampD=(0, 0, -1, -2))
NO = (0, 0, 0, 0)
PRINT = (.78, .86, .97, 0.0)                     # the masked photo as a dull print in one cold grey: her signal is the only strong colour


class Page:
    def __init__(s, g):
        s.g = g; c = g.c; s.L = layout(); OUT.mkdir(parents=True, exist_ok=True)
        src, post = (SH / "page.glsl").read_text(), (SH / "page_post.glsl").read_text()
        d = lambda t, k: t.replace("#version 450", "#version 450\n#define " + k, 1)
        s.prog = g.prog(d(src, "VERT"), d(src, "FRAG")); s.bg = g.prog(QUAD, d(post, "BG")); s.dof = g.prog(QUAD, d(post, "DOF"))
        s.vbg, s.vdof = g.quad(s.bg), g.quad(s.dof)
        s.ct = c.texture((g.w, g.h), 4, dtype="f4"); s.vt = c.texture((g.w, g.h), 2, dtype="f4")
        for t in (s.ct, s.vt): t.filter = (moderngl.NEAREST, moderngl.NEAREST); t.repeat_x = t.repeat_y = False
        s.scene = c.framebuffer([s.ct, s.vt], c.depth_renderbuffer((g.w, g.h)))
        s.fib = g.tex(fibre(), "f1", mip=True, repeat=True); s.none = g.tex(np.zeros((2, 2, 1), np.float16), "f2", mip=False)
        s.grids = {n: grid(c, s.prog, n, n) for n in (6, 24, 128)}; s.cards, s.close, s.N, s.T = {}, {}, None, None

    def card(s, cid):
        if cid not in s.cards:
            cov, sd = bake_card(s.L, cid); c = s.L["cards"][cid]
            bars = [mask_rect(it, s.L) for it in c["items"] if "mask" in it]
            head = [mask_rect(it, s.L) for it in c["items"] if it.get("mask") == "N" and it["st"] == "head"]
            name = [mask_rect(it, s.L) for it in c["items"] if it.get("mask") == "N"]
            s.cards[cid] = dict(cov=s.g.tex(cov, "f1", mip=True), sdf=s.g.tex(sd, "f2", mip=False), size=(s.L["CW"], c["h"]), bars=bars,
                                hero=head[0] if head else None, name=name[0], photo=c["photo"] or (0, 0, 0, 0), items=c["items"], date=c["date"], dateAt=c["dateAt"])
        return s.cards[cid]

    def closeup(s, cid, box, S, patch=None, steps=(.15,)):
        """A finer distance field for part of a card, and a mesh with the ink's height on it in chunks (x0, x1, step)."""
        k = (cid, tuple(box), S)
        if k not in s.close:
            a = bake_close(s.L, cid, box, S); vas = []
            if patch:
                for x0, x1, st in steps: vas.append(((x0, patch[1], x1, patch[1] + patch[3]), grid(s.g.c, s.prog, max(1, int((x1 - x0) / st)), int(patch[3] / st))))
            s.close[k] = dict(tex=s.g.tex(a, "f2", mip=False), box=box, patch=patch, vas=vas, sd=a)
        return s.close[k]

    # ---- the night: ground, lights, threads, a window --------------------------------------------------------------
    def night(s):
        if s.N is None:
            g = s.g; c = g.c; src = (SH / "page_night.glsl").read_text(); d = lambda k: src.replace("#version 450", "#version 450\n#define " + k, 1)
            N = s.N = {k: g.prog(d(k + "_VERT"), d(k + "_FRAG")) for k in ("GROUND", "CAP", "THR", "WIN")}
            N["vg"] = grid(c, N["GROUND"], 24, 24)
            q = np.array([(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)], "f4"); N["vw"] = c.vertex_array(N["WIN"], [(c.buffer(q.tobytes()), "2f", "g")])
            for k, n in (("CAP", 9), ("THR", 7)): N[k + "b"] = None
            pts = people(); N["dens"] = g.tex(density(pts), "f2", mip=False); N["dbox"] = DBOX
        return s.N

    # ---- the table at night: wood, dust in the lamp's light, the air in its beam (shaders/page_table.glsl) --------------------
    def desk(s):
        if s.T is None:
            g = s.g; c = g.c; src = (SH / "page_table.glsl").read_text(); d = lambda k: src.replace("#version 450", "#version 450\n#define " + k, 1)
            T = s.T = dict(table=g.prog(d("TABLE_VERT"), d("TABLE_FRAG")), dust=g.prog(d("DUST_VERT"), d("DUST_FRAG")), haze=g.prog(QUAD, d("HAZE")))
            T["vt"] = grid(c, T["table"], 8, 8); T["vh"] = g.quad(T["haze"]); T["db"] = None
            T["ht"] = c.texture((g.w, g.h), 4, dtype="f4"); T["ht"].filter = (moderngl.NEAREST, moderngl.NEAREST); T["ht"].repeat_x = T["ht"].repeat_y = False
            T["hf"] = c.framebuffer([T["ht"]])
        return s.T

    def dyn(s, k, data, fmt, names):
        """A vertex array over a buffer rewritten each moment."""
        N = s.N; data = np.ascontiguousarray(data, "f4")
        if N[k + "b"] is None or N[k + "b"].size < data.nbytes:
            N[k + "b"] = s.g.c.buffer(reserve=max(data.nbytes, 1 << 20) * 2); N[k + "v"] = s.g.c.vertex_array(N[k], [(N[k + "b"], fmt, *names)])
        N[k + "b"].write(data.tobytes()); return N[k + "v"]

    def lod(s, cam, asp, M, reg):
        P = np.array([[reg[0], -reg[1], 0, 1], [reg[2], -reg[1], 0, 1], [reg[0], -reg[3], 0, 1], [reg[2], -reg[3], 0, 1]]) @ M.T
        q = P @ cam.mat(asp).T
        if (q[:, 3] < cam.near).any(): return 24 if np.linalg.norm(P[:, :3].mean(0) - cam.eye) > 300 else 128
        xy = q[:, :2] / q[:, 3:4] * (s.g.w / 2, s.g.h / 2); e = (xy.max(0) - xy.min(0)).max()
        return 6 if e < 160 else 24 if e < 900 else 128

    def render(s, fbo, S, j):
        """One moment. S: cam, sheets [dict(card, M, ...)], dof (focus distance, blur px at 1080 for far), bg colours, night;
        S["_p"], S["_n"]: the same scene a little before and after, for the motion over the shutter."""
        g = s.g; c = g.c; cam = S["cam"]; asp = g.w / g.h; Mc = mat4(cam.mat(asp, j))
        Sp, Sn = S.get("_p", S), S.get("_n", S); MP, MN = mat4(Sp["cam"].mat(asp)), mat4(Sn["cam"].mat(asp))
        s.scene.use(); s.scene.color_mask = ((True,) * 4, (True,) * 4); s.scene.clear(0, 0, 0, 1e5, depth=1.0)
        c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE | moderngl.BLEND)
        bg = S.get("bg", ((.004, .005, .012), (.012, .014, .040), (.05, .03, .05)))
        put(s.bg, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, bgA=bg[0], bgB=bg[1], bgC=bg[2], far=1e5); s.vbg.render(moderngl.TRIANGLES, 3)
        c.enable(moderngl.DEPTH_TEST); lt = {**LIGHT, **S.get("light", {})}
        kd = np.asarray(lt["keyD"], float); kd /= np.linalg.norm(kd); fd = np.asarray(lt["fillD"], float); fd /= np.linalg.norm(fd)
        com = dict(cam=Mc, camP=MP, camN=MN, eye=cam.eye, camF=cam.f, scrn=(g.w, g.h), rt=cam.r, upv=cam.u, lens=cam.lens)
        nt = S.get("night")
        if nt:
            N = s.night(); p = N["GROUND"]; N["dens"].use(0); p["dens"] = 0; gd = nt.get("ground", {})
            put(p, **com, gbox=(-90000, -90000, 180000, 180000), dbox=N["dbox"], moonD=gd.get("moonD", (.5, .55, .35)), moonC=gd.get("moonC", (.05, .06, .14)),
                glowC=gd.get("glowC", (1.0, .62, .32)), glowK=gd.get("glowK", 0.0), fogC=gd.get("fogC", (.0085, .0085, .026)), fogK=gd.get("fogK", 1 / 15000), amb=gd.get("amb", (.004, .004, .010)),
                lamp=gd.get("lamp", NO), lampC=gd.get("lampC", (1, .6, .25)), seed=3.0)
            N["vg"].render(moderngl.TRIANGLES)
        tb = S.get("table")
        if tb:
            T = s.desk(); p = T["table"]; cd = list(tb.get("cards", []))[:4]
            put(p, **com, box=tb["box"], tz=tb["z"], lamp=lt["lamp"], lampD=lt["lampD"], keyC=lt["keyC"], fillD=fd, fillC=lt["fillC"], amb=lt["amb"],
                poolW=tb.get("poolW", (0, 0, 1e6, 1.0)), cards=arr([q[:4] for q in cd], 4), cardsR=arr([q[4:] for q in cd], 4), ncards=len(cd),
                grainA=tb.get("grainA", 0.0), wseed=tb.get("seed", 1.0))
            T["vt"].render(moderngl.TRIANGLES)
        kp = {sh.get("key", i): sh for i, sh in enumerate(Sp["sheets"])}; kn = {sh.get("key", i): sh for i, sh in enumerate(Sn["sheets"])}
        order = sorted(range(len(S["sheets"])), key=lambda i: np.linalg.norm(card_pt(S["sheets"][i].get("M", flat()), (450, 300)) - cam.eye))
        for i in order:
            sh = S["sheets"][i]; k = sh.get("key", i); s.sheet(sh, kp.get(k, sh), kn.get(k, sh), com, cam, asp, lt, kd, fd)
        if nt and nt.get("win"):
            N = s.N; w = nt["win"]; p = N["WIN"]; put(p, **com, wc=w["c"], wa=w["a"], wb=w["b"], wk=w["k"], wcol=w.get("col", (1.0, .64, .27))); N["vw"].render(moderngl.TRIANGLES)
        if nt and (nt.get("caps") is not None or nt.get("thr") is not None):
            N = s.N; c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.scene.color_mask = ((True, True, True, False), (False,) * 4); s.scene.depth_mask = False
            if nt.get("thr") is not None and len(nt["thr"]):
                put(N["THR"], **com); s.dyn("THR", nt["thr"], "3f 4f", ("p", "a")).render(moderngl.TRIANGLES, vertices=len(nt["thr"]))
            if nt.get("caps") is not None and len(nt["caps"]):
                put(N["CAP"], **com); s.dyn("CAP", nt["caps"], "3f 3f 3f", ("p", "a", "col")).render(moderngl.TRIANGLES, vertices=len(nt["caps"]))
            c.disable(moderngl.BLEND); s.scene.depth_mask = True; s.scene.color_mask = ((True,) * 4, (True,) * 4)
        if S.get("dust") is not None and len(S["dust"]):                    # motes: soft discs added to the light, behind whatever stands in front of them
            T = s.desk(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.scene.color_mask = ((True, True, True, False), (False,) * 4)
            s.scene.depth_mask = False; data = np.ascontiguousarray(S["dust"], "f4")
            if T["db"] is None or T["db"].size < data.nbytes:
                T["db"] = c.buffer(reserve=max(data.nbytes, 1 << 18) * 2); T["dv"] = c.vertex_array(T["dust"], [(T["db"], "3f 2f 1f 3f", "p", "k", "r", "col")])
            T["db"].write(data.tobytes()); put(T["dust"], scrn=(g.w, g.h)); T["dv"].render(moderngl.TRIANGLES, vertices=len(data))
            c.disable(moderngl.BLEND); s.scene.depth_mask = True; s.scene.color_mask = ((True,) * 4, (True,) * 4)
        src = s.ct
        if S.get("haze"):                                                   # the lamp's light in the air, up to the first surface
            T = s.desk(); c.disable(moderngl.DEPTH_TEST); T["hf"].use(); s.ct.use(0); hz = S["haze"]
            put(T["haze"], sc=0, fwd=cam.f, rt=cam.r, upv=cam.u, eyeH=cam.eye, lens=cam.lens, aspect=asp, hazeK=hz[0], hazeC=hz[1], lamp=lt["lamp"], lampD=lt["lampD"],
                hseed=(j[0] * 917.3 + j[1] * 311.9) % 97.0)
            T["vh"].render(moderngl.TRIANGLES, 3); src = T["ht"]
        # the lens: focus, and each point's motion over the shutter
        fbo.use(); c.disable(moderngl.DEPTH_TEST); src.use(0); s.vt.use(1); s.dof["sc"] = 0; s.dof["vt"] = 1
        fdist, K = S.get("dof", (cam.dist, 0.0)); k = g.h / 1080
        put(s.dof, px=(1 / g.w, 1 / g.h), fd=fdist, K=K * k, maxR=S.get("maxR", 40.0) * k, rot=(j[0] * g.w * 3.7 + j[1] * g.h * 5.3) * 2.4 + 1.0,
            velK=S.get("velK", 1.0))
        s.vdof.render(moderngl.TRIANGLES, 3)

    def sheet(s, sh, shp, shn, com, cam, asp, lt, kd, fd):
        p = s.prog; C = s.card(sh["card"]); M = sh.get("M", flat()); keyS = np.linalg.solve(M[:3, :3], kd); keyS /= np.linalg.norm(keyS)
        cu = sh.get("close"); tex = {"cov": C["cov"], "sdf": C["sdf"], "hsdf": cu["tex"] if cu else s.none, "fib": s.fib, "land": sh.get("landT", s.none)}
        for i, (k, t) in enumerate(tex.items()): t.use(i); p[k] = i
        hero = sh.get("hero", C["hero"]) or NO; ln = sh.get("line", []); lift = sh.get("lift", [])
        reg = sh.get("reg", (0, 0, *C["size"]))
        put(p, **com, model=mat4(M), modelP=mat4(shp.get("M", M)), modelN=mat4(shn.get("M", M)), size=C["size"], curl=sh.get("curl", (.03, .02, .0, 400.)),
            covS=COVS, sdS=SDS, hOn=1.0 if cu else 0.0, hbox=cu["box"] if cu else (0, 0, 1, 1), relief=sh.get("relief", .16),
            photo=C["photo"], bars=arr(C["bars"], 8), nbars=len(C["bars"]), hero=hero, heat=sh.get("heat", NO),
            line=arr(ln, 16), nline=len(ln), lineK=sh.get("lineK", (0, 0, 1)), keyD=kd, keyC=lt["keyC"], fillD=fd, fillC=lt["fillC"], amb=lt["amb"],
            keyS=keyS, pool=lt["pool"], poolF=lt["poolF"], glowR=sh.get("glowR", (0, 0, 1, 1)), glowK=sh.get("glowK", 0.0), glowA=sh.get("glowA", (1, .66, .26)),
            glowB=sh.get("glowB", (.86, .40, .46)), glowC=sh.get("glowC", (.30, .20, .90)), glowL=sh.get("glowL", (0, 1000)), dim=sh.get("dim", 1.0), emK=sh.get("emK", 1.0), seed=sh.get("seed", 1.0),
            paperK=sh.get("paperK", .35), shK=sh.get("shK", 0.0), inkK=sh.get("inkK", 1.0), paperC=lt["paperC"], sig=SIGNAL,
            fold=sh.get("fold", NO), flt=sh.get("flt", NO), scr=sh.get("scr", NO), crop=sh.get("crop", NO), win=sh.get("win", NO), rim=sh.get("rim", NO),
            lift=arr([q[0] for q in lift], 3), liftK=arr([q[1] for q in lift], 3), liftP=arr([q[2] if len(q) > 2 else NO for q in lift], 3), nlift=len(lift),
            peel=sh.get("peel", NO), lamp=lt["lamp"], lampD=lt["lampD"], print=sh.get("print", PRINT), crs=sh.get("crs", NO), wear=sh.get("wear", NO))
        pa = cu["patch"] if cu else None; deep = pa and sh.get("hRelief", 0) > 0
        put(p, reg=reg, hRelief=0.0, hole=(pa if deep else NO))
        s.grids[sh.get("grid") or s.lod(cam, asp, M, reg)].render(moderngl.TRIANGLES)
        if deep:
            for r, va in cu["vas"]: put(p, reg=r, hRelief=sh["hRelief"], hole=NO); va.render(moderngl.TRIANGLES)


def bend(p, size, curl):
    """The sheet's lift at card point p (as page.glsl's bend), so a camera can sit on the paper's real surface."""
    u = (p[0] / size[0] - .5, p[1] / size[1] - .5)
    return curl[0] * u[0] ** 2 * size[0] + curl[1] * (u[1] + .5) ** 3 * size[1] + curl[2] * math.sin(p[0] / curl[3] * 6.2832 + p[1] / curl[3] * 2.1)


def depth(cam, p):
    return float(np.dot(np.asarray(p, float) - cam.eye, cam.f))


def path_at(pts, d):
    """The head of a polyline drawn to arc length d, as (segment index + fraction) for the shader."""
    P = np.asarray(pts, float)[:, :2]; L = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(L)])
    if d >= cum[-1]: return float(len(P) - 1)
    i = int(np.searchsorted(cum, d, side="right") - 1); return i + (d - cum[i]) / L[i]


def subs(sub, fast):
    """Moments in a frame: 4 where little moves, up to 8 where it is fast (for the finals' --sub 6; scaled with it)."""
    return max(2, int(round(sub * mixf(4, 8, cl(fast)) / 6)))


def shoot(P, scene, t, sub, fast=0.0, shutter=.5, n=None):
    """The frame at t: `subs` moments (or n) over the shutter, each blurred along its own share of the motion."""
    n = n or subs(sub, fast); h = (.25 / n if shutter > 0 else .25) / FPS
    def draw(fbo, tt, j):
        S = scene(tt); S["_p"], S["_n"] = scene(tt - h), scene(tt + h); P.render(fbo, S, j)
    return P.g.frame(draw, t, n, shutter)


def spring(u, w=9.0, z=5.5):
    """0 to 1 with one soft overshoot (u in s from the onset)."""
    return 0.0 if u <= 0 else 1 - math.exp(-z * u) * (math.cos(w * u) + z / w * math.sin(w * u))


def contact(u, a=4, b=14):
    """Light on contact: charges in a frames, falls away over b."""
    return 0.0 if u <= 0 else ss(0, a / FPS, u) * (1 - ss(a / FPS, (a + b) / FPS, u))


# ---- the night: people as lights over dark country (a generic spread, no real map) ---------------------------------
DBOX = (-36000., -36000., 72000., 72000.)
WINDOW = np.array([3650., 5480.])               # the one warm window the orange thread reaches
_PPL = {}


def people(seed=5):
    """Positions (N, 3), colours with brightness (N, 3), radii (N,) of the lights: towns, the roads between them, farms."""
    if seed in _PPL: return _PPL[seed]
    rng = np.random.default_rng(seed); T = []
    while len(T) < 170:
        p = rng.uniform(-31000, 31000, 2)
        if np.hypot(*p) < 1300 or np.hypot(*(p - WINDOW)) < 1500: continue
        if all(np.hypot(*(p - q)) > 1700 for q in T): T.append(p)
    T = np.array(T); n = np.clip((rng.pareto(1.25, len(T)) + 1) * 9, 6, 520).astype(int); P, I = [], []
    T = np.vstack([T, [WINDOW * .24 + (160, -90), WINDOW * .48 + (-120, 60), WINDOW * .73 + (90, -40)]]); n = np.concatenate([n, [130, 280, 150]])   # crowds on her thread's way
    for c0, k in zip(T, n):
        R = 55 * math.sqrt(k); m = int(k * .55)
        P.append(c0 + rng.normal(0, R * .45, (m, 2))); I.append(rng.lognormal(.25, .45, m) * (1 + .6 * (k > 150)))
        for _ in range(3):                                                   # streets through the middle
            a = rng.uniform(0, math.pi); u = rng.uniform(-1, 1, (k - m) // 3 + 1)[:, None] * R
            P.append(c0 + u * (math.cos(a), math.sin(a)) + rng.normal(0, 14, (len(u), 2))); I.append(rng.lognormal(.1, .4, len(u)))
    for i, c0 in enumerate(T):                                               # roads to the nearest towns
        for j in np.argsort(np.hypot(*(T - c0).T))[1:3]:
            if j < i: continue
            d = T[j] - c0; L = np.hypot(*d); m = int(L / 260); u = np.sort(rng.uniform(0, 1, m))[:, None]
            q = c0 + u * d + np.stack([-d[1], d[0]]) / L * np.sin(u * 6.3 + i) * 120; keep = rng.uniform(0, 1, m) < .55
            P.append((q + rng.normal(0, 30, (m, 2)))[keep]); I.append(rng.lognormal(-.2, .4, m)[keep])
    f = rng.uniform(-33000, 33000, (5200, 2)); keep = (np.sin(f[:, 0] / 4100 + 1.3) * np.sin(f[:, 1] / 3300 - .4) + rng.uniform(-.6, .6, len(f))) > .05
    P.append(f[keep]); I.append(rng.lognormal(-.5, .4, keep.sum()))
    w = rng.uniform(-1, 1, (9, 2)) * (60, 45) + WINDOW + (-150, 90)          # the few lights near the window, dim
    P.append(w); I.append(np.full(len(w), .35))
    P = np.concatenate(P); I = np.concatenate(I); N = len(P)
    pal = np.array([(1.0, .74, .44), (1.0, .86, .66), (.80, .88, 1.0), (1.0, .66, .36), (.92, .95, 1.0)])
    C = pal[rng.choice(len(pal), N, p=[.34, .30, .14, .14, .08])] * np.clip(I, .15, 4.5)[:, None] * 1.25
    R = rng.uniform(3.2, 6.0, N); Z = np.zeros(N)
    _PPL[seed] = (np.column_stack([P, Z]), C, R); return _PPL[seed]


def density(pts):
    """Where the lights are, as glow on the ground: near (r) and wide (g)."""
    f = OUT / "night_dens_1.npy"
    if f.exists(): return np.load(f)
    P, C, R = pts; n = 1024; x0, y0, w, h = DBOX; a = np.zeros((n, n), np.float32)
    ix = ((P[:, 0] - x0) / w * n).astype(int); iy = ((P[:, 1] - y0) / h * n).astype(int); ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
    np.add.at(a, (iy[ok], ix[ok]), C[ok].mean(1))
    r = cv2.GaussianBlur(a, (0, 0), 1.6); g = cv2.GaussianBlur(a, (0, 0), 9)
    o = np.dstack([r / np.percentile(r[r > 0], 99.5), g / np.percentile(g[g > 0], 99.5)]).astype(np.float16); np.save(f, o); return o


def caps(P0, P1, R, C, cam, h, minPx=.85):
    """Lights as capsules from P0 to P1 (their motion over the moment): vertices (6N, 9) for the CAP pass."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float); m = (P0 + P1) / 2; d = P1 - P0; L = np.linalg.norm(d, axis=1)
    dep = np.maximum((m - cam.eye) @ cam.f, .5); wpx = h * .5 * cam.lens / dep; Re = np.maximum(R, minPx / wpx)
    I = C * ((R / Re) ** 2 / (1 + 1.27 * L / 2 / Re))[:, None]
    u = np.where(L[:, None] > 1e-3 * Re[:, None], d / np.maximum(L, 1e-9)[:, None], cam.r)
    w = np.cross(u, m - cam.eye); wl = np.linalg.norm(w, axis=1); w = np.where(wl[:, None] > 1e-9, w / np.maximum(wl, 1e-9)[:, None], cam.u)
    ext = L / 2 + 3 * Re; corn = np.array([(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)], float)
    V = m[:, None] + u[:, None] * (ext[:, None, None] * corn[None, :, :1]) + w[:, None] * (3 * Re[:, None, None] * corn[None, :, 1:])
    A = np.stack([np.broadcast_to(3 * corn[:, 1], (len(m), 6)), (ext / Re)[:, None] * corn[None, :, 0], np.broadcast_to((L / 2 / Re)[:, None], (len(m), 6))], -1)
    out_ = np.concatenate([V, A, np.broadcast_to(I[:, None], (len(m), 6, 3))], -1).reshape(-1, 9)
    vis = dep > 1.0; return out_.reshape(len(m), 6, 9)[vis].reshape(-1, 9)


def ribbons(threads, cam, h, minPx=1.0):
    """Threads of light: each (points (K, 3), half width (K,), colour (K, 3)) as camera-facing strips, vertices (n, 7)."""
    V = []
    for P, W, C in threads:
        P = np.asarray(P, float)
        if len(P) < 2: continue
        T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        sd = np.cross(T, P - cam.eye); sd /= np.maximum(np.linalg.norm(sd, axis=1), 1e-9)[:, None]
        dep = np.maximum((P - cam.eye) @ cam.f, .5); We = np.maximum(W, minPx * dep / (h * .5 * cam.lens)); C = C * (W / We)[:, None]
        a, b = P - sd * We[:, None], P + sd * We[:, None]
        q = np.stack([a[:-1], b[:-1], b[1:], a[:-1], b[1:], a[1:]], 1); s_ = np.array([-1, 1, 1, -1, 1, -1], float)
        cc = np.stack([C[:-1], C[:-1], C[1:], C[:-1], C[1:], C[1:]], 1); ok = (dep[:-1] > 1) | (dep[1:] > 1)
        V.append(np.concatenate([q, np.broadcast_to(s_[None, :, None], (len(q), 6, 1)), cc], -1)[ok].reshape(-1, 7))
    return np.concatenate(V) if V else np.zeros((0, 7))


def bez(a, b, c, d, u):
    u = np.asarray(u, float)[:, None]; return (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d


def arclen(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def at_len(P, cum, s):
    """Point and unit tangent at arc length s along polyline P."""
    s = float(np.clip(s, 0, cum[-1])); i = int(np.clip(np.searchsorted(cum, s) - 1, 0, len(P) - 2)); f = (s - cum[i]) / max(cum[i + 1] - cum[i], 1e-9)
    t = P[i + 1] - P[i]; return P[i] + f * t, t / max(np.linalg.norm(t), 1e-9)


# ---- v2-04-08: the storm ----------------------------------------------------------------------------------------
def canyon(seed=2, n=9, y0=-1500., step=820., wall=760., order=None):
    """Slots of a canyon of standing pages along +y: two walls, three tiers; and the small screens lodged in them."""
    rng = np.random.default_rng(seed); S = []; cyc = order or ["B", "D", "C", "B", "C", "D"]
    for side in (-1, 1):
        for tier, zc in enumerate((-760., 120., 980.)):
            for k in range(n):
                cid = cyc[(k + tier * 2 + (side > 0)) % len(cyc)]; y = y0 + k * step + rng.uniform(-140, 140) + (tier % 2) * step * .45
                x = side * (wall + rng.uniform(-60, 140) + tier * 40); face = (90 if side < 0 else 270) + rng.uniform(-13, 13)
                S.append(dict(card=cid, c=np.array([x, y, zc + rng.uniform(-120, 120)]), face=face, lean=rng.uniform(-6, 6) + tier * 3, roll=rng.uniform(-4, 4), side=side, tier=tier, k=k))
    scr = []
    tints = [(.70, .82, 1.0), (1.0, .90, .76), (.62, .96, .94), (1.0, .78, .86), (.84, .78, 1.0)]
    for i in range(26):
        side = -1 if i % 2 else 1; cid = "ABCD"[i % 4]; cw, ch = 900, {"A": 864, "B": 581, "C": 476, "D": 771}[cid]; cx = rng.uniform(52, 420); cy = rng.uniform(30, ch - 360)
        scr.append(dict(card=cid, crop=(cx, cy, cx + 300, cy + 330), c=np.array([side * (wall - 90 + rng.uniform(-40, 60)), y0 + rng.uniform(0, n * step), rng.uniform(-700, 1300)]),
                        face=(90 if side < 0 else 270) + rng.uniform(-20, 20), s=rng.uniform(.46, .66), tint=tints[i % len(tints)], side=side))
    return S, scr


def storm_world(P, shot, dur):
    """The storm as a function of time: scene(t), and when its page is read."""
    stranger, online, read, detail = (word(shot, "04.05", k) for k in ("stranger", "online", "read", "detail"))
    slots, scr = canyon(); rng = np.random.default_rng(8); zc = 120.
    ey = Track((0, -3900.), (1.2, -2300.), (read, -1250.), (dur, -1060.))            # the camera flies in, brakes, then pushes
    roll = Track((0, -16.), (1.0, -7.), (read, 1.5), (dur, 0.)); fov = Track((0, 50.), (read, 40.), (dur, 38.))
    # on "in detail" it begins to go down the page and a little faster towards it; v2-04-09 takes this move over at the speed it has here
    down = lambda t: 160. * cl((t - 3.2) / (dur - 3.2), 0, 1e9) ** 2.2; on_ = lambda t: 110. * cl((t - 3.4) / (dur - 3.4), 0, 1e9) ** 2.5
    eye = lambda t: np.array([0., ey(t) + on_(t), zc + 40 * math.sin(t * 1.1) - down(t)])
    # every sheet's own flight: an onset, a fastest moment, an arrival; it wheels about the camera's axis on the way
    F = []
    for sl in slots:
        near = cl((sl["c"][1] + 1500) / 7500); t1 = mixf(1.25, 2.75, near) + rng.uniform(-.25, .25); t0 = t1 - rng.uniform(1.6, 2.6)
        r0 = rng.uniform(120, 800); th = math.atan2(sl["c"][2] - zc, sl["c"][0]); W = rng.choice([1, 1, 1, -1]) * rng.uniform(2.2, 4.4)
        F.append(dict(t0=t0, t1=t1, r0=r0, th=th, W=W, ys=-3900 + rng.uniform(-900, 1600), ax=rng.normal(0, 1, 3), sp=rng.uniform(2.5, 6.5), rs=np.hypot(sl["c"][0], sl["c"][2] - zc)))
    G = []
    for i, sc in enumerate(scr):
        t1 = rng.uniform(1.5, 2.9); t0 = t1 - rng.uniform(1.5, 2.3); on = stranger + .02 + (i * .061 if i < 6 else (online - .15 - stranger) + (i - 6) * .028)
        G.append(dict(t0=t0, t1=t1, r0=rng.uniform(140, 700), th=math.atan2(sc["c"][2] - zc, sc["c"][0]), W=rng.uniform(2.5, 4.5), ys=-3900 + rng.uniform(-600, 1800),
                      ax=rng.normal(0, 1, 3), sp=rng.uniform(3, 8), rs=np.hypot(sc["c"][0], sc["c"][2] - zc), on=on))
    CA = P.card("A"); A_end = np.array([0., -1060 + 1190., zc - 20.])
    hl = (450, 185)                                                                    # the headline's middle, framed

    def fly(f, c_end, R_end, t):
        a = out(cl((t - f["t0"]) / (f["t1"] - f["t0"])), 2.4); b = 1 - a
        th = f["th"] + f["W"] * b ** 1.5; r = mixf(f["rs"], f["r0"], b ** 1.2); y = mixf(c_end[1], f["ys"] + 900 * cl(t / 2.5), b ** 1.25)
        c = np.array([r * math.cos(th), y, zc + r * math.sin(th)]); R = rot(f["ax"], f["sp"] * b ** 1.4) @ R_end
        return c, R, a

    def scene(t):
        E = eye(t); sheets = []
        for i, (sl, f) in enumerate(zip(slots, F)):
            C = P.card(sl["card"]); c, R, a = fly(f, sl["c"], facing(sl["face"], sl["lean"], sl["roll"]), t)
            dd = np.linalg.norm(c - E); dm = mixf(1.0, .22, ss(1800, 9000, dd)) * (.75 + .25 * math.sin(i * 2.3))
            sheets.append(dict(key=f"w{i}", card=sl["card"], M=pose(R, c, C["size"]), dim=dm, curl=(.04, .05, .5, 380), seed=1 + i * .37, relief=.16,
                               rim=(1.0, .88, .72, .35 * contact(t - f["t1"] + .05, 4, 16))))
        for i, (sc, f) in enumerate(zip(scr, G)):
            C = P.card(sc["card"]); c, R, a = fly(f, sc["c"], facing(sc["face"]), t); x0, y0, x1, y1 = sc["crop"]; bz = 22
            lit = ss(0, 4 / FPS, t - f["on"]); fl = contact(t - f["on"], 3, 12)
            sheets.append(dict(key=f"s{i}", card=sc["card"], M=pose(R, c, C["size"], sc["s"], at=((x0 + x1) / 2, (y0 + y1) / 2)), reg=(x0 - bz, y0 - bz, x1 + bz, y1 + bz), crop=sc["crop"],
                               scr=(*sc["tint"], 1.0 * lit + 1.3 * fl), curl=(0, 0, 0, 400), grid=6, seed=3 + i, rim=(*sc["tint"], .5 * fl), dim=.9))
        # card A comes out of the storm on its own arc and swings to the front
        u = cl((t + .2) / (read + .2)); a = io(u, 2.2) if u < 1 else 1.0
        sw = t - read; swing = 13 * math.exp(-2.6 * sw) * math.sin(7.2 * sw) if sw > 0 else 0.0; turn = 7 * math.exp(-3 * sw) * math.sin(6.1 * sw + .6) if sw > 0 else 0.0
        start = np.array([1150., -3500., 900.]); mid = np.array([700., -900., 1400.])
        c = (1 - a) ** 2 * start + 2 * a * (1 - a) * mid + a * a * A_end
        R = facing(180 + mixf(150, 0, out(u, 1.8)) + turn, mixf(-70, 0, out(u, 1.6)) + swing, mixf(40, 0, out(u, 2)))
        MA = pose(R, c, CA["size"], at=hl)
        sheets.append(dict(key="A", card="A", M=MA, curl=(.03, .035, .4, 420), seed=2.0, relief=.18, rim=(1.0, .90, .76, .30 * contact(t - read + .06, 4, 16))))
        cam = look(E, E + np.array([0, 1000, 0]) + np.array([0, 0, -15]), fov(t), roll(t), near=6, far=30000)
        fz = mixf(1500., depth(cam, card_pt(MA, hl)), ss(read - .5, read + .1, t)); K = mixf(9., 15., ss(read - .4, read + .3, t))
        dk = 1 - .35 * ss(read, detail, t)                                             # the canyon gives way to the page that is read
        for sh in sheets[:-1]: sh["dim"] *= dk
        return dict(cam=cam, sheets=sheets, dof=(fz, K), bg=((.004, .004, .012), (.016, .012, .045), (.06, .03, .06)),
                    light=dict(keyD=(-.45, -.55, .70), keyC=(2.0, 1.55, 1.0), fillD=(.85, -.20, .45), fillC=(.32, .38, 1.25), amb=(.03, .03, .055)))
    return scene, read


STORM_FINISH = dict(exposure=1.0, glow=.15, vig=.28, grain=.010)


def storm(P, shot, dur):
    scene, read = storm_world(P, shot, dur)

    def f(t, sub):
        fast = 1 - ss(read - .2, read + .6, t)
        return {"hdr": shoot(P, scene, t, sub, fast), "finish": STORM_FINISH}
    return f


# ---- v2-04-09: the minute -----------------------------------------------------------------------------------------------
class Moved:
    """A camera given in a sheet's own space, standing where that sheet (model M, no scale) stands in the world."""
    def __init__(s, c, M):
        R = M[:3, :3]; s.f, s.r, s.u = R @ c.f, R @ c.r, R @ c.u; s.at, s.eye = R @ c.at + M[:3, 3], R @ c.eye + M[:3, 3]
        s.dist, s.lens, s.near, s.far = c.dist, c.lens, c.near, c.far
    mat = Camera.mat


def joined(t0, v0, slope, *keys):
    """A Track that leaves its first key at a given speed (v0 per s) and goes through its second at another (slope): one move handed over to the next."""
    T = Track((0, t0), *keys); T.m[0], T.m[1] = np.atleast_1d(v0), np.atleast_1d(slope); return T


def minute_dive(P, shot, dur, before="v2-04-08"):
    """One take with the storm before it: the first frame is the storm's next one (its world, its camera, its speed, its light). On "right
    down to the minute" the camera goes down the page that stood in front and into the line that says 9:44 p.m.; the canyon goes dark behind."""
    C = P.card("A"); it = next(i for i in C["items"] if i.get("mark") == "9:44 p.m."); x0, y0, w = it["x"], it["y"], it["w"]
    box = (x0 - 36, y0 - 36, 290, 52); patch = (x0 - 4, y0 - 23.5, w + 8, 33.0)
    sd = bake_close(P.L, "A", box, 32); S = 32
    cols = sd[int((patch[1] - box[1]) * S):int((patch[1] + patch[3] - box[1]) * S)].max(0)  # the gap between "9:44" and "p.m."
    xs = box[0] + (np.arange(len(cols)) + .5) / S; gap = (xs > x0 + w * .35) & (xs < x0 + w * .75) & (cols < -1.0)
    xm = float(xs[gap].mean()) if gap.any() else x0 + w * .55
    cu = P.closeup("A", box, 32, patch, steps=((patch[0], xm, .11), (xm, patch[0] + patch[2], .17)))
    minute, texted, good, end = (word(shot, "04.05", k) for k in ("minute", "texted", "goodnight", "end"))
    T0 = EDL[before]["frames"] / FPS; world, _ = storm_world(P, before, T0); size = C["size"]
    curl0, curl1 = (.03, .035, .4, 420.), (.02, .015, 0.0, 420.)                      # the page as the storm has it, and as it lies under the lens
    curl = lambda t: tuple(mixf(a, b, ss(.1, 1.2, t)) for a, b in zip(curl0, curl1))

    def taken(t):
        """The storm's camera seen from its page: where its axis meets the paper, log distance, heading, pitch, roll."""
        W = world(t); cam = W["cam"]; M = W["sheets"][-1]["M"]; R = M[:3, :3]; eye, f, r = R.T @ (cam.eye - M[:3, 3]), R.T @ cam.f, R.T @ cam.r
        k = -eye[2] / f[2]
        for _ in range(6): q = eye + f * k; k = (bend((q[0], -q[1]), size, curl0) - eye[2]) / f[2]
        a = math.atan2(-r[1], r[0]); return np.array([*(eye + f * k)[:2], math.log(k), math.degrees(a), math.degrees(math.atan2(-f[2], f[0] * math.sin(a) + f[1] * math.cos(a)))])
    z = taken(T0); v = (z - taken(T0 - .02)) / .02
    # five moves in one, each (at the minute, its speed there, on the 9, at the end); from "minute" on this is the dive as it always was
    run = lambda z0, v0, m, sp, g, e: joined(z0, v0, sp, (minute, m), (good, g), (dur, e))
    at = run(z[:2], v[:2], (205., -642.), (-90.8, -18.2), (x0 + 30, -(y0 - 10)), (x0 + 29, -(y0 - 10)))
    logd = run(z[2], v[2], math.log(330.), -1.387, math.log(42.), math.log(40.5))
    head = run(z[3], v[3], 2., 16., 38., 39.); pitch = run(z[4], v[4], 50., -10.9, 34., 33.); roll = run(0., 0., -2., 5.9, 14., 15.)
    fov = run(38., 0., 36., 8.6, 58., 60.)                                             # the lens widens as it dives
    LK, LF = np.array((-.80, -.30, -.42)), np.array((.88, -.44, .32))                  # key and fill of the close view, in the world (the page stands: its face looks to -y)
    unit = lambda q: np.asarray(q, float) / np.linalg.norm(q)

    def view(t):
        p = np.append(at(t), 0.); p[2] = bend((p[0], -p[1]), size, curl(t)); return Camera(p, math.exp(logd(t)), head(t), pitch(t), fov(t), roll(t))

    def scene(t):
        W = world(T0 + t); M = W["sheets"][-1]["M"]; loc = view(t); cam = Moved(loc, M); d = cam.dist; cam.near, cam.far = min(6., d * .02), 30000.
        on = lambda x, y: M[:3, :3] @ np.array((x, -y, bend((x, y), size, curl(t)))) + M[:3, 3]
        # focus: on the line while diving, on the 9 as it arrives, and there it stays: the minute is what one reads
        fz = depth(cam, on(x0 + 7, y0 - 9)) if t > good - .5 else depth(cam, cam.at)
        u = ss(0, .9, t); K = mixf(mixf(15., 3., ss(0, .5, t)), 22.0, ss(math.log(300), math.log(40), math.log(d)))
        g = ss(texted - .15, good + .7, t); rk = ss(math.log(150), math.log(40), math.log(d))
        page = {**W["sheets"][-1], "close": cu, "hRelief": .62 * rk, "relief": mixf(.18, .62, rk), "shK": 1.0, "curl": curl(t), "glowR": (x0 - 120, y0 - 75, w + 230, 130), "glowL": (x0 - 30, w + 60),
                "glowK": 1.55 * g, "glowA": (1.0, .80, .40), "glowB": (.88, .44, .52), "glowC": (.30, .20, .95), "paperK": mixf(.35, .16, rk), "rim": NO}
        away = 1 - ss(.25, 1.15, t); rest = [{**sh, "dim": sh.get("dim", 1.0) * away, "emK": away} for sh in W["sheets"][:-1]] if away > .004 else []
        L0 = W["light"]; mx = lambda a, b: tuple(mixf(np.asarray(a, float), np.asarray(b, float), u))
        return dict(cam=cam, sheets=[*rest, page], dof=(fz, K), bg=tuple(mx(a, b) for a, b in zip(W["bg"], ((.004, .005, .012), (.010, .012, .034), (.012, .014, .036)))),
                    light=dict(keyD=tuple(unit(mixf(unit(L0["keyD"]), unit(LK), u))), keyC=mx(L0["keyC"], np.array((2.0, 1.62, 1.05)) * .95 * (1 - .84 * g)), pool=(x0 + 40, y0 - 10, 900, mixf(1., .45, u)),
                               fillD=tuple(unit(mixf(unit(L0["fillD"]), unit(LF), u))), fillC=mx(L0["fillC"], np.array((.30, .40, 1.30)) * .7 * (1 - .6 * g)), poolF=(900, 300, 600, mixf(1., .15, u)),
                               amb=mx(L0["amb"], LIGHT["amb"])))
    last = dict(exposure=1.10, glow=.14, vig=.56, grain=.010)                          # set for the storm's tone in the edit: both shots have the same one there

    def f(t, sub):
        fast = 1 - ss(good - .3, good + .2, t); u = ss(0, .9, t); a = shoot(P, scene, t, sub, fast, shutter=0.0)
        L = (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]; a = np.maximum(L + (a - L) * (1 + .6 * u * np.clip((L - .015) / .10, 0, 1)), 0)  # that tone takes most of the colour: some is given back on the paper
        return {"hdr": a.astype(np.float32), "finish": {k: mixf(STORM_FINISH[k], last[k], u) for k in last}}
    f.scene, f.view, f.curl = scene, view, curl; return f


# ---- v2-06-05: the words lift off ----------------------------------------------------------------------------------
_LAND = {}


def land_of(g):
    if id(g) not in _LAND:
        from terrain import Land
        _LAND[id(g)] = Land(g)
    return _LAND[id(g)]


def lift_words(P, shot, dur):
    C = P.card("B"); L = P.L
    its = {i["mark"]: i for i in C["items"] if i.get("mark")}
    names = ("15-year-old", "missing", "Utah"); R = {k: word_rect(its[k], L) for k in names}
    on = {"15-year-old": word(shot, "06.03", "15") - .04, "missing": word(shot, "06.03", "missing") - .04, "Utah": word(shot, "06.03", "utah") - .04}
    run = {"15-year-old": word(shot, "06.03", "old") + .22 - on["15-year-old"], "missing": .30, "Utah": .26}   # "fifteen-year-old" peels as it is said
    open_t = dur - 12 / FPS
    H = {"15-year-old": 7.0, "missing": 7.0, "Utah": 8.0}; TILT = {"15-year-old": 34.0, "missing": 36.0, "Utah": 40.0}
    yb = its["Utah"]["y"]; cx = {k: (R[k][0] + R[k][2]) / 2 for k in names}
    # the camera moves along the line, word to word, then pushes into Utah's letters
    ax = Track((0, cx["15-year-old"] - 60), (on["15-year-old"] + .5, cx["15-year-old"] + 10), (on["missing"] - .45, cx["15-year-old"] + 150),
               (on["missing"] + .25, cx["missing"]), (on["Utah"] + .25, cx["Utah"] - 10), (open_t, cx["Utah"] - 4), (dur, cx["Utah"] + 4))
    logd = Track((0, math.log(360.)), (on["missing"], math.log(340.)), (on["Utah"] + .3, math.log(318.)), (open_t, math.log(306.)), (dur, math.log(140.)))
    head = Track((0, 22.), (on["Utah"], 16.), (open_t, 14.), (dur, 10.)); pitch = Track((0, 40.), (on["Utah"], 37.), (open_t, 36.), (dur, 30.))
    curl = (.03, .02, .3, 300.)
    land = land_of(P.g); lfb = P.g.target(P.g.w, P.g.h, depth=True, f="f4")
    UT = np.array([252.0, -455.0])

    def lift_at(k, t):
        u = t - on[k]; h = H[k] * spring(u, 7.5, 5.0); a = math.radians(TILT[k]) * spring(u - 2 / FPS, 7.0, 4.6); p = cl(u / run[k])
        if k == "Utah": e = io(cl((t - open_t + .1) / .5), 2); a += math.radians(22) * e; h += 5 * e
        return h, a, p

    def scene(t):
        cam = Camera((ax(t), -yb + 8, 0), math.exp(logd(t)), head(t), pitch(t), 34.0, -2.0)
        sheets = []; lifts = []
        for k in names:
            h, a, p = lift_at(k, t)
            if p > 0: lifts.append((R[k], (h, a, its[k]["y"], 0), (R[k][0], R[k][2], p, 26.0)))
        o = ss(open_t, dur, t)
        sheets.append(dict(key="B", card="B", M=flat(), curl=curl, relief=.22, seed=1.0, lift=lifts))
        for k in names:
            h, a, p = lift_at(k, t)
            if p <= 0: continue
            wk = (mixf(2.4, -1.6, io(o, 1.6)), 0, o, 0) if k == "Utah" and o > 0 else NO
            sheets.append(dict(key=k, card="B", M=flat(), reg=R[k], flt=(h, a, its[k]["y"], 1.0), peel=(R[k][0], R[k][2], p, 26.0), curl=curl, relief=.30,
                               grid=128 if k == "Utah" else 24, seed=2.0, win=wk, landT=lfb.color_attachments[0]))
        cur = "Utah" if t > on["Utah"] - .3 else "missing" if t > on["missing"] - .3 else "15-year-old"
        rc = R[cur]; h, a, p = lift_at(cur, t); fp = np.array((cx[cur], -(rc[1] + rc[3]) / 2, h + 6))
        return dict(cam=cam, sheets=sheets, dof=(depth(cam, fp), mixf(12., 6., o)), land=o > 0,
                    light=dict(keyD=(-.80, -.30, .52), keyC=(2.1, 1.66, 1.08), pool=(cx[cur] - 200, 170, 800, .35), fillD=(.70, .55, .42), fillC=(.30, .38, 1.25), poolF=(800, 120, 600, .2)))

    def lcam(t):
        f = Camera((0, 0, 0), 1, head(t), pitch(t), 34, 0).f
        return Camera((*(UT + f[:2] * 40), 3.0), mixf(430., 300., ss(open_t, dur, t)), head(t), 58.0, 38, 0)

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        if S["land"]:
            land.draw(lfb, lcam(tt), tt, j, 9.0, haze=.0010, cloud=0.0, exposure=.75, space=0.0)
        P.render(fbo, S, j)

    def f(t, sub):
        lifting = max(ss(0, .2, t - on[k]) * (1 - ss(run[k] + .2, run[k] + .5, t - on[k])) for k in names); fast = max(lifting, ss(open_t - .1, open_t, t))
        P._n = subs(sub, fast); return {"hdr": P.g.frame(draw, t, P._n, .5), "finish": dict(exposure=1.0, glow=.12, vig=.26, grain=.010)}
    return f


# ---- v2-06-06: her bar ------------------------------------------------------------------------------------------------
def heat_of(u, tf=.62, ti=.66, tsp=.80, breathe=0.0):
    """Her bar heating, u s after the onset: (front, inner light, light on the paper, the contour's charge)."""
    charge = ss(0, 4 / FPS, u) * (1 - .78 * ss(4 / FPS, 18 / FPS, u))
    front = out(cl((u - .02) / tf), 2.2); inner = io(cl((u - .02) / ti), 2) * (1 + .025 * math.sin(breathe * 3.7)) * (1 + .02 * math.sin(breathe * 6.1 + 1))
    return (front, inner, io(cl((u - .10) / tsp), 2), charge)


def bar_turn(P, shot, dur):
    C = P.card("B"); hero = C["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2
    girl, stories, end = word(shot, "06.04", "girl"), word(shot, "06.04", "stories"), word(shot, "06.04", "end")
    yl = 203.0                                                         # her line runs in the gap under the headline
    line = [(hero[2] - 2, hy + 10), (hero[2] + 10, yl - 2), (hero[2] + 26, yl), (1400, yl)]
    Ll = np.linalg.norm(np.diff(np.asarray(line), axis=0), axis=1).sum()
    logd = Track((0, math.log(905.)), (1.55, math.log(883.)), (3.4, math.log(876.)), (dur, math.log(872.5)))  # a slow push that eases into a hold and never stops
    at = Track((0, (448., -128., 0)), (3.0, (436., -135.4, 0)), (dur, (434., -142., 0)))                        # "15" and "Utah" keep about 40 px to the frame's edges
    MD, MC = stand(-260, 760, -40, 14, 84, 1.0), stand(420, 1000, -430, -18, 80, 1.0)   # both name bars in frame, upper left and upper right
    CC, CD = P.card("C"), P.card("D")
    # it opens travelling: at the cut the camera is already swinging round her bar and down onto the page, at full speed for .7 s,
    # then easing into the reading place by 2.3 s ("stories"); from there the page is calm enough to read
    def left(t, a=.70, b=2.30):
        x = cl(t, 0, a) + max(0.0, min(t, b) - a) - max(0.0, min(t, b) - a) ** 2 / (2 * (b - a)); return 1 - x / (a + (b - a) / 2)
    # mostly a push and a swing, so "15" and "Utah" come to their 40 px margins from inside the frame and never touch its edges
    view = lambda t: Camera(at(t) + np.array((140., 30., 0.)) * left(t), math.exp(logd(t) + .55 * left(t)), 7.0 + 24.0 * left(t), 45.0 - 9.0 * left(t), 30.0, -2.5 + 3.0 * left(t))
    head_r = lambda t: cl((t - (stories - .02)) / .62)
    # the moment her line leaves the frame, from the line itself
    tl = stories
    for tt in np.arange(stories, dur, 1 / FPS):
        cam = view(tt); x = line[0][0] + 0; p = np.array(line, float)
        hd = path_at(line, Ll * head_r(tt) ** 1.45); i = min(int(hd), len(line) - 2); q = p[i] + (p[i + 1] - p[i]) * (hd - i)
        (nx, ny), _ = cam.ndc((q[0], -q[1], 0), 16 / 9)
        if nx > 1.0: tl = tt; break
    tC, tD = tl + .5, tl + .5 + .34                                    # then the same bars on the cards behind, one after the other

    def scene(t):
        cam = view(t)
        u = (t - girl + .04)                                            # from the onset of "girl": it lands on the word
        r = head_r(t); head = Ll * r ** 1.45                            # leaves the bar gathering speed and runs off the frame
        sheet = dict(key="B", card="B", M=flat(), heat=heat_of(u, .36, .42, .62, breathe=t), line=line,
                     lineK=(path_at(line, head), 1.0 if r > 0 else 0.0, 1.25), curl=(.035, .02, .4, 300.), relief=.22, seed=1.0)
        hc, hd_ = (np.array(heat_of(t - x, .55, .60, .75)) * (1, 1, .30, .45) for x in (tC, tD))
        back = [dict(key="D", card="D", M=MD, dim=.30, curl=(.05, .06, 0, 400), seed=3.0, hero=CD["name"], heat=hd_, emK=.80),
                dict(key="C", card="C", M=MC, dim=.22, curl=(.04, .05, 0, 400), seed=5.0, hero=CC["name"], heat=hc, emK=.80)]
        dk = 1 - .50 * sheet["heat"][2]                                  # the room gives way to her light
        lp = left(t * 1.05) ** .8                                       # the light runs a little ahead of the camera
        return dict(cam=cam, sheets=[*back, sheet], dof=(depth(cam, (hx, -hy, 0)), 17.0),
                    light=dict(pool=(170 + 1000 * lp, 120 - 90 * lp, 640 - 160 * lp, .16), poolF=(1010, 330, 470, .05),         # the key's pool sweeps in over the paper with the camera
                               keyC=tuple(np.array((2.0, 1.62, 1.05)) * .95 * dk), fillC=tuple(np.array((.30, .40, 1.30)) * .75 * dk)))

    def f(t, sub):
        fast = max(ss(girl - .1, girl + .1, t) * (1 - ss(stories + .7, stories + 1.0, t)), 1 - ss(.8, 1.8, t))   # the travel and her line move fast
        return {"hdr": shoot(P, scene, t, sub, fast * .5), "finish": dict(exposure=1.0, glow=.07, vig=.26, grain=.010)}
    return f


# ---- v2-09-01: the canyon, date by date ------------------------------------------------------------------------------
def date_walk(P, shot, dur):
    months, people_, looking, disappeared, utah = (word(shot, "09.01", k) for k in ("months", "people", "looking", "disappeared", "utah"))
    order = ["B", "C", "A", "D"]                                          # August, September, December, May: the dates in order
    rng = np.random.default_rng(4); wall = -700.; step = 1020.
    row = []
    for k, cid in enumerate(order):
        C = P.card(cid); R = facing(90 + rng.uniform(-5, 5), rng.uniform(-3, 3), rng.uniform(-2, 2))
        c = np.array([wall + rng.uniform(-30, 30), k * step, 0.]); M = pose(R, c, C["size"], at=(450, 60))  # the date line at eye height
        row.append(dict(card=cid, M=M))
    slots, scr = canyon(seed=6, n=10, y0=-2600, step=860, wall=760)
    rest = []
    for i, sl in enumerate(slots):
        if sl["side"] < 0 and sl["tier"] < 2 and -1300 < sl["c"][1] < 4 * step + 500: continue   # the row the camera reads takes their place
        C = P.card(sl["card"]); rest.append(dict(key=f"w{i}", card=sl["card"], M=pose(facing(sl["face"], sl["lean"], sl["roll"]), sl["c"] + (0, 0, 60), C["size"]), dim=.8 + .2 * math.sin(i),
                                                 curl=(.04, .05, .5, 380), seed=1 + i * .37))
    for i, sc in enumerate(scr):
        C = P.card(sc["card"]); x0, y0, x1, y1 = sc["crop"]; bz = 22
        rest.append(dict(key=f"s{i}", card=sc["card"], M=pose(facing(sc["face"]), sc["c"], C["size"], sc["s"], at=((x0 + x1) / 2, (y0 + y1) / 2)), reg=(x0 - bz, y0 - bz, x1 + bz, y1 + bz),
                         crop=sc["crop"], scr=(*sc["tint"], .55), curl=(0, 0, 0, 400), grid=6, seed=3 + i, dim=.9))
    # the date each stop reads, in the world
    da = [card_pt(r["M"], (P.card(r["card"])["dateAt"][0] + 150, P.card(r["card"])["dateAt"][1] - 9)) for r in row]
    stops = [months - .1, people_ - .1, looking + .1, disappeared + .05]
    keys = [(0.0, da[0][1] - 520)]
    for k, ts in enumerate(stops): keys += [(ts - .30, da[k][1] - 30), (ts + .30, da[k][1] + 10)]
    yk = [keys[0]] + [kk for kk in keys[1:] if kk[0] > keys[0][0] + .05]
    ycam = Track(*yk, (utah, da[3][1] + 22), (dur, da[3][1] + 40))     # the walk slows into a read of May 2026 and never quite stops
    hd = [card_pt(r["M"], (450, 175)) for r in row]                        # each headline's middle
    push = lambda t: io(cl((t - (disappeared - .1)) / (dur - disappeared + .1)), 1.6)
    rack = lambda t: io(cl((t - (utah - .12)) / .40), 2)                   # on "Utah" focus leaves the date for the headline

    def scene(t):
        y = ycam(t); u = push(t)
        e = np.array([wall + mixf(600., 545., u), y - 300., mixf(-5., 5., u)]); tg = np.array([wall, y + 330, -8.]) * (1 - u) + (hd[3] + (0, -10, 10)) * u
        cam = look(e, tg, mixf(44., 39., u), -5.0, near=5, far=40000)
        sheets = []
        for k, r in enumerate(row):                                         # each date catches the light as it is reached
            fl = contact(t - stops[k] + .18, 4, 16)
            sheets.append(dict(key=f"r{k}", card=r["card"], M=r["M"], curl=(.035, .03, .4, 380), seed=2 + k, relief=.18, rim=(1.0, .88, .70, .32 * fl)))
        fz = mixf(depth(cam, np.array([wall, y + 160, 0])), depth(cam, hd[3]), rack(t))
        return dict(cam=cam, sheets=sheets + rest, dof=(fz, 11.), bg=((.004, .004, .012), (.016, .012, .045), (.06, .03, .06)),
                    light=dict(keyD=(.40, -.62, .66), keyC=(2.0, 1.55, 1.0), fillD=(-.85, -.20, .45), fillC=(.32, .38, 1.25), amb=(.03, .03, .055)))

    def f(t, sub):
        v = abs(ycam(t + .02) - ycam(t - .02)) / .04; fast = cl(v / 2400)
        n = math.ceil(v * 2.03 / FPS * .5 / 10 * sub / 6)                  # between two pages the headlines fly by: a moment for every 10 pixels, so they smear and do not stand there several times
        return {"hdr": shoot(P, scene, t, sub, fast, n=max(n, subs(sub, fast))), "finish": dict(exposure=1.0, glow=.14, vig=.28, grain=.010)}
    return f


# ---- the night world: page B above the dark country ------------------------------------------------------------------
HP = 620.0                                                               # the page's height over the land
NIGHT_BG = ((.003, .003, .010), (.0095, .0095, .028), (.0080, .0072, .022))   # the sky meets the fogged land without a seam
NIGHT_LIGHT = dict(keyD=(-.55, -.62, .56), keyC=(1.55, 1.18, .78), fillD=(.80, .30, .52), fillC=(.24, .30, 1.0), amb=(.02, .02, .04))


def night_page(P):
    C = P.card("B"); M = flat(-450, 290, HP); return C, M


def thread_of_her(P):
    """Her thread in the night: along the paper from the bar to the page's edge, then down and out over the land to the window."""
    C, M = night_page(P); hero = C["hero"]; hy = (hero[1] + hero[3]) / 2; yl = 203.0
    paper = [(hero[2] - 2, hy + 10), (hero[2] + 10, yl - 2), (hero[2] + 26, yl), (900, yl)]
    a = card_pt(M, paper[-1]); W = np.array([*WINDOW, 9.0]); d = W - a; dh = d / np.linalg.norm(d)
    side = np.cross(dh, (0, 0, 1)); side /= np.linalg.norm(side)
    u = np.linspace(0, 1, 360)
    b1 = bez(a, a + np.array([260, 120, -60]), a + dh * 900 + np.array([0, 0, -420]), a + dh * 1500 + np.array([0, 0, -HP + 70]), u[:120])
    p0 = b1[-1]; L2 = np.linalg.norm(W - p0)
    v = np.linspace(0, 1, 240)[:, None]; skim = p0 + (W - p0) * v + side * np.sin(v * 7.5) * 140 * (1 - v) * (v > 0) + np.array([0, 0, 1]) * (np.sin(v * 5.0 + .7) * 18 * (1 - v))
    skim[:, 2] = np.maximum(skim[:, 2], 22 + 0 * v[:, 0]); skim[-12:, 2] = np.linspace(skim[-12, 2], 9.0, 12)
    pp = np.array([card_pt(M, q) for q in paper]); Pt = np.concatenate([pp[:-1], b1, skim[1:]])
    return paper, Pt, arclen(Pt), len(pp) - 1


def orbit(phi, k=1.0, h=1.0):
    """The high view over the country, turned about the page by phi (deg): eye, and the point looked at."""
    a = math.radians(phi); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return np.array([*(R @ (300., -3100.) * k), 3200. * h]), np.array([*(R @ (500., 4800.) * mixf(1, .8, 1 - k)), 0.])


def page_lights(P, shot, dur):
    """09-02: the page folds light out of itself; the points fall and become lights over the country."""
    when, someone, shares, child = (word(shot, "09.02", k) for k in ("when", "someone", "shares", "child"))
    C, M = night_page(P); G, Cl, Rl = people(); N = len(G); rng = np.random.default_rng(12)
    # where each light leaves the page from: the paper, more of it near the crease
    src = np.column_stack([np.where(rng.uniform(0, 1, N) < .45, rng.normal(450, 60, N), rng.uniform(40, 860, N)).clip(20, 880), rng.uniform(30, 550, N)])
    dist = np.hypot(G[:, 0], G[:, 1]); te = shares + .05 + 1.0 * (rng.uniform(0, 1, N) ** 1.3) * .75 + .25 * np.clip(dist / 30000, 0, 1)
    fd = .5 + .95 * np.sqrt(np.clip(dist / 30000, 0, 1)); tl = te + fd
    E2 = Track((0, (0., -650., HP + 880)), (shares, (0., -600., HP + 830)), (child, (0., -2700., 2900.)), (dur, orbit(0)[0]))
    T2 = Track((0, (0., 40., HP)), (shares, (0., 40., HP)), (child, (0., 4500., 0.)), (dur, orbit(0)[1]))

    def folded(t): return .62 * io(cl((t - someone) / .7), 2) * (1 - io(cl((t - child + .3) / 1.0), 2))

    def src_world(t):
        fa = folded(t); x = src[:, 0] - 450; xr = np.where(x > 0, x * math.cos(fa), x); zr = np.where(x > 0, x * math.sin(fa), 0)
        return np.column_stack([xr + 450 - 450, -src[:, 1] + 290, HP + zr + 2])

    def pos(t):
        S0 = src_world(t); u = np.clip((t - te) / fd, 0, 1); s = u * u * (3 - 2 * u)
        mid = (S0 + G) / 2 + np.column_stack([np.zeros(N), np.zeros(N), 260 + .20 * np.hypot(*(G - S0)[:, :2].T)])
        p = (1 - s)[:, None] ** 2 * S0 + 2 * (s * (1 - s))[:, None] * mid + s[:, None] ** 2 * G
        I = np.where(t < te, 0.0, np.where(t < tl, 1.5, 1.0)) + 2.2 * np.clip(1 - (t - tl) / (14 / FPS), 0, 1) * (t >= tl) * np.clip((t - tl) / (3 / FPS), 0, 1)
        return p, I

    def scene(t):
        cam = look(E2(t), T2(t), 50.0, -2.0, near=4, far=120000)
        glow = ss(when, shares, t) * (1 - .85 * ss(shares, child, t))
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, fold=(450, folded(t), 0, 0), grid=128,
                     glowR=(-40, -40, 980, 660), glowK=1.6 * glow, glowA=(1.0, .86, .66), glowB=(1.0, .84, .64), glowC=(1.0, .82, .62),
                     rim=(1.0, .86, .62, .5 * glow))
        return dict(cam=cam, sheets=[sheet], dof=(mixf(depth(cam, (0, 40, HP)), depth(cam, (0, 6000, 0)), ss(shares, child, t)), mixf(10., 4., ss(shares, child, t))), bg=NIGHT_BG,
                    light=NIGHT_LIGHT, night=dict(ground=dict(glowK=.8 * ss(shares + .6, child + .6, t))), _t=t)

    def draw(fbo, tt, j):
        n = P._n; h = .25 / n / FPS; S = scene(tt); S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        p0, _ = pos(tt - h); p1, I = pos(tt + h); vis = I > 0
        S["night"]["caps"] = caps(p0[vis], p1[vis], Rl[vis] * np.where((tt > te) & (tt < tl), 1.6, 1.0)[vis], Cl[vis] * I[vis, None], S["cam"], P.g.h)
        P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(shares - .2, shares + .2, t) * (1 - ss(child + .2, child + .8, t)); P._n = subs(sub, fast)
        return {"hdr": P.g.frame(draw, t, P._n, .5), "finish": dict(exposure=1.0, glow=.20, vig=.30, grain=.010)}
    return f


PAL = np.array([(1.0, .36, .62), (.22, .92, .86), (.62, .42, 1.0), (.36, .58, 1.0), (1.0, .80, .38), (.52, 1.0, .58)])


def fan(P, n=110, seed=21):
    """The threads that fan out from the page to the lights: (points (40, 3), colour, onset, run, fade or not)."""
    C, M = night_page(P); G, Cl, Rl = people(); rng = np.random.default_rng(seed); d = np.hypot(G[:, 0], G[:, 1])
    pick = rng.choice(np.where((d > 700) & (d < 21000))[0], n, replace=False); T = []
    for k, i in enumerate(pick):
        s0 = card_pt(M, (rng.uniform(80, 820), rng.uniform(60, 520))); e = G[i] + (0, 0, 6); L = np.linalg.norm(e - s0)
        h = 200 + .22 * L; c1 = s0 + np.array([0, 0, h * .9]) + (e - s0) * .25; c2 = e + np.array([0, 0, h * .7]) - (e - s0) * .2
        T.append(dict(P=bez(s0, c1, c2, e, np.linspace(0, 1, 44)), col=PAL[k % len(PAL)] * rng.uniform(.8, 1.25), i=i, L=L,
                      t0=rng.uniform(0, 1) ** 1.4, run=.45 + .7 * cl(L / 21000), stay=rng.uniform(0, 1) < .10, tf=rng.uniform(0, 1)))
    return T


def thread_cols(T, t, t_on, t_fade, t_lead=None, n_lead=0):
    """Each thread drawn to its head, its light at the far end flashing on arrival; most fade. A few lead threads can go first, slowly."""
    out_, flash = [], {}
    for k_, th in enumerate(T):
        lead = t_lead is not None and k_ < n_lead; run = th["run"] * (1.7 if lead else 1.0)
        a = (t_lead + .12 * k_ if lead else t_on + th["t0"] * .55); u = out(cl((t - a) / run), 2.0)
        if u <= 0: continue
        fade = 1 - (1 - .40 * th["stay"]) * ss(t_fade + th["tf"] * .6, t_fade + th["tf"] * .6 + .38, t)
        q = u * 43; k = min(int(q), 42); Pk = np.vstack([th["P"][:k + 1], th["P"][k] + (th["P"][k + 1] - th["P"][k]) * (q - k)])
        s = np.linspace(0, 1, len(Pk)); I = (.45 + .55 * s ** 1.5) * fade * 1.1
        out_.append((Pk, np.full(len(Pk), 1.6), th["col"][None] * I[:, None]))
        arr_ = t - a - run
        if arr_ > 0: flash[th["i"]] = 3.0 * contact(arr_, 4, 16) + .8 * fade
    return out_, flash


def threads_fan(P, shot, dur):
    """09-03: threads fan out from the page to the lights, coloured; most fade."""
    hoping, reach, whos, seen = (word(shot, "09.02", k) for k in ("hoping", "reach", "whos", "seen"))
    C, M = night_page(P); T = fan(P); G, Cl, Rl = people()
    ph = Track((0, 0.), (dur, 32.)); kk = Track((0, 1.0), (dur, .85)); hh = Track((0, 1.0), (dur, .88))

    def scene(t):
        cam = look(*orbit(ph(t), kk(t), hh(t)), 50.0, -2.0 + 3 * ss(0, dur, t), near=4, far=120000)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, rim=(1.0, .86, .62, .22 * contact(t - hoping, 4, 16) + .3 * contact(t - reach + .3, 5, 20) + .08))
        return dict(cam=cam, sheets=[sheet], dof=(depth(cam, (0, 6000, 0)), 4.0), bg=NIGHT_BG, light=NIGHT_LIGHT, night=dict(ground=dict(glowK=.8)))

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        thr, fl = thread_cols(T, tt, reach - .1, whos - .05, hoping + .02, 5); F = np.zeros(len(G))   # five go first, on "hoping"
        for i, v in fl.items(): F[i] = v
        S["night"]["thr"] = ribbons(thr, S["cam"], P.g.h); S["night"]["caps"] = caps(G, G, Rl, Cl * (1 + F)[:, None], S["cam"], P.g.h)
        P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(reach - .1, reach + .1, t) * (1 - ss(seen, seen + .3, t)) * .5; P._n = subs(sub, fast)
        return {"hdr": P.g.frame(draw, t, P._n, .5), "finish": dict(exposure=1.0, glow=.20, vig=.30, grain=.010)}
    return f


def window_quad(Pt, k):
    W = np.array([*WINDOW, 9.0]); wn = Pt[-1] - Pt[-60]; wn[2] = 0; wn /= np.linalg.norm(wn)
    return dict(c=W + (0, 0, 2), a=np.array([-wn[1], wn[0], 0]) * 26, b=np.array([0, 0, 20.]), k=(.30, .36, k, 0)), wn


def her_ribbon(Pt, cum, s0, s1, w=1.2, k=1.0, head=True):
    """Her thread from arc length s0 to s1, in the signal colour, with its spark at the head."""
    m = (cum >= s0) & (cum <= s1); Q = Pt[m]
    if s1 < cum[-1]: Q = np.vstack([Q, at_len(Pt, cum, s1)[0]])
    if len(Q) < 2: return [], None
    I = np.full(len(Q), 1.15 * k); return [(Q, np.full(len(Q), w), np.array(SIGNAL)[None] * I[:, None])], (Q[-1] if head else None)


def ride_out(P, shot, dur):
    """09-04: one thread is orange; ride it close through the lights to one warm window."""
    one, stories, reached, family, player, game = (word(shot, "09.03", k) for k in ("one", "stories", "reached", "family", "player", "game"))
    C, M = night_page(P); T = fan(P); G, Cl, Rl = people(); paper, Pt, cum, npap = thread_of_her(P); Lp = cum[npap]; Lt = cum[-1]
    hero = C["hero"]; hy = (hero[1] + hero[3]) / 2
    sh_ = Track((0, 0.), (one, 0.), (one + .22, Lp), (reached, Lp + 1400), (family, Lt * .42), (player, Lt * .78), (game - .25, Lt - 30), (game, Lt))   # her head
    lag = Track((0, 600.), (stories, 360.), (reached, 210.), (player, 170.), (game, 92.), (dur, 84.))
    wide = Track((0, 0.), (one + .25, 0.), (stories + .3, 1.0))
    ph = Track((0, 32.), (stories, 40.)); kk = Track((0, .85), (stories, .50)); hh = Track((0, .88), (stories, .42))
    r3, w3 = word("v2-09-03", "09.02", "reach"), word("v2-09-03", "09.02", "whos"); before, _ = thread_cols(T, 3.1, r3 - .1, w3 - .05)   # the threads of before, faded
    W = np.array([*WINDOW, 9.0]); wn = (Pt[-1] - Pt[-60]); wn[2] = 0; wn /= np.linalg.norm(wn)

    def ride_cam(t):
        sh = max(sh_(t) - lag(t), Lp + 10); e, tg = at_len(Pt, cum, sh); la = at_len(Pt, cum, min(sh + 420, Lt))[0]
        side = np.cross(tg, (0, 0, 1)); side /= max(np.linalg.norm(side), 1e-6); a = ss(game - .6, game + .3, t)
        eye = e + np.array([0, 0, 16 + 10 * (1 - a)]) + side * 9; tgt = la if t < game - .8 else la + (W + (0, 0, 2) - la) * ss(game - .8, game, t)
        return eye, tgt

    def scene(t):
        w = io(wide(t), 2.2)
        if w < 1:
            e1, t1 = ride_cam(t); e0, t0 = orbit(ph(t), kk(t), hh(t))
            cam = look(e0 + (e1 - e0) * w, t0 + (t1 - t0) * w, mixf(50., 52., w), mixf(1., -4., w), near=1.5, far=120000)
        else:
            e1, t1 = ride_cam(t); cam = look(e1, t1, 52.0, -4 + 3 * ss(family, game, t), near=1.5, far=120000)
        shp = sh_(t); lk = (path_at(paper, min(shp, Lp)), 1.0 if shp > 0 else 0.0, 1.25)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, line=paper, lineK=lk, rim=(1.0, .86, .62, .08))
        arrive = t - game; wk = .9 + 2.2 * contact(arrive, 4, 18) + .5 * ss(0, .4, arrive)
        win, _ = window_quad(Pt, wk)
        fz = depth(cam, at_len(Pt, cum, min(sh_(t), Lt))[0]) if w > .5 else depth(cam, (0, 6000, 0))
        return dict(cam=cam, sheets=[sheet], dof=(fz, mixf(4., 9., w)), bg=NIGHT_BG, light=NIGHT_LIGHT, maxR=30.,
                    night=dict(ground=dict(glowK=.8, lamp=(*(W[:2] - wn[:2] * 6), 14., 1.2 * wk), lampC=(1.0, .62, .26)), win=win))

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        thr = [(a, b, c * (1 - .6 * ss(0, 1.5, tt))) for a, b, c in before]
        shp = sh_(tt)
        her, hd = her_ribbon(Pt, cum, Lp, shp) if shp > Lp else ([], None)
        S["night"]["thr"] = ribbons(thr + her, S["cam"], P.g.h)
        cps = [caps(G, G, Rl, Cl, S["cam"], P.g.h)]
        if hd is not None and shp < Lt - 1: cps.append(caps(hd[None], hd[None], np.array([5.0]), np.array(SIGNAL)[None] * 2.2, S["cam"], P.g.h))
        S["night"]["caps"] = np.concatenate(cps); P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(one, stories, t) * (1 - ss(game - .5, game, t)); P._n = subs(sub, fast)
        return {"hdr": P.g.frame(draw, t, P._n, .5), "finish": dict(exposure=1.0, glow=.20, vig=.30, grain=.010)}
    return f


def ride_back(P, shot, dur):
    """09-05: the same thread ridden back the other way, fast, to the page it came from and to her bar, glowing. Hold."""
    was, one, sent = (word(shot, "09.04", k) for k in ("was", "one", "sent"))
    C, M = night_page(P); G, Cl, Rl = people(); paper, Pt, cum, npap = thread_of_her(P); Lp = cum[npap]; Lt = cum[-1]
    hero = C["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2; bar = card_pt(M, (hx, hy))
    sc = Track((0, Lt - 70.), (.35, Lt - 520.), (was - .35, Lp + 900.), (was + .05, Lp + 90.))
    land = Track((0, 0.), (was - .3, 0.), (was + .5, 1.0))
    # where it settles: above her bar, looking down at it with her line running off to the right (as in 06-06)
    endc = Camera(bar + np.array([60, -18, 0]), 860.0, 7.0, 46.0, 32.0, -2.5); W = np.array([*WINDOW, 9.0])

    def scene(t):
        s = sc(t); e, tg = at_len(Pt, cum, max(s, Lp + 20)); la = at_len(Pt, cum, max(s - 500, 0))[0]
        side = np.cross(tg, (0, 0, 1)); side /= max(np.linalg.norm(side), 1e-6)
        e1 = e + np.array([0, 0, 18]) - side * 9; t1 = la; u = io(land(t), 2.2)
        push = mixf(1.0, .95, ss(one, dur, t))
        cam = look(e1 + (endc.eye - e1) * u, t1 + (endc.at - t1) * u, mixf(54., 32., u), mixf(4., -2.5, u), near=1.5, far=120000) if u < 1 else \
            Camera(endc.at, endc.dist * push, 7.0, 46.0, 32.0, -2.5, near=4, far=120000)
        lk = (path_at(paper, Lp), 1.0, 1.25)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, line=paper, lineK=lk, heat=heat_of(t - one + .02, breathe=t))
        fz = depth(cam, la) if u < .5 else depth(cam, bar)
        return dict(cam=cam, sheets=[sheet], dof=(fz, mixf(5., 15., u)), bg=NIGHT_BG, light=NIGHT_LIGHT, maxR=34.,
                    night=dict(ground=dict(glowK=.8, lamp=(*W[:2], 14., 1.2), lampC=(1.0, .62, .26)),
                               win=window_quad(Pt, 1.4)[0]))

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        her, _ = her_ribbon(Pt, cum, Lp, Lt, head=False)
        S["night"]["thr"] = ribbons(her, S["cam"], P.g.h); S["night"]["caps"] = caps(G, G, Rl, Cl, S["cam"], P.g.h); P.render(fbo, S, j)

    def f(t, sub):
        fast = 1 - ss(was, was + .4, t); P._n = subs(sub, fast)
        return {"hdr": P.g.frame(draw, t, P._n, .5), "finish": dict(exposure=1.0, glow=.08, vig=.28, grain=.010)}
    return f


# ---- v2-09-05: the page on a table at night; her bar turns to an ember ---------------------------------------------------
# A real place, not a stage: page B lies on a dark wooden table, folded once and opened out, one corner worn. One weak lamp
# stands off the left edge of the frame, its light rakes across the paper and dies on the wood; dust drifts in it. A slow
# push, close, on the headline. On "the one who sent it" her bar, black until then, turns to the signal's deep orange like
# an ember, spills a little light on the paper and holds to the last frame; 3 s of black follow on a straight cut.
TABLE = dict(box=(-7000., -7000., 7000., 7000.), z=-.9, grainA=math.radians(-8.), seed=4.0, cards=[(450., -290.5, 450., 290.5, 0., 6.)],
             poolW=(1000., -150., 650., .25))


def desk_light(k=1.0):
    """One weak lamp off the page's left side, pale gold, its shade aimed across the paper; a little cold light from a window."""
    lamp = np.array([-560., 300., 440.]); aim = np.array([230., -190., 0.]); d = aim - lamp; d /= np.linalg.norm(d)
    return dict(lamp=(*lamp, 800. ** 2), lampD=(*d, math.cos(math.radians(34.))), keyD=tuple(-d), keyC=tuple(np.array((1.0, .80, .57)) * 1.5 * k),
                fillD=(.62, .30, .72), fillC=(.020, .028, .060), amb=(.003, .003, .005), pool=(450, 300, 1e6, 1.0), poolF=(1000, 150, 650, .25))


def motes(n=180, seed=12):
    """Dust in the room's air: where each mote is at t=0, its drift on a slow draught, its wander, size and turning glint."""
    rng = np.random.default_rng(seed)
    return dict(base=np.stack([rng.uniform(-1000, 820, n), rng.uniform(-720, 560, n), 18 + 680 * rng.uniform(0, 1, n) ** 1.35], 1),
                vel=np.stack([rng.normal(8, 4, n), rng.normal(-3, 3, n), rng.normal(3, 2.5, n)], 1), ph=rng.uniform(0, 6.283, (n, 3)),
                w=rng.uniform(.25, .7, (n, 3)), amp=rng.uniform(3, 11, (n, 3)), size=rng.lognormal(0, .45, n), tw=rng.uniform(1.2, 3.5, n), tp=rng.uniform(0, 6.283, n))


def dust_at(D, t, cam, lt, g, focus, K, gain=1.0, maxR=40.0):
    """The motes at t as soft discs on screen (6 vertices each: ndc x, y, z, corner, radius px, light), lit by the lamp,
    brighter towards it (they scatter forwards), each already the size the lens makes it."""
    P = D["base"] + D["vel"] * t + D["amp"] * np.sin(D["w"] * t + D["ph"]); lp = np.asarray(lt["lamp"][:3], float)
    L = lp - P; dl = np.linalg.norm(L, axis=1); Ld = L / dl[:, None]; ld = np.asarray(lt["lampD"][:3], float); c0 = lt["lampD"][3]
    u = np.clip((np.sum(-Ld * ld, 1) - c0) / .12, 0, 1); la = lt["lamp"][3] / dl ** 2 * u * u * (3 - 2 * u)
    V = cam.eye - P; Vd = V / np.linalg.norm(V, axis=1)[:, None]; gg = .6; cs = np.sum(-Ld * Vd, 1)
    phase = (1 - gg * gg) / (1 + gg * gg - 2 * gg * cs) ** 1.5                     # Henyey-Greenstein, 1 = as much as an even scatter
    b = la * phase * D["size"] ** 2 * (.70 + .30 * np.sin(D["tw"] * t + D["tp"])) * .055 * gain
    q = np.c_[P, np.ones(len(P))] @ cam.mat(g.w / g.h).T; ok = q[:, 3] > cam.near; nd = q[:, :3] / np.where(ok, q[:, 3], 1.0)[:, None]
    z = (P - cam.eye) @ cam.f; k = g.h / 1080; coc = np.minimum(K * np.abs(1 - focus / np.maximum(z, 1.0)), maxR) * k
    r = np.maximum(np.maximum(.75, 1.1 * k * np.sqrt(D["size"])), coc); pk = b * (1.1 * k) ** 2 / r ** 2
    keep = ok & (pk > 2e-4) & (np.abs(nd[:, 0]) < 1.05) & (np.abs(nd[:, 1]) < 1.05)
    if not keep.any(): return np.zeros((0, 9), np.float32)
    nd, r, col = nd[keep], r[keep], pk[keep, None] * np.asarray(lt["keyC"], float)[None]
    cn = np.array([(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)], np.float32)
    v = np.zeros((len(nd), 6, 9), np.float32); v[:, :, :3] = nd[:, None]; v[:, :, 3:5] = cn[None]; v[:, :, 5] = r[:, None]; v[:, :, 6:] = col[:, None]
    return v.reshape(-1, 9)


def table_end(P, shot, dur):
    C = P.card("B"); hero = C["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2
    the_ = word(shot, "09.04", "the")                                     # "... was the one who sent it."
    logd = Track((0, math.log(TABLE_D[0])), (dur, math.log(TABLE_D[1])))  # an even, very slow push
    at = Track((0, TABLE_AT[0]), (dur, TABLE_AT[1]))
    view = lambda t: Camera(at(t), math.exp(logd(t)), 2.0 + .4 * t / dur, 50.0, 28.0, -1.0)
    D = motes(); lt = desk_light()

    def scene(t):
        cam = view(t); u = t - the_ + .03
        h = heat_of(u, .50, .58, .95, breathe=t); heat = (h[0], h[1] * .50, h[2] * .30, h[3] * .25)   # an ember, quieter than the night's
        sheet = dict(key="B", card="B", M=flat(), heat=heat, curl=(.02, .015, .25, 340.), relief=.22, seed=1.0, paperK=.42,
                     crs=(0., 318., 0., 5.0), wear=(0., 17., 4.5, .65))
        fz = depth(cam, (hx, -hy, 0)); K = 10.0
        dust = dust_at(D, t, cam, lt, P.g, fz, K); P._dust = len(dust) // 6
        return dict(cam=cam, sheets=[sheet], table=TABLE, dust=dust, haze=(HAZE_K, (1.0, .84, .64)),
                    dof=(fz, K), bg=((.0012, .0012, .002), (.0015, .0016, .003), (.002, .002, .003)), light=lt)

    def f(t, sub):
        return {"hdr": shoot(P, scene, t, sub, 0.0), "finish": dict(exposure=1.0, glow=.09, vig=.30, grain=.011)}
    return f


# ---- v2-06-05: the words, by one small light; v2-06-06: the bars on every page -----------------------------------------------
# The same table, a year earlier: the page is new, two of the other articles lie beside it. Somebody reads with a small light in the
# hand: it reaches each phrase as it is said (15-year-old, missing, Utah), and the rest of the page stays in the dark. Nothing
# leaves the paper. Then the camera draws back from her bar: on "the girl in the stories" it turns to an ember, and after it
# the bars on the other pages, one after the other.
def lying(x, y, turn, size, z=0.0):
    """A sheet on the table with its centre at (x, y), turned by `turn` degrees."""
    return pose(rot((0, 0, 1), math.radians(turn)), (x, y, z), size)


def on_table(M, size, high=5.0):
    """The same sheet for the table's shader (its shadow): centre, half size, turn, how high its edges stand."""
    c = card_pt(M, (size[0] / 2, size[1] / 2)); return (c[0], c[1], size[0] / 2, size[1] / 2, math.atan2(M[1, 0], M[0, 0]), high)


def hand_light(p, k=1.0, off=(-300., 215., 250.), half=21.0):
    """A small light held over the page, aimed at p."""
    p = np.array([p[0], p[1], 0.]); lamp = p + np.array(off); d = p - lamp; r = np.linalg.norm(d); d /= r
    return dict(lamp=(*lamp, r * r), lampD=(*d, math.cos(math.radians(half))), keyD=tuple(-d), keyC=tuple(np.array((1.0, .83, .63)) * 3.6 * k),
                fillD=(.62, .30, .72), fillC=(.030, .042, .085), amb=(.003, .003, .005), pool=(450, 300, 1e6, 1.0), poolF=(450, 100, 900, .35))


def read_words(P, shot, dur):
    C = P.card("B"); L = P.L; its = {i["mark"]: i for i in C["items"] if i.get("mark")}
    names = ("15-year-old", "missing", "Utah"); R = {k: word_rect(its[k], L) for k in names}; cx = {k: (R[k][0] + R[k][2]) / 2 for k in names}
    y = -(R["Utah"][1] + R["Utah"][3]) / 2
    a, b, c = word(shot, "06.03", "15"), word(shot, "06.03", "missing"), word(shot, "06.03", "utah")
    # the light goes ahead of the voice and waits on the word; it never stops quite still in the hand
    lx = Track((0, cx["15-year-old"] - 210.), (a - .02, cx["15-year-old"] - 26.), (a + .75, cx["15-year-old"] + 22.), (b - .34, cx["15-year-old"] + 60.), (b + .02, cx["missing"] - 6.), (b + .28, cx["missing"] + 8.),
               (c - .02, cx["Utah"] - 8.), (dur, cx["Utah"] + 10.))
    ly = Track((0, y + 58.), (a, y + 4.), (b - .2, y + 9.), (b + .1, y), (c, y + 2.), (dur, y - 3.))
    hand = lambda t: (2.6 * math.sin(2.1 * t + .4) + 1.4 * math.sin(4.7 * t), 2.2 * math.sin(1.7 * t + 1.9) + 1.1 * math.sin(5.3 * t + .7))
    ax = Track((0, cx["15-year-old"] + 24.), (a + .3, cx["15-year-old"] + 58.), (c + .3, cx["Utah"] - 66.), (dur, cx["Utah"] - 44.))       # one slow ride along the line
    view = lambda t: Camera((ax(t), y + 16., 0.), mixf(500., 455., t / dur), mixf(15., 9., t / dur), 41.0, 32.0, -2.0)
    D = motes(260, 21)

    def scene(t):
        cam = view(t); h = hand(t); p = (lx(t) + h[0], ly(t) + h[1]); lt = hand_light(p, ss(.06, .20, t))
        fz = depth(cam, (p[0], y, 0)); K = 11.0; dust = dust_at(D, t, cam, lt, P.g, fz, K, .8); P._dust = len(dust) // 6
        sheet = dict(key="B", card="B", M=flat(), curl=(.02, .015, .25, 340.), relief=.26, seed=1.0, paperK=.42)
        return dict(cam=cam, sheets=[sheet], table=TABLE, dust=dust, haze=(HAZE_K, (1.0, .86, .68)), dof=(fz, K), bg=((.0012, .0012, .002), (.0015, .0016, .003), (.002, .002, .003)), light=lt)

    def f(t, sub):
        v = abs(lx(t + .04) - lx(t - .04)) / .08
        return {"hdr": shoot(P, scene, t, sub, cl(v / 900.)), "finish": dict(exposure=1.0, glow=.09, vig=.30, grain=.011)}
    return f


def bars_on_table(P, shot, dur):
    B, A, C = P.card("B"), P.card("A"), P.card("C"); hero = B["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2
    girl, stories = word(shot, "06.04", "girl"), word(shot, "06.04", "stories")
    # C above her page, A to its right, wood between them; the three bars stand in a triangle in the last picture
    MC, MA = lying(345., 262., 4.0, C["size"], -.4), lying(1432., -118., -5.0, A["size"], -.5)
    tb = dict(TABLE, cards=[on_table(flat(), B["size"], 6.), on_table(MC, C["size"]), on_table(MA, A["size"])])
    e = lambda t: ss(.2, dur + .9, t)                                      # one even move back, still going at the last frame
    view = lambda t: Camera((mixf(hx + 40., 700., e(t)), mixf(-hy - 6., 62., e(t)), 0.), math.exp(mixf(math.log(690.), math.log(1720.), e(t))), mixf(6., 1.0, e(t)), mixf(46., 56., e(t)), 30.0, mixf(-2., -.5, e(t)))
    D = motes(220, 33); lamp = np.array([-660., -40., 700.]); aim = np.array([500., -20., 0.]); d = (aim - lamp) / np.linalg.norm(aim - lamp)
    lt = dict(lamp=(*lamp, 1130. ** 2), lampD=(*d, math.cos(math.radians(36.))), keyD=tuple(-d), keyC=tuple(np.array((1.0, .80, .57)) * 1.55),
              fillD=(.62, .30, .72), fillC=(.026, .036, .078), amb=(.003, .003, .005), pool=(450, 300, 1e6, 1.0), poolF=(450, 0, 1200, .4))
    ember = lambda h, k=1.0: (h[0], h[1] * .46 * k, h[2] * .34 * k, h[3] * .25)
    tC, tA = stories + .42, stories + .86

    def scene(t):
        cam = view(t)
        def page(key, card, M, t0, k, **kw):
            c = P.card(card); return dict(key=key, card=card, M=M, hero=c["hero"] or c["name"], heat=ember(heat_of(t - t0, .50, .58, .95, breathe=t), k), curl=(.02, .015, .25, 340.), relief=.22, paperK=.42, **kw)
        sheets = [page("B", "B", flat(), girl - .03, 1.0, seed=1.0), page("C", "C", MC, tC, .9, seed=3.0), page("A", "A", MA, tA, .9, seed=5.0)]
        fz = depth(cam, (hx, -hy, 0)); K = 9.0; dust = dust_at(D, t, cam, lt, P.g, fz, K); P._dust = len(dust) // 6
        return dict(cam=cam, sheets=sheets, table=tb, dust=dust, haze=(HAZE_K, (1.0, .84, .64)), dof=(fz, K), bg=((.0012, .0012, .002), (.0015, .0016, .003), (.002, .002, .003)), light=lt)

    def f(t, sub):
        return {"hdr": shoot(P, scene, t, sub, 0.0), "finish": dict(exposure=1.0, glow=.09, vig=.30, grain=.011)}
    return f


HAZE_K = 1.0e-5
TABLE_D = (1115., 1060.)                                                  # the push: distance at the first and last frame
TABLE_AT = ((424., -140., 0.), (421., -142., 0.))


SHOTS = {"v2-04-08": storm, "v2-04-09": minute_dive, "v2-06-05": read_words, "v2-06-06": bars_on_table, "v2-09-01": date_walk,
         "v2-09-02": page_lights, "v2-09-03": threads_fan, "v2-09-04": ride_out, "v2-09-05": table_end}
_P = {}


def make(shot, g, dur):
    if shot not in SHOTS: raise SystemExit(f"{shot}: not a page shot")
    if id(g) not in _P: _P[id(g)] = Page(g)
    return SHOTS[shot](_P[id(g)], shot, dur)
