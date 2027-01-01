"""romania_table_layers: one render, every lamp by itself, for the home places (romania_table, her_kitchen, suitcase_hall, friend_room).

Each lamp, flame and sky is a light group. A camera is rendered once; every group is denoised by itself and kept as scene-linear light in
<picture>.layers.npz (half floats). A picture is the sum of the groups, each with a gain, so the balance of gold and blue is found at a desk
in a second instead of in another render, a candle can flicker and a telephone can light up with no new render, and all states match to the
pixel. (The way of hospital_bay_layers.py, in this lane's own copy.)

In a camera dict, beside what shoot.py knows: `gains` {group: number or (r, g, b)}; `states` {suffix: {group: gain}}: more pictures, <out>_<suffix>.png.
A picture named final_... is delivered for the editor as final_<cam>_<state>.png with its _graded.png at 1920x1080 (one for each state; `finals` names
the camera's own state, `cam` its name in the shot plan); the layers stay at the size of the render.

Flames, snow, steam and smoke are noted by the stage with `moving(kind, name, ...)`. The render only keeps a matte of each (light group
m_<name>); romania_table_alive.py draws them into the light at any second of the shot.

Outside Blender, with the graphics Python:

    <gfx python> -I romania_table_layers.py <x.layers.npz> <out.png> [exposure] [t=2.5] [lamp=1.3 window=2,2,2.4 ...]
    <gfx python> -I romania_table_layers.py <x.layers.npz> <out.mp4> [exposure] [seconds=12] [fps=24] [lamp=1.3>0.9 ...]
                                            [size=1920x1080] [push=0.04 | drift=-0.03,0,0] [from=0.0 to=1.0] [state=dusk] [car=0.4 car_for=3.4 car_gain=0.5]

develops a kept render with other gains, grades it as shoot.py does and prints its luma; an .mp4 is the shot with everything that moves in
it, and `lamp=1.3>0.9` lets a gain travel from its first to its last frame (`phone=0>1@0.7+0.12`: 0.7 s after the start, within 0.12 s). Blender's AgX is worked out here in numpy from its own table, so
both ways give the same picture.
"""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romania_table_alive as live  # noqa: E402

OCIO = glob.glob("/root/venv-bpy/lib/python3*/site-packages/bpy/*/datafiles/colormanagement/luts/AgX_Base_sRGB.cube")
HALO = ((2.2, 0.040),)      # (sigma in pixels at 1080 lines, share): the lens alone; the glow round lamps and flames is the edit's (edit/halo.py)
GRADE = ("curves=r='0/0.010 0.25/0.232 0.5/0.518 0.78/0.822 1/0.995':g='0/0.014 0.25/0.236 0.5/0.505 0.78/0.795 1/0.980':"
         "b='0/0.032 0.25/0.250 0.5/0.492 0.78/0.755 1/0.945',"
         "eq=saturation=1.16,format=rgb24,vignette=angle=PI/9,noise=alls=10:allf=u")     # shoot.py's print, for the desk


# ---------------------------------------------------------------- developing (numpy only)
_LUT = None


def _table():
    global _LUT
    if _LUT is None:
        rows, n = [], 0
        for ln in open(OCIO[0]):
            if ln.startswith("LUT_3D_SIZE"):
                n = int(ln.split()[1])
            elif ln[:1] in "0123456789-." and ln.strip():
                rows.append(ln)
        a = np.array(" ".join(rows).split(), np.float32).reshape(n, n, n, 3)      # index b, g, r
        _LUT = a
    return _LUT


def agx(lin, exposure=0.0):
    """Scene linear Rec.709 to display sRGB 0..1 as Blender's AgX, Base Contrast."""
    xyz = np.array([[0.4123907993, 0.3575843394, 0.1804807884], [0.2126390059, 0.7151686788, 0.0721923154], [0.0193308187, 0.1191947798, 0.9505321522]])
    egamut = np.array([[0.7053968501, 0.1640413283, 0.0810177487], [0.2801307241, 0.8202066415, -0.1003373656], [-0.1037815116, -0.0729072570, 1.2657465190]])
    m = (np.linalg.inv(egamut) @ xyz).astype(np.float32)
    x = np.maximum(lin.astype(np.float32) * 2.0 ** exposure @ m.T, 1e-10)
    t = np.clip((np.log2(x) + 12.47393) / 25.0, 0, 1)
    L = _table()
    n = L.shape[0]
    q = t * (n - 1)
    i = np.minimum(q.astype(np.int32), n - 2)
    f = q - i
    r, g, b = i[..., 0], i[..., 1], i[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    out = 0.0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + w * L[b + db, g + dg, r + dr]
    y = np.maximum(out, 0.0) ** 2.4
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - 0.055).astype(np.float32)


def blur(a, s):
    """Gaussian blur of (h, w, 3) by FFT, edges reflected."""
    if s <= 0.05:
        return a
    p = int(min(3 * s, min(a.shape[:2]) - 1)) + 1
    b = np.pad(a, ((p, p), (p, p), (0, 0)), mode="reflect").astype(np.float32)
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None, None], np.fft.rfftfreq(b.shape[1])[None, :, None]
    g = np.exp(-2 * (np.pi * s) ** 2 * (fy ** 2 + fx ** 2))
    return np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * g, s=b.shape[:2], axes=(0, 1))[p:-p, p:-p].astype(np.float32)


def mix(layers, gains, meta=None, t=0.0):
    """The light of a picture: every group with its gain, each flame's own light as strong as the flame is at the time t, and what moves."""
    flick = live.breath(meta, t) if meta else {}
    out = 0.0
    for n, a in layers.items():
        if not n.startswith("m_"):                                 # m_: mattes and the depth
            out = out + a.astype(np.float32) * np.asarray(live.gain_of(gains, n), np.float32) * np.float32(flick.get(n, 1.0))
    if meta:
        g = dict(gains)
        for it in meta.get("alive", []):                           # a flame is as bright as the light it gives
            if it["name"] not in g and it.get("light") in g:
                g[it["name"]] = float(np.mean(g[it["light"]]))
        live.add(out, layers, meta, g, t)
    return out


def halo_(lin, s, halo=HALO):
    top = np.minimum(lin, 40.0)
    out = lin
    for r, w in halo:
        q = r * s
        if live.cv2 is not None:                                   # the wide ones on a small copy: the same glow, a hundred times sooner
            k = max(1, int(q / 3.0))
            small = live.cv2.resize(top, None, fx=1 / k, fy=1 / k, interpolation=live.cv2.INTER_AREA) if k > 1 else top
            b = live.cv2.GaussianBlur(small, (0, 0), q / k, borderType=live.cv2.BORDER_REFLECT)
            b = live.cv2.resize(b, (top.shape[1], top.shape[0]), interpolation=live.cv2.INTER_CUBIC) if k > 1 else b
        else:
            b = blur(top, q)
        out = out + w * (b - top)
    return np.maximum(out, 0.0)


def picture(lin, exposure, seed=7, move=None):
    """Scene light to the eight bits of a picture. `move`: a function laid over the picture before it is rounded."""
    s = lin.shape[0] / 1080.0
    d = agx_fast(halo_(lin, s), exposure) if live.cv2 is not None else agx(halo_(lin, s), exposure)
    d = live.cv2.GaussianBlur(d, (0, 0), 0.50 * s) if live.cv2 is not None else blur(d, 0.50 * s)     # a render is sharper than any lens
    d = move(d) if move else d
    h, w, _ = d.shape
    q = np.random.default_rng(seed).random((h, w, 1), np.float32) - 0.5
    return np.clip(np.round(d * 255.0 + q), 0, 255).astype(np.uint8)


_FAST = None


def agx_fast(lin, exposure=0.0):
    """The same as agx(), by numba."""
    global _FAST
    if _FAST is None:
        import numba as nb
        xyz = np.array([[0.4123907993, 0.3575843394, 0.1804807884], [0.2126390059, 0.7151686788, 0.0721923154], [0.0193308187, 0.1191947798, 0.9505321522]])
        egamut = np.array([[0.7053968501, 0.1640413283, 0.0810177487], [0.2801307241, 0.8202066415, -0.1003373656], [-0.1037815116, -0.0729072570, 1.2657465190]])
        m = (np.linalg.inv(egamut) @ xyz).astype(np.float32)
        y = np.maximum(_table(), 0.0) ** 2.4                       # the table in display light; the curve to sRGB is a table too
        x = np.linspace(0, 1, 4097)
        s = np.where(x <= 0.0031308 ** (1 / 2.4), 12.92 * x ** 2.4, 1.055 * np.maximum(x ** 2.4, 1e-12) ** (1 / 2.4) - 0.055).astype(np.float32)
        y = (y ** (1 / 2.4)).astype(np.float32)

        @nb.njit(parallel=True, fastmath=True, cache=False)
        def run(a, k, m, L, s):
            h, w, _ = a.shape
            n = L.shape[0]
            out = np.empty_like(a)
            for j in nb.prange(h):
                for i in range(w):
                    r, g, b = a[j, i, 0] * k, a[j, i, 1] * k, a[j, i, 2] * k
                    q0 = min(max((np.log2(max(m[0, 0] * r + m[0, 1] * g + m[0, 2] * b, 1e-10)) + 12.47393) / 25.0, 0.0), 1.0) * (n - 1)
                    q1 = min(max((np.log2(max(m[1, 0] * r + m[1, 1] * g + m[1, 2] * b, 1e-10)) + 12.47393) / 25.0, 0.0), 1.0) * (n - 1)
                    q2 = min(max((np.log2(max(m[2, 0] * r + m[2, 1] * g + m[2, 2] * b, 1e-10)) + 12.47393) / 25.0, 0.0), 1.0) * (n - 1)
                    i0, i1, i2 = min(int(q0), n - 2), min(int(q1), n - 2), min(int(q2), n - 2)
                    f0, f1, f2 = q0 - i0, q1 - i1, q2 - i2
                    for c in range(3):
                        v = 0.0
                        for d2 in range(2):
                            for d1 in range(2):
                                for d0 in range(2):
                                    v += (f0 if d0 else 1 - f0) * (f1 if d1 else 1 - f1) * (f2 if d2 else 1 - f2) * L[i2 + d2, i1 + d1, i0 + d0, c]
                        p = min(max(v, 0.0), 1.0) * 4096
                        e = min(int(p), 4095)
                        out[j, i, c] = s[e] + (s[e + 1] - s[e]) * (p - e)
            return out
        _FAST = lambda a, ex: run(a.astype(np.float32), np.float32(2.0 ** ex), m, y, s)
    return _FAST(lin, exposure)


def sharp(px):
    """A little of the edge that enlarging took away."""
    a = px.astype(np.float32)
    return np.clip(np.round(a + np.clip(0.75 * (a - live.cv2.GaussianBlur(a, (0, 0), 1.5)), -14, 14)), 0, 255).astype(np.uint8)


def enlarge(layers, meta, size):
    """The kept light at a larger size: enlarged as the eye sees it (in its logarithm), so that no rings appear round small lights."""
    cv2 = live.cv2
    h, w = next(iter(layers.values())).shape[:2]
    if (w, h) == tuple(size):
        return layers, meta
    out = {}
    for n, a in layers.items():
        if n == "m_depth":
            z = cv2.medianBlur(np.minimum(a[..., 0], 400.0).astype(np.float32), 5)
            out[n] = cv2.resize(z, tuple(size), interpolation=cv2.INTER_LINEAR)[..., None]
        elif n.startswith("m_"):
            out[n] = np.maximum(cv2.resize(a, tuple(size), interpolation=cv2.INTER_LINEAR), 0)
        else:
            b = cv2.GaussianBlur(cv2.resize(np.log1p(a * 60.0), tuple(size), interpolation=cv2.INTER_CUBIC), (0, 0), 0.55)
            out[n] = np.expm1(np.maximum(b, 0)) / 60.0
    m = json.loads(json.dumps(meta or {}))
    if "cam" in m:
        m["cam"]["f"] *= size[0] / w
        m["cam"]["res"] = list(size)
    return out, m


def travelled(d, depth, cam, T, zoom=0.0):
    """The picture as the camera would see it after moving by T (metres: right, up, forward) in the room, from the picture and its depth; `zoom` only
    enlarges, which keeps the edge of the frame covered."""
    cv2 = live.cv2
    h, w, _ = d.shape
    X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + 0.5 - w / 2) / (1 + zoom), (np.arange(h, dtype=np.float32) + 0.5 - h / 2) / (1 + zoom))
    if any(T):
        z, f = depth, cam["f"]
        for _ in range(4):
            k = 1 - T[2] / z
            sx, sy = X * k + f * T[0] / z, Y * k - f * T[1] / z
            z = cv2.remap(depth, (sx + w / 2 - 0.5).astype(np.float32), (sy + h / 2 - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k = 1 - T[2] / z
        X, Y = X * k + f * T[0] / z, Y * k - f * T[1] / z
    return cv2.remap(d, (X + w / 2 - 0.5).astype(np.float32), (Y + h / 2 - 0.5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def write(px, path):
    h, w, _ = px.shape
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path], input=px.tobytes(), check=True)


def develop(layers, gains, exposure, path, meta=None, t=0.0):
    write(picture(mix(layers, gains, meta, t), exposure), path)


class Finish:
    """What every clip gets before it is a clip, in the film's order: the glow round its lights (edit/halo.py), the print, the grain that moves (edit/grain.py)."""

    def __init__(s, path, first, grade=None):
        import zlib
        edit = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "edit"))
        if edit not in sys.path:
            sys.path.append(edit)
        import grain
        import halo
        s.glow = halo.halo
        s.vf = grain.moving(grade or GRADE, zlib.crc32(os.path.basename(path).encode()) % 9973, grain.level(s.glow(first)))


def film(layers, gains, exposure, path, meta, seconds, fps=24, grade=None, start=0.0, move=None, crisp=False, extra=None):
    """The shot itself. `gains` may hold (first, last) pairs marked by a dict {"from": g, "to": g}: they travel over the shot; or a function of the
    seconds since its start. `move(q)`: the camera's way at the share q of the shot, a function of the picture. `extra(s)`: more light in the
    picture s seconds after the start, or None."""
    of = lambda n: live.gain_of(gains, n)
    still = [n for n in layers if not n.startswith("m_") and n not in live.breath(meta, 0.0) and not isinstance(of(n), dict) and not callable(of(n))]
    fixed = mix({n: layers[n] for n in still}, gains)
    rest = {n: a for n, a in layers.items() if n not in still}
    h, w, _ = fixed.shape
    N = int(round(seconds * fps))
    p = end = None
    for i in range(N):
        q = i / max(1, N - 1)
        g = {n: (np.asarray(v["from"], float) * (1 - q) + np.asarray(v["to"], float) * q if isinstance(v, dict) else v(i / fps) if callable(v) else v) for n, v in gains.items()}
        lin = fixed + mix(rest, g, meta, start + i / fps)
        more = extra(i / fps) if extra else None
        px = picture(lin if more is None else lin + more, exposure, seed=i, move=move and move(q))
        px = sharp(px) if crisp else px
        if p is None:
            from romania_table_move import ENCODE
            end = Finish(path, px, grade)
            p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", end.vf + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *ENCODE, path], stdin=subprocess.PIPE)
        p.stdin.write(end.glow(px).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    print(f"FILM {path} {N} frames {w}x{h}", flush=True)


def way(layers, meta, push=0.0, drift=(0, 0, 0), first=0.0, last=1.0):
    """The camera's way through a shot: `push` so many per cent nearer to what is in focus (less than nothing: it starts near and pulls back), or a
    `drift` in metres (right, up, forward), what is in focus kept in its place. A shot that is cut in two runs first..last of one way."""
    cam = meta["cam"]
    depth = np.maximum(layers["m_depth"][..., 0].astype(np.float32), 0.05)
    f = cam["focus"]
    edge = 1.15 * 0.62 * 0.5 * max(abs(drift[0]) * cam["f"] / f / (cam["res"][0] / 2), abs(drift[1]) * cam["f"] / f / (cam["res"][1] / 2))

    def at(q):
        s = first + (last - first) * q
        p = push * s if push >= 0 else -push * (1 - s)
        T = [drift[0] * (s - 0.5), drift[1] * (s - 0.5), drift[2] * s + f * p / (1 + p)]

        def go(d):
            e = travelled(d, depth, cam, T, edge)
            if any(drift[:2]):                                     # turn back a little toward the subject
                dx, dy = 0.62 * cam["f"] * T[0] / f, -0.62 * cam["f"] * T[1] / f
                e = live.cv2.warpAffine(e, np.float32([[1, 0, dx], [0, 1, dy]]), (e.shape[1], e.shape[0]), flags=live.cv2.INTER_CUBIC, borderMode=live.cv2.BORDER_REFLECT)
            return e
        return go
    return at


def luma(path, stamp=""):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    y = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    p = np.percentile(y, (10, 50, 90, 99))
    print(f"LUMA {os.path.basename(path)} {stamp}mean {y.mean():.1f} p10 {p[0]:.0f} p50 {p[1]:.0f} p90 {p[2]:.0f} p99 {p[3]:.0f} under12 {100 * float((y < 12).mean()):.0f}%", flush=True)
    return float(y.mean()), p


def graded(path, grade=None):
    g = path.replace(".png", "_graded.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", grade or GRADE, g], check=True)
    return g


def kept(path):
    """(layers, meta) of a kept render."""
    with np.load(path) as z:
        return {n: z[n].astype(np.float32) for n in z.files if n != "meta"}, (json.loads(str(z["meta"])) if "meta" in z.files else None)


# ---------------------------------------------------------------- in Blender
def group(name, *objs):
    import bpy
    vl = bpy.context.view_layer
    if name not in vl.lightgroups:
        vl.lightgroups.add(name=name)
    for o in objs:
        if o is not None:
            o.lightgroup = name


def group_all(rules, rest="room"):
    """Put every lamp and every glowing thing into its group: rules [(name begins with, group)], all else that shines into `rest`."""
    import bpy
    for o in bpy.data.objects:
        if o.type == "LIGHT" or (o.type == "MESH" and any(m and m.use_nodes and any(n.type == "EMISSION" or (n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].is_linked or n.inputs["Emission Strength"].default_value > 0)) for n in m.node_tree.nodes) for m in o.data.materials)):
            group(next((g for p, g in rules if o.name.startswith(p)), rest), o)


MOVING = []


def moving(kind, name, only="", **kw):
    """Note a thing that the desk will draw: flame (at, size, lean, light, seed), steam and smoke (at, wide, high, ...), snow (pane, box, ...).
    `only`: the camera states it belongs to, as in romania_table_kit.only. Upright things get a pane that faces each camera."""
    MOVING.append(dict(kind=kind, name=name, only=only, **kw))


def lens(res):
    """The camera in plain numbers for the desk."""
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    c = bpy.context.scene.camera.evaluated_get(dg)
    m, d = c.matrix_world, c.data
    at, fwd = m.translation, -m.col[2].xyz.normalized()
    o = d.dof.focus_object
    return dict(loc=list(at), right=list(m.col[0].xyz.normalized()), up=list(m.col[1].xyz.normalized()), fwd=list(fwd), res=list(res), f=d.lens / 36.0 * res[0], mm=d.lens,
                fstop=d.dof.aperture_fstop if d.dof.use_dof else 0.0, focus=(o.evaluated_get(dg).matrix_world.translation - at).dot(fwd) if o else d.dof.focus_distance)


def mattes(cam, state):
    """A clear pane that shines white to the eye alone, in a light group of its own, for everything that moves in this view."""
    import bpy
    import romania_table_kit as k
    m = bpy.data.materials.get("matte")
    if m is None:
        m = bpy.data.materials.new("matte")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        e, t, a, o = (nt.nodes.new(q) for q in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
        nt.links.new(e.outputs[0], a.inputs[0])
        nt.links.new(t.outputs[0], a.inputs[1])
        nt.links.new(a.outputs[0], o.inputs["Surface"])
        m.cycles.emission_sampling = "NONE"
    obs, items = [], []
    for it in MOVING:
        if it["only"] and not k.shown(it["only"], state):
            continue
        q = {n: v for n, v in it.items() if n != "only"}
        if "pane" not in q:
            r = np.array([cam["right"][0], cam["right"][1], 0.0])
            r /= np.linalg.norm(r)
            a, w = np.array(q["at"], float), q["wide"] / 2
            lo, hi = np.array((0, 0, q.get("low", 0.0))), np.array((0, 0, q["high"]))
            q["pane"] = [list(map(float, p)) for p in (a - r * w - lo, a + r * w - lo, a + r * w + hi, a - r * w + hi)]
        x, y, z = live.project(cam, q["pane"])
        if z.min() < 0.05 or x.max() < -9 or x.min() > cam["res"][0] + 9 or y.max() < -9 or y.min() > cam["res"][1] + 9:
            continue
        ob = k.mesh("matte_" + q["name"], q["pane"], np.array([[0, 1, 2, 3]]), m, False)
        ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = ob.visible_volume_scatter = False
        group("m_" + q["name"], ob)
        obs.append(ob)
        items.append(q)
    return obs, items


def _array(path, res):
    import bpy
    im = bpy.data.images.load(path)
    try:
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
    finally:
        bpy.data.images.remove(im)
    if (w, h) != tuple(res):
        raise RuntimeError(f"{path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def render_layers(samples, res, tmp, threshold=None):
    """{group: (h, w, 3) scene linear}, each denoised with the shared albedo and normal passes, and m_depth (metres along the camera's axis). The stage's
    own Cycles settings stay."""
    import time

    import bpy
    sc, vl = bpy.context.scene, bpy.context.view_layer
    names = [g.name for g in vl.lightgroups]
    sc.render.engine = "CYCLES"
    vl.cycles.denoising_store_passes = vl.use_pass_z = True
    c = sc.cycles
    c.device, c.samples = "CPU", samples
    c.use_denoising = False
    c.use_adaptive_sampling = bool(threshold)                      # a threshold looks at the sum and can starve the lamp a state needs: not under half the samples
    if threshold:
        c.adaptive_threshold, c.adaptive_min_samples = threshold, max(8, samples // 2)
    c.use_light_tree = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    before = sc.compositing_node_group
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeOutputFile")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "16", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "g_"
        sock = {s.name: s for s in rl.outputs}
        for n in names:
            dn = tree.nodes.new("CompositorNodeDenoise")
            for q, v in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
                if q in dn.inputs:
                    dn.inputs[q].default_value = v
            tree.links.new(sock[f"Combined_{n}"], dn.inputs["Image"])
            tree.links.new(sock["Denoising Albedo"], dn.inputs["Albedo"])
            tree.links.new(sock["Denoising Normal"], dn.inputs["Normal"])
            item = wr.file_output_items.new("RGBA", "lg_" + n)
            tree.links.new(dn.outputs[0], wr.inputs[item.name])
        item = wr.file_output_items.new("RGBA", "lg_m_depth")
        tree.links.new(sock["Depth"], wr.inputs[item.name])
        names = names + ["m_depth"]
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        sc.render.filepath = os.path.join(tmp, "plate.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        L = {}
        for n in names:
            hit = [f for f in files if f"lg_{n}." in os.path.basename(f) or f"lg_{n}0" in os.path.basename(f) or os.path.basename(f).endswith(f"lg_{n}.exr")]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: {hit} of {files}")
            L[n] = np.nan_to_num(np.maximum(_array(hit[0], res), 0.0))
        L["m_depth"] = L["m_depth"][..., :1]
        print(f"LAYERS {len(L)} at {res[0]}x{res[1]}, {samples} samples, {time.time() - t0:.0f} s: " + ", ".join(f"{n} {a.mean():.4f}" for n, a in L.items()), flush=True)
    finally:
        sc.compositing_node_group = before
        bpy.data.node_groups.remove(tree)
    return L


def clean_passes(res, tmp):
    """What the desk needs to let a new light cross the picture: how far everything is, which way it faces and its own colour, seen with a pinhole
    so that nothing is smeared by the lens: {"s_depth", "s_normal", "s_albedo"}. A few seconds."""
    import bpy
    sc, vl = bpy.context.scene, bpy.context.view_layer
    c, cam = sc.cycles, sc.camera.data
    was = (c.samples, c.use_adaptive_sampling, cam.dof.use_dof, sc.compositing_node_group, sc.render.filepath, c.max_bounces)
    vl.use_pass_normal = vl.use_pass_z = vl.cycles.denoising_store_passes = True
    c.samples, c.use_adaptive_sampling, cam.dof.use_dof, c.max_bounces = 6, False, False, 1
    d = os.path.join(tmp, "clean")
    os.makedirs(d, exist_ok=True)
    tree = bpy.data.node_groups.new("clean passes", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeOutputFile")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "32", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = d, "g_"
        sock = {s.name: s for s in rl.outputs}
        for n, q in (("s_depth", "Depth"), ("s_normal", "Normal"), ("s_albedo", "Denoising Albedo")):
            tree.links.new(sock[q], wr.inputs[wr.file_output_items.new("RGBA", "lg_" + n).name])
        sc.compositing_node_group = tree
        sc.render.filepath = os.path.join(d, "plate.png")
        bpy.ops.render.render(write_still=True)
        L = {}
        for n in ("s_depth", "s_normal", "s_albedo"):
            hit = [os.path.join(a, f) for a, _, fs in os.walk(d) for f in fs if f.endswith(".exr") and f"lg_{n}" in f]
            L[n] = np.nan_to_num(_array(hit[0], res))
        L["s_depth"] = L["s_depth"][..., :1]
        print("CLEAN passes " + ", ".join(f"{n} {a.mean():.3f}" for n, a in L.items()), flush=True)
    finally:
        sc.compositing_node_group = was[3]
        bpy.data.node_groups.remove(tree)
        c.samples, c.use_adaptive_sampling, cam.dof.use_dof, _, sc.render.filepath, c.max_bounces = was
    return L


def shapes(box):
    """Every triangle that can throw a shadow inside a box ((x0, x1), (y0, y1), (z0, z1)), as the render sees it (n, 3, 3)."""
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    T = []
    lo, hi = np.array(box).T
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render or not o.visible_shadow or o.name.startswith("matte_"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        if me is not None and len(me.polygons):
            me.calc_loop_triangles()
            v = np.empty(len(me.vertices) * 3, np.float32)
            f = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.vertices.foreach_get("co", v)
            me.loop_triangles.foreach_get("vertices", f)
            M = np.array(e.matrix_world, np.float64)
            w = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
            if (w.max(0) > lo).all() and (w.min(0) < hi).all():
                q = w[f.reshape(-1, 3)]
                T.append(q[((q.max(1) > lo) & (q.min(1) < hi)).all(1)].astype(np.float32))
        e.to_mesh_clear()
    return np.concatenate(T)


# ---------------------------------------------------------------- planes: a picture in depth, each part of it whole (romania_table_move.py)
def pick(plan, name):
    """Which plane of a plan [(name, "begins begins ..."), ...] a thing belongs to, by how its name begins; the plane without words takes the rest."""
    for i, (_, words) in enumerate(plan):
        if words and name.startswith(tuple(words.split())):
            return i
    return next(i for i, (_, words) in enumerate(plan) if not words)


KNOWN = set()                                                      # what the place itself has built (install)


def lies_on(o, obs, of, plan, rest):
    """The plane of a small thing added after the place was built: its own word for it (o["plane"] = "table", or o["on"] = "her_plate"), or else what is
    under it, or the nearest thing of ours round it."""
    import bpy
    from mathutils import Vector
    names = [n for n, _ in plan]
    if o.get("plane") in names:
        return names.index(o["plane"])
    if o.get("on") in of:
        return of[o["on"]]
    w = [o.matrix_world @ Vector(q) for q in o.bound_box]
    low, mid, size = min(q.z for q in w), sum(w, Vector()) / 8, max((a - b).length for a in w for b in w)
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    for d in (Vector((0, 0, -1)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0))):
        at = Vector((mid.x, mid.y, low + 0.004)) if d.z else mid
        for _ in range(12):
            hit, p, _n, _i, h, _m = sc.ray_cast(dg, at, d, distance=0.03 if d.z else 0.5 * size + 0.03)
            if not hit:
                break
            if h.name in KNOWN and h.name in of:
                return of[h.name]
            at = p + d * 0.0004
    return rest


def _round(m, r):
    """How many of the pixels in the square of 2r+1 round each one are set."""
    n = 2 * r + 1
    s = np.pad(np.pad(m, r, mode="edge").astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return s[n:, n:] - s[:-n, n:] - s[n:, :-n] + s[:-n, :-n]


def boxes(cam, Z, shift=0.045):
    """Which part of each plane is ever seen, past what stands before it and on the way of the camera: (x0, y0, x1, y1) or None. Z: depths, far to near, 0 = nothing."""
    h, w = Z[0].shape
    out, cover = [None] * len(Z), np.zeros((h, w), bool)
    for i in reversed(range(len(Z))):
        on = Z[i] > 0
        if not on.any():
            continue
        g = int(math.ceil(float(np.max(live.coc(cam, np.percentile(Z[i][on], (0.5, 99.5))))) * 0.6)) + 6
        see = (_round(on, g) > 0) & ~cover
        if see.any():
            y, x = np.nonzero(see.any(1))[0], np.nonzero(see.any(0))[0]
            out[i] = (max(0, int(x[0]) - 4), max(0, int(y[0]) - 4), min(w, int(x[-1]) + 5), min(h, int(y[-1]) + 5))
        r = g + int(shift * w)
        cover |= _round(on, r) == (2 * r + 1) ** 2
    return out


def _passes(items, res, tmp, clean=()):
    """One render. items {name: pass}; those in `clean` are denoised with the albedo and normal of the same render. {name: (h, w, 3)}"""
    import shutil

    import bpy
    sc = bpy.context.scene
    d = os.path.join(tmp, "p")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    before = sc.compositing_node_group
    tree = bpy.data.node_groups.new("one plane", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeOutputFile")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "32", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = d, "g_"
        sock = {s.name: s for s in rl.outputs}
        for n, q in items.items():
            s = sock[q]
            if n in clean:
                dn = tree.nodes.new("CompositorNodeDenoise")
                for a, v in (("HDR", n != "m_alpha"), ("Prefilter", "Accurate"), ("Quality", "High")):
                    if a in dn.inputs:
                        dn.inputs[a].default_value = v
                tree.links.new(s, dn.inputs["Image"])
                tree.links.new(sock["Denoising Albedo"], dn.inputs["Albedo"])
                tree.links.new(sock["Denoising Normal"], dn.inputs["Normal"])
                s = dn.outputs[0]
            tree.links.new(s, wr.inputs[wr.file_output_items.new("RGBA", "lg_" + n).name])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        sc.render.filepath = os.path.join(d, "plate.png")
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(a, f) for a, _, fs in os.walk(d) for f in fs if f.endswith(".exr")]
        L = {}
        for n in items:
            hit = [f for f in files if f"lg_{n}." in os.path.basename(f) or f"lg_{n}0" in os.path.basename(f)]
            if len(hit) != 1:
                raise RuntimeError(f"pass {n}: {hit} of {files}")
            L[n] = np.nan_to_num(np.maximum(_array(hit[0], res), 0.0))
        return L
    finally:
        sc.compositing_node_group = before
        bpy.data.node_groups.remove(tree)


def render_planes(plan, samples, res, tmp, threshold=None):
    """The camera's picture in planes. Each plane is rendered with the others gone from the camera's eye only: it is whole behind what stands before
    it, has its own soft edge, and the light and the shadows of everything in the room. Only what can be seen of it is rendered. A pinhole look at one
    sample says how far everything is. [dict(name, box, alpha or None, depth, light {group: (h, w, 3)})], far to near."""
    import time

    import bpy
    sc, vl = bpy.context.scene, bpy.context.view_layer
    c, r, d = sc.cycles, sc.render, sc.camera.data
    groups = [g.name for g in vl.lightgroups if not g.name.startswith("m_")]
    r.engine, c.device, c.use_denoising, c.use_light_tree = "CYCLES", "CPU", False, True
    vl.cycles.denoising_store_passes = vl.use_pass_z = True
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    was = (c.samples, c.use_adaptive_sampling, d.dof.use_dof, r.filepath, c.max_bounces, r.film_transparent, r.use_persistent_data)
    obs = [o for o in sc.objects if o.type not in ("EMPTY", "CAMERA") and not o.hide_render and o.visible_camera]
    of = {o.name: pick(plan, o.name) for o in obs}

    rest = next(i for i, (_, words) in enumerate(plan) if not words)
    for o in [o for o in obs if KNOWN and o.name not in KNOWN and of[o.name] == rest]:      # what scenes/detail laid down later: the plane of what it lies on
        of[o.name] = lies_on(o, obs, of, plan, rest)

    def eye(i):
        for o in obs:
            see = i is None or of[o.name] == i
            if o.visible_camera != see:
                o.visible_camera = see
    t0, out = time.time(), []
    try:
        r.use_persistent_data = True
        c.samples, c.use_adaptive_sampling, d.dof.use_dof, c.max_bounces, r.film_transparent = 1, False, False, 1, True
        Z = []
        for i in range(len(plan)):
            eye(i)
            z = _passes({"m_depth": "Depth"}, res, tmp)["m_depth"][..., 0]
            Z.append(np.where(z < 1.0e4, z, 0.0))
        BOX = boxes(lens(res), Z)
        lead = next(i for i, b in enumerate(BOX) if b)             # the farthest plane has nothing behind it
        PATCH = {n: [float(v) for v in q.split(",")] for n, q in (p.split("=") for p in os.environ.get("PATCH", "").split())}
        whole = {n[:-1] for n in PATCH if n.endswith("*")}           # "near*=...": all of the part asked for, also where nothing stands any more (something was taken away)
        PATCH = {n.rstrip("*"): q for n, q in PATCH.items()}
        if PATCH:                                                  # only these parts again, for a picture that is there already: "room=x0,y0,x1,y1 ..." in shares of the wide frame
            BOX = [(0, 0, *res) if b is not None and n in whole else b for (n, _), b in zip(plan, BOX)]
            BOX = [None if b is None or n not in PATCH else (max(b[0], int(PATCH[n][0] * res[0])), max(b[1], int(PATCH[n][1] * res[1])), min(b[2], int(PATCH[n][2] * res[0])), min(b[3], int(PATCH[n][3] * res[1]))) for (n, _), b in zip(plan, BOX)]
        d.dof.use_dof, c.max_bounces = was[2], was[4]
        c.samples, c.use_adaptive_sampling = samples, bool(threshold)
        if threshold:
            c.adaptive_threshold, c.adaptive_min_samples = threshold, max(8, samples // 2)
        t1 = time.time()
        for i, (n, _) in enumerate(plan):
            b = BOX[i]
            if b is None:
                continue
            t = time.time()
            eye(i)
            first = i == lead
            r.film_transparent = not first
            r.use_border = r.use_crop_to_border = True
            r.border_min_x, r.border_max_x = (b[0] + 0.01) / res[0], (b[2] + 0.01) / res[0]
            r.border_min_y, r.border_max_y = (res[1] - b[3] + 0.01) / res[1], (res[1] - b[1] + 0.01) / res[1]
            q = {g: f"Combined_{g}" for g in groups}
            if not first:
                q["m_alpha"] = "Alpha"
            L = _passes(q, (b[2] - b[0], b[3] - b[1]), tmp, tuple(q))
            a = None if first else np.clip(L.pop("m_alpha")[..., 0], 0, 1)
            out.append(dict(name=n, box=b, alpha=a, depth=Z[i][b[1]:b[3], b[0]:b[2]], light=L))
            print(f"PLANE {n} {b[2] - b[0]}x{b[3] - b[1]} at {b[0]},{b[1]}: {sum(v == i for v in of.values())} things, {time.time() - t:.0f} s", flush=True)
        share = sum((p["box"][2] - p["box"][0]) * (p["box"][3] - p["box"][1]) for p in out) / (res[0] * res[1])
        print(f"PLANES {len(out)} at {res[0]}x{res[1]}, {samples} samples: {share:.2f} pictures, looks {t1 - t0:.0f} s, light {time.time() - t1:.0f} s", flush=True)
    finally:
        eye(None)
        r.use_border = r.use_crop_to_border = False
        c.samples, c.use_adaptive_sampling, d.dof.use_dof, r.filepath, c.max_bounces, r.film_transparent, r.use_persistent_data = was
    return out


def keep_sweep(c, path, res, tmp, meta):
    """What a passing light needs (her_kitchen_sweep.py), beside the picture; the picture goes on without it if that fails."""
    import traceback
    try:
        np.savez_compressed(path.replace(".png", ".sweep.npz"), shapes=shapes(c["sweep"]), meta=np.array(json.dumps(dict(meta, window=c.get("sweep_window")))), **clean_passes(res, tmp))
    except Exception:
        print("BROKEN sweep: the picture goes on without it", flush=True)
        traceback.print_exc(file=sys.stdout)


def laid_in(kept_, P, edge=14):
    """Freshly rendered parts laid into the planes of a finished picture, with a soft edge; everything else stays as it was."""
    Z = np.load(kept_)
    old = json.loads(str(Z["meta"]))["planes"]
    R = []
    for j, p in enumerate(old):
        R.append(dict(name=p["name"], box=p["box"], alpha=Z[f"p{j}_m_alpha"].astype(np.float32) if f"p{j}_m_alpha" in Z.files else None, depth=Z[f"p{j}_m_depth"], light={n: Z[f"p{j}_{n}"].astype(np.float32) for n in p["groups"]}))
    for n in {n for p in P for n in p["light"] if n.endswith("_2")}:       # a lamp that has become a pair since: the old parts give half to each
        for r in R:
            if n not in r["light"] and n[:-2] in r["light"]:
                r["light"][n[:-2]] = 0.5 * r["light"][n[:-2]]
                r["light"][n] = r["light"][n[:-2]].copy()
    for p in P:
        r = next(q for q in R if q["name"] == p["name"])
        b, o = p["box"], r["box"]
        x0, y0, x1, y1 = max(b[0], o[0]), max(b[1], o[1]), min(b[2], o[2]), min(b[3], o[3])
        there, here = np.s_[y0 - o[1]:y1 - o[1], x0 - o[0]:x1 - o[0]], np.s_[y0 - b[1]:y1 - b[1], x0 - b[0]:x1 - b[0]]
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        far = np.full(Y.shape, 1.0e3, np.float32)                  # no soft edge where the part ends with its plane
        for d, inner in ((X - x0, x0 > o[0]), (x1 - 1 - X, x1 < o[2]), (Y - y0, y0 > o[1]), (y1 - 1 - Y, y1 < o[3])):
            far = np.minimum(far, d) if inner else far
        w = np.clip(far / edge, 0, 1)
        for n, a in p["light"].items():
            was = r["light"].setdefault(n, np.zeros((o[3] - o[1], o[2] - o[0], 3), np.float32))
            was[there] = was[there] * (1 - w[..., None]) + a[here][..., :3] * w[..., None]
        if r["alpha"] is not None and p["alpha"] is not None:
            r["alpha"][there] = r["alpha"][there] * (1 - w) + p["alpha"][here] * w
        r["depth"][there] = np.where(w > 0.5, p["depth"][here], r["depth"][there])
        print(f"LAID IN {p['name']} {x1 - x0}x{y1 - y0}", flush=True)
    return R


def in_planes(c, path, samples, res, tmp, exposure, threshold=None):
    """A camera with `planes`: rendered a little wider than the picture (`over`), so that there is something at its edges when the camera goes by."""
    import bpy
    d = bpy.context.scene.camera.data
    over = c.get("over", 1.10)
    wide = tuple(int(round(q * over / 8)) * 8 for q in res)
    was = d.lens, d.dof.aperture_fstop
    try:
        d.lens, d.dof.aperture_fstop = was[0] * res[0] / wide[0], was[1] * res[0] / wide[0]
        bpy.context.view_layer.update()
        cam = lens(wide)
        panes, items = mattes(cam, c.get("state", ""))
        for o in panes:
            bpy.data.objects.remove(o)
        plan = c["planes"]
        for it in items:
            it["size"] = it.get("size", 1.0) * c.get("big", {}).get(it["name"], 1.0)      # a taller flame for a picture that is about it
            it["plane"] = plan[pick(plan, it["name"])][0]
        P = render_planes(plan, samples, wide, tmp, threshold)
        if c.get("sweep"):
            keep_sweep(c, path, wide, tmp, dict(cam=cam, over=wide[0] / res[0]))
    finally:
        d.lens, d.dof.aperture_fstop = was
    meta = dict(cam=cam, over=wide[0] / res[0], alive=items, gains=c.get("gains", {}), states=c.get("states", {}), exposure=exposure, planes=[dict(name=p["name"], box=p["box"], groups=list(p["light"])) for p in P])
    A = {}
    if os.environ.get("PATCH"):
        P = laid_in(path.replace(".png", ".planes.npz"), P)
        meta["planes"] = [dict(name=p["name"], box=p["box"], groups=list(p["light"])) for p in P]
    for j, p in enumerate(P):
        A.update({f"p{j}_{n}": np.minimum(a, 6.0e4).astype(np.float16) for n, a in p["light"].items()})
        A[f"p{j}_m_depth"] = p["depth"].astype(np.float32)
        if p["alpha"] is not None:
            A[f"p{j}_m_alpha"] = p["alpha"].astype(np.float16)
    kept_ = path.replace(".png", ".planes.npz")
    np.savez_compressed(kept_, meta=np.array(json.dumps(meta)), **A)
    return kept_


def from_planes(c, name, kept_, path, res, t=1.0):
    """Every state of the camera as a picture with its depth, and a second one without the things that stand nearest (`back`), for a camera that goes by."""
    final = os.path.basename(path).startswith("final_")
    for s in [c.get("finals") or c.get("state", "day").split()[0], *c.get("states", {})]:
        other = s in c.get("states", {})
        p = os.path.join(os.path.dirname(path), f"final_{c.get('cam', name)}_{s}.png") if final else path.replace(".png", f"_{s}.png") if other else path
        for tail, more in (("", []),) + ((("_back", ["but=" + ",".join(c["back"].split())]),) if c.get("back") else ()):
            o = p.replace(".png", tail + ".png")
            subprocess.run([os.environ.get("GFXPY", "/root/venv-gfx/bin/python"), "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "romania_table_move.py"), kept_, o, "size=1920x1080" if final else f"size={res[0]}x{res[1]}",
                            f"t={t}", "depth=" + o.replace(".png", ".layers.npz")] + more + ([f"state={s}"] if other else []), check=True)


def install(cameras, grade=None, exposure=0.0):
    """Make this the way setkit renders. If a layer goes wrong the plain render is made instead: a picture is never lost."""
    import shutil
    import tempfile
    import traceback

    import bpy
    import setkit as sk
    plain = sk.render
    KNOWN.clear()
    KNOWN.update(o.name for o in bpy.data.objects)

    def render(path, samples=24, res=(960, 540), exposure=exposure, **kw):
        sc = bpy.context.scene
        if getattr(sys.modules.get("__main__"), "TODO", None) is not None:       # the editor's depth tool only wants the view, not the light
            return plain(path, samples, res, exposure=exposure, **kw)
        name = sc.camera.get("stage_camera") or next(iter(cameras))
        c = cameras[name]
        w = sc.world
        if w is None or not w.get("own"):
            w = bpy.data.worlds.get("no sky") or bpy.data.worlds.new("no sky")
            w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
            sc.world = w
        tmp = tempfile.mkdtemp(prefix="home_layers_", dir=os.environ.get("LAYERS_TMP", "/tmp/claude-0/s/649034347245/scratchpad/home_places"))
        panes = []
        flames = [o for o in bpy.data.objects if o.name.endswith("_flame")]
        for o in flames:
            o.visible_camera = o.visible_transmission = False
        try:
            if c.get("also") and os.environ.get("ALSO"):           # a shot of its own kind, made by its own file instead of the still
                import importlib
                importlib.import_module(c["also"]).shoot(c, path, samples, res, tmp, kw.get("noise_threshold"))
                return
            if c.get("planes") and not os.environ.get("FLAT"):     # FLAT: a small quick look, without the planes
                return from_planes(c, name, in_planes(c, path, samples, res, tmp, exposure, kw.get("noise_threshold")), path, res, c.get("t", 1.0))
            cam = lens(res)
            panes, items = mattes(cam, c.get("state", ""))
            base = c.get("gains", {})
            meta = dict(cam=cam, alive=items, gains=base, states=c.get("states", {}), exposure=exposure)
            L = render_layers(samples, res, tmp, kw.get("noise_threshold"))
            if c.get("sweep"):                                     # a passing light is drawn at the desk (her_kitchen_sweep.py)
                keep_sweep(c, path, res, tmp, meta)
            np.savez_compressed(path.replace(".png", ".layers.npz"), meta=np.array(json.dumps(meta)), **{n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in L.items()})
            if os.path.basename(path).startswith("final_"):        # for the editor: every state by its own name, at the film's size
                kept_ = path.replace(".png", ".layers.npz")
                for s in [c.get("finals") or c.get("state", "day").split()[0], *c.get("states", {})]:
                    p = os.path.join(os.path.dirname(path), f"final_{c.get('cam', name)}_{s}.png")
                    subprocess.run([os.environ.get("GFXPY", "/root/venv-gfx/bin/python"), "-I", os.path.abspath(__file__), kept_, p, str(exposure), "size=1920x1080", f"t={c.get('t', 1.0)}"]
                                   + ([f"state={s}"] if s in c.get("states", {}) else []), check=True)
                return
            develop(L, base, exposure, path, meta, c.get("t", 1.0))
            for s, more in c.get("states", {}).items():
                p = path.replace(".png", f"_{s}.png")
                develop(L, {**base, **more}, exposure, p, meta, c.get("t", 1.0))
                luma(graded(p, grade))
        except Exception:
            print("BROKEN layers: the plain render follows", flush=True)
            traceback.print_exc(file=sys.stdout)
            for o in flames:
                o.visible_camera = o.visible_transmission = True
            for o in panes:
                o.hide_render = True
            plain(path, samples, res, exposure=exposure, **kw)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            for o in panes:
                bpy.data.objects.remove(o)
        g = graded(path, grade)
        luma(g)
    sk.render = render


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    Z, meta = kept(src)
    arg = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    ex = next((float(a) for a in sys.argv[3:] if "=" not in a), (meta or {}).get("exposure", 0.0))
    num = lambda s: [float(q) for q in s.split(",")] if "," in s else float(s)
    gn = dict((meta or {}).get("gains", {}))
    gn.update((meta or {}).get("states", {}).get(arg.pop("state", ""), {}))
    secs, fps, t = float(arg.pop("seconds", 4)), int(arg.pop("fps", 24)), float(arg.pop("t", 1.0))
    size = tuple(int(q) for q in arg.pop("size", "0x0").split("x"))
    big = size[0] > next(iter(Z.values())).shape[1]
    if size[0]:
        Z, meta = enlarge(Z, meta, size)
    car = None
    if "car" in arg:                                               # a car goes by: it comes so many seconds after the start
        import her_kitchen_sweep as sweep
        at, lasts, much = float(arg.pop("car")), float(arg.pop("car_for", 3.4)), float(arg.pop("car_gain", 0.5))
        S = sweep.Sweep(src.replace(".layers.npz", ".sweep.npz"), size if size[0] else None)

        def car(s):
            a = S.at((s - at) / lasts)
            return None if a is None else a * np.float32(much)
    push, drift, a0, a1 = float(arg.pop("push", 0)), [float(q) for q in arg.pop("drift", "0,0,0").split(",")], float(arg.pop("from", 0)), float(arg.pop("to", 1))

    def timed(v):
        """lamp=2, lamp=1,0.9,0.8, lamp=1>0.4 (over the whole shot), lamp=0>1@0.7+0.12 (from 0.7 s on, within 0.12 s)."""
        if ">" not in v:
            return num(v)
        v, _, when = v.partition("@")
        p, q = (np.asarray(num(s), float) for s in v.split(">"))
        if not when:
            return {"from": p, "to": q}
        s0, _, d = when.partition("+")
        return lambda s: p + (q - p) * live.smooth((s - float(s0)) / max(1e-3, float(d or 0.1)))
    gn.update({n: timed(v) for n, v in arg.items()})
    print("groups:", ", ".join(f"{n} {a.mean():.4f}" for n, a in Z.items()))
    if dst.endswith(".mp4"):
        move = way(Z, meta, push, drift, a0, a1) if push or any(drift) else None
        film(Z, gn, ex, dst, meta or {}, secs, fps, start=t, move=move, crisp=big, extra=car)
    else:
        lin = mix(Z, gn, meta, t)
        more = car(t) if car else None                             # in a still: t seconds after the start
        px = picture(lin if more is None else lin + more, ex)
        write(sharp(px) if big else px, dst)
        luma(graded(dst))
