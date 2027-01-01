"""Her side window, close: breath on the glass, the mirror image of one lit house window in it, and drops that gather, let go and
run. The car and what lies behind the glass are rendered once; the glass itself (breath, gold, drops, tracks) is worked out for
every picture on the glass's own surface, so that it stays on the glass while the camera moves along it.

  0  light <bpy python> -I scenes/stages/drive_night_pane.py -- plan <dir>                       where glass is seen: glass.npz, mask.png
  1  heavy <bpy python> -I scenes/stages/drive_night_pane.py -- shoot <dir> [--spp 20] [--body 1600x900] [--inner 1280x720]
  2  heavy <graphics python> scenes/stages/drive_night_pane.py mix <dir> <out.mp4> [--seconds 8] [--still 2.2 out.png] [--sheet out.png]

1 keeps in <dir>: body.npz (the door round the glass, all breath on the pane: what the street does to it), inner.npz (what a small
eye just inside the pane sees) with inner.depth.npz, glass.npz (the pane's surface and where it shows) and mix.json.
The way drops gather, slip and leave a clean track follows two studies in gokayfem/glsl-studies (wear/lib/09, liquids/lib/05); the
code is our own.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, p)
import numpy as np  # noqa: E402

FPS, W, H = 24, 1920, 1080
BREATH = 1.9                                                # how much of the street's light the breath gives back: it has to be seen as breath, not as dark glass
MID = np.array((-1.268, -4.635, 1.268))                     # the gold's middle on the glass
FOCAL, SENSOR = 78.0, 36.0
AWAY = np.array((-1.10, -0.42, 0.09))                       # from there to the camera, half way through the shot
AIM = np.array((0.0, -0.070, -0.018))                       # the gold stands left of the middle; the foot of the glass and the bar towards the rear are seen
GOLD = np.array((1.0, 0.535, 0.165), np.float32)
WIDE = 1.16                                                 # the body's picture is that much wider than the shot, for the camera's way
TY, TZ, MM = (-5.06, -4.30), (1.06, 1.45), 0.0002           # the glass as a sheet: along the car, up, metres a texel
BIG = 0.001                                                 # the grid on which it is found out where glass is seen


def camera_at(s):
    """s 0..1 through the shot: a slow push along the glass, turning about the gold by three degrees. Returns eye and aim."""
    k = s - 0.5
    a = math.radians(3.4) * k
    d = AWAY * (1 - 0.10 * k)
    d = np.array((d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), d[2] - 0.010 * k))
    slide = np.array((0.0, -0.026 * k, 0.004 * k))
    return MID + AIM + slide + d, MID + AIM + slide


def frame_of(eye, aim):
    f = (aim - eye) / np.linalg.norm(aim - eye)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    return r, np.cross(r, f), f


INNER_AT = MID + (0.035, 0.0, 0.0)                          # the small eye inside: where it stands, where it looks
INNER_TO = INNER_AT + (1.0, 0.30, -0.06)
INNER_LENS = 17.0


# ---------------------------------------------------------------- 0, 1
def seen_glass(her, out):
    """Rays from outside straight on to the side of the car: where do they meet glass before anything else?"""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def tree(obs):
        V, F = [], []
        for o in obs:
            if o.type != "MESH":
                continue
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            me.calc_loop_triangles()
            n = len(V)
            V += [tuple(o.matrix_world @ v.co) for v in me.vertices]
            F += [tuple(n + i for i in t.vertices) for t in me.loop_triangles]
            e.to_mesh_clear()
        return BVHTree.FromPolygons(V, F), np.array(V)
    glass, V = tree(her.glass)
    rest, _ = tree([o for o in her.parts if o not in her.glass])
    ys, zs = np.arange(TY[0], TY[1], BIG) + BIG / 2, np.arange(TZ[0], TZ[1], BIG) + BIG / 2
    X, m = np.full((len(zs), len(ys)), np.nan, np.float32), np.zeros((len(zs), len(ys)), np.float32)
    d = Vector((1, 0, 0))
    for j, z in enumerate(zs):
        for i, y in enumerate(ys):
            o = Vector((-1.60, y, z))
            g = glass.ray_cast(o, d, 0.6)
            if g[0] is None:
                continue
            X[j, i] = g[0].x
            r = rest.ray_cast(o, d, 0.6)
            m[j, i] = r[0] is None or r[3] > g[3] - 0.0002
    np.savez(os.path.join(out, "glass.npz"), X=X, m=m)
    print("GLASS seen", m.mean().round(3), "x", np.nanmin(X).round(3), np.nanmax(X).round(3), flush=True)
    for z in np.arange(1.08, 1.45, 0.04):
        q = np.nonzero(m[int((z - TZ[0]) / BIG)])[0]
        print(f"  z {z:.2f}: " + (f"y {ys[q[0]]:.3f} .. {ys[q[-1]]:.3f}, {len(q)} of {q[-1] - q[0] + 1}" if len(q) else "-"), flush=True)


def plan(a):
    import bpy  # noqa: F401
    import setkit as sk
    import drive_night_car as cars
    import drive_night_mats as mt
    import drive_night_street as st
    os.makedirs(a[0], exist_ok=True)
    sk.reset()
    her = cars.car("her", cars.HERS, mt.car_mats("her", "#88A7C0", 0.50, 1.30))
    cars.place(her, -0.60, -3.90, 90.0, st.ground)
    seen_glass(her, a[0])


def shoot(a):
    import bpy
    import setkit as sk
    import drive_night as dn
    import drive_night_depth as dp
    import drive_night_light as lt
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    out = os.path.abspath(a[0])
    os.makedirs(out, exist_ok=True)
    os.environ["LAYERS_DIR"] = out
    rb, ri = (tuple(int(v) for v in o(k, d).split("x")) for k, d in (("--body", "1600x900"), ("--inner", "1280x720")))
    spp = int(o("--spp", 20))
    sk.reset()
    dn.build()
    import detail
    detail.dress("drive_night", "glass_gold_mist")
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    seen_glass(dn.SET["her"], out)

    def see(eye, aim, lens, wide, focus, fstop, res):
        cam = sk.camera(tuple(eye), tuple(aim), lens=lens)
        cam["stage_camera"] = "glass_gold_mist"
        n, k = dn.prepare(res)
        cam.data.shift_y, cam.data.clip_start, cam.data.sensor_width = 0.0, 0.01, SENSOR * wide
        cam.data.dof.use_dof = focus is not None
        if focus:
            cam.data.dof.focus_object, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = None, focus, fstop
        for q in bpy.data.objects:
            if "pane" in q:
                q.hide_render = True                                                       # the gold is laid in afterwards
        bpy.context.view_layer.update()
        return dict(dn.GAINS, **dn.STATE_GAINS.get(k, {}), **dn.TRIM.get(n, {}))

    eye, aim = camera_at(0.5)
    os.environ["MIST"] = "5.0"
    mix = see(eye, aim, FOCAL, WIDE, float(np.linalg.norm(AWAY)), 8.0, rb)
    json.dump({k: float(v) for k, v in mix.items()}, open(os.path.join(out, "mix.json"), "w"))
    lt.settings(spp, rb, 0.03, 7)
    lt.layers(rb, keep="body")
    del os.environ["MIST"]
    see(INNER_AT, INNER_TO, INNER_LENS, 1.0, None, 8.0, ri)
    lt.settings(max(12, spp * 3 // 4), ri, 0.04, 7)
    lt.layers(ri, keep="inner")
    dp.save(out, "inner", "drive_night", ri, solid=("side glass", "rear glass", "windscreen", "pane"))
    print("PANE shot", flush=True)


# ---------------------------------------------------------------- 2
# a drop: where it gathers (along the car from the gold's middle, up from it), when it lets go, its size, then (seconds after, metres fallen);
# where the way is flat it stands, and there it takes in the neighbour that hangs in its path
DROPS = (
    (0.043, 0.086, 0.60, 0.0047, ((0.16, 0.003), (0.40, 0.024), (0.62, 0.047), (0.74, 0.0505), (1.02, 0.0520), (1.22, 0.068), (1.55, 0.112), (1.90, 0.150), (2.25, 0.197), (2.55, 0.250))),
    (-0.050, 0.098, 3.55, 0.0041, ((0.20, 0.003), (0.55, 0.026), (0.85, 0.043), (1.00, 0.0460), (1.40, 0.0475), (1.70, 0.066), (2.10, 0.112), (2.55, 0.150), (3.00, 0.210), (3.30, 0.262))),
    (-0.150, 0.066, 5.10, 0.0043, ((0.22, 0.003), (0.60, 0.026), (0.95, 0.050), (1.10, 0.0530), (1.45, 0.0545), (1.80, 0.080), (2.30, 0.150), (2.70, 0.225))),
    (0.012, 0.036, 6.30, 0.0034, ((0.30, 0.003), (0.70, 0.022), (1.00, 0.040), (1.20, 0.0425), (1.50, 0.0440), (1.90, 0.080))),
)
TRAIL = 0.135                                               # metres behind the drop after which its film is gone


def smooth(a, b, x):
    k = np.clip((x - a) / (b - a), 0.0, 1.0)
    return k * k * (3 - 2 * k)


def fallen(u, stops):
    """Metres fallen u seconds after it let go, a smooth way through the stops that never turns back."""
    T, Z = np.array([0.0] + [q[0] for q in stops]), np.array([0.0] + [q[1] for q in stops])
    h, d = np.diff(T), np.diff(Z) / np.diff(T)
    if u >= T[-1]:
        return float(Z[-1] + (u - T[-1]) * d[-1])
    m = np.concatenate([[0.0], [0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d[:-1], d[1:])], [d[-1]]])
    u = max(u, 0.0)
    i = int(np.searchsorted(T, u, side="right")) - 1
    k = (u - T[i]) / h[i]
    return float((1 + 2 * k) * (1 - k) ** 2 * Z[i] + k * (1 - k) ** 2 * h[i] * m[i] + k * k * (3 - 2 * k) * Z[i + 1] + k * k * (k - 1) * h[i] * m[i + 1])


def stand(stops):
    """Where it stands: seconds after it let go, metres fallen."""
    i = min(range(1, len(stops)), key=lambda i: (stops[i][1] - stops[i - 1][1]) / (stops[i][0] - stops[i - 1][0]))
    return stops[i][0], stops[i][1]


class Sheet:
    """Everything that lies on the glass, drawn on the glass: how thick the breath is, and the slope of the water."""

    def __init__(self, seed=5):
        import cv2
        self.cv = cv2
        self.w, self.h = int(round((TY[1] - TY[0]) / MM)), int(round((TZ[1] - TZ[0]) / MM))
        rs = np.random.RandomState(seed)
        n = lambda cells, amp=1.0: amp * (cv2.resize(rs.rand(max(int(self.h * MM / cells), 2) + 2, max(int(self.w * MM / cells), 2) + 2).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_CUBIC) - 0.5)
        z = np.linspace(TZ[0], TZ[1], self.h, dtype=np.float32)[:, None]
        low = smooth(1.34, 1.12, z)
        lumps = n(0.12, 0.42) + n(0.045, 0.26) + n(0.016, 0.16)
        fine = n(0.0010, 0.34) + n(0.0005, 0.30)
        self.breath = np.clip(0.70 + 0.20 * low + lumps * 0.72, 0.24, 0.97) * (1.0 + fine * 0.36)
        # beads that stand: many small, few large, more of them low on the glass; each has drunk the breath round it
        self.sy, self.sz, self.bead = (np.zeros((self.h, self.w), np.float32) for _ in range(3))
        P = []
        for count, r0, r1 in ((60, 0.0016, 0.0025), (900, 0.0008, 0.0015), (6500, 0.0004, 0.0008)):
            m = 0
            while m < count:
                y, zz = rs.uniform(0, self.w), rs.uniform(0, 1)
                if rs.rand() > 0.35 + 0.65 * (1 - zz):
                    continue
                P.append((y, zz * self.h, rs.uniform(r0, r1) / MM, rs.uniform(0.92, 1.12), rs.uniform(-0.12, 0.12)))
                m += 1
        r2, self.breath = np.random.RandomState(seed + 40), self.breath.astype(np.float32)
        self.smoothed = cv2.GaussianBlur(self.breath, (0, 0), 14)
        self.ways = [(r2.uniform(0, 99), r2.uniform(0, 99)) for _ in DROPS]
        self.inway = [[] for _ in DROPS]
        self.chain = []
        for i, (y0, z0, t0, a, st) in enumerate(DROPS):                                       # what is left of the film when it breaks: a string of tiny beads
            z_, q = z0 - 0.004, []
            while z_ > -0.20:
                q.append((z_, r2.uniform(-0.10, 0.10) * a, r2.uniform(0.00045, 0.00095), r2.uniform(0, 0.5)))
                z_ -= r2.uniform(0.0035, 0.0105)
            self.chain.append(q)
        placed = {}
        for y, zz, r, k, tilt in P:
            c = (int(y // 24), int(zz // 24))
            if any((y - b[0]) ** 2 + (zz - b[1]) ** 2 < (r + b[2] + 1.0) ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for b in placed.get((c[0] + i, c[1] + j), ())):
                continue
            placed.setdefault(c, []).append((y, zz, r))
            ym, zm, mine = y * MM + TY[0] - MID[1], zz * MM + TZ[0] - MID[2], None
            for i, (y0, z0, t0, a, st) in enumerate(DROPS):
                if abs(ym - self.way(i, min(zm, z0))) < a * 1.05 + r * MM and zm < z0 + a * 1.6:
                    mine = i
            if mine is not None:
                if zm < DROPS[mine][1] - DROPS[mine][3] * 1.6:
                    self.inway[mine].append((y, zz, r, r * k * 1.06, tilt, zm))
                continue
            self.cap(self.sy, self.sz, self.bead, y, zz, r, r * k * 1.06, tilt, 0.55 + 0.45 * float(smooth(0.0006, 0.0016, r * MM)))
        ring = cv2.GaussianBlur(self.bead, (0, 0), 3.0)
        self.breath = self.breath * (1 - np.clip(ring * 1.15, 0, 0.55))

    def cap(self, sy, sz, bead, y, z, rw, rh, tilt=0.0, k=1.0):
        """A drop lying on the sheet (texels): its slopes outward from the middle, 0..1 at the rim, and where it is."""
        R = int(max(rw, rh) + 3)
        x0, x1, y0, y1 = max(int(y) - R, 0), min(int(y) + R + 1, self.w), max(int(z) - R, 0), min(int(z) + R + 1, self.h)
        if x0 >= x1 or y0 >= y1:
            return
        gy, gz = np.meshgrid(np.arange(x0, x1) + 0.5 - y, np.arange(y0, y1) + 0.5 - z)
        u, v = gy / rw + tilt * gz / rh, gz / rh
        q = np.sqrt(u * u + v * v)
        on = np.clip((1.0 - q) * min(rw, rh) + 0.5, 0, 1).astype(np.float32) * k
        s = (np.minimum(q, 1.0) ** 1.35 / np.maximum(q, 1e-4)).astype(np.float32)
        for A, c in ((sy, u), (sz, v)):
            A[y0:y1, x0:x1] = A[y0:y1, x0:x1] * (1 - on) + c.astype(np.float32) * s * on
        bead[y0:y1, x0:x1] = np.maximum(bead[y0:y1, x0:x1], on)

    def tear(self, sy, sz, bead, wy, zc, a, L):
        """The running drop (texels): round below, drawn out upward by L times its size, following its way."""
        below, above = 1.12 * a, a * (1.12 + 2.5 * L)
        y0, y1 = max(int(zc - below) - 1, 0), min(int(zc + above) + 2, self.h)
        if y0 >= y1:
            return
        z = np.arange(y0, y1) + 0.5 - zc
        p = np.clip(np.where(z < 0, -z / below, z / above), 0, 1)
        l = min(L, 1.0)
        hw = a * np.where(z < 0, np.sqrt(1 - p ** 2), (1 - l) * np.sqrt(1 - p ** 2) + l * (1 - p) ** 0.8 * (1 + 0.8 * p))[:, None]
        v = np.where(z < 0, -p, p ** 1.25 * (1 - 0.25 * l))[:, None]
        c = wy[y0:y1]
        x0, x1 = max(int(c.min() - a) - 2, 0), min(int(c.max() + a) + 3, self.w)
        if x0 >= x1:
            return
        d = np.arange(x0, x1)[None] + 0.5 - c[:, None]
        on = (np.clip(hw - np.abs(d) + 0.5, 0, 1) * np.clip(hw * 1.5, 0, 1)).astype(np.float32)
        u = np.clip(d / np.maximum(hw, 0.5), -1, 1) * np.sqrt(np.maximum(1 - v * v, 0))
        q = np.hypot(u, v)
        k = np.minimum(q, 1.0) ** 1.35 / np.maximum(q, 1e-4)
        box = (slice(y0, y1), slice(x0, x1))
        for A, g in ((sy, u), (sz, v * np.ones_like(u))):
            A[box] = A[box] * (1 - on) + (g * k).astype(np.float32) * on
        bead[box] = np.maximum(bead[box], on)

    def way(self, i, z):
        """Where drop i's path lies at height z (metres along the car, both from the gold's middle)."""
        a, b = self.ways[i]
        f = lambda q: 0.0036 * np.sin(q * 21 + a) + 0.0021 * np.tanh(2.2 * np.sin(q * 47 + b)) + 0.0007 * np.sin(q * 131 + a)
        return DROPS[i][0] + f(z) - f(DROPS[i][1])

    def at(self, t):
        """Texel maps at t seconds: breath, slope along, slope up, bead, place across the film (-1..1), its edges, the film."""
        k, sy, sz, bead = self.breath.copy(), self.sy.copy(), self.sz.copy(), self.bead.copy()
        film, lip, self.lane = (np.zeros_like(k) for _ in range(3))
        tx = lambda y: (MID[1] + y - TY[0]) / MM
        tz = lambda z: (MID[2] + z - TZ[0]) / MM
        zz = (np.arange(self.h) + 0.5) * MM + TZ[0] - MID[2]
        for i, (y0, z0, t0, a, stops) in enumerate(DROPS):
            dz = fallen(t - t0, stops) if t > t0 else 0.0
            head, small = z0 - dz, lambda r_: 0.55 + 0.45 * float(smooth(0.0006, 0.0016, r_ * MM))
            for y, z, rw, rh, tilt, zm in self.inway[i]:
                if zm < head - 0.75 * a:
                    self.cap(sy, sz, bead, y, z, rw, rh, tilt, small(rw))
            g = smooth(t0 - 2.6, t0, t)                                                      # it gathers: its neighbours run into it, one after the other
            # the neighbour lower down: it hangs in the way, is touched while the drop stands, and is drawn into it
            ts, ds = stand(stops)
            touch, zn = t0 + ts - 0.10, z0 - ds - 1.02 * a - 0.0013
            took = float(smooth(touch, touch + 0.13, t))
            if took < 1:
                yn = self.way(i, zn) - 0.0027
                self.cap(sy, sz, bead, float(tx(yn + (self.way(i, head) - yn) * took)), float(tz(zn + (head - zn) * took)), 0.0023 * (1 - 0.3 * took) / MM, 0.0026 * (1 - 0.3 * took) / MM)
            if g <= 0:
                continue
            grow = 0.45 + 0.55 * (g * 0.7 + 0.3 * sum(smooth(t0 - q, t0 - q + 0.10, t) for q in (1.5, 0.85, 0.3)) / 3)
            size = a * grow * (1.0 - 0.06 * smooth(0.0, 0.05, dz) + 0.07 * took - 0.08 * smooth(0.06, 0.25, dz))
            v = max((dz - fallen(t - t0 - 0.05, stops)) / 0.05, 0.0) if t > t0 + 0.05 else 0.0  # metres a second: a fast drop is long
            if dz > 0.0005:
                row0, row1 = max(int(tz(head)), 0), min(int(tz(z0)), self.h)
                if row0 < row1:
                    z_ = zz[row0:row1]
                    wy, up = tx(self.way(i, z_)), z_ - head
                    age = np.array([t - t0 - self.when(stops, z0 - q) for q in z_])
                    wid = size * 0.42 * (1 - 0.50 * np.clip(up / TRAIL, 0, 1)) * (1 + 0.07 * np.sin(z_ * 310 + i) + 0.05 * np.sin(z_ * 131 + 2 * i)) / MM
                    there = (smooth(TRAIL, TRAIL * 0.55, up) * smooth(1.55, 1.0, age) * smooth(0.0, 0.010, z0 - z_))[:, None]
                    c0, c1 = max(int(wy.min() - size / MM), 0), min(int(wy.max() + size / MM) + 1, self.w)
                    off = np.arange(c0, c1, dtype=np.float32)[None] + 0.5 - wy[:, None]
                    d = off / wid[:, None]
                    lane = (smooth(1.10, 0.90, np.abs(d)) * there).astype(np.float32)
                    box = (slice(row0, row1), slice(c0, c1))
                    k[box] = k[box] * (1 - lane) + 0.97 * self.smoothed[box] * lane                # the same light as beside it, without the grain of the breath
                    film[box] = film[box] * (1 - lane) + lane * np.clip(d, -1, 1).astype(np.float32)
                    self_ = np.exp(-((np.abs(off) - wid[:, None]) / (0.00033 / MM)) ** 2) * there
                    lip[box] = lip[box] + (np.sign(d) * self_).astype(np.float32)
                    self.lane[box] = np.maximum(self.lane[box], lane)
                for zb, off, r_, wait in self.chain[i]:                                            # the film breaks: first a swelling, then a bead
                    if head + size * 1.5 < zb < z0:
                        u = t - t0 - self.when(stops, z0 - zb) - 1.0 - wait
                        if u > 0:
                            q = float(smooth(0.0, 0.35, u))
                            self.cap(sy, sz, bead, float(tx(self.way(i, zb) + off)), float(tz(zb)), r_ * (0.55 + 0.45 * q) / MM, r_ * (1.35 - 0.20 * q) / MM, 0.0, q * 0.92)
            # the drop: a round head, a back that narrows upward the faster it goes
            L = float(min(v * 8.0, 1.3) + 0.55 * smooth(0.0, 0.006, dz))
            self.tear(sy, sz, bead, tx(self.way(i, zz)), float(tz(head)), size / MM, L)
        return k, sy, sz, bead, film, lip, self.lane

    @staticmethod
    def when(stops, d):
        """When the drop had fallen d metres (seconds after it let go)."""
        key = id(stops)
        if key not in Sheet._when:
            u = np.linspace(0, stops[-1][0], 400)
            Sheet._when[key] = u, np.maximum.accumulate([fallen(q, stops) for q in u])
        u, z = Sheet._when[key]
        return float(np.interp(d, z, u)) if d <= z[-1] else float(u[-1] + (d - z[-1]) / max((z[-1] - z[-20]) / (u[-1] - u[-20]), 0.02))

    _when = {}


def house_window(y, z, soft, half=(0.092, 0.080), bar=0.0105):
    """The lit window as it stands in the glass: y along the car, z up, metres from its middle. Two panes and a top light with
    dark bars; a lamp somewhere inside, thin curtains drawn back at the sides."""
    y = -y                                                                                    # to the right of the picture
    x = y + z * 0.07                                                                          # it leans with the glass
    zz = z + y * 0.035
    hw, hh = half
    e = lambda q, h: smooth(-soft, soft, h - np.abs(q))
    line = lambda q, b: 1.0 - 0.96 * smooth(b / 2 + soft * 0.75, b / 2 - soft * 0.55, np.abs(q)) * min(1.0, b / (soft * 0.9))
    lit = e(x, hw) * e(zz, hh) * line(x, bar) * line(zz - hh * 0.40, bar * 0.9)
    lamp = np.exp(-(((x - 0.030) / 0.026) ** 2 + ((zz + 0.016) / 0.024) ** 2))
    tone = 0.30 + 0.42 * np.exp(-(((x - 0.026) / 0.060) ** 2 + ((zz + 0.004) / 0.066) ** 2)) + 0.62 * lamp - 0.10 * smooth(0.0, -hh, zz)
    q = np.abs(x) / hw
    fold = smooth(0.60, 0.74, q + 0.05 * np.sin(zz * 19 + 1.0) * np.sign(x))
    hang = 0.5 + 0.28 * np.sin(x * 410 + 2.2 * np.sin(zz * 17)) + 0.22 * np.sin(x * 905 + 1.3)
    tone = tone * (1 - fold * (0.22 + 0.34 * hang))
    return (lit * tone).astype(np.float32)


class Pane:
    def __init__(self, where, scale=1.0, gold=1.0):
        import cv2
        self.cv, self.k, self.gold = cv2, scale, gold
        self.W, self.H = int(W * scale), int(H * scale)
        mix = json.load(open(os.path.join(where, "mix.json")))

        def load(n):
            z = np.load(os.path.join(where, n + ".npz"))
            return np.maximum(sum(z[q].astype(np.float32) * mix.get(q, 1.0) for q in z.files if q not in ("BOX", "gold")), 0)
        self.body, self.inner = load("body"), load("inner")
        w = np.load(os.path.join(where, "inner.depth.npz"))["w"].astype(np.float32)
        self.depth = cv2.resize(1.0 / np.maximum(w, 1 / 60.0), self.inner.shape[1::-1], interpolation=cv2.INTER_NEAREST)
        G = np.load(os.path.join(where, "glass.npz"))
        X, m = G["X"], G["m"]
        gy, gz = np.meshgrid(np.arange(X.shape[1]) * BIG + BIG / 2 + TY[0], np.arange(X.shape[0]) * BIG + BIG / 2 + TZ[0])
        ok = np.isfinite(X)
        A = self.terms(gy[ok] - MID[1], gz[ok] - MID[2])
        self.fit = np.linalg.lstsq(A, X[ok], rcond=None)[0]
        print("PANE the glass fits to", np.abs(A @ self.fit - X[ok]).max().round(5), "m")
        self.sheet = s = Sheet()
        m = cv2.GaussianBlur(cv2.medianBlur((m * 255).astype(np.uint8), 5).astype(np.float32) / 255, (0, 0), 1.3)
        m = smooth(0.38, 0.62, cv2.resize(m, (s.w, s.h), interpolation=cv2.INTER_CUBIC)).astype(np.float32)
        self.mask = m
        inside = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5) * MM
        s.breath = (s.breath * (0.80 + 0.20 * smooth(0.0, 0.016, inside))).astype(np.float32)
        self.rim = smooth(0.006, 0.0, inside).astype(np.float32)
        self.E0 = camera_at(0.5)
        # the street's light on the breath, lifted off the body's picture on to the sheet
        yy, zz = np.meshgrid((np.arange(0, s.w, 10) + 5) * MM + TY[0], (np.arange(0, s.h, 10) + 5) * MM + TZ[0])
        x, yv, _ = self.project(np.stack([self.surface(yy, zz), yy, zz], -1), *self.E0, FOCAL, SENSOR * WIDE, self.body.shape)
        v = cv2.remap(self.body, x.astype(np.float32), yv.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        on = cv2.resize(self.mask, (yy.shape[1], yy.shape[0]), interpolation=cv2.INTER_AREA)
        ok = ((on > 0.98) & (x > 2) & (x < self.body.shape[1] - 3) & (yv > 2) & (yv < self.body.shape[0] - 3)).astype(np.float32)
        ok = cv2.erode(ok, np.ones((3, 3)))
        b = lambda q: cv2.GaussianBlur(q, (0, 0), 9)
        lum = v.max(-1)
        top_ = np.percentile(lum[ok > 0], 75)
        wide = cv2.GaussianBlur(np.minimum(lum, top_) * ok, (0, 0), 40) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 40), 1e-3)
        v = v * np.minimum(1.0, 1.25 * wide / np.maximum(lum, 1e-6))[..., None].astype(np.float32)      # no lamp's glint is smeared into the breath
        self.veil = BREATH * b(v * ok[..., None]) / np.maximum(b(ok), 1e-3)[..., None]
        print("PANE breath in the street's light", self.veil[ok > 0].mean(0).round(4), "inside", self.inner.mean((0, 1)).round(4), "body", self.body.mean((0, 1)).round(4))

    @staticmethod
    def terms(y, z):
        return np.stack([np.ones_like(y), y, z, y * y, y * z, z * z, z ** 3, y ** 3], -1)

    def surface(self, y, z):
        return self.terms(y - MID[1], z - MID[2]) @ self.fit

    @staticmethod
    def project(P, eye, aim, lens, sensor, shape):
        r, u, f = frame_of(eye, aim)
        d = P - eye
        q = np.maximum(d @ f, 1e-4)
        k = lens / sensor * shape[1]
        return shape[1] / 2 + (d @ r) / q * k - 0.5, shape[0] / 2 - (d @ u) / q * k - 0.5, q

    def frame(self, t, T):
        cv2, s = self.cv, self.sheet
        eye, aim = camera_at(t / T)
        r, u, f = frame_of(eye, aim)
        k = FOCAL / SENSOR * self.W
        q = 8
        px, py = np.meshgrid(np.arange(self.W // q + 2) * q - self.W / 2, self.H / 2 - np.arange(self.H // q + 2) * q)
        D = f + px[..., None] / k * r + py[..., None] / k * u
        n = (MID[0] - eye[0]) / D[..., 0]
        for _ in range(4):
            P = eye + D * n[..., None]
            n = n + (self.surface(P[..., 1], P[..., 2]) - P[..., 0]) / D[..., 0]
        P = eye + D * n[..., None]
        if not hasattr(self, "up"):
            self.up = [v.astype(np.float32) for v in np.meshgrid((np.arange(self.W) + 0.5) / q, (np.arange(self.H) + 0.5) / q)]
        full = lambda A: cv2.remap(A.astype(np.float32), *self.up, cv2.INTER_LINEAR)
        bx, by, _ = self.project(P, *self.E0, FOCAL, SENSOR * WIDE, self.body.shape)
        y, z, bx, by = full(P[..., 1] - MID[1]), full(P[..., 2] - MID[2]), full(bx), full(by)
        gy, gz = y, z
        y, z = y + float(MID[1]), z + float(MID[2])
        mx, my = (gy + float(MID[1] - TY[0])) / MM - 0.5, (gz + float(MID[2] - TZ[0])) / MM - 0.5
        get = lambda A, c=1.0: cv2.remap(A, (mx + 0.5) * c - 0.5, (my + 0.5) * c - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        b, sy, sz, bead, film, lip, lane = (get(q) for q in s.at(t))
        mask, rim, veil = get(self.mask), get(self.rim), get(self.veil, 1 / 10)
        out_ = (mx < 0) | (mx > s.w - 1) | (my < 0) | (my > s.h - 1)
        mask = np.where(out_, 0, mask)
        # the car round the pane
        body = cv2.remap(self.body, bx, by, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        # behind the glass: what the small eye saw, found along each ray, far out of focus
        q = 4
        h4 = lambda A: np.stack([cv2.remap(A[..., i].astype(np.float32), *(v[q // 2::q, q // 2::q] for v in self.up), cv2.INTER_LINEAR) for i in range(3)], -1).astype(np.float64)
        d4, P4 = h4(D), h4(P - MID) + MID
        d4 = d4 / np.linalg.norm(d4, axis=-1, keepdims=True)
        far, ff = np.full(d4.shape[:2], 3.0), frame_of(INNER_AT, INNER_TO)[2]
        for _ in range(6):
            ix, iy, _ = self.project(P4 + d4 * far[..., None], INNER_AT, INNER_TO, INNER_LENS, SENSOR, self.inner.shape)
            dd = cv2.remap(self.depth, ix.astype(np.float32), iy.astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            far = np.clip(0.5 * far + 0.5 * np.maximum((dd - (P4 - INNER_AT) @ ff) / np.maximum(d4 @ ff, 0.15), 0.05), 0.05, 80.0)
        back = np.minimum(cv2.remap(self.inner, ix.astype(np.float32), iy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0.045)                # no lamp stands behind the breath as a round spot
        disc = lambda rad: (lambda g: (g / g.sum()).astype(np.float32))((np.hypot(*np.mgrid[-rad:rad + 1, -rad:rad + 1]) <= rad + 0.3).astype(np.float32))
        one, two = cv2.filter2D(back, -1, disc(max(int(5 * self.k), 1))), cv2.filter2D(back, -1, disc(max(int(16 * self.k), 2)))
        m = cv2.GaussianBlur(smooth(0.5, 2.5, far).astype(np.float32), (0, 0), 3)[..., None]
        # mist going by behind it, in the lamp's light
        yy, zz = y[q // 2::q, q // 2::q], z[q // 2::q, q // 2::q]
        fog = self.drift(yy + 0.022 * t, zz + 0.004 * t)
        back = (one * (1 - m) + two * m) * (0.72 + 0.75 * fog[..., None])
        back = back + np.float32((0.74, 0.87, 1.0)) * (0.010 * fog * smooth(1.10, 1.38, zz))[..., None]
        back = cv2.resize(back.astype(np.float32), (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        # the gold: soft in the breath, sharp in clean glass, upside down in every drop
        g = float(self.gold)
        near = np.exp(-((gy / 0.13) ** 2 + (gz / 0.11) ** 2))
        fog2 = 0.84 + 0.32 * cv2.resize(self.drift(yy * 0.7 - 0.018 * t + 5, zz * 0.7), (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        soft = house_window(gy, gz, 0.0062)
        if lane.max() > 0:                                                                    # through the film the same window, a little clearer, a hair to the side
            soft = soft * (1 - lane) + house_window(gy + 0.0009 * film, gz + 0.0005, 0.0034) * lane
        soft = (soft * 0.90 + 0.045 * near) * fog2
        sharp = house_window(gy + 0.0010 * np.sin(gz * 150), gz, 0.0013) * 1.30
        lens = 0.185
        inv = house_window(gy * 0.55 - sy * lens, gz * 0.55 - sz * lens, 0.012) * (1.9 * np.exp(-((gy / 0.24) ** 2 + (gz / 0.20) ** 2)))
        q2 = np.hypot(sy, sz)
        bb = np.clip(b, 0, 1.2) * (1 - bead)
        clean = np.clip(1 - bb, 0, 1) * (1 - bead)
        tint = np.float32((0.80, 0.88, 0.90))
        col = veil * bb[..., None] * 1.05 + GOLD * (g * soft * bb ** 1.15)[..., None]
        col = col + back * tint * clean[..., None] + GOLD * (g * 0.24 * sharp * clean)[..., None]
        # a drop: the dark of the street at its top, the pale ground-light low in it, its rim dark, the lamp one hard point
        sky = smooth(0.15, -0.95, sz) * 0.55 + 0.12
        water = veil * (sky * (1 - 0.75 * smooth(0.74, 1.0, q2)))[..., None] * 1.25 + GOLD * (g * inv * (1 - 0.55 * smooth(0.80, 1.0, q2)))[..., None]
        star = np.exp(-(((sy + 0.30) / 0.15) ** 2 + ((sz - 0.46) / 0.15) ** 2))
        water = water + np.float32((0.80, 0.90, 1.0)) * (0.85 * star * smooth(0.62, 0.45, sz))[..., None]
        col = col * (1 - bead[..., None]) + water * bead[..., None]
        lit, dark = (np.clip(v, 0, 1) * (1 - bead) for v in (-lip, lip))                        # the film's two edges: a fine bright line towards the lamp, a fine dark one opposite
        col = col * (1 - 0.42 * dark[..., None]) + (veil * 0.9 + GOLD * (g * 0.34 * soft)[..., None]) * lit[..., None]
        col = col * (1 - 0.55 * rim[..., None])
        return np.maximum(body * (1 - mask[..., None]) + col * mask[..., None], 0).astype(np.float32)

    _n = None

    def drift(self, y, z):
        """Slow clouds, 0..1."""
        if Pane._n is None:
            rs = np.random.RandomState(3)
            big = sum(a * self.cv.resize(np.pad(rs.rand(c, c), ((0, 1), (0, 1)), mode="wrap").astype(np.float32), (512, 512), interpolation=self.cv.INTER_CUBIC) for c, a in ((5, 0.5), (11, 0.3), (23, 0.2)))
            Pane._n = (big - big.min()) / (big.max() - big.min())
        return self.cv.remap(Pane._n, ((y * 900) % 511).astype(np.float32), ((z * 900) % 511).astype(np.float32), self.cv.INTER_LINEAR)


def mix(a):
    import subprocess
    import tempfile
    import cv2
    import drive_night_move as mv
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    where, out = a[0], os.path.abspath(a[1])
    T = float(o("--seconds", 8))
    P = Pane(where, float(o("--scale", 1.0)), float(o("--gold", 1.3)))
    tmp = tempfile.mkdtemp(prefix="pane_")
    lut = mv.cube(os.path.join(tmp, "agx.cube"))
    k = 2.0 ** float(o("--ev", 0.0))
    enc = lambda x: (np.clip((np.log2(np.maximum(x * k, 2.0 ** mv.LO)) - mv.LO) / (mv.HI - mv.LO), 0, 1) * 65535 + 0.5).astype(np.uint16)
    look = f"lut3d=file={lut}:interp=tetrahedral"

    def still(t, png, extra=""):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{P.W}x{P.H}", "-i", "-", "-vf", look + extra, "-frames:v", "1", "-pix_fmt", "rgb24", png], input=enc(P.frame(t, T)).tobytes(), check=True)
        return cv2.imread(png)
    if "--still" in a:
        i = a.index("--still")
        t, png = float(a[i + 1]), a[i + 2]
        still(t, png)
        q = still(t, png.replace(".png", "_graded.png"), "," + mv.grade())
        print("PANE still", png, "graded mean", (q[..., ::-1] @ np.array((0.2126, 0.7152, 0.0722))).mean().round(1))
    if "--sheet" in a:
        S_ = []
        for t in (0.0, 0.9, 1.9, 3.1, 5.0, 7.4):
            q = still(t, os.path.join(tmp, "f.png"), "," + mv.grade())
            S_.append(cv2.resize(q, (640, 360), interpolation=cv2.INTER_AREA))
            if t == 1.9:
                big = q
        eye, aim = camera_at(1.9 / T)
        y0, z0, t0, a_, st = DROPS[0]
        hd = z0 - fallen(1.9 - t0, st)
        q = np.array((MID[0], MID[1] + P.sheet.way(0, hd), MID[2] + hd))
        x, y, _ = P.project(q[None], eye, aim, FOCAL, SENSOR, (P.H, P.W))
        x, y = int(np.clip(x[0], 160, P.W - 160)), int(np.clip(y[0], 90, P.H - 90))
        z = cv2.resize(big[y - 90:y + 90, x - 160:x + 160], (1280, 720), interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(o("--sheet", ""), np.vstack([np.hstack(S_[:2]), np.hstack(S_[2:4]), np.hstack(S_[4:]), z]))
        print("PANE sheet")
    if "--sheet" in a or "--still" in a:
        return
    n = mv.roll((enc(P.frame(i / FPS, T)) for i in range(int(round(T * FPS)))), (P.W, P.H), out, look + (f",scale={W}:{H}:flags=lanczos" if P.W != W else ""), FPS, (W, H))
    print(f"PANE {out}: {n} pictures")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    dict(plan=plan, shoot=shoot, mix=mix)[args[0]](args[1:])
