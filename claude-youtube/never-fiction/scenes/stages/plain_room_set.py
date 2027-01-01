"""One rented double room, built: a made bed, a folded towel, a lamp on its cabinet, a wardrobe, a curtain, a small window.
Nothing else is ever put in this room.

The corner of the door wall and the head wall is the origin: x away from the head of the bed (0 .. 3.35), y towards the
window (0 .. 3.15), z up. The bed stands with its head at x = 0; the door is in the wall y = 0; the window in y = 3.15.
"""
import math
import os

import bpy
import numpy as np

import drive_night_geo as g
import plain_room_cloth as pc
import shared_hall_mats as mm
import shared_hall_set as hs
from drive_night_geo import Frame, Noise, Parts, smooth
from drive_night_mats import keep
from drive_night_nodes import Mat, S, lin

W, D, H = 3.35, 3.15, 2.36
DOOR = (2.40, 3.162, 1.98)
WIN = (0.86, 1.92, 0.98, 2.02)
BED = (0.055, 1.62)                                       # where the bed's own frame starts: its head, its middle
NS = Noise(41)


# ---------------------------------------------------------------- materials of this room
def shade(hexa, k):
    """A plain colour, darker or lighter: what a colour ramp's stop needs (T.times gives a node)."""
    return tuple(min(v * k, 1.0) for v in lin(hexa)[:3])


@keep("pile")
def pile(hexa="#77706A"):
    """Cheap twist carpet, hoovered before the guest comes: the pile leans one way, then the other, in long strips."""
    T = Mat("room carpet")
    P = T.pos()
    x, y, z = T.xyz()
    worn = T.attr("worn")
    q = x * 0.94 + y * 0.34 + (T.noise(P, 1.3, 2) - 0.5) * 0.05
    strip = ((q * math.pi / 0.27).sin()).ramp(-0.22, 0.22)
    ends = T.noise(T.comb(q * 3.7, y * 0.4, 0.0), 1.0, 1).ramp(0.35, 0.65, 0.5, 1.0)
    tuft = T.noise(P, 420, 2, 0.75)
    fleck = T.noise(P, 190, 2, 0.6)
    c = T.stops(fleck, (0.30, shade(hexa, 0.62)), (0.5, lin(hexa)), (0.68, lin("#A19A92")))
    c = T.times(c, tuft.ramp(0.2, 0.8, 0.55, 1.38) * T.noise(P, 2.2, 4, 0.6).ramp(0.2, 0.8, 0.86, 1.08))
    c = T.times(c, T.fmix(ends, 1.0, strip.ramp(0, 1, 0.84, 1.14, False)))
    c = T.mix(worn * 0.35, c, T.times(lin("#6B6560"), tuft.ramp(0.2, 0.8, 0.7, 1.2)))
    T.set(color=c, rough=0.97, sheen=T.fmix(worn, 0.30, 0.10), spec=0.12)
    T.bump(tuft, T.fmix(worn, 0.0060, 0.0028))
    return T.m


@keep("bedding")
def bedding(base="#C9CDCB", band="#7F96A5", line="#9C6468", tag="duvet", turn=False):
    """A washed polycotton cover with woven stripes along the bed, in the cloth's own metres (UV)."""
    T = Mat("bedding " + tag)
    u, v, _ = T.sep(T.uv())
    if turn:
        u, v = v, u
    P = T.pos()
    f = (v / 0.170).fract()
    b1 = f.ramp(0.10, 0.108) * f.ramp(0.262, 0.27, 1.0, 0.0)
    b2 = f.ramp(0.335, 0.341) * f.ramp(0.363, 0.369, 1.0, 0.0)
    b3 = f.ramp(0.030, 0.036) * f.ramp(0.046, 0.052, 1.0, 0.0)
    th = T.noise(T.comb(u * 2600.0, v * 60.0, 0.0), 1.0, 1) * 0.5 + T.noise(T.comb(u * 60.0, v * 2600.0, 3.0), 1.0, 1) * 0.5
    c = T.times(lin(base), T.noise(P, 2.2, 4, 0.6).ramp(0.2, 0.8, 0.90, 1.05))
    c = T.mix(b1 * th.ramp(0.3, 0.6, 0.62, 0.95), c, lin(band))
    c = T.mix((b2 + b3) * th.ramp(0.3, 0.6, 0.55, 0.90), c, lin(line))
    c = T.times(c, th.ramp(0.25, 0.75, 0.93, 1.05))
    crease = T.noise(T.warp(T.comb(u, v, 0.0), 0.05, 5), 13, 3, 0.55)
    T.set(color=c, rough=0.86, sheen=0.25, sheen_rough=0.5, spec=0.25, sss=0.10, sss_s=0.012, sss_r=(1.0, 0.96, 0.90))
    T.bump(th * 0.10 + crease * 1.0, 0.0028)
    return T.m


@keep("terry")
def terry(hexa="#B7B5A6"):
    """Washed-thin terry: loops, a flat woven band near one end."""
    T = Mat("terry")
    u, v, _ = T.sep(T.uv())
    P = T.obj()
    band = v.ramp(0.052, 0.054) * v.ramp(0.084, 0.086, 1.0, 0.0)
    rib = (v * 2 * math.pi / 0.0042).sin() * 0.5 + 0.5
    loop = T.noise(P, 430, 2, 0.7)
    c = T.times(lin(hexa), T.noise(P, 7, 4, 0.6).ramp(0.2, 0.8, 0.86, 1.12) * loop.ramp(0.2, 0.8, 0.55, 1.35))
    c = T.mix(band, c, T.times(lin("#8DA3A6"), rib.ramp(0, 1, 0.75, 1.1, False)))
    T.set(color=c, rough=0.96, sheen=0.5, sheen_rough=0.6, spec=0.1)
    T.bump(T.fmix(band, loop, rib * 0.35), 0.0030)
    return T.m


@keep("thinglass")
def pane():
    """Double glazing on a cold day: clear above, breath-grey and beaded along its foot."""
    T = Mat("room pane")
    u, v, _ = T.sep(T.uv())
    P = T.pos()
    edge = (v + (T.noise(P, 5, 4, 0.62) - 0.5) * 0.14).ramp(0.05, 0.23, 1.0, 0.0)
    drop = T.vor(P, 210, "Distance").ramp(0.20, 0.30, 1.0, 0.0) * T.noise(P, 30, 2).ramp(0.35, 0.6)
    run = (T.noise(T.stretch(P, (95, 95, 3)), 1.0, 2, 0.5)).ramp(0.66, 0.70) * edge
    mist = (edge * 0.34 - run * 0.3 + drop * edge * 0.25).clamp()
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.5
    tr = T.shader("ShaderNodeBsdfTransparent", Color=(0.90, 0.945, 0.935))
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.012)
    body = T.blend(S(T, fn.outputs[0]) * 0.9, tr, gl)
    t1 = T.shader("ShaderNodeBsdfTranslucent", Color=(0.085, 0.094, 0.10))
    T.surface(T.blend(mist * 0.72, body, t1))
    return T.m


@keep("drapecloth")
def drape_cloth(hexa="#6C837B", through=0.40):
    """Lined curtain cotton, faded where the sun has found the folds for years; it lets a little light through."""
    T = Mat("curtain cloth")
    u, v, _ = T.sep(T.uv())
    P = T.obj()
    fade = T.attr("fold").ramp(0.35, 1.0) * 0.45 + T.noise(P, 1.6, 3).ramp(0.3, 0.8) * 0.12
    th = T.noise(T.comb(u * 1500.0, v * 90.0, 0.0), 1.0, 1) * 0.5 + T.noise(T.comb(u * 90.0, v * 1500.0, 5.0), 1.0, 1) * 0.5
    c = T.mix(fade, lin(hexa), lin("#94A39A"))
    # a small printed sprig, half gone with washing
    a, b = u / 0.085, v / 0.085 + ((u / 0.085).floor() * 0.5).fract()
    d = ((a.fract() - 0.5) * (a.fract() - 0.5) * 2.2 + (b.fract() - 0.5) * (b.fract() - 0.5)).sqrt()
    c = T.mix(d.ramp(0.11, 0.15, 1.0, 0.0) * th.ramp(0.3, 0.65) * 0.42, c, lin("#B7B59F"))
    c = T.times(c, th.ramp(0.2, 0.8, 0.84, 1.12))
    hem = v.ramp(0.055, 0.057, 1.0, 0.0)
    nm = T.bumped(th + hem * 0.4, 0.0009)
    df = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": c, "Roughness": 0.9, "Normal": nm, "Sheen Weight": 0.25})
    tl = T.shader("ShaderNodeBsdfTranslucent", Color=T.times(c, 1.25), Normal=nm)
    T.surface(T.blend((1.0 - hem * 0.5) * through, df, tl))
    return T.m


@keep("shadecloth")
def shade_cloth(hexa="#CBC3B2"):
    """A pleated lampshade, unlit: dusty cream cloth, light comes through it softly from the window behind."""
    T = Mat("lamp shade cloth")
    P = T.obj()
    th = T.noise(T.stretch(P, (900, 900, 60)), 1.0, 1)
    dust = T.up().ramp(0.0, 0.5) * 0.3
    c = T.times(T.mix(dust, lin(hexa), lin("#8F8A80")), th.ramp(0.2, 0.8, 0.9, 1.06) * T.noise(P, 9, 3).ramp(0.2, 0.8, 0.9, 1.04))
    df = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": c, "Roughness": 0.92, "Normal": T.bumped(th, 0.0005)})
    tl = T.shader("ShaderNodeBsdfTranslucent", Color=c)
    T.surface(T.blend(0.42, df, tl))
    return T.m


@keep("glaze")
def glaze(hexa="#5D7F86"):
    """A glazed pottery lamp foot: pools darker in its hollows, a fine craze."""
    T = Mat("glaze")
    P = T.obj()
    x, y, z = T.oxyz()
    c = T.mix(T.noise(T.stretch(P, (9, 9, 22)), 1.0, 4, 0.6).ramp(0.3, 0.75), T.times(lin(hexa), 0.62), T.times(lin(hexa), 1.35))
    pt = S(T, T.geo().outputs["Pointiness"])
    c = T.mix(pt.ramp(0.52, 0.60) * 0.6, c, lin("#B9B7A6"))
    cr = T.vor(T.warp(P, 0.004, 80), 150, "Distance", "DISTANCE_TO_EDGE").ramp(0.0, 0.012, 1.0, 0.0)
    T.set(color=T.times(c, 1.0 - cr * 0.18), rough=0.13, spec=0.5, coat=0.5, coat_rough=0.04)
    T.bump(T.noise(P, 24, 2), 0.0008)
    return T.m


# ---------------------------------------------------------------- the bed
def bed():
    bx, by = BED
    Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plain_room_cloth.npz"))
    place = lambda o: setattr(o, "location", (bx, by, 0.0)) or o
    base = place(pc.mattress("bed_base", 0.0, pc.LEN, -pc.WID / 2, pc.WID / 2, 0.06, 0.30, 0.02))
    mat = place(pc.mattress("bed_mattress", 0.0, pc.LEN, -pc.WID / 2, pc.WID / 2, 0.30, pc.TOP, 0.06))
    base.data.materials.clear()
    base.data.materials.append(mm.fabric("#8C8578", 300, 0.9, 0.3, 0.2, tag="divan"))
    mat.data.materials.clear()
    mat.data.materials.append(mm.fabric("#D2D3CE", 800, 0.88, 0.2, 0.1, bump=0.0009, tag="sheet"))
    G = Z["duvet"].astype(float)
    nu, nv = G.shape[:2]
    U, V = np.meshgrid(np.linspace(0, 1.98, nu), np.linspace(0, 2.04, nv), indexing="ij")
    o = place(g.obj("duvet", g.mesh("duvet", G.reshape(-1, 3), g.grid_quads(nu, nv), mats=bedding(), uv=np.stack([U, V], -1).reshape(-1, 2), shade=True)))
    t = o.modifiers.new("thick", "SOLIDIFY")
    t.thickness, t.offset, t.use_even_offset = 0.024, -1.0, False
    s = o.modifiers.new("soft", "SUBSURF")
    s.levels, s.render_levels = 1, 2
    for i, (k, y, yaw, tip) in enumerate((("1", -0.335, 2.2, 0.0), ("2", 0.345, -1.4, 0.012))):
        P, Q = Z["p" + k].astype(float), Z["q" + k]
        a = math.radians(yaw)
        R = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1.0)))
        c = P.mean(0) * (1, 1, 0)
        zmin = P[:, 2].min()
        q = (P - c - (0, 0, zmin)) @ R.T
        q[:, 2] += pc.TOP - 0.006 + tip + 0.10 * smooth(0.02, -0.25, q[:, 0])                  # a little up against the headboard
        q[:, :2] += (0.255, y)
        uv = np.stack([P[:, 0], P[:, 1]], 1) + 0.4
        p = place(g.obj(f"pillow_{k}", g.mesh(f"pillow_{k}", q, Q, mats=bedding(tag="pillow"), uv=uv, shade=True)))
        sb = p.modifiers.new("soft", "SUBSURF")
        sb.levels, sb.render_levels = 1, 2
    # headboard: pine, varnished long ago
    B = Parts(91)
    fr = Frame((0.006, by, 0), (0, 1, 0), (1, 0, 0))
    hw = pc.WID / 2 + 0.005
    for s in (-1, 1):
        B.box((s * hw - 0.032, 0.0, 0.0), (s * hw + 0.032, 0.036, 1.015), 0, 0.006, fr)
        B.box((s * hw - 0.037, -0.002, 1.015), (s * hw + 0.037, 0.041, 1.032), 0, 0.007, fr)
    for z0, z1 in ((0.905, 0.985), (0.560, 0.625)):
        B.box((-hw + 0.03, 0.006, z0), (hw - 0.03, 0.029, z1), 0, 0.006, fr)
    n = 9
    for i in range(n):
        u = -hw + 0.03 + (2 * hw - 0.06) * (i + 0.5) / n
        B.box((u - 0.034, 0.010, 0.60), (u + 0.034, 0.024, 0.915), 0, 0.004, fr)
    B.obj("headboard", mm.varnished("#9A6B3E", 0.30, (46.0, 46.0, 3.0)), shade=True, sharp=32)
    return o, G


def towel(G, at=(1.44, -0.20), yaw=8.0, size=(0.300, 0.440)):
    """A bath towel folded in four and laid on the foot of the bed: one round fold, loose edges on the other side. It lies
    on the duvet's own surface (G, the settled grid)."""
    L, Wd = size
    t, s = 0.0080, 0.0116                                                                    # cloth thickness, layer spacing
    path = []
    add = lambda x, z: path.append((x, z))
    for x in np.linspace(0.006, L - 1.6 * s, 26):
        add(x, 0.0)
    for a in np.linspace(-math.pi / 2, math.pi / 2, 15)[1:-1]:
        add(L - 1.6 * s + 1.6 * s * math.cos(a), 1.5 * s + 1.5 * s * math.sin(a))
    for x in np.linspace(L - 1.6 * s, 0.5 * s, 26):
        add(x, 3 * s)
    for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)[1:-1]:
        add(0.5 * s + 0.5 * s * math.cos(a), 2.5 * s + 0.5 * s * math.sin(a))
    for x in np.linspace(0.5 * s, L - 2.3 * s, 26):
        add(x, 2 * s)
    for a in np.linspace(math.pi / 2, -math.pi / 2, 9)[1:-1]:
        add(L - 2.3 * s + 0.5 * s * math.cos(a), 1.5 * s + 0.5 * s * math.sin(a))
    for x in np.linspace(L - 2.3 * s, 0.018, 26):
        add(x, s)
    P = np.array(path)
    d = np.gradient(P, axis=0)
    nn = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
    ring = np.concatenate([P + nn * t / 2, [P[-1] + d[-1] / np.linalg.norm(d[-1]) * t * 0.35], (P - nn * t / 2)[::-1], [P[0] - d[0] / np.linalg.norm(d[0]) * t * 0.35]])
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    nv, m = 90, len(ring)
    v = np.linspace(0, Wd, nv)
    X = np.repeat(ring[:, 0][:, None], nv, 1)
    Zz = np.repeat(ring[:, 1][:, None], nv, 1)
    Y = np.repeat(v[None], m, 0)
    lay = np.clip(np.round(Zz / s), 0, 3)
    X = X + 0.0045 * (NS.fbm(Y * 7 + lay * 9.1, lay * 3.3, 3) - 0.5) * 2
    Zz = Zz + (0.0045 * (NS.fbm(X * 6 + 3, Y * 6 + lay * 0.4, 3) - 0.5) * 2) * (0.4 + 0.3 * lay)
    edge = np.minimum(v, Wd - v)
    Y = Y + (0.0040 * (NS.fbm(X * 9 + lay * 5, lay * 7.7, 3) - 0.5) * 2) * smooth(0.05, 0.0, edge)[None]
    Zz = Zz - 0.0035 * smooth(0.02, 0.0, edge)[None] * (lay - 1.5) * 0.5
    a = math.radians(yaw)
    wx = at[0] + (X - L / 2) * math.cos(a) - (Y - Wd / 2) * math.sin(a)
    wy = at[1] + (X - L / 2) * math.sin(a) + (Y - Wd / 2) * math.cos(a)
    # the duvet under it, smoothed: the bottom follows it, the top less so
    gx, gy, gz = G[..., 0].ravel(), G[..., 1].ravel(), G[..., 2].ravel()
    k = gz > pc.TOP - 0.02
    gx, gy, gz = gx[k], gy[k], gz[k]
    q = np.stack([wx.ravel(), wy.ravel()], 1)
    hgt = np.empty(len(q))
    for i in range(0, len(q), 2000):
        w = np.exp(-((q[i:i + 2000, 0:1] - gx) ** 2 + (q[i:i + 2000, 1:2] - gy) ** 2) / (2 * 0.016 ** 2))
        hgt[i:i + 2000] = (w * gz).sum(1) / np.maximum(w.sum(1), 1e-9)
    hgt = hgt.reshape(wx.shape)
    hm = hgt.mean()
    wz = hm + (hgt - hm) * np.interp(Zz, (0, 3 * s), (1.0, 0.55)) + Zz + t / 2 + 0.001
    V = np.stack([wx, wy, wz], -1)
    uv = np.stack([np.repeat(sl[:, None], nv, 1), Y], -1)
    Q = g.grid_quads(m, nv, True)
    me = g.mesh("towel", V.reshape(-1, 3), Q, polys=[tuple(range(0, m * nv, nv)), tuple(range(nv - 1, m * nv, nv))[::-1]], mats=terry(), uv=uv.reshape(-1, 2), shade=True)
    o = g.obj("towel", me)
    o.location = (BED[0], BED[1], 0.0)
    # loose loops standing off the cloth: they soften its outline
    rs = np.random.RandomState(6)
    n = 70000
    i, j = rs.randint(0, m, n), rs.uniform(0, nv - 1.001, n)
    j0 = j.astype(int)
    f = (j - j0)[:, None]
    i1 = (i + 1) % m
    e = rs.uniform(0, 1, n)[:, None]
    p = (V[i, j0] * (1 - f) + V[i, j0 + 1] * f) * (1 - e) + (V[i1, j0] * (1 - f) + V[i1, j0 + 1] * f) * e
    nr = np.cross(V[i1, j0] - V[i, j0], V[i, j0 + 1] - V[i, j0])
    nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
    flip = np.sign((nr * (p - V.reshape(-1, 3).mean(0))).sum(1, keepdims=True))
    nr = nr * np.where(flip == 0, 1, flip)
    vv = (Y[i, j0] * (1 - f[:, 0]) + Y[i, j0 + 1] * f[:, 0])
    ok = (vv < 0.050) | (vv > 0.088)
    p, nr = p[ok], nr[ok]
    n = len(p)
    l = rs.uniform(0.0016, 0.0032, n)[:, None]
    side = np.cross(nr, rs.normal(0, 1, (n, 3)))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    C = np.stack([p, p + nr * l + side * l * 0.3, p + nr * l * 0.9 + side * l * 0.8], 1)
    T = Mat("terry loops")
    r = T.attr("tone")
    T.set(color=T.stops(r, (0.0, shade("#B7B5A6", 0.55)), (0.5, lin("#B7B5A6")), (1.0, shade("#BDBBAC", 1.2))), rough=0.95, sheen=0.3)
    hh = g.hair("towel_loops", np.full(n, 3), C.reshape(-1, 3), np.tile((0.00022, 0.0002, 0.00014), n), T.m, rs.uniform(0, 1, n))
    hh.location = o.location
    return o, hm + 4 * s


# ---------------------------------------------------------------- cabinet and lamp
def cabinet(x0=0.012, y0=2.415, w=0.39, d=0.36, h=0.515):
    """A flat-pack bedside cabinet: one drawer, one open shelf with nothing on it."""
    B = Parts(92)
    fr = Frame((x0, y0, 0), (0, 1, 0), (1, 0, 0))
    t = 0.016
    B.box((0, 0, 0), (t, d - 0.004, h - 0.018), 0, 0.0012, fr)
    B.box((w - t, 0, 0), (w, d - 0.004, h - 0.018), 0, 0.0012, fr)
    B.box((-0.006, -0.004, h - 0.018), (w + 0.006, d + 0.010, h), 1, 0.0022, fr)
    B.box((t, 0.004, 0.055), (w - t, d - 0.006, 0.055 + t), 1, 0.001, fr)
    B.box((t, 0.004, h - 0.195), (w - t, d - 0.006, h - 0.195 + t), 1, 0.001, fr)
    B.box((t, 0.0, 0.055), (w - t, 0.006, h - 0.03), 0, 0.001, fr)
    B.box((t, d - 0.030, 0.0), (w - t, d - 0.018, 0.055), 0, 0.001, fr)
    B.box((0.0035, d - 0.018, h - 0.190), (w - 0.0035, d, h - 0.0215), 0, 0.0016, fr)
    c = fr(w / 2, d, h - 0.105)
    B.rod(c, c + (0.012, 0, 0), 0.007, 0.006, 2, 18)
    B.rod(c + (0.012, 0, 0), c + (0.026, 0, 0), 0.0155, 0.0130, 2, 26)
    B.obj("bedside_cabinet", [mm.laminate("#A98058", (40.0, 40.0, 2.0)), mm.laminate("#AA825B", (2.0, 40.0, 40.0)), mm.varnished("#8E6238", 0.26, (30.0, 30.0, 30.0))], shade=True, sharp=32)
    return fr(w / 2, d / 2 - 0.02, h)


def lamp(at):
    """A small bedside lamp, off: glazed foot, pleated shade, its flex over the back of the cabinet."""
    x, y, z = at
    prof = [(0.001, 0.0), (0.052, 0.0), (0.056, 0.004), (0.055, 0.010), (0.046, 0.016), (0.043, 0.024), (0.056, 0.046), (0.069, 0.076), (0.071, 0.098), (0.061, 0.124), (0.042, 0.146), (0.027, 0.160), (0.022, 0.170), (0.024, 0.176), (0.023, 0.182), (0.001, 0.183)]
    prof = np.array(prof)
    s = np.linspace(0, len(prof) - 1, 90)
    k = np.arange(len(prof))
    smo = np.stack([g.pchip(k, prof[:, 0], s), g.pchip(k, prof[:, 1], s)], 1)
    g.lathe("lamp_foot", smo, glaze(), 72, (x, y, z), sharp=60)
    B = Parts(93)
    B.rod((x, y, z + 0.180), (x, y, z + 0.235), 0.0145, 0.0145, 0, 28)
    B.rod((x, y, z + 0.196), (x, y, z + 0.204), 0.0185, 0.0185, 0, 28)
    for a in (0.3, 0.3 + 2 * math.pi / 3, 0.3 + 4 * math.pi / 3):
        B.rod((x + 0.018 * math.cos(a), y + 0.018 * math.sin(a), z + 0.200), (x + 0.0700 * math.cos(a), y + 0.0700 * math.sin(a), z + 0.352), 0.0013, None, 1, 8)
    B.obj("lamp_holder", [mm.plastic("#D8D2C0", 0.35), mm.metal("#B8B6AE", 0.35)], shade=True, sharp=32)
    o = g.lathe("lamp_bulb", [(0.001, 0.305), (0.014, 0.302), (0.0235, 0.290), (0.0265, 0.275), (0.0235, 0.258), (0.0150, 0.240), (0.0135, 0.232), (0.001, 0.231)], mm.plastic("#DDDDD8", 0.25), 36, (x, y, z), sharp=70)
    n = 72 * 8
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    hz = np.concatenate([[0.160, 0.1615, 0.166], np.linspace(0.172, 0.346, 12), [0.352, 0.3565, 0.358]])
    f = (hz - 0.160) / 0.198
    R = 0.128 + (0.066 - 0.128) * f
    pl = 0.0030 * np.abs(np.sin(a * 36))[:, None] * np.clip(np.minimum(f, 1 - f) / 0.05, 0.1, 1)[None] * (1 - 0.35 * f)[None]
    bind = np.where((hz < 0.1665) | (hz > 0.3515), 0.0016, 0.0)
    rr = R[None] + pl + bind[None]
    V = np.stack([rr * np.cos(a)[:, None], rr * np.sin(a)[:, None], np.repeat(hz[None], n, 0)], -1)
    tilt = math.radians(1.8)                                                                 # no shade ever sits quite straight
    Rt = np.array(((1, 0, 0), (0, math.cos(tilt), -math.sin(tilt)), (0, math.sin(tilt), math.cos(tilt))))
    V = (V - (0, 0, 0.2)) @ Rt.T + (0, 0, 0.2)
    sh = g.obj("lamp_shade", g.mesh("lamp_shade", V.reshape(-1, 3), g.grid_quads(n, len(hz), True), mats=shade_cloth(), shade=True), (x, y, z))
    sh.modifiers.new("t", "SOLIDIFY").thickness = 0.0012
    pts = [(x + 0.045, y + 0.020, z + 0.008), (x - 0.010, y + 0.075, z + 0.0035), (x - 0.085, y + 0.095, z + 0.0035), (x - 0.155, y + 0.085, z + 0.004), (x - 0.172, y + 0.084, z - 0.02), (x - 0.172, y + 0.083, z - 0.30)]
    g.tube("lamp_flex", g.spline(pts, 10, False), 0.0026, mm.plastic("#C9C3B2", 0.45), res=3)


# ---------------------------------------------------------------- wardrobe
def wardrobe(y0=2.015, w=0.905, d=0.545, h=1.845):
    """Two doors, foil-faced: one hangs a little low. Against the wall opposite the bed's head."""
    B = Parts(94)
    fr = Frame((W - 0.022, y0, 0), (0, 1, 0), (-1, 0, 0))
    t = 0.016
    B.box((0, 0, 0), (t, d - 0.020, h - 0.02), 0, 0.0012, fr)
    B.box((w - t, 0, 0), (w, d - 0.020, h - 0.02), 0, 0.0012, fr)
    B.box((-0.008, -0.004, h - 0.022), (w + 0.008, d + 0.012, h), 1, 0.003, fr)
    B.box((t, 0, 0.06), (w - t, 0.004, h - 0.02), 0, 0.001, fr)
    B.box((t, d - 0.050, 0), (w - t, d - 0.036, 0.062), 0, 0.001, fr)
    B.box((t, 0.0, 0.060), (w - t, d - 0.024, 0.076), 1, 0.001, fr)
    half = w / 2
    for i, (a, b, drop, twist) in enumerate(((0.002, half - 0.0016, 0.0, 0.0), (half + 0.0020, w - 0.002, 0.0038, 0.006))):
        # each door a board with a shallow frame line pressed in it
        R = g.rotz(twist if i else 0.0)
        c = fr((a + b) / 2, d - 0.009 + (0.0012 if i else 0), (0.066 + h - 0.026) / 2 - drop)
        hz = (h - 0.026 - 0.066) / 2
        B.boxes([c], [(0.0085, (b - a) / 2, hz)], 0, c=0.0018, R=R)
        fx = c[0] - 0.0087
        for p, q, r, s in ((a + 0.055, b - 0.055, 0.066 + 0.075, 0.066 + 0.079), (a + 0.055, b - 0.055, h - 0.105, h - 0.101)):
            B.box((fx - 0.0012, y0 + p, r - drop), (fx + 0.001, y0 + q, s - drop), 2, 0.0004)
        for u in (a + 0.055, b - 0.059):
            B.box((fx - 0.0012, y0 + u, 0.141 - drop), (fx + 0.001, y0 + u + 0.004, h - 0.101 - drop), 2, 0.0004)
        k = y0 + (half - 0.045 if i == 0 else half + 0.045)
        z = 1.02 - drop
        B.rod((fx, k, z), (fx - 0.013, k, z), 0.0075, 0.0065, 3, 18)
        B.rod((fx - 0.013, k, z), (fx - 0.029, k, z), 0.0175, 0.0145, 3, 28)
    B.obj("wardrobe", [mm.laminate("#A47B52", (40.0, 40.0, 1.5)), mm.laminate("#A67E56", (40.0, 2.0, 40.0)), mm.laminate("#6E4E32", (40.0, 40.0, 2.0), 0.42), mm.varnished("#8A5E36", 0.26, (30.0, 30.0, 30.0))], shade=True, sharp=32)


# ---------------------------------------------------------------- window and curtain
def window():
    u0, u1, z0, z1 = WIN
    fr = Frame((0, D, 0), (1, 0, 0), (0, -1, 0))
    B = Parts(95)
    dp = -0.165
    # plastered reveal
    for a, b in (((u0 - 0.02, dp - 0.06, z0 - 0.02), (u0, -0.0005, z1 + 0.02)), ((u1, dp - 0.06, z0 - 0.02), (u1 + 0.02, -0.0005, z1 + 0.02)), ((u0 - 0.02, dp - 0.06, z1), (u1 + 0.02, -0.0005, z1 + 0.02))):
        B.box(a, b, 2, 0.0008, fr)
    bx = lambda a, b, c, e, p, q, m=0, ch=0.003: B.box((a, p, c), (b, q, e), m, ch, fr)
    fw, mu = 0.052, u0 + 0.62
    d0, d1 = dp - 0.066, dp
    bx(u0, u0 + fw, z0, z1, d0, d1)
    bx(u1 - fw, u1, z0, z1, d0, d1)
    bx(u0 + fw, u1 - fw, z0, z0 + fw, d0, d1)
    bx(u0 + fw, u1 - fw, z1 - fw, z1, d0, d1)
    bx(mu - 0.030, mu + 0.030, z0 + fw, z1 - fw, d0, d1)
    G = []
    # the fixed light: a bead round the glass
    def bead(a, b, c, e, q, w=0.016):
        bx(a, a + w, c, e, q - 0.022, q, 0, 0.005)
        bx(b - w, b, c, e, q - 0.022, q, 0, 0.005)
        bx(a + w, b - w, c, c + w, q - 0.022, q, 0, 0.005)
        bx(a + w, b - w, e - w, e, q - 0.022, q, 0, 0.005)
        for s0, s1, r0, r1 in ((a + w, a + w + 0.003, c + w, e - w), (b - w - 0.003, b - w, c + w, e - w), (a + w, b - w, c + w, c + w + 0.003), (a + w, b - w, e - w - 0.003, e - w)):
            bx(s0, s1, r0, r1, q - 0.024, q - 0.0165, 3, 0.0004)                               # black gasket
        G.append((a + w, b - w, c + w, e - w, q - 0.020))
    bead(u0 + fw, mu - 0.030, z0 + fw, z1 - fw, d1 - 0.012)
    # the casement: its own frame, proud of the outer one, and a handle
    a, b, c, e = mu + 0.018, u1 - fw + 0.012, z0 + fw - 0.012, z1 - fw + 0.012
    sw = 0.056
    q = d1 + 0.016
    bx(a, a + sw, c, e, d0 + 0.02, q)
    bx(b - sw, b, c, e, d0 + 0.02, q)
    bx(a + sw, b - sw, c, c + sw, d0 + 0.02, q)
    bx(a + sw, b - sw, e - sw, e, d0 + 0.02, q)
    bead(a + sw, b - sw, c + sw, e - sw, q - 0.006)
    hx, hz = a + 0.026, (c + e) / 2
    bx(hx - 0.015, hx + 0.015, hz - 0.048, hz + 0.026, q, q + 0.010, 0, 0.005)
    B.rod(fr(hx, q + 0.008, hz), fr(hx, q + 0.034, hz), 0.0095, 0.009, 0, 20)
    B.beam(fr(hx, q + 0.032, hz + 0.008), fr(hx, q + 0.038, hz - 0.118), 0.018, 0.012, 0, c=0.005, up=(0, 1, 0))
    B.rod(fr(hx, q + 0.038, hz - 0.003), fr(hx, q + 0.0405, hz - 0.003), 0.0045, None, 4, 12)
    # the board: two coats of gloss too many, its front edge round
    B.box((u0 - 0.045, dp - 0.01, z0 - 0.026), (u1 + 0.045, 0.036, z0), 1, 0.010, fr)
    B.obj("window_frame", [mm.plastic("#D9DAD6", 0.30), mm.gloss("#D8D6CC", 0.5), mm.emulsion("#CDD0C8", 0.15), mm.plastic("#17181A", 0.6), mm.metal("#B6B6B2", 0.3)], shade=True, sharp=32)
    V, Q, uv = [], [], []
    for i, (p, r, s, t, y) in enumerate(G):
        V += [fr(p, y, s), fr(r, y, s), fr(r, y, t), fr(p, y, t)]
        Q.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
        k = (r - p) / (t - s)
        uv += [(0, 0), (k, 0), (k, 1), (0, 1)]
    return g.obj("window_panes", g.mesh("window_panes", V, Q, mats=pane(), uv=uv))


def _hang(x0, x1, ztop, zbot, folds, seed, air=0.0, flare=0.03):
    """A pleated curtain as a grid: pencil pleats at the tape run together into deep folds that wander as they fall.
    air: how far the hem has swung into the room."""
    nu, nv = folds * 26, 110
    N = Noise(seed)
    u, t = np.linspace(0, 1, nu), np.concatenate([np.linspace(0, 0.10, 24)[:-1], np.linspace(0.10, 1.0, nv - 23)])
    Ug, T = np.meshgrid(u, t, indexing="ij")
    wand = 0.040 * (N.fbm(Ug * 2.1 + 5, T * 1.1, 2) - 0.5) * smooth(0.04, 0.6, T)
    ph = 2 * math.pi * folds * (Ug + wand)
    amp = 0.55 + 0.75 * N.at(Ug * folds + 3.3, T * 0.8 + 1)
    A = np.interp(t, (0, 0.03, 0.06, 0.16, 0.5, 1.0), (0.013, 0.010, 0.011, 0.026, 0.038, 0.043))[None]
    body = np.sin(ph) + 0.22 * np.sin(2 * ph + 1.1) + 0.10 * np.sin(3 * ph + 0.4)
    pen = np.interp(t, (0, 0.05, 0.14), (1.0, 1.0, 0.0))[None]
    dep = A * (body * amp * (1 - 0.75 * pen) + np.sin(3 * ph) * 0.8 * pen)
    w = (x1 - x0) / folds
    X = x0 + (x1 - x0) * Ug + w * (0.17 * (1 - pen)) * np.sin(2 * ph + 0.3) * amp
    X = X + (Ug - 0.5) * flare * T ** 1.5 * 2
    Z = ztop - (ztop - zbot) * T + 0.006 * (N.fbm(Ug * 4, T * 0 + 2, 2) - 0.5) * T
    if air:
        g1 = smooth(0.12, 1.0, T) ** 1.4
        dep = dep + air * g1 * (0.75 + 0.5 * np.sin(Ug * 3.0 + 0.6)) + air * 0.18 * g1 * np.sin(Ug * 9 - T * 4)
        Z = Z + 0.22 * np.abs(air) * g1 ** 2
        X = X + air * 0.20 * g1 * np.sin(T * 3)
    return X, dep, Z, Ug, T, body


def curtains(m=None):
    """Two short curtains on a thin pole, drawn back, the right one not quite as far. Each has a shape key "air": the draught
    from an old window (0 still, 1 the hem 9 cm into the room)."""
    out = []
    y, zp = D - 0.088, 2.128
    for nm, x0, x1, folds, seed in (("curtain_left", 0.545, 0.945, 7, 51), ("curtain_right", 1.765, 2.265, 8, 52)):
        L = 2.095 - 0.735
        X, d, Z, Ug, T, body = _hang(x0, x1, 2.100, 0.735, folds, seed)
        V = np.stack([X, y - d, Z], -1).reshape(-1, 3)
        uv = np.stack([Ug * folds * 0.30, (1 - T) * L], -1).reshape(-1, 2)
        o = g.obj(nm, g.mesh(nm, V, g.grid_quads(*X.shape), mats=m or drape_cloth(), uv=uv, shade=True, attrs=dict(fold=np.clip(0.5 - 0.5 * body, 0, 1).ravel())))
        o.shape_key_add(name="still")
        X, d, Z, *_ = _hang(x0, x1, 2.100, 0.735, folds, seed, 0.09)
        k = o.shape_key_add(name="air")
        k.data.foreach_set("co", np.stack([X, y - d, Z], -1).astype(np.float32).ravel())
        k.value = 0.10 if nm.endswith("right") else 0.0
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0016
        out.append(o)
        for i in range(folds + 1):                                                            # rings on the pole
            xr = x0 + 0.01 + (x1 - x0 - 0.02) * i / folds + 0.004 * math.sin(i * 2.3)
            a = np.linspace(0, 2 * math.pi, 29)[:-1]
            sw = 0.16 * math.sin(i * 1.9 + seed)
            P = np.stack([xr + 0.0165 * np.sin(a) * sw, y + 0.0165 * np.cos(a), zp - 0.0064 + 0.0165 * np.sin(a)], 1)
            g.tube("curtain_ring", P, 0.0017, mm.metal("#9D9B94", 0.3), closed=True, res=2)
    B = Parts(96)
    B.rod((0.470, y, zp), (2.345, y, zp), 0.0085, None, 0, 20)
    for x, s in ((0.470, -1), (2.345, 1)):
        B.rod((x, y, zp), (x + s * 0.010, y, zp), 0.0125, 0.0125, 0, 20)
        B.rod((x + s * 0.010, y, zp), (x + s * 0.024, y, zp), 0.0125, 0.006, 0, 20)
    for x in (0.505, 2.310):
        B.rod((x, D, zp), (x, y, zp), 0.0055, None, 0, 14)
        B.rod((x, D - 0.004, zp), (x, D, zp), 0.021, None, 0, 24)
    B.obj("curtain_pole", mm.metal("#A5A29A", 0.28), shade=True, sharp=32)
    return out


def snib(fr, u0, u1):
    """What the room side of the door has: a turn to lock it."""
    B = Parts(97)
    k = u1 - 0.055 - 0.003
    z = 1.235
    B.rod(fr(k, -0.003, z), fr(k, 0.004, z), 0.021, None, 0, 30)
    B.rod(fr(k, 0.004, z), fr(k, 0.012, z), 0.0095, 0.0085, 0, 20)
    B.beam(fr(k - 0.014, 0.016, z + 0.004), fr(k + 0.014, 0.016, z - 0.004), 0.008, 0.009, 0, c=0.003, up=(0, 1, 0))
    B.obj("door_turn", mm.metal("#B3AFA4", 0.30), shade=True, sharp=32)


def heating(x0=0.93, x1=1.83, z0=0.150, z1=0.590):
    """The radiator under the window, as in every such room, with a thermostat head on one valve."""
    o = hs.radiator(0.0, x0, x1, z0, z1)
    o.name, o.rotation_euler, o.location = "room_radiator", (0, 0, -math.pi / 2), (0, D, 0)      # built along a wall at the left; turned to the window wall
    B = Parts(99)
    x, y = x1 + 0.030, D - 0.050
    B.rod((x, y, z0 + 0.082), (x, y, z0 + 0.098), 0.0150, 0.0150, 1, 26)
    B.rod((x, y, z0 + 0.098), (x, y, z0 + 0.104), 0.0195, 0.0215, 0, 30)
    B.rod((x, y, z0 + 0.104), (x, y, z0 + 0.158), 0.0215, 0.0205, 0, 30)
    B.rod((x, y, z0 + 0.158), (x, y, z0 + 0.170), 0.0205, 0.0140, 0, 30)
    for i in range(18):                                                                       # the ribs one turns it by
        a = 2 * math.pi * i / 18
        B.beam((x + 0.0210 * math.cos(a), y + 0.0210 * math.sin(a), z0 + 0.110), (x + 0.0204 * math.cos(a), y + 0.0204 * math.sin(a), z0 + 0.155), 0.0034, 0.0034, 0, c=0.0010)
    B.obj("radiator_thermostat", [mm.plastic("#D6D3C8", 0.34), mm.metal("#A8A59B", 0.3)], shade=True, sharp=35)
    return o


def socket(y=2.925, z=0.305):
    """A double switched socket low on the wall beside the cabinet, the lamp's plug in it (square pins, its flex leaving downwards)."""
    B = Parts(100)
    fr = Frame((0, y, z), (0, 1, 0), (1, 0, 0))
    bx = lambda a, b, c, e, p, q, m=0, ch=0.003: B.box((a, p, c), (b, q, e), m, ch, fr)
    bx(-0.073, 0.073, -0.043, 0.043, 0.0, 0.0092)
    for s in (-1, 1):
        u = s * 0.0375
        bx(u - s * 0.0165 - 0.0052, u - s * 0.0165 + 0.0052, 0.0165, 0.0345, 0.0085, 0.0128, 0, 0.0012)   # its rocker
        if s > 0:
            for du, dz, a, b in ((0.0, 0.0180, 0.0016, 0.0040), (-0.011, -0.0060, 0.0032, 0.0016), (0.011, -0.0060, 0.0032, 0.0016)):
                bx(u + du - a, u + du + a, dz - b, dz + b, 0.0085, 0.0094, 1, 0.0002)
    for u in (-0.060, 0.060):
        B.rod(fr(u, 0.0088, 0.0), fr(u, 0.0100, 0.0), 0.0032, None, 2, 12)
    u = -0.0375                                                                               # the plug: a flat block, wider at its foot
    bx(u - 0.0245, u + 0.0245, -0.0310, 0.0120, 0.0090, 0.0270, 3, 0.0050)
    bx(u - 0.0170, u + 0.0170, -0.0250, 0.0060, 0.0265, 0.0310, 3, 0.0030)
    B.obj("room_socket", [mm.plastic("#D8D5C8", 0.34), mm.plastic("#101010", 0.6), mm.metal("#A9A69A", 0.35), mm.plastic("#CFCBBE", 0.42)], shade=True, sharp=32)
    p = fr(u, 0.018, -0.031)
    pts = [p, p + (0.001, -0.001, -0.030), p + (0.013, -0.008, -0.110), p + (0.019, -0.024, -0.185), p + (0.016, -0.042, -0.203), p + (0.004, -0.062, -0.186), p + (-0.010, -0.080, -0.155), p + (-0.0125, -0.105, -0.130), p + (-0.0125, -0.270, -0.060)]     # a slack loop, then up over the skirting and behind the cabinet
    g.tube("lamp_flex_low", g.spline([tuple(q) for q in pts], 12, False), 0.0027, mm.plastic("#C9C3B2", 0.45), res=3)


def switch(fr, u, z=1.105):
    B = Parts(98)
    B.box((u - 0.043, 0.0, z - 0.043), (u + 0.043, 0.0095, z + 0.043), 0, 0.003, fr)
    B.box((u - 0.012, 0.009, z - 0.014), (u + 0.012, 0.0142, z + 0.014), 0, 0.002, fr)
    for s in (-1, 1):
        B.rod(fr(u + s * 0.030, 0.009, z), fr(u + s * 0.030, 0.0102, z), 0.0032, None, 1, 12)
    B.obj("switch", [mm.plastic("#D5D1C2", 0.34), mm.metal("#A9A69A", 0.35)], shade=True, sharp=32)
