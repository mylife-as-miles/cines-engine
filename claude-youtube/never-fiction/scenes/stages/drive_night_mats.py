"""Materials for drive_night: an English cul-de-sac after frost. Full colour in the surfaces (brick reds, a green door, blue
paint, grass), weather and wear on all of it, and one frost that lies on whatever faces the sky.

Only Maria's car is ever gold, and that is light, not paint: nothing here is gold.
"""
import math

from drive_night_nodes import Mat, S, emitter, lin

FROST = (0.60, 0.70, 0.80)
M = {}


def keep(name):
    """Make each material once, on demand."""
    def deco(f):
        def g(*a, **k):
            key = (name, a, tuple(sorted(k.items())))
            if key not in M:
                M[key] = f(*a, **k)
            return M[key]
        return g
    return deco


# ---------------------------------------------------------------- frost
def frost(T, amount, P=None, lie=(0.25, 0.80), big=0.55, mid=6.0, fine=130.0, soft=(0.30, 0.78)):
    """How much frost lies here, 0..1: patches on three scales, only on what faces the sky (`lie`: from, full)."""
    P = P or T.pos()
    m = (T.noise(P, big, 3, 0.55) - 0.5) * 0.9 + (T.noise(P, mid, 4, 0.62) - 0.5) * 0.9 + (T.noise(P, fine, 2, 0.6) - 0.5) * 0.6 + amount
    m = m.ramp(*soft)
    return m * T.up().ramp(*lie) if lie else m


def finish(T, color, rough, mask, normal=None, glitter=1.0, P=None, cell=420.0, far=13.0, colour=FROST, **kw):
    """Lay the frost over a finished surface: pale grains, rough, with single crystals that flash as the eye moves."""
    P = P or T.pos()
    grain = T.noise(P, 300.0, 2, 0.7)
    T.set(color=T.mix(mask, color, T.times(colour, grain.ramp(0.25, 0.8, 0.62, 1.22))), rough=T.fmix(mask, rough, 0.72), **kw)
    hb = T.bumped(grain, 0.0011, mask * 0.9, normal)
    T.put(T.b.inputs["Normal"], hb)
    if glitter:
        d, c = T.vor(P, cell, ("Distance", "Color"))
        r, g, b = T.sep(c, rgb=True)
        sel = r.over(0.90) * d.under(0.42) * mask.ramp(0.25, 0.7) * T.dist().ramp(2.5, far, 1.0, 0.0) * glitter
        nm = T.vec("NORMALIZE", T.vec("ADD", S(T, T.geo().outputs["Normal"]), T.vec("SCALE", T.vec("SUBTRACT", c, (0.5, 0.5, 0.5)), scale=1.5)))
        gl = T.shader("ShaderNodeBsdfGlossy", Color=(0.92, 0.96, 1.0), Roughness=0.28, Normal=nm)
        T.surface(T.blend(sel, T.b.outputs[0], gl))
    return T.m


# ---------------------------------------------------------------- walls
BRICKS = {
    "red": ("#5A2A20", "#7C3B2A", "#8E4B35", "#985A41", "#6C3B33", "#452A2A"),
    "brown": ("#4B2E25", "#6A4433", "#7A523D", "#86604A", "#5B3F36", "#3B2B29"),
    "buff": ("#7B6044", "#9B7C58", "#A98B66", "#B09573", "#846A50", "#5E4C3E"),
    "plum": ("#47262A", "#613238", "#743F40", "#7F4E4A", "#553036", "#38242A"),
}


def _brick_tone(T, r, kind):
    c = [lin(h) for h in BRICKS[kind]]
    return T.stops(r, (0.0, c[0]), (0.24, c[1]), (0.48, c[2]), (0.70, c[3]), (0.87, c[4]), (1.0, c[5]))


def _wall_weather(T, col, z, P):
    """Rain and splash: darker and a little green low down, pale salts here and there, soot in soft streaks."""
    low = z.ramp(0.15, 0.95, 1.0, 0.0) * T.noise(P, 2.6, 3, 0.6).ramp(0.25, 0.7)
    col = T.mix(low * 0.62, col, (0.022, 0.024, 0.016))
    salt = (T.noise(P, 1.3, 4, 0.62) * 0.7 + T.noise(P, 21, 2, 0.6) * 0.3).ramp(0.60, 0.74)
    col = T.mix(salt * 0.24, col, (0.42, 0.39, 0.35))
    run = T.noise(T.stretch(P, (5.0, 5.0, 0.45)), 1.0, 3, 0.55).ramp(0.50, 0.78)
    return T.mix(run * 0.30, col, (0.03, 0.028, 0.027))


@keep("brick")
def brick(kind="red"):
    """Bricks that are geometry: every one its own tone, sand-faced, with burnt ends."""
    T = Mat(f"brick {kind}")
    r, g, b, a = T.rnd()
    P = T.pos()
    col = _brick_tone(T, r, kind)
    face = T.noise(P, 55, 4, 0.65)
    col = T.times(col, face.ramp(0.25, 0.8, 0.62, 1.30) * b.ramp(0, 1, 0.80, 1.16, False))
    burnt = T.noise(P, 13, 3, 0.6).ramp(0.52, 0.72) * g.over(0.55)
    col = T.mix(burnt * 0.55, col, (0.035, 0.022, 0.022))
    col = _wall_weather(T, col, T.xyz()[2], P)
    h = T.noise(P, 190, 3, 0.7) * 0.6 + T.noise(P, 34, 3, 0.6) * 0.4
    nm = T.bumped(h, 0.0030)
    fr = frost(T, 0.56, lie=(0.45, 0.9))
    return finish(T, col, 0.88, fr, nm, 0.0)


@keep("mortar")
def mortar():
    T = Mat("mortar")
    P = T.pos()
    g = T.noise(P, 60, 4, 0.65)
    col = T.stops(g, (0.25, (0.115, 0.105, 0.090)), (0.55, (0.20, 0.185, 0.160)), (0.8, (0.28, 0.262, 0.232)))
    col = _wall_weather(T, col, T.xyz()[2], P)
    T.set(color=col, rough=0.95)
    T.bump(g * 0.5 + T.noise(P, 260, 2, 0.7) * 0.5, 0.0040)
    return T.m


@keep("brickwork")
def brickwork(kind="red", seed=0.0):
    """Brickwork drawn in the shader for the houses further off: in each house's own coordinates, so it turns with the wall."""
    T = Mat(f"brickwork {kind}")
    x, y, z = T.oxyz()
    tc = T.once("tc", lambda: T.n("ShaderNodeTexCoord"))
    nx, _, _ = T.sep(S(T, tc.outputs["Normal"]))
    u = T.fmix(nx.abs().over(0.5), x, y)
    row = (z / 0.075).floor()
    v = (z / 0.075).fract()
    cu = u / 0.225 + (row * 0.5).fract()
    col, f = cu.floor(), cu.fract()
    e = (f.min(1.0 - f) * 0.225).min(v.min(1.0 - v) * 0.075)
    joint = e.ramp(0.0038, 0.0065, 1.0, 0.0)
    r = T.white(T.comb(col, row, seed))
    c = _brick_tone(T, r, kind)
    P = T.pos()
    c = T.times(c, T.noise(P, 55, 3, 0.65).ramp(0.25, 0.8, 0.68, 1.25))
    c = T.mix(joint, c, (0.20, 0.185, 0.160))
    c = _wall_weather(T, c, z, P)
    T.set(color=c, rough=0.9)
    T.bump(joint.inv() + T.noise(P, 130, 2, 0.6) * 0.4, 0.006)
    return T.m


@keep("render")
def render_coat(hexa="#C9C3B4"):
    """Pebble-dash or a rough painted render: pale, stained below the sills."""
    T = Mat("render " + hexa)
    P = T.pos()
    d = T.vor(P, 95)
    c = T.times(lin(hexa), T.noise(P, 5, 4, 0.6).ramp(0.2, 0.8, 0.66, 1.06) * d.ramp(0.1, 0.7, 1.1, 0.72))
    run = T.noise(T.stretch(P, (7.0, 7.0, 0.35)), 1.0, 3, 0.6).ramp(0.48, 0.75)
    c = T.mix(run * 0.42, c, (0.09, 0.085, 0.072))
    T.set(color=c, rough=0.93)
    T.bump(d.ramp(0.0, 0.7, 1.0, 0.0), 0.006)
    return T.m


@keep("tile")
def rooftile(kind="brown", amount=0.66):
    """Concrete tiles: each with its own tone, lichen, moss in the laps, and the night's frost."""
    T = Mat(f"roof tile {kind}")
    r, g, b, a = T.rnd()
    P = T.pos()
    pal = dict(brown=("#3E322D", "#574438", "#6A5344", "#4A3F3C"), grey=("#33363A", "#484B4F", "#5A5B5C", "#3D3F44"), red=("#5A2E22", "#77402E", "#8A503A", "#4F2F29"))[kind]
    c = [lin(h) for h in pal]
    col = T.stops(r, (0.0, c[0]), (0.35, c[1]), (0.7, c[2]), (1.0, c[3]))
    col = T.times(col, T.noise(P, 90, 3, 0.7).ramp(0.25, 0.8, 0.7, 1.25))
    lich = T.noise(P, 17, 4, 0.62).ramp(0.60, 0.70) * g.over(0.35)
    col = T.mix(lich * 0.55, col, (0.27, 0.27, 0.20))
    moss = T.noise(P, 5.5, 4, 0.6).ramp(0.60, 0.74)
    col = T.mix(moss * 0.7, col, (0.030, 0.042, 0.014))
    nm = T.bumped(T.noise(P, 240, 2, 0.7) * 0.5 + moss * T.noise(P, 60, 2, 0.6), 0.004)
    return finish(T, col, 0.88, frost(T, amount - 0.10 + b * 0.16, lie=(0.35, 0.80), big=0.35), nm, 0.5)


@keep("upvc")
def upvc(hexa="#D9DBD7"):
    """White window plastic: a little grey, rain marks, dirt in its corners."""
    T = Mat("upvc " + hexa)
    P = T.pos()
    dirt = T.noise(T.stretch(P, (9, 9, 1.6)), 1.0, 4, 0.6).ramp(0.45, 0.78)
    c = T.mix(dirt * 0.42, lin(hexa), (0.20, 0.20, 0.17))
    T.bump(T.noise(P, 160, 2, 0.6), 0.0003)
    return finish(T, c, 0.34, frost(T, 0.60, lie=(0.5, 0.95)), None, 0.0)


@keep("paintwood")
def painted(hexa, rough=0.35, wear=0.25):
    """Gloss paint on wood or steel: brush marks, chips at the foot, dust."""
    T = Mat("paint " + hexa)
    P = T.pos()
    z = T.xyz()[2]
    c = T.times(lin(hexa), T.noise(P, 7, 3, 0.6).ramp(0.2, 0.8, 0.82, 1.12))
    chip = (T.noise(P, 46, 4, 0.66) + z.ramp(0.3, 1.0, 0.12, 0.0)).ramp(0.70, 0.74) * wear
    c = T.mix(chip, c, (0.20, 0.16, 0.12))
    grain = T.noise(T.stretch(P, (60, 60, 3.0)), 1.0, 3, 0.6)
    T.set(color=c, rough=T.noise(P, 11, 3, 0.6).ramp(0.3, 0.8, rough - 0.08, rough + 0.16))
    T.bump(grain, 0.0006)
    return T.m


@keep("concrete")
def concrete(tone="#8D8A81", amount=0.50, parts=True, name="concrete"):
    """Cast concrete: kerbs, copings, sills, slabs. Each part its own tone; fines worn to the stone, black lichen, moss."""
    T = Mat(name)
    P = T.pos()
    c = T.times(lin(tone), T.noise(P, 3.1, 4, 0.6).ramp(0.2, 0.8, 0.62, 1.10))
    if parts:
        r, g, b, a = T.rnd()
        c = T.mix(g.ramp(0.0, 1.0, 0.0, 0.30, False), T.times(c, r.ramp(0, 1, 0.72, 1.20, False)), (0.19, 0.165, 0.13))
    stone, sc = T.vor(P, 105, ("Distance", "Color"))
    sr, _, _ = T.sep(sc, rgb=True)
    worn = T.noise(P, 9, 3, 0.6).ramp(0.42, 0.68)
    c = T.mix(worn * stone.ramp(0.15, 0.42, 1.0, 0.0) * 0.55, c, T.stops(sr, (0.0, (0.05, 0.045, 0.04)), (0.5, (0.22, 0.19, 0.15)), (1.0, (0.34, 0.33, 0.31))))
    lich = T.noise(P, 24, 4, 0.66).ramp(0.60, 0.68)
    c = T.mix(lich * 0.55, c, (0.028, 0.028, 0.026))
    h = T.noise(P, 150, 3, 0.7) * 0.5 + (worn * stone.ramp(0.0, 0.5, 1.0, 0.0)) * 0.5
    return finish(T, c, 0.86, frost(T, amount), T.bumped(h, 0.0026), 1.0)


# ---------------------------------------------------------------- the ground
def _stones(T, P, scale, pale):
    """Chippings in bitumen: height 0..1 and colour."""
    d, c = T.vor(P, scale, ("Distance", "Color"))
    r, g, b = T.sep(c, rgb=True)
    h = d.ramp(0.10, 0.62, 1.0, 0.0) * g.ramp(0, 1, 0.55, 1.0, False)
    col = T.stops(r, (0.0, (0.022, 0.023, 0.026)), (0.35, (0.050, 0.050, 0.054)), (0.65, (0.088, 0.083, 0.078)), (0.86, (0.12, 0.105, 0.095)), (1.0, (0.17, 0.17, 0.175)))
    return h, T.times(col, pale), r


@keep("road")
def road():
    """Old wet tarmac: chippings standing out of bitumen, wheel tracks, patches, water in the low places with a skin of ice,
    frost where nothing has driven. The mesh gives `water` (metres of depth, negative = dry), `frost` and `patch`."""
    T = Mat("road")
    P = T.pos()
    x, y, z = T.xyz()
    F = T.comb(x, y, 0.0)
    water = T.attr("water") + (T.noise(F, 7.0, 4, 0.62) - 0.5) * 0.009
    fa, patch, track = T.attr("frost"), T.attr("patch"), T.attr("track")
    h1, c1, r1 = _stones(T, F, 92.0, 1.0)
    h2, c2, r2 = _stones(T, T.vec("ADD", F, (3.3, 7.1, 0.0)), 190.0, 0.8)
    mac = T.noise(F, 1.4, 4, 0.6)
    h = T.fmix(patch.over(0.5), h1 * 0.72 + h2 * 0.28, h2 * 0.75)
    bit = T.times((0.0125, 0.0130, 0.0150), mac.ramp(0.2, 0.8, 0.6, 1.5))
    col = T.mix(h.ramp(0.30, 0.66) * T.fmix(patch.over(0.5), 1.0, 0.45), bit, T.mix(0.35, c1, c2))
    col = T.times(col, T.fmix(track, 1.12, 0.74))
    # damp: everything is damp; the low places hold water
    damp = (T.noise(F, 0.9, 4, 0.6) * 0.55 + track * 0.42 + T.noise(F, 15, 3, 0.6) * 0.25).ramp(0.28, 0.82)
    fill = (water + (1.0 - h) * 0.0045).ramp(0.0000, 0.0052)
    col = T.times(col, damp.ramp(0, 1, 1.0, 0.58, False) * fill.ramp(0, 1, 1.0, 0.62, False))
    rough = T.fmix(fill, T.fmix(damp, 0.66, 0.30), 0.045)
    bump = T.bumped(h, 0.0052, T.fmix(fill, T.fmix(patch.over(0.5), 1.0, 0.6), 0.03))
    bump = T.bumped(T.noise(F, 24, 3, 0.55), 0.0016, fill.inv() * 0.8, bump)
    # a skin of ice at the edges of the water: pale, scratched
    ice = water.ramp(-0.004, 0.0, 0.0, 1.0) * water.ramp(0.0015, 0.0065, 1.0, 0.0)
    fern = T.noise(T.warp(F, 0.10, 9.0), 55, 4, 0.7).ramp(0.46, 0.62)
    fr = frost(T, 0.20 + fa * 0.62 + h * 0.20 - damp * 0.16 - track * 0.20, lie=None, big=0.42, mid=4.2, fine=95) * fill.inv()
    mask = (fr + ice * fern * 0.55).clamp()
    return finish(T, col, rough, mask, bump, 1.3, far=16.0, spec=0.5)


@keep("drive")
def drive():
    """The concrete drive in its bays: brushed, cracked, an oil stain where a car stands every night."""
    T = Mat("drive concrete")
    P = T.pos()
    x, y, z = T.xyz()
    F = T.comb(x, y, 0.0)
    fa, oil, crack = T.attr("frost"), T.attr("oil"), T.attr("crack")
    c = T.times(lin("#8E897C"), T.noise(F, 1.7, 5, 0.62).ramp(0.2, 0.8, 0.52, 1.12))
    stone, sc = T.vor(F, 88, ("Distance", "Color"))
    sr, sg, _ = T.sep(sc, rgb=True)
    worn = T.noise(F, 2.3, 4, 0.62).ramp(0.44, 0.66)
    c = T.mix(worn * stone.ramp(0.14, 0.44, 1.0, 0.0) * 0.7, c, T.stops(sr, (0.0, (0.05, 0.045, 0.045)), (0.4, (0.17, 0.13, 0.10)), (0.75, (0.25, 0.23, 0.20)), (1.0, (0.36, 0.35, 0.34))))
    c = T.mix((oil * T.noise(F, 7, 4, 0.66).ramp(0.28, 0.6)).clamp() * 0.88, c, (0.012, 0.011, 0.010))
    c = T.mix(T.noise(F, 31, 4, 0.66).ramp(0.58, 0.68) * 0.5, c, (0.035, 0.036, 0.030))
    line = crack.ramp(0.0016, 0.0050, 1.0, 0.0)
    c = T.mix(line * 0.9, c, (0.018, 0.020, 0.012))
    brush = T.noise(T.warp(T.stretch(F, (2.0, 150.0, 1.0)), 0.6, 1.2), 1.0, 2, 0.6)
    h = brush * 0.30 * worn.inv() + stone.ramp(0.0, 0.5, 1.0, 0.0) * worn * 0.5 + T.noise(F, 120, 3, 0.7) * 0.35 - line * 1.6
    damp = (T.noise(F, 0.8, 4, 0.6) + oil * 0.2).ramp(0.42, 0.66)
    c = T.times(c, damp.ramp(0, 1, 1.0, 0.60, False))
    fr = frost(T, 0.12 + fa * 0.62 - oil * 0.25, lie=None, big=0.6, mid=5.0)
    return finish(T, c, T.fmix(damp, 0.82, 0.42), fr, T.bumped(h, 0.0034), 1.2)


@keep("soil")
def soil():
    T = Mat("soil")
    P = T.pos()
    n = T.noise(P, 26, 5, 0.66)
    c = T.stops(n, (0.25, (0.012, 0.010, 0.007)), (0.55, (0.030, 0.026, 0.015)), (0.8, (0.055, 0.050, 0.028)))
    return finish(T, c, 0.95, frost(T, 0.52, lie=(0.2, 0.7), mid=9.0), T.bumped(n, 0.020), 0.6)


@keep("grass")
def grass():
    """Frosted blades: green at the root, pale from the middle up; some dead straw."""
    T = Mat("grass")
    nd = T.n("ShaderNodeHairInfo")
    up = S(T, nd.outputs["Intercept"])
    tone = T.attr("tone")
    c = T.stops(tone, (0.0, lin("#223816")), (0.40, lin("#3D5A24")), (0.74, lin("#64773A")), (0.88, lin("#8D8554")), (1.0, lin("#A99B6E")))
    P = T.pos()
    lie = (T.noise(P, 1.1, 3, 0.6) * 0.55 + tone * 0.25 + up * 0.60).ramp(0.52, 0.95)
    c = T.mix(lie * 0.88, c, FROST)
    T.set(color=c, rough=0.6, spec=0.3)
    tr = T.shader("ShaderNodeBsdfTranslucent", Color=c)
    T.surface(T.blend(0.28, T.b.outputs[0], tr))
    return T.m


@keep("leaf")
def leaf(kind="privet"):
    """Hedge leaves and ivy: dark, waxy, edged with frost."""
    T = Mat(f"leaf {kind}")
    r, g, b, a = T.rnd()
    pal = dict(privet=("#16280F", "#243D18", "#3A5222", "#5C5B2B"), laurel=("#10240F", "#1B3A18", "#2E5426", "#4E6830"), dead=("#3A2415", "#5A3A20", "#7A5431", "#4A3322"))[kind]
    c = [lin(h) for h in pal]
    col = T.stops(r, (0.0, c[0]), (0.4, c[1]), (0.8, c[2]), (1.0, c[3]))
    P = T.pos()
    edge = T.attr("edge")
    m = (edge * 0.55 + T.up().abs().ramp(0.1, 0.9) * 0.55 + (T.noise(P, 60, 3, 0.65) - 0.5) * 0.9 + g * 0.25).ramp(0.50, 0.95)
    T.set(color=T.mix(m * 0.9, col, FROST), rough=T.fmix(m, 0.38, 0.75), spec=0.45)
    tr = T.shader("ShaderNodeBsdfTranslucent", Color=T.times(col, 1.6))
    T.surface(T.blend(0.16, T.b.outputs[0], tr))
    return T.m


@keep("bark")
def bark():
    T = Mat("bark")
    P = T.pos()
    n = T.noise(T.stretch(P, (22, 22, 5)), 1.0, 4, 0.66)
    c = T.stops(n, (0.25, lin("#1E1A17")), (0.55, lin("#3D352E")), (0.85, lin("#6A6055")))
    c = T.mix(T.noise(P, 6, 3, 0.6).ramp(0.58, 0.72) * 0.5, c, (0.075, 0.095, 0.050))
    return finish(T, c, 0.9, frost(T, 0.62, lie=(0.1, 0.75), big=1.4), T.bumped(n, 0.010), 0.0)


@keep("twig")
def twig():
    """Twigs, drawn as hair: dark, furred with frost on their upper side."""
    T = Mat("twig")
    tone = T.attr("tone")
    c = T.stops(tone, (0.0, lin("#241C1A")), (0.5, lin("#40322B")), (1.0, lin("#5A4A3F")))
    m = (T.up().ramp(-0.25, 0.75) * 0.95 + (T.noise(T.pos(), 3.0, 3, 0.6) - 0.5) * 0.9).clamp()
    T.set(color=T.mix(m * 0.82, c, FROST), rough=0.75, spec=0.3)
    return T.m


@keep("plastic")
def plastic(hexa="#20352A", rough=0.48, amount=0.66):
    """Moulded plastic: scuffs, sun-bleach, muck in the grain. Wheelie bins, lids, flowerpots."""
    T = Mat("plastic " + hexa)
    P = T.pos()
    bleach = T.noise(P, 2.4, 3, 0.6).ramp(0.3, 0.8)
    c = T.mix(bleach * 0.30, lin(hexa), T.times(lin(hexa), 2.2))
    sc = T.noise(T.stretch(T.warp(P, 0.05, 3.0), (3, 3, 70)), 1.0, 2, 0.7).ramp(0.66, 0.72) * T.noise(P, 5, 2).ramp(0.45, 0.6)
    c = T.mix(sc * 0.30, c, (0.30, 0.30, 0.28))
    c = T.mix(T.noise(T.stretch(P, (8, 8, 0.8)), 1.0, 4, 0.6).ramp(0.5, 0.8) * 0.45, c, (0.05, 0.045, 0.035))
    return finish(T, c, rough, frost(T, amount, lie=(0.25, 0.8), big=1.3), T.bumped(T.noise(P, 420, 2, 0.6), 0.0006), 0.8)


@keep("galv")
def galvanised(hexa="#7D838A", metal=0.55):
    """Zinc gone dull: lamp columns, posts, dish arms."""
    T = Mat("galvanised " + hexa)
    P = T.pos()
    sp = T.vor(T.warp(P, 0.02, 20), 55, "Color")
    r, _, _ = T.sep(sp, rgb=True)
    c = T.times(lin(hexa), r.ramp(0, 1, 0.78, 1.14, False) * T.noise(T.stretch(P, (8, 8, 1.0)), 1.0, 3, 0.6).ramp(0.3, 0.8, 1.1, 0.62))
    return finish(T, c, 0.50, frost(T, 0.62, lie=(0.3, 0.85), big=1.3), T.bumped(T.noise(P, 90, 3, 0.6), 0.0008), 0.0, metal=metal)


@keep("fence")
def timber(hexa="#5E5145", along=(60.0, 60.0, 2.2), amount=0.62):
    """Fence boards gone grey: every board its own tone, grain, knots, green at the foot."""
    T = Mat("timber " + hexa)
    r, g, b, a = T.rnd()
    P = T.vec("ADD", T.pos(), T.comb(0.0, 0.0, r * 7.0))
    gr = T.noise(T.stretch(T.warp(P, 0.02, 5.0), along), 1.0, 4, 0.62)
    c = T.times(lin(hexa), gr.ramp(0.2, 0.8, 0.45, 1.5) * g.ramp(0, 1, 0.68, 1.30, False))
    c = T.mix(b * 0.35, c, lin("#6C6A66"))
    c = T.mix(T.xyz()[2].ramp(0.15, 0.8, 1.0, 0.0) * T.noise(P, 4, 3, 0.6).ramp(0.3, 0.7) * 0.6, c, (0.030, 0.038, 0.016))
    return finish(T, c, 0.86, frost(T, amount, lie=(0.3, 0.85), big=1.0), T.bumped(gr, 0.0030), 0.0)


@keep("metalpaint")
def metal_painted(hexa="#22252A", rough=0.5):
    T = Mat("painted metal " + hexa)
    P = T.pos()
    rust = T.noise(P, 30, 5, 0.66).ramp(0.66, 0.72)
    c = T.mix(rust * 0.7, T.times(lin(hexa), T.noise(P, 9, 3).ramp(0.2, 0.8, 0.8, 1.2)), (0.085, 0.034, 0.014))
    return finish(T, c, rough, frost(T, 0.55, lie=(0.4, 0.9), big=1.0), T.bumped(T.noise(P, 120, 3), 0.0008), 0.0)


@keep("castiron")
def cast_iron():
    """Gully grates and covers: iron polished by tyres on its ribs, black in between."""
    T = Mat("cast iron")
    P = T.pos()
    n = T.noise(P, 90, 4, 0.66)
    c = T.stops(n, (0.3, (0.012, 0.011, 0.011)), (0.6, (0.040, 0.034, 0.030)), (0.8, (0.085, 0.060, 0.042)))
    return finish(T, c, 0.42, frost(T, 0.44, lie=(0.5, 0.95)), T.bumped(n, 0.0016), 1.0, metal=0.55)


# ---------------------------------------------------------------- glass, cloth, light
@keep("pane")
def pane(tint=(0.80, 0.88, 0.86), wave=0.0022, dusty=0.10):
    """A window pane: what is behind it, and the street lying on it, a little bent as double glazing does."""
    T = Mat("pane")
    P = T.pos()
    nm = T.bumped(T.noise(P, 1.5, 2, 0.5), wave * 12)
    fr = T.n("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.62
    T.put(fr.inputs["Normal"], nm)
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(0.95, 0.97, 1.0), Roughness=0.012, Normal=nm)
    tr = T.shader("ShaderNodeBsdfTransparent", Color=tint)
    df = T.shader("ShaderNodeBsdfDiffuse", Color=(0.30, 0.31, 0.31))
    dust = T.noise(P, 3.5, 4, 0.62).ramp(0.35, 0.8, dusty * 0.25, dusty)
    T.surface(T.blend(S(T, fr.outputs[0]), T.blend(dust, tr, df), gl))
    return T.m


@keep("obscure")
def obscure():
    """The patterned glass of a front door, dark behind: pimpled, so the lamp breaks up in it."""
    T = Mat("obscure glass")
    x, y, z = T.oxyz()
    P = T.comb(x, z, 0.0)
    d = T.vor(P, 62, "Distance", "SMOOTH_F1")
    h = d.ramp(0.05, 0.75, 1.0, 0.0)
    nm = T.bumped(h, 0.0045)
    T.set(color=(0.010, 0.013, 0.014), rough=0.07, spec=0.75, normal=nm)
    return T.m


@keep("cloth")
def cloth(hexa="#5B5A60", weave=900.0):
    T = Mat("cloth " + hexa)
    P = T.pos()
    c = T.times(lin(hexa), T.noise(P, 6, 3, 0.6).ramp(0.2, 0.8, 0.75, 1.15))
    T.set(color=c, rough=0.95, sheen=0.3)
    T.bump(T.noise(P, weave, 1), 0.0006)
    return T.m


@keep("dark")
def dark(v=0.006):
    T = Mat("dark")
    T.set(color=(v, v, v * 1.1), rough=0.9, spec=0.1)
    return T.m


@keep("curtainlit")
def lit_curtain(hexa, strength, folds=26.0, top=0.65):
    """A curtain with a lamp behind it: folds, a brighter middle, never gold."""
    T = Mat("lit curtain " + hexa)
    u = T.uv()
    ux, uy, _ = T.sep(u)
    f = ((T.warp(u, 0.012, 3.0)))
    fx, _, _ = T.sep(f)
    wave = (fx * folds).sin() * 0.5 + 0.5
    w2 = (fx * folds * 2.37 + 1.0).sin() * 0.5 + 0.5
    mid = 1.0 - ((ux - 0.42).abs() * 1.25) ** 2.0
    k = wave.ramp(0, 1, 0.62, 1.0) * w2.ramp(0, 1, 0.84, 1.0) * mid.clamp().ramp(0, 1, 0.42, 1.0) * uy.ramp(0.0, 1.0, 1.0, top)
    T.surface(T.shader("ShaderNodeEmission", Color=T.times(lin(hexa), k), Strength=strength))
    T.m.cycles.emission_sampling = "AUTO"
    return T.m


# ---------------------------------------------------------------- the two cars
def _dirt(T, P, z):
    """Road film on a car in December: heavy at the sills and behind the wheels, thin above."""
    n = T.noise(T.stretch(P, (3.0, 3.0, 1.4)), 1.0, 5, 0.64)
    return (z.ramp(0.20, 0.78, 0.92, 0.10) + (n - 0.5) * 0.85).ramp(0.22, 0.95)


def car_paint(name, hexa, metallic, roof, side):
    """Paint under lacquer, road film, and frost: `roof` on what faces the sky, `side` a thin bloom on the rest."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    base = T.times(lin(hexa), T.noise(P, 1400, 1).ramp(0.3, 0.7, 0.86, 1.14))
    d = _dirt(T, P, z)
    col = T.mix(d * 0.66, base, (0.085, 0.078, 0.068))
    lie = T.up()
    grain = T.noise(P, 210, 3, 0.68)
    big = T.noise(P, 2.1, 4, 0.6)
    fern = T.noise(T.warp(P, 0.09, 6.0, 3), 30, 4, 0.68)
    top = (lie.ramp(0.18, 0.86) * roof + (big - 0.5) * 0.55 + (fern - 0.5) * 0.55 + (grain - 0.5) * 0.45).ramp(0.28, 0.82) * lie.ramp(0.10, 0.42)
    thin = ((big - 0.5) * 1.1 + (fern - 0.5) * 0.9 + (grain - 0.5) * 0.9 + side).ramp(0.30, 0.95) * 0.46
    fr = top.max(thin)
    rough = T.fmix(d, 0.34, 0.66)
    T.set(metal=T.fmix(fr, T.fmix(d, metallic, 0.05), 0.0), coat=T.fmix(fr, T.fmix(d, 1.0, 0.25), 0.0), coat_rough=T.fmix(d, 0.018, 0.30), spec=0.5)
    nm = T.bumped(T.noise(P, 46, 2, 0.5), 0.00016)
    T.put(T.b.inputs["Coat Normal"], nm)
    return finish(T, col, rough, fr, None, 1.0, P=P, cell=520.0, far=12.0)


def car_glass(name, edge, tint, grow, all_over, clear=0.0):
    """Glass with frost grown in from its rubber: `edge` is the attribute holding the distance to the edge (metres, negative
    inside). In the middle it is clear: that is where the gold lies."""
    T = Mat(name)
    P = T.obj()
    inn = -T.attr(edge)
    big = T.noise(P, 2.6, 3, 0.6)
    fern = T.noise(T.warp(P, 0.16, 7.0, 3), 24, 5, 0.70)
    needle = T.noise(T.warp(T.stretch(P, (9.0, 9.0, 46.0)), 2.4, 0.7, 3), 1.0, 3, 0.65)
    grain = T.noise(P, 260, 2, 0.7)
    m = inn.ramp(0.0, grow, 0.85, 0.0) + all_over + (big - 0.5) * 0.85 + (fern - 0.5) * 0.95 + (needle - 0.5) * 0.35 + (grain - 0.5) * 0.35
    m = (m - clear).ramp(0.30, 0.74)
    film = ((big * 0.5 + fern * 0.5) - 0.28).ramp(0.0, 0.5) * 0.075
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.60
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(0.96, 0.98, 1.0), Roughness=0.008)
    tr = T.shader("ShaderNodeBsdfTransparent", Color=tint)
    hz = T.shader("ShaderNodeBsdfDiffuse", Color=FROST)
    glass = T.blend(S(T, fn.outputs[0]), T.blend(film, tr, hz), gl)
    ng = T.bumped(grain * 0.6 + fern * 0.4, 0.0016)
    T.set(color=T.times(FROST, grain.ramp(0.2, 0.8, 0.70, 1.25)), rough=0.46, spec=0.5, normal=ng)
    thick = T.blend(m.ramp(0.0, 1.0, 0.35, 0.86, False), T.shader("ShaderNodeBsdfTransparent", Color=(0.85, 0.92, 0.96)), T.b.outputs[0])
    d, c = T.vor(P, 560, ("Distance", "Color"))
    r, _, _ = T.sep(c, rgb=True)
    nm = T.vec("NORMALIZE", T.vec("ADD", S(T, T.geo().outputs["Normal"]), T.vec("SCALE", T.vec("SUBTRACT", c, (0.5, 0.5, 0.5)), scale=1.4)))
    spark = T.shader("ShaderNodeBsdfGlossy", Color=(0.95, 0.97, 1.0), Roughness=0.25, Normal=nm)
    thick = T.blend(r.over(0.88) * d.under(0.42) * T.dist().ramp(2.5, 12, 1.0, 0.0), thick, spark)
    T.surface(T.blend(m, glass, thick))
    return T.m


def _lens(name, colours, line=True):
    """A lamp lens, unlit: coloured plastic over its bowl, ribbed inside. colours: (height, colour) stops from below."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    nd = T.n("ShaderNodeValToRGB")
    nd.color_ramp.interpolation = "CONSTANT"
    lo, hi = 0.66, 1.02
    st = [((h - lo) / (hi - lo), c) for h, c in colours]
    while len(nd.color_ramp.elements) < len(st):
        nd.color_ramp.elements.new(0.5)
    for e, (p, c) in zip(nd.color_ramp.elements, st):
        e.position, e.color = max(p, 0.0), (*c, 1.0)
    T.put(nd.inputs[0], z.ramp(lo, hi, 0, 1, False))
    col = S(T, nd.outputs[0])
    ribs = ((y * 2 * math.pi / 0.011).sin() * (z * 2 * math.pi / 0.011).sin()) * 0.5 + 0.5
    nm = T.bumped(ribs, 0.0022)
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.50
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.02)
    tr = T.shader("ShaderNodeBsdfTransparent", Color=col)
    body = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": T.times(col, 0.55), "Roughness": 0.35, "Normal": nm})
    fr = (T.noise(P, 3, 3, 0.6) * 0.6 + T.noise(P, 40, 4, 0.68) * 0.4).ramp(0.50, 0.72) * 0.55 + z.ramp(0.90, 0.985) * 0.35
    hz = T.shader("ShaderNodeBsdfDiffuse", Color=FROST)
    T.surface(T.blend(fr, T.blend(S(T, fn.outputs[0]), T.blend(0.62, tr, body), gl), hz))
    return T.m


def car_mats(tag, hexa, metallic=0.45, roof=0.74, side=0.10, grow=0.085, all_over=0.02, clear=0.06, rear_all=0.16, trim="#7F868C"):
    """Everything a car of drive_night_car needs. More `roof`, `side` and `all_over`: a car that has stood longer."""
    def plain(name, c, rough, metal=0.0, spec=0.5, am=None, coat=0.0):
        T = Mat(f"{tag} {name}")
        P = T.obj()
        col = T.times(c, T.noise(P, 30, 3, 0.6).ramp(0.2, 0.8, 0.75, 1.25))
        T.set(metal=metal, spec=spec, coat=coat, coat_rough=0.05)
        if am is None:
            T.set(color=col, rough=rough)
            return T.m
        return finish(T, T.mix(_dirt(T, P, T.oxyz()[2]) * 0.5, col, (0.07, 0.065, 0.058)), rough, frost(T, am, P=P, lie=(0.2, 0.8), big=2.0, mid=9), None, 0.6, P=P)
    paint = car_paint(f"{tag} paint", hexa, metallic, roof, side)
    red, amber, clear_c = (0.36, 0.012, 0.010), (0.42, 0.12, 0.012), (0.62, 0.66, 0.66)
    plate = Mat(f"{tag} plate")                                            # a blank plate, furred over with frost and road film
    P = plate.obj()
    fr = (plate.noise(P, 5, 3, 0.6) * 0.5 + plate.noise(P, 55, 4, 0.68) * 0.5).ramp(0.30, 0.62)
    col = plate.mix(plate.noise(P, 14, 4, 0.6).ramp(0.35, 0.75) * 0.6, lin("#A99A56"), (0.075, 0.070, 0.058))
    plate.set(color=plate.mix(fr * 0.85, col, plate.times(FROST, 0.8)), rough=0.6)
    white = plain("front plate", lin("#9A9C98"), 0.5, am=0.55)
    return dict(
        paint=paint, paint_low=paint, void=dark(0.003), black=plain("black", (0.016, 0.017, 0.018), 0.55, am=0.58),
        black_gloss=plain("black gloss", (0.008, 0.008, 0.009), 0.12), rubber=plain("rubber", (0.012, 0.012, 0.013), 0.62),
        steel=plain("steel", (0.40, 0.40, 0.41), 0.4, 1.0), lamp_red=_lens(f"{tag} tail lens", [(0.66, clear_c), (0.762, amber), (0.826, red)]),
        lamp_clear=_lens(f"{tag} head lens", [(0.60, (0.85, 0.88, 0.88)), (0.95, (0.85, 0.88, 0.88))]), lamp_bowl=plain("bowl", (0.55, 0.56, 0.57), 0.22, 1.0),
        lamp_bowl_red=plain("tail bowl", (0.50, 0.50, 0.50), 0.30, 0.9),
        glass_side=car_glass(f"{tag} side glass", "side", (0.62, 0.72, 0.70), grow, all_over, clear),
        glass_rear=car_glass(f"{tag} rear glass", "rg", (0.55, 0.66, 0.64), grow * 1.15, rear_all, clear),
        glass_front=car_glass(f"{tag} windscreen", "ws", (0.70, 0.80, 0.77), grow * 1.3, rear_all + 0.14, clear),
        plate_rear=plate.m, plate_front=white, reflector=plain("reflector", (0.16, 0.006, 0.006), 0.15, coat=1.0),
        mirror=plain("mirror", (0.80, 0.82, 0.84), 0.02, 1.0), tyre=plain("tyre", (0.017, 0.017, 0.018), 0.80, am=0.40),
        trim=plain("wheel trim", lin(trim), 0.38, 0.35, am=0.34), cloth=plain("seat cloth", (0.045, 0.050, 0.060), 0.95, spec=0.2),
        cabin=plain("cabin plastic", (0.022, 0.023, 0.025), 0.62))
