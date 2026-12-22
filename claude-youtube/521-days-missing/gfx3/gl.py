"""The graphics engine of "521 Days Missing": OpenGL 4.5 off screen, light in linear HDR, many moments added into each frame.

Every shot is a pure function of time. A frame is the mean of SUB moments spread over a half-frame shutter, each with its
own sub-pixel shift, so motion blur and smooth edges come from the same samples. Then bloom, a print curve and grain.
"""
import math
from pathlib import Path
import cv2
import moderngl
import numpy as np

HERE = Path(__file__).resolve().parent
FPS = 24
SIGNAL = np.array([1.0, 0.30, 0.03], np.float32)         # the film's reserved orange, linear
QUAD = "#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}"


def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ss(a, b, x): u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)
def mixf(a, b, u): return a + (b - a) * u
def io(u, p=3.0): u = cl(u); return .5 * (2 * u) ** p if u < .5 else 1 - .5 * (2 - 2 * u) ** p
def out(u, p=3.0): return 1 - (1 - cl(u)) ** p
def halton(i, b):
    f, r = 1.0, 0.0
    while i > 0: f /= b; r += f * (i % b); i //= b
    return r


class Track:
    """A smooth path through timed keys (monotone cubic per channel: no overshoot, speed carried through each key)."""
    def __init__(s, *keys):
        s.t = np.array([k[0] for k in keys], float); s.v = np.array([np.atleast_1d(k[1]) for k in keys], float)
        d = np.diff(s.v, axis=0) / np.diff(s.t)[:, None]; m = np.zeros_like(s.v)
        if len(d) > 1:
            a, b = d[:-1], d[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
        m[0], m[-1] = d[0], d[-1]; s.m = m

    def __call__(s, t):
        i = int(np.clip(np.searchsorted(s.t, t) - 1, 0, len(s.t) - 2)); h = s.t[i + 1] - s.t[i]; u = cl((t - s.t[i]) / h)
        r = ((1 + 2 * u) * (1 - u) ** 2 * s.v[i] + u * (1 - u) ** 2 * h * s.m[i] + u * u * (3 - 2 * u) * s.v[i + 1]
             + u * u * (u - 1) * h * s.m[i + 1])
        return r if len(r) > 1 else float(r[0])


class Camera:
    """Orbit camera: looks at `at` (x east, y north, z up) from `dist`, heading (0 = looking north) and pitch down."""
    def __init__(s, at, dist, head, pitch, fov, roll=0.0, near=None, far=None):
        a, b, r = math.radians(head), math.radians(pitch), math.radians(roll)
        s.f = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b)])
        rt = np.array([math.cos(a), -math.sin(a), 0.0]); up = np.cross(rt, s.f)
        s.r, s.u = rt * math.cos(r) + up * math.sin(r), up * math.cos(r) - rt * math.sin(r)
        s.at = np.asarray(at, float); s.eye = s.at - s.f * dist; s.dist = dist
        s.lens = 1 / math.tan(math.radians(fov) / 2); s.near, s.far = near or dist * .02, far or dist * 40

    def mat(s, aspect, jit=(0.0, 0.0)):
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s.r, s.u, -s.f; V[:3, 3] = -V[:3, :3] @ s.eye
        n, f = s.near, s.far
        P = np.array([[s.lens / aspect, 0, -jit[0], 0], [0, s.lens, -jit[1], 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])
        return P @ V

    def ndc(s, p, aspect):
        q = s.mat(aspect) @ np.append(np.asarray(p, float), 1); return q[:2] / q[3], q[3]


class GL:
    def __init__(s, w, h):
        s.c = moderngl.create_standalone_context(backend="egl"); s.w, s.h = w, h
        s.acc = s.target(w, h); s.one = s.target(w, h, depth=True)
        s.add = s.prog(QUAD, "#version 450\nin vec2 uv;out vec4 o;uniform sampler2D a;uniform float k;void main(){o=texture(a,uv)*k;}")
        s.vq = s.c.vertex_array(s.add, [])

    def target(s, w, h, depth=False, f="f2"):
        t = s.c.texture((w, h), 4, dtype=f); t.repeat_x = t.repeat_y = False
        return s.c.framebuffer([t], s.c.depth_renderbuffer((w, h)) if depth else None)

    def prog(s, v, f): return s.c.program(vertex_shader=v, fragment_shader=f)

    def quad(s, p): return s.c.vertex_array(p, [])

    def tex(s, a, dtype="f1", mip=True, repeat=False, aniso=8.0):
        a = np.ascontiguousarray(a if a.ndim == 3 else a[..., None]); s.c.pack_alignment = 1
        t = s.c.texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), alignment=1, dtype=dtype)
        t.repeat_x = t.repeat_y = repeat
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = aniso
        else: t.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return t

    def frame(s, draw, t, sub=6, shutter=.5):
        """draw(fbo, t, jitter) fills one moment; returns the mean picture as float32 HxWx3, top row first."""
        s.acc.use(); s.acc.clear()
        for i in range(sub):
            j = ((halton(i + 1, 2) - .5) * 2 / s.w, (halton(i + 1, 3) - .5) * 2 / s.h)
            s.one.use(); draw(s.one, t + ((i + .5) / sub - .5) * shutter / FPS, j)
            s.acc.use(); s.c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); s.c.enable(moderngl.BLEND); s.c.blend_func = moderngl.ONE, moderngl.ONE
            s.one.color_attachments[0].use(0); s.add["a"] = 0; s.add["k"] = 1 / sub; s.vq.render(moderngl.TRIANGLES, 3)
            s.c.disable(moderngl.BLEND)
        a = np.frombuffer(s.acc.read(components=4, dtype="f4"), np.float32).reshape(s.h, s.w, 4)[::-1, :, :3]
        return a.copy()


def bloom(a, amount=.10, radii=(4, 14, 44), knee=.9):
    h, w = a.shape[:2]; k = h / 1080
    s = cv2.resize(np.maximum(a - knee, 0) + .12 * a, (w // 2, h // 2), interpolation=cv2.INTER_AREA); b = 0
    for i, r in enumerate(radii):
        q = 2 ** i; z = cv2.resize(s, (w // 2 // q, h // 2 // q), interpolation=cv2.INTER_AREA)
        b = b + cv2.resize(cv2.GaussianBlur(z, (0, 0), max(.8, r * k / 2 / q)), (w, h), interpolation=cv2.INTER_LINEAR) / len(radii)
    return a + amount * 6 * b


def finish(a, frame, exposure=1.0, grain=.010, vig=.20, glow=.10):
    """HDR light to a printed 8-bit frame: bloom, a soft shoulder that keeps hue, warm highlights and blue shade, grain."""
    a = bloom(np.maximum(a, 0) * exposure, glow); h, w = a.shape[:2]
    L = a @ np.array([.2126, .7152, .0722], np.float32) + 1e-6
    T = L * (1 + L / 9.0) / (1 + L * .82); r = a * (T / L)[..., None]
    pk = r.max(-1, keepdims=True); r = np.where(pk > 1, 1 - (1 - np.minimum(r / pk, 1)) * np.exp(-(pk - 1) * .55), r)
    r = np.clip(r, 0, 1) ** (1 / 2.2)
    x = r * r * (3 - 2 * r); r = r + .22 * (x - r)
    l = r @ np.array([.299, .587, .114], np.float32)
    r += (l[..., None] - .5) * np.array([.022, .0, -.026], np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = ((xx / w - .5) ** 2 * 1.1 + (yy / h - .5) ** 2) * 2
    r *= (1 - vig * d ** 1.2)[..., None]
    g = np.random.default_rng(frame * 7919 + 3).standard_normal((h, w)).astype(np.float32)
    r += (g * grain * (1 - .5 * l))[..., None]
    return (np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)
