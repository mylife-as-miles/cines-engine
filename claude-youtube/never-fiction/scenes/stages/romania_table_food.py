"""romania_table's food, as a family in the south of Romania has it at Christmas: cabbage rolls (sarmale) with polenta and sour cream, a
round house loaf, the sweet braided loaf with walnuts and cocoa (cozonac) cut open, oranges, walnuts.

Every thing is built at its own origin, foot at z = 0. Nothing is perfect: crusts are cracked and floured, one orange is half eaten,
crumbs lie where bread was broken.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_shape as sh
from romania_table_kit import M, smooth, fractal, noise
from romania_table_ware import k_plain


# ---------------------------------------------------------------- materials
def crust():
    """A baked crust: dark where it met the fire, straw at the sides, split where it rose, flour left in the hollows."""
    m, nt, b = k.new("crust")
    o = k.obj(nt)
    _, _, z = k.xyz(nt, o)
    t = k.tone(nt)                                                 # 0 in a crack .. 1 on the top
    n, f = k.nz(nt, o, 34.0, 5, 0.62), k.nz(nt, o, 190.0, 4, 0.65)
    c = k.mix(nt, k.ramp(nt, k.add(nt, t, k.mul(nt, k.sub(nt, n, 0.5), 0.9)), 0.25, 0.90), (0.430, 0.225, 0.082), (0.140, 0.046, 0.0135))
    c = k.mix(nt, k.ramp(nt, t, 0.20, 0.02), c, (0.560, 0.390, 0.205))
    c = k.mix(nt, k.ramp(nt, f, 0.56, 0.74, 0.0, 0.5), c, (0.085, 0.028, 0.009))
    flour = k.mul(nt, k.ramp(nt, k.nz(nt, o, 15.0, 4, 0.7), 0.47, 0.64), k.ramp(nt, f, 0.58, 0.38, 0.05, 1.0))
    c = k.mix(nt, k.mul(nt, flour, 0.50), c, (0.660, 0.580, 0.460))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, n, 0.3, 0.7, 0.44, 0.66), k.mul(nt, flour, 0.25)), b.inputs["Roughness"])
    k.set_(b, spec=0.35)
    k.bump(nt, b, k.add(nt, k.mul(nt, n, 0.8), k.mul(nt, f, 0.35)), 0.65, 0.0028)
    return m


def sweet_crust():
    """A baked, egg-washed crust: a warm middle brown, straw on the edges where a strand rose out of its fold, dark down in the fold; fine bumps, pores
    and small cracks; the gloss only where the brush went, on the top. `tone`: 0 in a fold .. 1 on a strand's back."""
    m, nt, b = k.new("sweet crust")
    o = k.obj(nt)
    t = k.tone(nt)
    _, _, z = k.xyz(nt, o)
    n, f, big = k.nz(nt, o, 30.0, 5, 0.6), k.nz(nt, o, 230.0, 3, 0.6), k.nz(nt, o, 11.0, 3, 0.6)
    q = k.add(nt, t, k.mul(nt, k.sub(nt, n, 0.5), 0.45))
    c = k.mix(nt, k.ramp(nt, q, 0.05, 0.24), (0.120, 0.038, 0.0115), (0.560, 0.290, 0.095))
    c = k.mix(nt, k.ramp(nt, q, 0.30, 0.66), c, (0.335, 0.128, 0.0365))
    c = k.mix(nt, k.ramp(nt, q, 0.74, 1.05, 0.0, 0.75), c, (0.205, 0.066, 0.0185))
    c = k.mix(nt, k.ramp(nt, big, 0.50, 0.66, 0.0, 0.60), c, (0.460, 0.215, 0.070))            # it did not brown evenly
    c = k.mix(nt, k.ramp(nt, f, 0.57, 0.72, 0.0, 0.55), c, (0.100, 0.032, 0.0110))
    v = k.node(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v.inputs["Scale"].default_value = 62.0
    w = k.node(nt, "ShaderNodeVectorMath", operation="ADD")
    wn = k.node(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 55.0
    ws = k.node(nt, "ShaderNodeVectorMath", operation="SCALE")
    ws.inputs["Scale"].default_value = 0.018
    nt.links.new(o, wn.inputs["Vector"])
    nt.links.new(wn.outputs["Color"], ws.inputs[0])
    nt.links.new(o, w.inputs[0])
    nt.links.new(ws.outputs[0], w.inputs[1])
    nt.links.new(w.outputs[0], v.inputs["Vector"])
    crack = k.mul(nt, k.ramp(nt, v.outputs["Distance"], 0.050, 0.010), k.ramp(nt, k.nz(nt, o, 24.0, 2), 0.50, 0.60))
    c = k.mix(nt, k.mul(nt, crack, 0.65), c, (0.560, 0.330, 0.135))                          # the crumb shows through a crack
    k.put(nt, c, b.inputs["Base Color"])
    wash = k.mul(nt, k.ramp(nt, z, 0.086, 0.102, soft=True), k.ramp(nt, t, 0.35, 0.75, soft=True))
    wash = k.mul(nt, wash, k.ramp(nt, k.nz(nt, o, 46.0, 3), 0.36, 0.56, 0.35, 1.0))
    k.put(nt, k.add(nt, k.ramp(nt, n, 0.3, 0.7, 0.52, 0.72), k.mul(nt, wash, -0.20)), b.inputs["Roughness"])
    k.put(nt, k.mul(nt, wash, 0.30), b.inputs["Coat Weight"])
    k.set_(b, spec=0.36, coat_rough=0.26)
    k.bump(nt, b, k.sub(nt, k.add(nt, n, k.mul(nt, f, 0.55)), k.mul(nt, crack, 0.45)), 0.70, 0.0026)
    return m


def cut(name, pic, w, h):
    """A cut face, its picture laid over the thing's own x, z (its foot 1 cm above the picture's lower edge)."""
    m, nt, b = k.new(name)
    uv = k.uvs(nt)
    c, _ = k.image(nt, pic, uv, extend="EXTEND")
    g, _ = k.image(nt, pic + "_h", uv, data=True, extend="EXTEND")
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.84, spec=0.20, sss=0.30, sss_scale=0.004)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.3)
    k.bump(nt, b, g, 0.65, 0.0014)
    return m


def peel():
    """Orange peel: pores, oil that shines between them, a green tinge at the stalk, light that goes a little way in."""
    m, nt, b = k.new("orange peel")
    o = k.obj(nt)
    _, _, z = k.xyz(nt, o)
    r = k.rand(nt)
    slow = k.nz(nt, o, 24.0, 3, 0.6, offset=r)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), (0.700, 0.185, 0.0125), (0.800, 0.270, 0.022))
    c = k.mix(nt, k.ramp(nt, r, 0.0, 1.0, 0.0, 0.35), c, (0.780, 0.330, 0.030))
    c = k.mix(nt, k.ramp(nt, k.add(nt, z, k.mul(nt, k.sub(nt, slow, 0.5), 0.012)), 0.0290, 0.0365, 0.0, 0.5), c, (0.420, 0.300, 0.040))
    pit = k.cells(nt, k.moved(nt, o, loc=(0.3, 0.1, 0.7)), 610.0)   # pores 1.6 mm apart, some deeper than others, little hills between them
    hill = k.nz(nt, o, 170.0, 3, 0.55, offset=r)
    c = k.mix(nt, k.ramp(nt, pit, 0.30, 0.05, 0.0, 0.55), c, (0.500, 0.110, 0.007))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, hill, 0.32, 0.68, 0.36, 0.54), k.ramp(nt, pit, 0.30, 0.05, 0.0, 0.16)), b.inputs["Roughness"])
    k.set_(b, spec=0.45, sss=0.35, sss_scale=0.004)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.08)
    w = k.bump(nt, None, hill, 0.45, 0.0016, under=k.bump(nt, None, slow, 0.45, 0.004))
    k.bump(nt, b, k.ramp(nt, pit, 0.0, 0.46, soft=True), 0.95, 0.00095, under=w)
    return m


def flesh():
    """A segment in its skin: the juice shows through, white threads of pith along the back."""
    m, nt, b = k.new("orange flesh")
    o = k.obj(nt)
    n, th = k.nz(nt, o, 150.0, 4, 0.62, stretch=(1, 1, 0.30)), k.nz(nt, o, 260.0, 3, 0.7, stretch=(1, 1, 0.10))
    x, y, _ = k.xyz(nt, o)
    r = k.math_(nt, "SQRT", k.add(nt, k.mul(nt, x, x), k.mul(nt, y, y)))
    c = k.mix(nt, k.ramp(nt, n, 0.35, 0.65), (0.640, 0.145, 0.0085), (0.780, 0.270, 0.026))
    c = k.mix(nt, k.mul(nt, k.ramp(nt, th, 0.57, 0.66), k.ramp(nt, r, 0.008, 0.024, 0.15, 0.75)), c, (0.800, 0.620, 0.400))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, 0.28, 0.46), b.inputs["Roughness"])
    k.set_(b, spec=0.45, sss=0.35, sss_scale=0.005)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.04)
    k.bump(nt, b, k.add(nt, n, k.mul(nt, th, 0.6)), 0.55, 0.0011)
    return m


def nutshell():
    m, nt, b = k.new("walnut shell")
    o = k.obj(nt)
    t, r = k.tone(nt), k.rand(nt)
    n, f = k.nz(nt, o, 130.0, 5, 0.65, offset=r), k.nz(nt, o, 42.0, 3, 0.6, offset=r)
    c = k.mix(nt, k.ramp(nt, k.add(nt, t, k.mul(nt, k.sub(nt, n, 0.5), 0.6)), 0.10, 0.75), (0.115, 0.055, 0.022), (0.430, 0.270, 0.130))
    c = k.mix(nt, k.ramp(nt, f, 0.5, 0.75, 0.0, 0.35), c, (0.240, 0.125, 0.055))
    k.put(nt, k.shade(nt, c, k.ramp(nt, r, 0, 1, 0.78, 1.15)), b.inputs["Base Color"])
    k.set_(b, rough=0.58, spec=0.35)
    k.bump(nt, b, n, 0.6, 0.0009)
    return m


def leafroll():
    """A cabbage leaf that has simmered four hours: olive going to amber, half clear, slick with tomato and fat, its veins pale."""
    m, nt, b = k.new("cabbage roll")
    o = k.obj(nt)
    t, r = k.tone(nt), k.rand(nt)
    n, f = k.nz(nt, o, 46.0, 4, 0.6, offset=r), k.nz(nt, o, 210.0, 3, 0.6, offset=r)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.250, 0.185, 0.035), (0.370, 0.230, 0.055))
    c = k.mix(nt, k.ramp(nt, k.add(nt, k.mul(nt, r, 0.5), n), 0.62, 1.0, 0.0, 0.8), c, (0.270, 0.088, 0.016))
    c = k.mix(nt, k.ramp(nt, t, 0.55, 1.0, 0.0, 0.6), c, (0.560, 0.430, 0.170))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, f, 0.3, 0.7, 0.18, 0.36), b.inputs["Roughness"])
    k.set_(b, spec=0.5, sss=0.35, sss_scale=0.006, coat=0.5, coat_rough=0.12)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.55, 0.15)
    k.bump(nt, b, k.add(nt, n, k.mul(nt, f, 0.35)), 0.45, 0.0016)
    return m


def polenta():
    m, nt, b = k.new("polenta")
    o = k.obj(nt)
    n, f = k.nz(nt, o, 40.0, 4, 0.6), k.nz(nt, o, 620.0, 3, 0.7)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.640, 0.360, 0.042), (0.740, 0.470, 0.080))
    c = k.mix(nt, k.ramp(nt, f, 0.58, 0.70, 0.0, 0.55), c, (0.780, 0.560, 0.190))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, 0.42, 0.60), b.inputs["Roughness"])
    k.set_(b, spec=0.4, sss=0.4, sss_scale=0.006)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.15)
    k.bump(nt, b, k.add(nt, n, k.mul(nt, f, 0.35)), 0.5, 0.0016)
    return m


def wet(name, rgb, rgb2, rough=0.16, sss=0.2, scale=30.0, dist=0.002):
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n = k.nz(nt, o, scale, 4, 0.6)
    k.put(nt, k.mix(nt, k.ramp(nt, n, 0.35, 0.66), rgb, rgb2), b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, rough, rough + 0.14), b.inputs["Roughness"])
    k.set_(b, spec=0.5, sss=sss, sss_scale=0.005)
    k.bump(nt, b, n, 0.5, dist)
    return m


def materials():
    k.textures(["sweet_cut", "bread_cut"])
    M.update({
        "crust": crust(), "sweet crust": sweet_crust(), "bread cut": cut("bread cut", "bread_cut", 0.26, 0.13), "sweet cut": cut("sweet cut", "sweet_cut", 0.15, 0.14),
        "peel": peel(), "flesh": flesh(), "pith": k_plain("pith", (0.700, 0.600, 0.420), 0.75, var=0.08), "shell": nutshell(), "stalk": k_plain("stalk", (0.110, 0.130, 0.040), 0.7),
        "kernel": k_plain("walnut kernel", (0.400, 0.235, 0.095), 0.55, var=0.35, scale=160.0, bump=0.6, dist=0.0012), "roll": leafroll(), "polenta": polenta(),
        "sauce": wet("tomato sauce", (0.240, 0.030, 0.006), (0.400, 0.095, 0.015), 0.10), "cream": wet("sour cream", (0.780, 0.740, 0.640), (0.800, 0.765, 0.680), 0.24, 0.5, 18.0, 0.004),
        "dill": k_plain("dill", (0.050, 0.105, 0.022), 0.6), "crumb": k_plain("crumb", (0.720, 0.540, 0.300), 0.85, var=0.3, scale=500.0), "sugar": k_plain("sugar", (0.800, 0.780, 0.740), 0.35),
        "crumb dark": k_plain("crumb dark", (0.190, 0.080, 0.028), 0.8, var=0.4, scale=500.0)})


# ---------------------------------------------------------------- loaves
def _disc(P, uv, rings=6):
    """A flat cut face inside the closed line P (n, 3), its picture coordinates following `uv` (n, 2)."""
    n = len(P)
    c, cu = P.mean(0), uv.mean(0)
    q = np.linspace(1, 0, rings + 1)[:-1]
    V = np.concatenate([c + (P - c) * s for s in q] + [c[None]])
    T = np.concatenate([cu + (uv - cu) * s for s in q] + [cu[None]])
    i = np.arange(n)
    last = (rings - 1) * n
    F = [k.grid_faces(n, rings, wrap=True), np.stack([last + i, last + (i + 1) % n, np.full(n, rings * n)], 1).astype(np.int32)]
    return V, F, T


def _pic(P2, w, h):
    return np.stack([P2[:, 0] / w + 0.5, (P2[:, 1] + 0.010) / h], 1)


def _flip(F):
    return [f[:, ::-1] for f in F]


def bread_half(name, parent):
    """Half of the round loaf: it stands on its foot, the cut toward -y."""
    O = sh.bread_outline(132)
    R, rows = 0.118, 34
    V, T = [], []
    for j in range(rows):
        q = math.sin(0.5 * math.pi * j / (rows - 1))
        s = math.sqrt(max(0.0, 1 - q * q))
        y = q * R * 1.02
        x = O[:, 0] * max(s, 0.02)
        z = O[:, 1] * (0.25 + 0.75 * s ** 0.72) + (1 - s ** 0.72) * 0.018
        P = np.stack([x, np.full(len(O), y), z], 1)
        up = smooth((O[:, 1] - 0.030) / 0.060)
        a = np.arctan2(P[:, 0], P[:, 1] + 0.05)
        crack = np.minimum(np.abs(fractal(a * 2.3 + 3, P[:, 2] / 0.05 + P[:, 1] / 0.04, 401, 2)) * 5.0, 1.0)
        lift = up * (0.0036 * fractal(P[:, 0] / 0.030, P[:, 1] / 0.030, 402, 3) - 0.0045 * (1 - crack) ** 2)
        # the baker's cut across the top, opened in the oven
        sl = np.abs(P[:, 0] + 0.35 * P[:, 1] - 0.016)
        slash = np.exp(-(sl / 0.0105) ** 2) * smooth((O[:, 1] - 0.075) / 0.02)
        P[:, 2] += lift - 0.0060 * slash + 0.0050 * np.exp(-((sl - 0.018) / 0.007) ** 2) * smooth((O[:, 1] - 0.075) / 0.02)
        V.append(P)
        T.append(np.clip(0.25 + 0.75 * up, 0, 1) * (1 - 0.75 * (1 - crack) ** 2) * (1 - 0.8 * slash))
    n = len(O)
    k.mesh(name, np.concatenate(V), k.grid_faces(n, rows, wrap=True)[:, ::-1], M["crust"], parent=parent, tone=np.concatenate(T))
    Vd, Fd, Td = _disc(V[0], _pic(O, 0.26, 0.13))
    k.mesh(name + "_cut", Vd, Fd, M["bread cut"], uv=Td, parent=parent)


def slice_(name, outline, t, w, h, cut_m, crust_m, parent, bend=0.0, seed=1, bite=None):
    """A slice standing in x, z, its thickness along y from 0 to t."""
    O = outline.copy()
    if bite is not None:                                           # somebody's teeth
        bx, bz, r = bite
        d = np.hypot(O[:, 0] - bx, O[:, 1] - bz)
        an = np.arctan2(O[:, 1] - bz, O[:, 0] - bx)
        rr = r * (1 + 0.06 * np.abs(np.sin(an * 7)))
        f = d < rr
        O[f] = np.array((bx, bz)) + (O[f] - (bx, bz)) / np.maximum(d[f, None], 1e-5) * rr[f, None]
    n = len(O)
    rows = [np.stack([O[:, 0] * s, np.full(n, y), O[:, 1] * s + (1 - s) * 0.04], 1) for y, s in ((0.0, 0.992), (0.0012, 1.0), (t * 0.5, 1.006), (t - 0.0012, 1.0), (t, 0.992))]
    for r in rows:
        r[:, 1] += bend * (r[:, 2] / 0.1) ** 2 + 0.0008 * fractal(r[:, 0] / 0.03, r[:, 2] / 0.03, seed, 2)
    tone = np.tile(smooth((O[:, 1] - 0.02) / 0.06), 5)
    k.mesh(name, np.concatenate(rows), k.grid_faces(n, 5, wrap=True)[:, ::-1], M[crust_m], parent=parent, tone=tone)
    uv = _pic(O, w, h)
    for s, r in ((0, rows[0]), (1, rows[-1])):
        V, F, T = _disc(r, uv)
        if s:
            T = np.stack([1 - T[:, 0], T[:, 1]], 1)
        k.mesh(f"{name}_face{s}", V, F if s == 0 else _flip(F), M[cut_m], uv=T, parent=parent)


def sweet_loaf(name, parent, L=0.205):
    """What is left of the sweet loaf: plaited on top, straight where the tin held it, the cut toward -y."""
    O = sh.loaf_outline(260)
    n, rows = len(O), 300
    seg = np.linalg.norm(np.roll(O, -1, 0) - O, axis=1)
    run = np.concatenate([[0.0], np.cumsum(seg)[:-1]])
    i0 = int(np.argmin(np.abs(O[:, 0]) + 10 * (O[:, 1] < 0.06)))
    a = run - run[i0]
    a = (a + seg.sum() / 2) % seg.sum() - seg.sum() / 2            # how far round from the middle of the top, left and right
    out = np.stack([np.roll(O[:, 1], -1) - np.roll(O[:, 1], 1), np.roll(O[:, 0], 1) - np.roll(O[:, 0], -1)], 1)
    out /= np.linalg.norm(out, axis=1)[:, None] + 1e-9
    V, T = [], []
    for j in range(rows):
        y = L * j / (rows - 1)
        end = smooth((L - y) / 0.030)
        x, z = O[:, 0], O[:, 1]
        # a plait: a strand comes over from the left, then one from the right, each a pillow that dives under the next; they rose out of the tin and ran a little way down its side
        mid = a - 0.0065 * math.sin(2 * math.pi * y / 0.047 + 0.6)
        side = (mid > 0).astype(np.float64)
        ph = (y + 0.62 * np.abs(mid) + 0.0030 * fractal(a / 0.03, np.full(n, y) / 0.04, 413, 2)) / 0.047 + 0.5 * side + 0.15
        q = ph - np.floor(ph)
        wide_ = 0.90 + 0.12 * np.sin(np.floor(ph) * 2.3 + side)    # no two alike
        pil = np.clip(1 - np.abs(2 * q - 1) ** 2.6, 0, 1) ** 0.5
        pil = pil * np.clip(1 - np.exp(-(np.abs(mid) / 0.0055) ** 1.4), 0, 1)
        up = smooth((z - 0.040) / 0.045)                           # below the tin's rim only a trace of them is left
        h = (0.0125 * wide_ * pil - 0.0045) * (0.10 + 0.90 * up) + 0.0035 * smooth((z - 0.050) / 0.014) * (1 - 0.4 * up)
        h = h + 0.0011 * fractal(a / 0.013, np.full(n, y) / 0.013, 411, 3) * (0.4 + 0.6 * up) + 0.0016 * fractal(a / 0.05, np.full(n, y) / 0.05, 414, 2)
        h = h * smooth(y / 0.003 + 0.25) * smooth((z - 0.001) / 0.006)
        px, pz = x + out[:, 0] * h, z + out[:, 1] * h
        P = np.stack([px * (0.90 + 0.10 * end ** 0.5), np.full(n, y), np.maximum(pz, 0.0) * (0.84 + 0.16 * end ** 0.5)], 1)
        V.append(P)
        T.append(np.clip(pil * (0.25 + 0.75 * up) + 0.52 * (1 - up), 0, 1))
    k.mesh(name, np.concatenate(V), k.grid_faces(n, rows, wrap=True)[:, ::-1], M["sweet crust"], parent=parent, tone=np.concatenate(T))
    Vd, Fd, Td = _disc(V[0], _pic(O, 0.15, 0.14), 8)
    k.mesh(name + "_cut", Vd, Fd, M["sweet cut"], uv=Td, parent=parent)
    c = V[-1].mean(0) + (0, 0.004, 0)
    i = np.arange(n)
    k.mesh(name + "_end", np.concatenate([V[-1], c[None]]), [np.stack([(i + 1) % n, i, np.full(n, n)], 1).astype(np.int32)], M["sweet crust"], parent=parent, tone=np.full(n + 1, 0.5))
    # coarse sugar and chopped walnuts that stayed on the crust
    rng = np.random.default_rng(3)
    A = np.array(V)
    grains, nuts = [], []
    while len(grains) < 320 or len(nuts) < 46:
        j, i = rng.integers(8, rows - 8), rng.integers(0, n)
        p = A[j, i]
        if p[2] < 0.094 or O[i, 1] < 0.092:
            continue
        big = len(grains) >= 320
        s = rng.uniform(0.0016, 0.0034) if big else rng.uniform(0.0005, 0.0010)
        q = k.block_geo((s, s * rng.uniform(0.6, 1), s * rng.uniform(0.5, 1)), p + (0, 0, s * 0.3), tuple(rng.uniform(0, 3, 3)))
        (nuts if big else grains).append(q)
    k.mesh(name + "_sugar", *k.join(grains), M["sugar"], False, parent=parent)
    k.soften(k.mesh(name + "_nuts", *k.join(nuts), M["kernel"], False, parent=parent), 0.0004, 2)


# ---------------------------------------------------------------- fruit, nuts
def orange(name, loc, r=0.037, rot=(0.3, 0.2, 0.0), parent=None, seed=1):
    V, F = k.ball_geo(1.0, 72, 48)
    u = V / np.linalg.norm(V, axis=1, keepdims=True)
    a = np.arctan2(u[:, 1], u[:, 0])
    d = 1 + 0.020 * fractal(u[:, 0] * 1.7 + seed, u[:, 1] * 1.7 + u[:, 2], 420 + seed, 2) + 0.007 * fractal(u[:, 0] * 5.0 + seed, u[:, 1] * 5.0 + u[:, 2] * 4.0, 460 + seed, 3) - 0.045 * np.exp(-((1 - u[:, 2]) / 0.012)) * (1 + 0.2 * np.cos(5 * a)) - 0.02 * np.exp(-((1 + u[:, 2]) / 0.006))
    P = u * d[:, None] * np.array((1.0, 1.0, 0.95)) * 0.037
    ob = k.mesh(name, P, F, M["peel"], parent=parent)
    ob.location, ob.rotation_euler, ob.scale = loc, rot, (r / 0.037,) * 3
    s = k.mesh(name + "_stalk", *k.lathe_geo([(0.0, 0.0345), (0.0016, 0.0344), (0.0026, 0.0336), (0.0030, 0.0328)], 10, jitter=lambda a, z: 1 + 0.25 * np.cos(5 * a)), M["stalk"], parent=ob)
    return ob


def segment_geo(w=0.30, r=0.030):
    """One segment of a peeled orange: the axis of the fruit along z, its back toward +x."""
    nl, na = 22, 16
    V = []
    for t in np.linspace(-0.5 * np.pi * 0.985, 0.5 * np.pi * 0.985, nl):
        c, s = math.cos(t), math.sin(t)
        ph = np.linspace(-1, 1, na)
        rr = r * c ** 0.85 * (1 - 0.045 * np.abs(ph) ** 5)
        arc = np.stack([rr * np.cos(ph * w), rr * np.sin(ph * w)], 1)
        inn = np.array([(0.0035 * c + 0.16 * rr[0], 0.05 * rr[0]), (0.0030 * c + 0.05 * rr[0], 0.0), (0.0035 * c + 0.16 * rr[0], -0.05 * rr[0])])
        q = np.concatenate([arc, inn])
        V.append(np.column_stack([q, np.full(len(q), r * 0.94 * s)]))
    n = na + 3
    return np.concatenate(V), [k.grid_faces(n, nl, wrap=True), np.arange(n)[::-1][None].astype(np.int32), (np.arange(n) + (nl - 1) * n)[None].astype(np.int32)]


def segment(name, loc, rot, parent=None):
    return k.subdiv(_at(k.mesh(name, *segment_geo(), M["flesh"], parent=parent), loc, rot))


def _at(ob, loc, rot=(0, 0, 0), scale=1.0):
    ob.location, ob.rotation_euler = loc, rot
    ob.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return ob


def peel_piece(name, loc, rot, size=0.9, seed=1, parent=None, curl=1.0):
    """A torn piece of peel, pith side and bright side."""
    rng = np.random.default_rng(seed)
    na, nr = 44, 9
    a, q = np.meshgrid(np.linspace(0, 2 * np.pi, na, endpoint=False), np.linspace(0, 1, nr))
    edge = size * (0.55 + 0.18 * np.cos(2 * a + rng.uniform(0, 6)) + 0.10 * np.cos(3 * a + rng.uniform(0, 6)) + 0.05 * np.cos(7 * a + rng.uniform(0, 6)))
    t = q * edge
    R = 0.037 / curl

    def face(r, lift):
        s = t / 1.0 * curl
        return np.stack([r * np.sin(s) * np.cos(a), r * np.sin(s) * np.sin(a), R - r * np.cos(s) + lift * 0], -1).reshape(-1, 3)
    out, inn = face(R, 0), face(R - 0.0032, 0)
    F = k.grid_faces(na, nr, wrap=True)
    h = k.empty(name + "_at", loc, parent=parent)
    h.rotation_euler = rot
    ob = k.mesh(name, out, F[:, ::-1], M["peel"], parent=h)
    e = np.arange(na) + (nr - 1) * na
    V = np.concatenate([inn, out[e]])
    i = np.arange(na)
    k.mesh(name + "_pith", V, [np.concatenate([F, np.stack([e, e[(i + 1) % na], na * nr + (i + 1) % na, na * nr + i], 1)])], M["pith"], parent=h)
    return h


def walnut_geo(seed=1, half=False):
    V, F = k.ball_geo(1.0, 80, 52)
    u = V / np.linalg.norm(V, axis=1, keepdims=True)
    x, y, z = u.T
    ridge = np.exp(-(y / 0.075) ** 2)                              # the seam runs round in the x, z plane
    a = np.arctan2(y, x)
    w1 = 1 - np.abs(fractal(x * 2.6 + seed + 2.1 * y, z * 2.1 + 1.7 * y, 430 + seed, 3)) * 2.4
    w2 = 1 - np.abs(fractal(x * 5.5 - y * 4 + seed, z * 3.9 + y * 3, 440 + seed, 2)) * 2.2
    g = 0.050 * np.clip(w1, 0, 1) + 0.025 * np.clip(w2, 0, 1)
    d = 1 + g * (1 - 0.6 * ridge) + 0.070 * ridge + 0.10 * np.exp(-((1 - z) / 0.05))
    P = u * d[:, None] * np.array((0.0160, 0.0168, 0.0186))
    return P, F, np.clip(0.15 + g * 11, 0, 1)


def walnuts(places, seed=3, parent=None):
    """Whole walnuts at [(x, y, z), ...], three shapes among them."""
    rng = np.random.default_rng(seed)
    shapes = [walnut_geo(s) for s in (1, 2, 3)]
    first = {}
    for i, p in enumerate(places):
        j = i % 3
        rot = tuple(rng.uniform(0, 6.28, 3))
        s = rng.uniform(0.92, 1.10)
        if j not in first:
            P, F, t = shapes[j]
            first[j] = k.mesh(f"walnut_{j}", P, F, M["shell"], tone=t, parent=parent)
            _at(first[j], p, rot, s)
        else:
            _at(k.link(bpy.data.objects.new("walnut", first[j].data), parent), p, rot, s)


def half_shell(name, loc, rot, seed=1, kernel=False, parent=None):
    """Half a walnut shell, open side up in its own frame (+y up before `rot`), with or without the nut in it."""
    P, F, t = walnut_geo(seed)
    F4 = F[0]
    c = P[F4].mean(1)
    keep = F4[c[:, 1] < 0.0004]
    h = k.empty(name + "_at", loc, parent=parent)
    h.rotation_euler = rot
    ob = k.mesh(name, P, [keep] + [f[P[f].mean(1)[:, 1] < 0.0004] for f in F[1:]], M["shell"], tone=t, parent=h)
    k.solid(ob, 0.0014, -1.0)
    if kernel:
        V, G = k.ball_geo(1.0, 64, 40)
        u = V / np.linalg.norm(V, axis=1, keepdims=True)
        g = np.abs(fractal(u[:, 0] * 2.4 + seed, u[:, 2] * 2.2 + u[:, 1] * 1.5, 450 + seed, 3)) * 2
        d = 1 - 0.22 * np.clip(1 - g * 2.2, 0, 1) - 0.25 * np.exp(-(u[:, 0] / 0.10) ** 2)
        k.mesh(name + "_nut", u * d[:, None] * np.array((0.0128, 0.0105, 0.0155)) - (0, 0.0044, 0), G, M["kernel"], parent=h)
    return h


# ---------------------------------------------------------------- the hot dish
def roll_geo(seed=1, L=0.070, r=0.0165):
    """One cabbage roll along x: fat in the middle, its ends tucked, the leaf's edge lying across it, ribs standing out."""
    rng = np.random.default_rng(seed)
    nu, nv = 60, 64
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    V, T = [], []
    ph = rng.uniform(0, 6.28, 4)
    for s in np.linspace(-1, 1, nv):
        rr = r * (1 - np.abs(s) ** 4.2) ** 0.42 * (1.0 - 0.10 * s * s + 0.05 * math.sin(2.2 * s + ph[0]))
        x = s * L / 2 * (1 - 0.05 * np.cos(a))
        edge = a - (0.9 + 0.55 * s + 0.12 * np.sin(5 * s + ph[1]))
        e = np.angle(np.exp(1j * edge))
        step = 0.0016 * smooth(e / 0.10 + 0.5) * np.exp(-np.maximum(e, 0) / 1.3)
        rib = np.exp(-((np.angle(np.exp(1j * (a - ph[2] - 0.22 * s)))) / 0.10) ** 2)
        for q, sg in ((0.55, 1), (0.25, -1), (-0.05, 1), (-0.35, -1)):
            rib = np.maximum(rib, 0.65 * np.exp(-((np.angle(np.exp(1j * (a - ph[2] - 0.22 * s - sg * 2.0 * np.clip(q - s, 0, 0.7))))) / 0.07) ** 2) * (s < q))
        wr = 0.0012 * fractal(np.cos(a) * 1.5 + seed, s * 3 + np.sin(a) * 1.5, 460 + seed, 3)
        R = rr + step + 0.0011 * rib * (1 - s ** 4) + wr
        V.append(np.stack([np.broadcast_to(x, (nu,)), R * np.cos(a) * 1.06, R * np.sin(a) * 0.92], 1))
        T.append(rib)
    V, T = np.concatenate(V), np.concatenate(T)
    n = nu * nv
    V = np.concatenate([V, [(-L / 2, 0, 0), (L / 2, 0, 0)]])
    i = np.arange(nu)
    F = [k.grid_faces(nu, nv, wrap=True), np.concatenate([np.stack([(i + 1) % nu, i, np.full(nu, n)], 1), np.stack([n - nu + i, n - nu + (i + 1) % nu, np.full(nu, n + 1)], 1)]).astype(np.int32)]
    return V, F, np.concatenate([T, [0, 0]])


def rolls(places, parent=None, seed=5):
    """Cabbage rolls at [(x, y, z, yaw, pitch, roll, size), ...]."""
    shapes = []
    for s in range(4):
        V, F, T = roll_geo(s + 1, 0.066 + 0.005 * s)
        me = k.mesh(f"roll_shape{s}", V, F, M["roll"], tone=T)
        shapes.append(me.data)
        bpy.data.objects.remove(me)
    for i, (x, y, z, yaw, pitch, turn, size) in enumerate(places):
        ob = k.link(bpy.data.objects.new("cabbage_roll", shapes[i % 4]), parent)
        _at(ob, (x, y, z), (turn, pitch, yaw), size)


def dish_of_rolls(x, y, z, bowl):
    """A country bowl heaped with cabbage rolls in their sauce; returns the height of the heap's middle."""
    bowl("rolls_bowl", x, y, z, 0.158, 0.078)
    V, F = k.lathe_geo([(0.139, 0.050), (0.120, 0.0505), (0.060, 0.0515), (0.0, 0.052)], 64)
    V[:, 2] += 0.0016 * fractal(V[:, 0] / 0.02, V[:, 1] / 0.02, 470, 3)
    _at(k.mesh("rolls_sauce", V, F, M["sauce"]), (x, y, z))
    rng = np.random.default_rng(21)
    P = []
    for rad, n, zz, a0 in ((0.098, 10, 0.060, 0.2), (0.050, 5, 0.066, 0.7)):
        for i in range(n):
            a = a0 + 2 * math.pi * i / n + rng.normal(0, 0.06)
            P.append((x + rad * math.cos(a), y + rad * math.sin(a), z + zz + rng.normal(0, 0.002), a + math.pi / 2 + rng.normal(0, 0.22), rng.normal(0, 0.10), rng.uniform(0, 6), rng.uniform(0.94, 1.08)))
    for i, (dx, dy, yaw) in enumerate(((-0.052, 0.020, 0.5), (0.004, -0.040, 0.15), (0.050, 0.024, 1.0), (-0.004, 0.056, -0.2), (0.000, 0.006, 0.7))):
        P.append((x + dx, y + dy, z + (0.090 if i < 4 else 0.114), yaw + rng.normal(0, 0.1), rng.normal(0, 0.12), rng.uniform(0, 6), rng.uniform(0.96, 1.06)))
    rolls(P)
    herb(x + 0.01, y - 0.005, z + 0.126, 0.040, 90, 7)
    return z + 0.10


def herb(x, y, z, r, n, seed, flat=False):
    """Chopped dill: short green hairs, some in sprigs."""
    rng = np.random.default_rng(seed)
    parts = []
    for _ in range(n):
        a, d = rng.uniform(0, 6.28), r * math.sqrt(rng.random())
        p = np.array((x + d * math.cos(a), y + d * math.sin(a), z + (0 if flat else -0.9 * d ** 2 / max(r, 1e-6) * 0.9) + rng.uniform(0, 0.0025)))
        v = rng.normal(0, 1, 3) * (1, 1, 0.3)
        v /= np.linalg.norm(v)
        L = rng.uniform(0.003, 0.008)
        q = np.array([p, p + v * L * 0.5 + (0, 0, 0.0006), p + v * L])
        parts.append(k.sweep_geo(q, k.ring(0.00028, 4)))
    k.mesh("dill", *k.join(parts), M["dill"])


def polenta_cake(x, y, z, r=0.092, h=0.052, gap=(0.35, 1.45)):
    """Polenta turned out of the pot onto a board: a low drum with a soft edge, a wedge already cut out with a thread."""
    n = 90
    a = np.linspace(gap[1], gap[0] + 2 * np.pi, n)
    prof = k.curve([(0.0, h * 1.02), (r * 0.5, h * 1.0), (r * 0.86, h * 0.97), (r * 0.965, h * 0.84), (r, h * 0.45), (r * 1.01, 0.0)], 6)
    V = []
    for q in prof:
        rr = q[0] * (1 + 0.010 * np.sin(3 * a + 1) + 0.006 * np.sin(7 * a))
        V.append(np.stack([rr * np.cos(a), rr * np.sin(a), np.full(n, q[1]) + 0.0016 * fractal(rr * np.cos(a) / 0.03, rr * np.sin(a) / 0.03, 480, 3) * (q[1] > 0.01)], 1))
    V = np.array(V)
    m = len(prof)
    ob = k.mesh("polenta", V.reshape(-1, 3), k.grid_faces(n, m), M["polenta"])
    _at(ob, (x, y, z))
    for s, j in ((0, 0), (1, n - 1)):                              # the two cut faces
        P = np.concatenate([V[:, j], [(0, 0, 0)]])
        f = np.arange(len(P))[None].astype(np.int32)
        _at(k.mesh(f"polenta_cut{s}", P, [f if s else f[:, ::-1]], M["polenta"], False), (x, y, z))


def blob(name, loc, size, m, seed=1, rough=0.25, flat=0.5):
    """A spoonful of something soft."""
    V, F = k.ball_geo(1.0, 48, 30)
    u = V / np.linalg.norm(V, axis=1, keepdims=True)
    d = 1 + rough * fractal(u[:, 0] * 1.6 + seed, u[:, 1] * 1.6 + u[:, 2], 490 + seed, 3)
    P = u * d[:, None] * np.array((1, 0.86, flat)) * size
    P[:, 2] = np.maximum(P[:, 2], -0.1 * size) + 0.1 * size
    return _at(k.mesh(name, P, F, M[m]), loc, (0, 0, seed * 1.3))


def crumbs(places, seed=9, m="crumb"):
    """Crumbs about the places [(x, y, z, spread, how many), ...]."""
    rng = np.random.default_rng(seed)
    V, F = k.ball_geo(1.0, 7, 5)
    parts = []
    for x, y, z, s, n in places:
        for _ in range(n):
            r = rng.lognormal(math.log(0.0008), 0.55)
            q = V * r * rng.uniform(0.6, 1.3, 3) * (1 + 0.35 * rng.normal(0, 1, (len(V), 1)))
            d = s * abs(rng.normal(0, 0.6))
            a = rng.uniform(0, 6.28)
            parts.append((q + (x + d * math.cos(a), y + d * math.sin(a), z + r * 0.5), F))
    k.mesh("crumbs", *k.join(parts), M[m], False)
