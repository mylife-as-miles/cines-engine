"""Materials of the hospital: tired public-service paint, vinyl and plastic, in real pigments.

Dominant: eau-de-nil walls and a pale green curtain over deep teal wall vinyl. Against it: navy mattress, a hospital-blue
blanket, blue chairs. One small accent: the lemon-yellow sharps bin. No gold, no wood, no letters.
Wear comes from painted pictures (hospital_bay_tex.py), so that no mark repeats; pattern and relief from noise in metres."""
import math
import os
import subprocess

from hospital_bay_kit import M, OUT, Mat, picture

HERE = os.path.dirname(os.path.abspath(__file__))
GFXPY = os.environ.get("GFXPY", "/root/venv-gfx/bin/python")
TEX = os.path.join(OUT, "hospital_bay", "tex")


def worn(kind, seed):
    """A wear picture, painted now if it is not there yet."""
    p = os.path.join(TEX, f"{kind}_{seed}.png")
    if not os.path.exists(p):
        os.makedirs(TEX, exist_ok=True)
        subprocess.run([GFXPY, "-I", os.path.join(HERE, "hospital_bay_tex.py"), kind, p, str(seed)], check=True)
    return picture(f"{kind}_{seed}", p)


def k(rgb, f):
    return tuple(c * f for c in rgb)


# ---------------------------------------------------------------- big surfaces
def vinyl(name="floor vinyl", base=(0.150, 0.198, 0.222), box=(-2.7, -1.0, 5.4, 10.8), seams=((-1.72, "x"), (0.30, "x"), (2.32, "x"), (8.4, "y")), tex=("floor", 3), worn_off=0.0):
    """Chipped sheet vinyl, polished by machine and dulled by wheels: small chips of four tones, welded seams with dirt in
    them, rubber, a mop's film, and a sub-floor that is not flat, so a tube's reflection wanders. worn_off: how much of the polish is gone (1: lamps make a broad soft glow on it, no streaks)."""
    m = Mat(name, base, 0.25)
    p = m.world()
    x, y, _ = m.xyz(p)
    r, g, b = m.xyz(m.vor(p, 410.0, out="Color"))
    r2, _, _ = m.xyz(m.vor(p, 950.0, out="Color"))
    col = m.ramp(r, [(0.0, k(base, 0.82)), (0.50, base), (0.60, k(base, 1.22)), (0.80, (0.270, 0.325, 0.335)), (0.92, (0.046, 0.084, 0.110)), (1.0, (0.034, 0.062, 0.084))], "CONSTANT")
    col = m.mix(m.mr(r2, 0.72, 0.74, 0.0, 0.55), col, k(base, 1.35))
    col = m.mix(m.mr(m.noise(p, 0.9, 4.0, 0.6), 0.34, 0.68, 0.0, 0.34), col, k(base, 0.66))
    w = m.comb(m.mr(x, box[0], box[0] + box[2], 0, 1), m.mr(y, box[1], box[1] + box[3], 0, 1), 0)
    dark, dull, scr = m.xyz(m.image(worn(*tex), w))
    film = m.noise(p, 7.0, 6.0, 0.66)
    dull = m.clip(m.add(m.mul(dull, 1.15), m.mr(film, 0.42, 0.72, 0.0, 0.16)))
    col = m.mix(m.mul(dull, 0.30), col, (0.215, 0.262, 0.252))
    dark = m.clip(m.mul(dark, 1.5))
    col = m.mix(m.mul(dark, 0.90), col, (0.012, 0.013, 0.014))
    col = m.mix(m.mul(scr, 0.45), col, (0.30, 0.34, 0.33))
    line, grime = 0.0, 0.0
    wob = m.mul(m.sub(m.noise(p, 3.0, 3.0, 0.6), 0.5), 0.004)
    for at, ax in seams:
        d = m.abs(m.add(x if ax == "x" else y, -at, wob))
        line = m.hi(line, m.mr(d, 0.0016, 0.0024, 1.0, 0.0))
        grime = m.hi(grime, m.mr(d, 0.0022, 0.012, 1.0, 0.0))
    col = m.mix(m.mul(grime, 0.55, m.mr(film, 0.35, 0.6, 0.2, 1.0)), col, (0.022, 0.028, 0.027))
    col = m.mix(m.mul(line, 0.7), col, k(base, 0.55))
    rough = m.add(0.135 + 0.20 * worn_off, m.mul(dull, 0.30), m.mul(dark, 0.22), m.mul(m.sub(film, 0.5), 0.10), m.mul(scr, 0.10))
    shine = m.clip(m.add(0.95, m.mul(dull, -0.85), m.mul(dark, -0.5)), 0.12, 1.0)                                        # what is left of the polish
    m.set(base=col, rough=m.clip(rough, 0.09, 0.7), spec=0.5, coat=m.mul(shine, 1.0 - 0.72 * worn_off), coat_rough=m.clip(m.add(0.055 + 0.24 * worn_off, m.mul(dull, 0.16), m.mul(m.sub(film, 0.5), 0.07)), 0.03, 0.5))
    wave = m.add(m.mul(m.noise(p, 1.15, 2.0, 0.5), 1.0), m.mul(m.noise(p, 5.2, 2.0, 0.5), 0.14))
    n1 = m.bump(wave, 1.0, 0.0021, last=False)
    m.bump(m.add(m.mul(m.noise(p, 260.0, 2.0, 0.5), 0.5), m.mul(line, -1.0), m.mul(scr, -0.5), m.mul(dark, 0.15)), 0.16, 0.0005, normal=n1)
    return m.cheap(k(base, 1.05)).m


def paint(name, rgb, axis="x", off=0.0, tex=("wall", 5), rough=0.50, plume=None, scuff=1.0, clean=0.0):
    """Hospital eggshell on old plaster: trowel and roller under it, touched up in other whites, scuffed, taped, chipped.
    axis: the way the wall runs. plume: (u, z, half width) of a lamp whose warmth has drawn dust up the wall above it."""
    m = Mat(name, rgb, rough)
    p = m.world()
    x, y, z = m.xyz(p)
    u = x if axis == "x" else y
    uv = m.comb(m.math("FRACT", m.add(m.math("DIVIDE", u, 10.24), 10.0 + off)), m.math("DIVIDE", z, 2.56), 0)
    dark, patch, chip = m.xyz(m.image(worn(*tex), uv, extend="REPEAT"))
    broad = m.noise(p, 0.8, 5.0, 0.6)
    mid = m.noise(p, 4.0, 5.0, 0.62)
    col = m.mix(m.mr(broad, 0.32, 0.68, 0.0, 1.0), k(rgb, 0.86), k(rgb, 1.08))
    col = m.mix(m.mr(mid, 0.45, 0.75, 0.0, 0.22), col, (rgb[0] * 0.80, rgb[1] * 0.80, rgb[2] * 0.70))                 # yellowed
    lane = m.noise(m.comb(u, 0.0, 0.0), 3.4, 2.0, 0.5)
    col = m.mix(m.mr(lane, 0.40, 0.64, 0.0, 0.10), col, k(rgb, 1.18))
    col = m.mix(m.mul(m.mr(patch, 0.05, 0.60, 0.0, 1.0), 0.62), col, (min(1, rgb[0] * 1.24 + 0.02), min(1, rgb[1] * 1.13 + 0.02), min(1, rgb[2] * 1.16 + 0.02)))
    col = m.mix(m.mr(patch, 0.60, 0.90, 0.0, 0.55), col, (0.36, 0.37, 0.27))                                            # old sticky tape
    grime = m.mr(m.add(z, m.mul(m.sub(mid, 0.5), 0.5)), 2.30, 2.66, 0.0, 0.34, soft=True)                               # under the ceiling
    col = m.mix(grime, col, (0.16, 0.18, 0.155))
    if plume:
        pu, pz, half = plume
        up = m.sub(z, pz)
        wide = m.add(half, m.mul(up, 0.05))
        side = m.mr(m.abs(m.add(u, -pu, m.mul(m.sub(m.noise(p, 2.6, 4.0, 0.6), 0.5), 0.10))), m.mul(wide, 0.72), m.mul(wide, 1.12), 1.0, 0.0, soft=True)
        rise = m.mul(m.mr(up, 0.0, 0.02, 0.0, 1.0), m.mr(up, 0.02, 0.85, 1.0, 0.0))
        streak = m.mr(m.noise(m.comb(u, 0.0, m.mul(z, 0.12)), 22.0, 4.0, 0.62), 0.30, 0.70, 0.35, 1.0)
        col = m.mix(m.mul(side, rise, streak, 0.40), col, (0.085, 0.092, 0.078))
    dark = m.clip(m.mul(dark, 1.25 * scuff))
    col = m.mix(m.mul(dark, 0.88), col, (0.040, 0.043, 0.042))
    col = m.mix(m.mul(chip, 0.9 * (1 - clean)), col, (0.56, 0.54, 0.49))
    m.set(base=col, rough=m.clip(m.add(rough, m.mul(m.sub(mid, 0.5), 0.16), m.mul(patch, -0.10), m.mul(dark, 0.12)), 0.25, 0.9), spec=0.42)
    trowel = m.add(m.mul(m.noise(p, 1.7, 3.0, 0.5), 1.0), m.mul(m.noise(p, 7.0, 4.0, 0.55), 0.30))
    n1 = m.bump(trowel, 0.9, 0.0042, last=False)
    roller = m.noise(p, 230.0, 3.0, 0.58, map=(1.0, 1.0, 0.72))
    m.bump(m.add(m.mul(roller, 0.9), m.mul(chip, -0.9), m.mul(m.mr(patch, 0.03, 0.12, 0.0, 1.0), 0.35)), 0.42, 0.0009, normal=n1)
    return m.cheap(k(rgb, 0.98)).m


def cladding(name="wall vinyl", rgb=(0.046, 0.172, 0.190), axis="x", off=0.0, tex=("wall", 5)):
    """Teal sheet vinyl over the lower wall, welded every 1.3 m, skinned by trolleys."""
    m = Mat(name, rgb, 0.36)
    p = m.world()
    x, y, z = m.xyz(p)
    u = x if axis == "x" else y
    uv = m.comb(m.math("FRACT", m.add(m.math("DIVIDE", u, 10.24), 10.0 + off)), m.math("DIVIDE", z, 2.56), 0)
    dark, _, chip = m.xyz(m.image(worn(*tex), uv, extend="REPEAT"))
    mid = m.noise(p, 3.2, 6.0, 0.64)
    col = m.mix(m.mr(mid, 0.30, 0.72, 0.0, 1.0), k(rgb, 0.80), k(rgb, 1.24))
    col = m.mix(m.mr(m.noise(p, 620.0, 2.0, 0.6), 0.5, 0.7, 0.0, 0.28), col, k(rgb, 1.7))
    dust = m.mul(m.mr(m.noise(p, 9.0, 6.0, 0.7), 0.46, 0.74, 0.0, 0.26), m.mr(z, 0.1, 0.7, 1.0, 0.35))
    col = m.mix(dust, col, (0.155, 0.205, 0.195))
    dark = m.clip(m.mul(dark, 1.5))
    col = m.mix(m.mul(dark, 0.85), col, (0.010, 0.012, 0.012))
    col = m.mix(m.mul(chip, 0.62), col, (0.17, 0.30, 0.29))
    seam = m.mr(m.abs(m.sub(m.fract(m.math("DIVIDE", m.add(u, 20.0 + off * 3.0), 1.3)), 0.5)), 0.0010, 0.0024, 1.0, 0.0)
    col = m.mix(m.mul(seam, 0.75), col, k(rgb, 0.35))
    m.set(base=col, rough=m.clip(m.add(0.33, m.mul(m.sub(mid, 0.5), 0.14), m.mul(dust, 0.9), m.mul(dark, 0.20)), 0.2, 0.8), spec=0.5)
    n1 = m.bump(m.noise(p, 2.4, 3.0, 0.5), 0.8, 0.0030, last=False)
    m.bump(m.add(m.noise(p, 420.0, 2.0, 0.6), m.mul(seam, -2.0), m.mul(chip, -0.6)), 0.22, 0.0005, normal=n1)
    return m.cheap(k(rgb, 1.1)).m


def ceiling_tile(name="ceiling tile", rgb=(0.640, 0.650, 0.590)):
    """Mineral fibre, pin-holed and fissured, each tile its own age ("tone"), a few with an old brown water mark ("wet")."""
    m = Mat(name, rgb, 0.92, spec=0.2)
    p = m.world()
    tone, wet = m.attr("tone"), m.attr("wet")
    col = m.mix(tone, k(rgb, 0.74), k(rgb, 1.08))
    col = m.mix(m.mr(m.noise(p, 1.3, 5.0, 0.62), 0.40, 0.72, 0.0, 0.34), col, (0.36, 0.37, 0.30))
    w = m.noise(p, 2.6, 5.0, 0.58, at=(3.0, 7.0, 0.0))
    ring = m.add(m.mul(m.mr(w, 0.46, 0.50, 0.0, 1.0), 0.45), m.band(w, 0.475, 0.008, 0.022))
    col = m.mix(m.mul(wet, m.clip(ring), 0.8), col, (0.200, 0.150, 0.075))
    hole = m.vor(p, 125.0)
    size = m.xyz(m.vor(p, 125.0, out="Color"))[0]
    pin = m.mr(hole, m.mul(size, 0.16), m.add(m.mul(size, 0.16), 0.10), 1.0, 0.0)
    worm = m.mr(m.abs(m.sub(m.noise(p, 38.0, 3.0, 0.6, map=(1.0, 0.45, 1.0)), 0.5)), 0.004, 0.022, 1.0, 0.0)
    worm = m.mul(worm, m.mr(m.noise(p, 14.0, 2.0), 0.52, 0.62, 0.0, 1.0))
    dent = m.hi(m.mul(pin, 0.9), worm)
    col = m.mix(m.mul(dent, 0.72), col, (0.10, 0.105, 0.09))
    m.set(base=col)
    m.bump(m.add(m.mul(dent, -1.0), m.mul(m.noise(p, 320.0, 3.0, 0.6), 0.25)), 0.7, 0.0016)
    return m.cheap(k(rgb, 0.92)).m


# ---------------------------------------------------------------- metals and plastics
def metal(name, rgb=(0.56, 0.58, 0.58), rough=0.26, brushed=0.0, dull=0.22):
    """Chrome, stainless or satin aluminium that hands have been on."""
    m = Mat(name, rgb, rough, 1.0)
    o = m.obj()
    s = m.noise(o, 9.0, 6.0, 0.68)
    f = m.noise(o, 60.0, 4.0, 0.65)
    smear = m.clip(m.add(m.mr(s, 0.42, 0.72, 0.0, 1.0), m.mr(f, 0.55, 0.75, 0.0, 0.5)))
    m.set(base=m.mix(m.mul(smear, 0.35), rgb, k(rgb, 0.58)), rough=m.add(rough, m.mul(smear, dull)))
    if brushed:
        m.bump(m.noise(o, 1.0, 3.0, 0.6, map=(6.0, 900.0, 900.0)), brushed, 0.0002)
    return m.m


def enamel(name, rgb, rough=0.34, chips=0.5, base=(0.055, 0.050, 0.046), scale=1.0, dirt=0.35):
    """Stoved paint on steel: small chips to the metal along the edges, grime in the corners."""
    m = Mat(name, rgb, rough)
    o = m.obj()
    a = m.noise(o, 5.0 * scale, 6.0, 0.66)
    edge = m.mr(m.pointy(), 0.52, 0.60, 0.0, 1.0)
    c = m.mr(m.add(m.noise(o, 70.0 * scale, 5.0, 0.68), m.mul(edge, 0.12)), 0.70, 0.72, 0.0, chips)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.86), k(rgb, 1.10))
    col = m.mix(m.mr(m.ao(0.045, 3), 0.35, 0.90, dirt, 0.0), col, k(rgb, 0.28))
    col = m.mix(m.mr(m.noise(o, 26.0 * scale, 5.0, 0.7), 0.60, 0.72, 0.0, dirt * 0.5), col, k(rgb, 0.45))
    m.set(base=m.mix(c, col, base), rough=m.add(rough, m.mul(m.sub(a, 0.5), 0.2), m.mul(c, 0.25)))
    m.bump(m.add(m.mul(m.noise(o, 300.0, 2.0), 0.3), m.mul(c, -1.0)), 0.18, 0.0004)
    return m.m


def plastic(name, rgb, rough=0.42, grain=0.25, scale=700.0, dirt=0.3, age=0.0, through=0.0, spec=0.5):
    """Moulded plastic with its moulding grain, handling marks and, with `age`, the yellow of years under lamps."""
    m = Mat(name, rgb, rough, spec=spec)
    o = m.obj()
    a = m.noise(o, 6.0, 6.0, 0.66)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.90), k(rgb, 1.06))
    if age:
        col = m.mix(m.mul(m.mr(m.noise(o, 2.2, 4.0, 0.6), 0.3, 0.7, 0.4, 1.0), age), col, (rgb[0] * 0.92, rgb[1] * 0.86, rgb[2] * 0.62))
    s = m.mr(m.noise(o, 34.0, 6.0, 0.72), 0.56, 0.74, 0.0, 1.0)
    col = m.mix(m.mul(s, dirt), col, k(rgb, 0.42))
    hair = m.mr(m.noise(o, 1.0, 4.0, 0.6, map=(18.0, 420.0, 90.0)), 0.66, 0.74, 0.0, 1.0)
    col = m.mix(m.mul(hair, 0.22), col, tuple(min(1.0, c * 1.5 + 0.03) for c in rgb))
    m.set(base=col, rough=m.clip(m.add(rough, m.mul(m.sub(a, 0.5), 0.16), m.mul(s, 0.16)), 0.08, 0.95))
    if through:
        m.set(sss=through, sss_r=(0.012, 0.012, 0.012), sss_scale=1.0)
    m.bump(m.add(m.noise(o, scale, 2.0, 0.6), m.mul(hair, -0.3)), grain, 0.0004)
    return m.m


def shell_blue(name="chair blue", rgb=(0.045, 0.135, 0.390)):
    """A stacking chair's polypropylene after ten years of corridor: a fine pebble grain polished away where people sit, pale scratches
    from being stacked, black heel marks at the front edge, the dull ghost of a sticker. UV: u across -1 .. 1, v from front edge to top."""
    m = Mat(name, rgb, 0.40)
    uv, o = m.uv(), m.obj()
    u, v, _ = m.xyz(uv)
    a = m.noise(o, 5.0, 6.0, 0.66)
    col = m.mix(m.mr(a, 0.30, 0.70, 0.0, 1.0), k(rgb, 0.76), k(rgb, 1.14))
    sat = m.mul(m.mr(m.abs(u), 0.25, 0.85, 1.0, 0.0, soft=True), m.hi(m.band(v, 0.24, 0.12, 0.10), m.band(v, 0.74, 0.07, 0.10)))
    worn_ = m.mul(sat, m.mr(m.noise(o, 16.0, 5.0, 0.66), 0.34, 0.62, 0.35, 1.0))
    col = m.mix(m.mul(worn_, 0.30), col, (0.085, 0.190, 0.440))
    q = m.vadd(o, m.noise(o, 3.0, 2.0, 0.5, color=True), 0.10)
    hair = m.hi(m.mr(m.noise(q, 1.0, 4.0, 0.62, map=(26.0, 620.0, 120.0)), 0.655, 0.70, 0.0, 1.0), m.mr(m.noise(q, 1.0, 4.0, 0.62, map=(520.0, 34.0, 90.0), at=(3, 1, 0)), 0.665, 0.71, 0.0, 0.8))
    hair = m.mul(hair, m.mr(m.noise(o, 7.0, 3.0), 0.42, 0.62, 0.15, 1.0))
    col = m.mix(m.mul(hair, 0.52), col, (0.26, 0.36, 0.55))
    rim = m.hi(m.mr(m.abs(u), 0.93, 0.995, 0.0, 1.0), m.hi(m.mr(v, 0.0, 0.035, 1.0, 0.0), m.mr(v, 0.975, 1.0, 0.0, 1.0)))
    rub = m.mul(rim, m.mr(m.noise(o, 42.0, 5.0, 0.7), 0.46, 0.60, 0.0, 1.0))
    col = m.mix(m.mul(rub, 0.60), col, (0.20, 0.30, 0.50))
    heel = m.mul(m.mr(v, 0.0, 0.16, 1.0, 0.0), m.mr(m.noise(o, 1.0, 4.0, 0.66, map=(14.0, 60.0, 60.0)), 0.56, 0.68, 0.0, 1.0))
    col = m.mix(m.mul(heel, 0.75), col, (0.012, 0.014, 0.020))
    dust = m.mr(m.noise(o, 60.0, 6.0, 0.74), 0.58, 0.72, 0.0, 0.30)
    col = m.mix(dust, col, (0.030, 0.060, 0.130))
    tag = m.mul(m.band(u, 0.42, 0.13, 0.01), m.band(v, 0.905, 0.017, 0.002), m.mr(m.noise(o, 70.0, 4.0, 0.7), 0.40, 0.52, 0.2, 1.0))
    col = m.mix(m.mul(tag, 0.35), col, (0.22, 0.27, 0.33))
    m.set(base=col, rough=m.clip(m.add(0.42, m.mul(worn_, -0.17), m.mul(m.sub(a, 0.5), 0.20), m.mul(hair, 0.12), m.mul(tag, 0.3)), 0.16, 0.8), spec=0.55)
    m.bump(m.add(m.mul(m.noise(o, 620.0, 2.0, 0.6), m.lerp(worn_, 1.0, 0.25)), m.mul(hair, -0.5)), 0.45, 0.0005)
    return m.m


def rubber(name="tyre rubber", rgb=(0.085, 0.092, 0.092)):
    m = Mat(name, rgb, 0.72, spec=0.3)
    o = m.obj()
    a = m.noise(o, 30.0, 6.0, 0.7)
    m.set(base=m.mix(m.mr(a, 0.35, 0.7, 0.0, 0.6), rgb, (0.20, 0.21, 0.20)))
    m.bump(a, 0.25, 0.0006)
    return m.m


def black(name="black plastic", rgb=(0.012, 0.013, 0.014), rough=0.45):
    return plastic(name, rgb, rough, 0.3, dirt=0.0)


# ---------------------------------------------------------------- cloth
def curtain(name="curtain", rgb=(0.400, 0.640, 0.455), through=(0.360, 0.700, 0.430), share=0.46, high=1.90):
    """A washed hospital curtain, pale green: plain weave, a doubled header and hem with their stitching, the packing creases
    of the laundry still in it, grey where hands take its edge. Light comes through: `share` of it. UV in metres (u along the
    cloth, v up from the hem)."""
    m = Mat(name, rgb, 0.9)
    uv = m.uv()
    u, v, _ = m.xyz(uv)
    a = m.noise(uv, 2.2, 5.0, 0.6)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.92), k(rgb, 1.06))
    slub = m.noise(uv, 1.0, 3.0, 0.6, map=(60.0, 900.0, 1.0))
    slub2 = m.noise(uv, 1.0, 3.0, 0.6, map=(900.0, 46.0, 1.0))
    weave = m.mul(m.add(slub, slub2), 0.5)
    col = m.mix(m.mr(weave, 0.44, 0.60, 0.0, 0.20), col, k(rgb, 0.66))
    hand = m.mul(m.mr(u, 0.0, 0.16, 1.0, 0.0, soft=True), m.band(v, 0.86, 0.22, 0.30), m.mr(m.noise(uv, 11.0, 5.0, 0.66), 0.40, 0.66, 0.0, 1.0))
    col = m.mix(m.mul(hand, 0.34), col, (0.22, 0.26, 0.20))
    foot = m.mul(m.mr(v, 0.0, 0.14, 1.0, 0.0), m.mr(m.noise(uv, 8.0, 5.0, 0.68), 0.44, 0.70, 0.0, 1.0))
    col = m.mix(m.mul(foot, 0.30), col, (0.20, 0.23, 0.19))
    hem = m.hi(m.mr(v, 0.0385, 0.0400, 1.0, 0.0), m.mr(v, high - 0.062, high - 0.060, 0.0, 1.0))
    side = m.mr(u, 0.0195, 0.0210, 1.0, 0.0)
    double = m.hi(hem, side)
    st = m.mul(m.hi(m.hi(m.band(v, 0.036, 0.0005, 0.0006), m.band(v, high - 0.058, 0.0005, 0.0006)), m.band(u, 0.0175, 0.0005, 0.0006)),
               m.mr(m.sin(m.mul(m.add(u, v), 2 * math.pi / 0.0048)), -0.3, 0.1, 0.0, 1.0))
    col = m.mix(m.mul(st, 0.6), col, k(rgb, 1.35))
    # the laundry's folds: level ones every 31 cm, upright every 42; soft, broken
    cr = m.hi(m.band(m.fract(m.math("DIVIDE", m.add(v, 0.10, m.mul(m.sub(a, 0.5), 0.02)), 0.31)), 0.5, 0.004, 0.020),
              m.band(m.fract(m.math("DIVIDE", m.add(u, 0.07), 0.42)), 0.5, 0.003, 0.014))
    cr = m.mul(cr, m.mr(m.noise(uv, 5.0, 4.0, 0.6), 0.36, 0.62, 0.15, 1.0))
    thin = m.mul(m.lerp(double, 1.0, 0.50), m.mr(weave, 0.38, 0.62, 1.10, 0.88), m.lerp(hand, 1.0, 0.8), m.lerp(m.mul(st, 1.0), 1.0, 0.75))
    df, tr, mx = m.n("ShaderNodeBsdfDiffuse"), m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
    m.put(df.inputs["Color"], col)
    m.put(tr.inputs["Color"], m.mix(1.0, m.tint(col, tuple(t / c for t, c in zip(through, rgb))), m.comb(thin, thin, thin), "MULTIPLY"))
    mx.inputs[0].default_value = share
    m.nt.links.new(df.outputs[0], mx.inputs[1])
    m.nt.links.new(tr.outputs[0], mx.inputs[2])
    n0 = m.bump(m.add(m.mul(m.noise(uv, 13.0, 5.0, 0.60), 1.0), m.mul(cr, 0.55)), 0.55, 0.0030, last=False)
    n1 = m.bump(m.add(weave, m.mul(double, 0.6), m.mul(st, -0.6)), 0.35, 0.0006, normal=n0, last=False)
    for s in (df, tr):
        m.nt.links.new(n1, s.inputs["Normal"])
    gl, add = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeMixShader")
    gl.inputs["Roughness"].default_value = 0.55
    gl.inputs["Color"].default_value = (0.8, 0.95, 0.85, 1)
    fr = m.n("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.25
    m.nt.links.new(m.mul(fr.outputs[0], 0.5), add.inputs[0])
    m.nt.links.new(mx.outputs[0], add.inputs[1])
    m.nt.links.new(gl.outputs[0], add.inputs[2])
    m.surface(add.outputs[0])
    return m.m


def cotton(name, rgb=(0.640, 0.690, 0.665), crumple=1.0, share=0.18, pitch=1.0):
    """Hospital sheeting: hard-wearing white, washed to a faint grey-blue; fine creases pressed in by somebody's weight."""
    m = Mat(name, rgb, 0.9)
    uv = m.uv()
    a = m.noise(uv, 3.0, 5.0, 0.6)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.90), k(rgb, 1.05))
    w = m.mul(m.add(m.noise(uv, 1.0, 2.0, 0.5, map=(260.0, 1500.0, 1.0)), m.noise(uv, 1.0, 2.0, 0.5, map=(1500.0, 260.0, 1.0))), 0.5)
    col = m.mix(m.mr(w, 0.42, 0.60, 0.0, 0.14), col, k(rgb, 0.70))
    q = m.vadd(uv, m.noise(uv, 5.0, 3.0, 0.55, color=True), 0.055)

    def ridges(scale, width, stretch=(1, 1, 1)):
        e = m.vor(m.move(q, stretch), scale, feature="DISTANCE_TO_EDGE")
        return m.mr(e, 0.0, width, 1.0, 0.0, soft=True)
    cr = m.add(m.mul(ridges(8.0, 0.16, (1.0, 0.45, 1.0)), 0.8), m.mul(ridges(19.0, 0.18), 0.42), m.mul(m.noise(q, 30.0, 4.0, 0.6), 0.35))
    zone = m.mr(m.noise(uv, 2.1, 3.0, 0.55, at=(4, 2, 0)), 0.34, 0.66, 0.30, 1.0)
    df, tr, mx = m.n("ShaderNodeBsdfDiffuse"), m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
    m.put(df.inputs["Color"], col)
    m.put(tr.inputs["Color"], col)
    mx.inputs[0].default_value = share
    m.nt.links.new(df.outputs[0], mx.inputs[1])
    m.nt.links.new(tr.outputs[0], mx.inputs[2])
    n0 = m.bump(m.mul(cr, zone), 0.50 * crumple, 0.0042, last=False)
    n1 = m.bump(w, 0.25, 0.0005, normal=n0, last=False)
    for s in (df, tr):
        m.nt.links.new(n1, s.inputs["Normal"])
    m.surface(mx.outputs[0])
    return m.m


def cellular(name="blanket", rgb=(0.070, 0.205, 0.460), pitch=0.0072):
    """The cellular cotton blanket of every ward: rows of small open cells, washed soft. UV in metres."""
    m = Mat(name, rgb, 0.95, spec=0.1)
    uv = m.uv()
    wob = m.vadd(uv, m.noise(uv, 40.0, 3.0, 0.6, color=True), 0.0022)
    u, v, _ = m.xyz(wob)
    row = m.floor(m.math("DIVIDE", v, pitch * 0.86))
    fu = m.sub(m.fract(m.add(m.math("DIVIDE", u, pitch), m.mul(m.math("MODULO", row, 2.0), 0.5))), 0.5)
    fv = m.sub(m.fract(m.math("DIVIDE", v, pitch * 0.86)), 0.5)
    d = m.math("SQRT", m.add(m.mul(fu, fu), m.mul(fv, fv)))
    pit = m.mr(d, 0.16, 0.40, 1.0, 0.0, soft=True)
    fuzz = m.noise(uv, 1100.0, 4.0, 0.72)
    a = m.noise(uv, 4.0, 5.0, 0.62)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.82), k(rgb, 1.20))
    col = m.mix(m.mr(fuzz, 0.40, 0.68, 0.0, 0.42), col, tuple(min(1, c * 1.9 + 0.02) for c in rgb))
    col = m.mix(m.mul(pit, 0.78), col, k(rgb, 0.16))
    m.set(base=col, sheen=0.35, sheen_rough=0.5, sheen_tint=(0.55, 0.75, 1.0))
    n0 = m.bump(m.noise(uv, 24.0, 4.0, 0.6), 0.5, 0.0030, last=False)
    n1 = m.bump(m.mul(pit, -1.0), 0.9, 0.0017, normal=n0, last=False)
    m.bump(fuzz, 0.6, 0.0006, normal=n1)
    return m.m


def wipe_clean(name="mattress vinyl", rgb=(0.010, 0.020, 0.042)):
    """The navy polyurethane of a trolley mattress: soft shine, wiped in streaks, creased where it bends."""
    m = Mat(name, rgb, 0.36)
    o = m.obj()
    a = m.noise(o, 7.0, 6.0, 0.64)
    wipe = m.noise(o, 1.0, 4.0, 0.6, map=(3.0, 26.0, 26.0))
    col = m.mix(m.mr(wipe, 0.44, 0.72, 0.0, 0.5), rgb, (0.030, 0.046, 0.074))
    m.set(base=col, rough=m.add(0.30, m.mul(m.sub(wipe, 0.5), 0.30), m.mul(m.sub(a, 0.5), 0.14)), spec=0.5)
    e = m.vor(m.vadd(o, m.noise(o, 9.0, 3.0, 0.6, color=True), 0.04), 20.0, feature="DISTANCE_TO_EDGE")
    n0 = m.bump(m.add(m.mr(e, 0.0, 0.2, 0.0, 0.45, soft=True), m.mul(a, 1.0)), 0.5, 0.0034, last=False)
    m.bump(m.noise(o, 900.0, 2.0, 0.5), 0.14, 0.0003, normal=n0)
    return m.m


# ---------------------------------------------------------------- lamps, glass
def lit_tube(name, rgb, strength, half, along="x", tube=0.28, twin=False, end=0.07, dirt=0.35, ribs=0.0, seen=0.22):
    """A lamp's cover with its tube burning behind it, in the lamp's own space: the long way is `along`, `half` = half its length.
    Brightest over the tube, greyer at the blackened ends, old flies and dust lying in the bottom of the cover. The lens sees
    `seen` of what it gives to the room, as a night exposure that keeps the lamp from burning a hole in the picture."""
    m = Mat(name)
    o = m.obj()
    x, y, z = m.xyz(o)
    L = x if along == "x" else y
    W = m.gen()
    gx, gy, gz = m.xyz(W)
    across = m.sub(gy if along == "x" else gx, 0.5)
    if twin:
        across = m.sub(m.abs(across), 0.22)
    core = m.pow(m.mr(m.abs(across), 0.0, tube, 1.0, 0.0), 1.4)
    fade = m.mr(m.sub(half, m.abs(L)), 0.0, end, 0.10, 1.0, soft=True)
    specks = m.mr(m.noise(o, 55.0, 4.0, 0.7), 0.64, 0.72, 0.0, dirt)
    s = m.mul(m.add(0.34, m.mul(core, 0.95)), fade, m.inv(specks))
    if ribs:
        s = m.mul(s, m.mr(m.sin(m.mul(L, 2 * math.pi / ribs)), -1.0, 1.0, 0.86, 1.10))
    warm = m.mix(fade, (rgb[0] * 1.0, rgb[1] * 0.72, rgb[2] * 0.55), rgb)
    em = m.n("ShaderNodeEmission")
    m.put(em.inputs["Color"], warm)
    gain = m.n("ShaderNodeValue")
    gain.name = "gain"
    gain.outputs[0].default_value = strength
    eye = m.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    m.put(em.inputs["Strength"], m.mul(s, gain.outputs[0], m.mr(eye, 0.0, 1.0, 1.0, seen)))
    m.surface(em.outputs[0])
    m.m.cycles.emission_sampling = "FRONT"
    return m.m


def dead_cover(name="lamp cover off", rgb=(0.50, 0.545, 0.495), ribs=0.006, along="x"):
    """A prismatic cover with its tube off: milky, ribbed, dust and flies inside."""
    m = Mat(name, rgb, 0.30)
    o = m.obj()
    x, y, z = m.xyz(o)
    L = x if along == "x" else y
    a = m.noise(o, 12.0, 6.0, 0.7)
    col = m.mix(m.mr(a, 0.36, 0.72, 0.0, 0.55), rgb, k(rgb, 0.55))
    col = m.mix(m.mr(m.noise(o, 60.0, 4.0, 0.7), 0.66, 0.72, 0.0, 0.8), col, (0.05, 0.048, 0.04))
    m.set(base=col, trans=0.0)
    m.bump(m.sin(m.mul(L, 2 * math.pi / ribs)), 0.35, 0.0008)
    return m.m


def lens_glass(name="clock glass", dust=0.022, rough=0.015):
    """A thin clear pane: mostly through, a mirror at a slant, a little dust."""
    m = Mat(name)
    o = m.obj()
    t, g, d = m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfDiffuse")
    t.inputs["Color"].default_value = (0.95, 0.97, 0.955, 1)
    g.inputs["Roughness"].default_value = rough
    d.inputs["Color"].default_value = (0.6, 0.64, 0.6, 1)
    fr = m.n("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.48
    a, b = m.n("ShaderNodeMixShader"), m.n("ShaderNodeMixShader")
    m.put(a.inputs[0], m.mul(m.mr(m.noise(o, 16.0, 6.0, 0.7), 0.35, 0.75, 0.3, 1.6), dust))
    m.nt.links.new(t.outputs[0], a.inputs[1])
    m.nt.links.new(d.outputs[0], a.inputs[2])
    m.nt.links.new(m.mul(fr.outputs[0], 0.9), b.inputs[0])
    m.nt.links.new(a.outputs[0], b.inputs[1])
    m.nt.links.new(g.outputs[0], b.inputs[2])
    m.surface(b.outputs[0])
    return m.m


def dial(name="clock dial", rgb=(0.84, 0.86, 0.82)):
    m = Mat(name, rgb, 0.55)
    o = m.obj()
    a = m.noise(o, 9.0, 5.0, 0.6)
    m.set(base=m.mix(m.mr(a, 0.3, 0.75, 0.0, 0.4), rgb, (rgb[0] * 0.93, rgb[1] * 0.90, rgb[2] * 0.76)))
    return m.m


def screen_black(name="dark screen"):
    m = Mat(name, (0.006, 0.007, 0.008), 0.10)
    o = m.obj()
    s = m.mr(m.noise(o, 22.0, 6.0, 0.68), 0.42, 0.74, 0.0, 1.0)
    m.set(rough=m.add(0.07, m.mul(s, 0.16)), base=m.mix(m.mul(s, 0.4), (0.006, 0.007, 0.008), (0.022, 0.024, 0.024)))
    return m.m


def build():
    """Everything the hospital uses, by name in M."""
    vinyl(worn_off=0.8)
    cream = (0.640, 0.632, 0.535)                                                   # old cream eggshell: it gives the lamps' light back
    paint("wall bay back", cream, "x", 0.13, plume=(-1.20, 1.80, 0.60), rough=0.46)
    paint("wall bay side", k(cream, 0.97), "y", 0.37)
    paint("wall hall", k(cream, 0.93), "y", 0.62, tex=("wall", 8))
    paint("wall right", k(cream, 0.92), "y", 0.08, tex=("wall", 8))
    paint("wall end", k(cream, 0.88), "x", 0.44, tex=("wall", 8))
    cladding("vinyl x", axis="x", off=0.21)
    cladding("vinyl y", axis="y", off=0.55, tex=("wall", 8))
    ceiling_tile()
    enamel("t bar", (0.50, 0.53, 0.48), 0.38, 0.2, dirt=0.2)
    metal("chrome", (0.60, 0.62, 0.62), 0.14, dull=0.24)
    metal("stainless", (0.50, 0.52, 0.52), 0.26, 0.12)
    metal("aluminium", (0.50, 0.53, 0.52), 0.34, 0.08)
    enamel("grey enamel", (0.335, 0.375, 0.365), 0.34, 0.6)
    enamel("white enamel", (0.560, 0.600, 0.560), 0.34, 0.4)
    enamel("door paint", (0.060, 0.130, 0.165), 0.40, 0.25, base=(0.25, 0.20, 0.14), dirt=0.3)
    plastic("white plastic", (0.565, 0.600, 0.545), 0.36, 0.12, age=0.5)
    plastic("grey plastic", (0.235, 0.270, 0.268), 0.46, 0.3)
    plastic("dark plastic", (0.045, 0.055, 0.060), 0.46, 0.3)
    plastic("rail plastic", (0.060, 0.150, 0.165), 0.42, 0.35, dirt=0.45)
    plastic("skirting", (0.022, 0.066, 0.072), 0.38, 0.2, dirt=0.5)
    plastic("sharps yellow", (0.720, 0.690, 0.030), 0.34, 0.12, through=0.25, dirt=0.16)
    plastic("sharps lid", (0.760, 0.700, 0.040), 0.30, 0.10, dirt=0.12)
    shell_blue()
    plastic("call red", (0.52, 0.040, 0.030), 0.35, 0.1)
    plastic("switch green", (0.05, 0.24, 0.12), 0.35, 0.1)
    plastic("gas white", (0.60, 0.63, 0.60), 0.3, 0.1)
    plastic("gas yellow", (0.58, 0.50, 0.030), 0.35, 0.1)
    plastic("pulp grey", (0.255, 0.265, 0.245), 0.95, 0.8, 340.0, dirt=0.3, spec=0.1)
    plastic("label", (0.58, 0.60, 0.56), 0.6, 0.05, dirt=0.15)
    plastic("glove box", (0.30, 0.42, 0.52), 0.55, 0.1, dirt=0.2)
    plastic("tubing", (0.20, 0.42, 0.30), 0.22, 0.05, through=0.3)
    rubber()
    black()
    black("clock black", (0.014, 0.015, 0.016), 0.30)
    curtain()
    cotton("sheet")
    cotton("pillowcase", (0.440, 0.600, 0.930), 0.75)
    cellular()
    wipe_clean()
    lens_glass()
    dial()
    screen_black()
    dead_cover("cover off y", along="y")
    dead_cover("cover off x", along="x")
    return M
