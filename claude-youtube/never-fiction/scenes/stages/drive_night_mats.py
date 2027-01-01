"""Materials for drive_night: an English cul-de-sac on a mild, wet December night. Full colour in the surfaces (brick reds, a
green door, blue paint, grass), weather and wear on all of it, and one rain that has soaked into what is porous and stands in
films and drops on what is not. No frost and no ice: that weekend was seven to ten degrees.

Dials (see `turn`), so that one build gives every hour: wet (1 after the rain, 0 a dry day), her_mist and red_mist (0 clear
.. 1 covered), run (how far the drops on her windscreen have come down).

Only Maria's car is ever gold, and that is light, not paint: nothing here is gold.
"""
import math

from drive_night_nodes import Mat, S, emitter, lin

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


# ---------------------------------------------------------------- weather
DIALS = dict(star_x=0.0, star_y=0.0, star_z=0.0, wet=1.0, her_mist=0.55, red_mist=0.72, run=0.0)
_dials = {}


def dial(T, name):
    """A number the whole set shares: turned after the build (or keyed), never baked in."""
    def make():
        nd = T.n("ShaderNodeValue")
        nd.label = nd.name = name
        nd.outputs[0].default_value = DIALS[name]
        _dials.setdefault(name, []).append(nd.outputs[0])
        return S(T, nd.outputs[0])
    return T.once("dial " + name, make)


def turn(**kw):
    for k, v in kw.items():
        DIALS[k] = v
        for o in _dials.get(k, []):
            o.default_value = v


def damp(T, amount, P=None, lie=(0.25, 0.80), big=0.55, mid=6.0, fine=130.0, soft=(0.30, 0.78)):
    """Where water stands as a film, 0..1: patches on three scales, only on what faces the sky (`lie`: from, full)."""
    P = P or T.pos()
    m = (T.noise(P, big, 3, 0.55) - 0.5) * 0.9 + (T.noise(P, mid, 4, 0.62) - 0.5) * 0.9 + (T.noise(P, fine, 2, 0.6) - 0.5) * 0.3 + amount
    m = m.ramp(*soft) * dial(T, "wet")
    return m * T.up().ramp(*lie) if lie else m


def drops(T, P, scale=150.0, share=0.55, size=(0.16, 0.44)):
    """Drops standing on something smooth: round tops of many sizes. Height 0..1."""
    d, c = T.vor(P, scale, ("Distance", "Color"))
    r, g, b = T.sep(c, rgb=True)
    q = (1.0 - d / r.ramp(0, 1, size[0], size[1], False)).max(0.0)
    return (q * (2.0 - q)).sqrt() * g.under(share) * r.ramp(0, 1, 0.5, 1.0, False)


def finish(T, color, rough, film=None, normal=None, porous=1.0, beads=0.0, film_rough=0.10, sheen=0.30, P=None, film_normal=None, **kw):
    """Wet a finished surface: what is porous goes dark and a little glossy all over, a film of water lies where `film` says,
    and on smooth things the rain stands in beads."""
    w = dial(T, "wet")
    film = 0.0 if film is None else film
    soak = w * porous
    c = T.mix(soak * (0.62 + film * 0.38 if porous else 0.0), color, T.times(color, 0.46)) if porous else color
    r = T.fmix(film, T.fmix(soak * 0.55, rough, 0.30), film_rough)
    T.set(color=c, rough=r, coat=(soak * sheen + film * 0.55).clamp(), coat_rough=T.fmix(film, 0.40, film_rough), **kw)
    T.put(T.b.inputs["Coat IOR"], 1.33)
    if beads:
        P = P or T.pos()
        k = w * beads * T.dist().ramp(4.0, 14.0, 1.0, 0.0)
        h = drops(T, P, 160.0) * 0.7 + drops(T, P, 420.0, 0.6) * 0.3
        normal = T.bumped(h, 0.0016, k, normal)
        T.put(T.b.inputs["Coat Normal"], normal)
    elif film_normal is not None:                                                                # a thin film still follows the grain under it
        T.put(T.b.inputs["Coat Normal"], film_normal)
    if normal is not None:
        T.put(T.b.inputs["Normal"], normal)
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
    return finish(T, col, 0.88, damp(T, 0.56, lie=(0.45, 0.9)), nm, sheen=0.34)


@keep("mortar")
def mortar():
    T = Mat("mortar")
    P = T.pos()
    g = T.noise(P, 60, 4, 0.65)
    col = T.stops(g, (0.25, (0.24, 0.222, 0.192)), (0.55, (0.36, 0.336, 0.294)), (0.8, (0.46, 0.434, 0.386)))      # paler than any brick, wet or dry
    col = _wall_weather(T, col, T.xyz()[2], P)
    return finish(T, col, 0.95, None, T.bumped(g * 0.5 + T.noise(P, 260, 2, 0.7) * 0.5, 0.0040), sheen=0.12)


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
    c = T.mix(joint, c, (0.36, 0.336, 0.294))
    c = _wall_weather(T, c, z, P)
    return finish(T, c, 0.9, None, T.bumped(joint.inv() + T.noise(P, 130, 2, 0.6) * 0.4, 0.006), sheen=0.34)


@keep("render")
def render_coat(hexa="#C9C3B4"):
    """Pebble-dash or a rough painted render: pale, stained below the sills."""
    T = Mat("render " + hexa)
    P = T.pos()
    d = T.vor(P, 95)
    c = T.times(lin(hexa), T.noise(P, 5, 4, 0.6).ramp(0.2, 0.8, 0.66, 1.06) * d.ramp(0.1, 0.7, 1.1, 0.72))
    run = T.noise(T.stretch(P, (7.0, 7.0, 0.35)), 1.0, 3, 0.6).ramp(0.48, 0.75)
    c = T.mix(run * 0.42, c, (0.09, 0.085, 0.072))
    return finish(T, c, 0.93, None, T.bumped(d.ramp(0.0, 0.7, 1.0, 0.0), 0.006), porous=0.7, sheen=0.16)


@keep("tile")
def rooftile(kind="brown", amount=0.66):
    """Concrete tiles: each with its own tone, lichen, moss in the laps, and the rain still on them."""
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
    return finish(T, col, 0.88, damp(T, amount - 0.06 + b * 0.16, lie=(0.35, 0.80), big=0.35), nm, film_rough=0.26)


@keep("upvc")
def upvc(hexa="#D9DBD7"):
    """White window plastic: a little grey, rain marks, dirt in its corners."""
    T = Mat("upvc " + hexa)
    P = T.pos()
    dirt = T.noise(T.stretch(P, (9, 9, 1.6)), 1.0, 4, 0.6).ramp(0.45, 0.78)
    c = T.mix(dirt * 0.42, lin(hexa), (0.20, 0.20, 0.17))
    return finish(T, c, 0.34, damp(T, 0.60, lie=(0.5, 0.95)), T.bumped(T.noise(P, 160, 2, 0.6), 0.0003), porous=0.0, beads=0.5)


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
def concrete(tone="#8D8A81", amount=0.50, parts=True, name="concrete", porous=1.0, sheen=0.30, stains=0.0):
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
    if stains:                                                                    # a pavement's years, all colour and no relief: sand in the cement, gum, rust and oil, and damp that has not dried
        grit, gc = T.vor(P, 210, ("Distance", "Color"))
        gr, gg, _ = T.sep(gc, rgb=True)
        speck = T.stops(gr, (0.0, (0.21, 0.205, 0.20)), (0.45, (0.40, 0.39, 0.37)), (0.8, (0.62, 0.61, 0.58)), (1.0, (0.85, 0.84, 0.81)))
        c = T.times(T.vec("MULTIPLY", c, T.mix(grit.ramp(0.10, 0.40, 1.0, 0.0) * 0.8 * stains, (0.5, 0.5, 0.5), speck)), 2.0)
        wet_ = (T.noise(T.warp(P, 0.20, 2.4), 0.95, 5, 0.62) + (T.noise(P, 9, 4, 0.66) - 0.5) * 0.22).ramp(0.50, 0.60) * dial(T, "wet")
        old = (T.noise(T.warp(P, 0.12, 5.0), 3.3, 5, 0.66) + (T.noise(P, 30, 3, 0.7) - 0.5) * 0.15).ramp(0.58, 0.72)
        gum, kc = T.vor(P, 2.6, ("Distance", "Color"))
        kr, _, _ = T.sep(kc, rgb=True)
        c = T.times(c, 1.0 - wet_ * 0.42 * stains)
        c = T.mix(old * 0.42 * stains, c, (0.060, 0.050, 0.038))
        h = h * 0.45 + grit.ramp(0.08, 0.42, 1.0, 0.0) * 0.40 + T.noise(P, 420, 2, 0.6) * 0.15
        c = T.mix((gum * 0.385).ramp(0.011, 0.016, 1.0, 0.0) * kr.over(0.45) * 0.7 * stains, c, (0.045, 0.045, 0.045))
    return finish(T, c, (0.98 - h * 0.30) if stains else 0.86, damp(T, amount), T.bumped(h, 0.0026), film_rough=0.15, porous=porous, sheen=sheen)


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
    """Old tarmac after rain: chippings standing out of bitumen, wheel tracks, patches, a film of water on all of it, puddles
    in the low places. The mesh gives `water` (metres of depth, negative = dry), `patch` and `track`."""
    T = Mat("road")
    P = T.pos()
    x, y, z = T.xyz()
    F = T.comb(x, y, 0.0)
    water = T.attr("water") + (T.noise(F, 5.0, 3, 0.55) - 0.5) * 0.0035
    patch, track, w = T.attr("patch"), T.attr("track"), dial(T, "wet")
    damp_ = w * 0.45                                                              # damp, not flooded: what stands as water, stands in the gutter and the wheel tracks
    h1, c1, r1 = _stones(T, F, 92.0, 1.0)
    h2, c2, r2 = _stones(T, T.vec("ADD", F, (3.3, 7.1, 0.0)), 190.0, 0.8)
    mac = T.noise(F, 1.4, 4, 0.6)
    h = T.fmix(patch.over(0.5), h1 * 0.72 + h2 * 0.28, h2 * 0.75)
    bit = T.times((0.0125, 0.0130, 0.0150), mac.ramp(0.2, 0.8, 0.6, 1.5))
    col = T.mix(h.ramp(0.30, 0.66) * T.fmix(patch.over(0.5), 1.0, 0.45), bit, T.mix(0.35, c1, c2))
    col = T.times(col, T.fmix(track, 1.00, 0.72))
    # everything is wet; wheels have pressed the film thin and smooth, the low places hold water
    soak = (T.noise(F, 0.9, 4, 0.6) * 0.55 + track * 0.42 + T.noise(F, 15, 3, 0.6) * 0.25).ramp(0.20, 0.72)
    fill = (water + (1.0 - h) * 0.0030).ramp(0.0012, 0.0062) * w
    col = T.times(col, T.fmix(damp_, 1.20, soak.ramp(0, 1, 0.50, 0.30, False)) * fill.ramp(0, 1, 1.0, 0.62, False))
    rough = T.fmix(fill, T.fmix(damp_, 0.86, T.fmix(soak, 0.62, 0.40)), 0.035)
    bump = T.bumped(h, 0.0020, T.fmix(fill, T.fmix(patch.over(0.5), 1.0, 0.6), 0.02))                # chippings only: a slower wave in it reads as open water
    T.set(color=col, rough=rough, spec=T.fmix(fill, h.ramp(0.25, 0.70, 0.05, 0.30), 0.5), coat=damp_ * soak * h.ramp(0.35, 0.75) * 0.40, coat_rough=0.30, normal=bump)      # only the tops of the stones shine: no sheet of light across the road
    T.put(T.b.inputs["Coat IOR"], 1.33)
    T.put(T.b.inputs["Coat Normal"], T.bumped(h, 0.0012, 0.7))
    return T.m


@keep("drive")
def drive():
    """The concrete drive in its bays: brushed, cracked, an oil stain where a car stands every night."""
    T = Mat("drive concrete")
    P = T.pos()
    x, y, z = T.xyz()
    F = T.comb(x, y, 0.0)
    sky, oil, crack, w = T.attr("frost"), T.attr("oil"), T.attr("crack"), dial(T, "wet")      # sky: 0 where a car has kept the rain off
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
    rain = w * sky.ramp(0.15, 0.75)
    soak = (T.noise(F, 0.8, 4, 0.6) * 0.8 + T.noise(F, 6, 4, 0.62) * 0.35 + sky * 0.25).ramp(0.44, 0.74) * rain
    fill = ((T.noise(F, 0.62, 3, 0.55) * 0.75 + T.noise(F, 4.5, 3, 0.6) * 0.25 - stone.ramp(0.0, 0.5, 0.05, 0.0) * worn) + oil * 0.05).ramp(0.575, 0.625) * rain
    c = T.times(c, T.fmix(rain, 1.0, T.fmix(soak, 0.72, 0.44)) * T.fmix(fill, 1.0, 0.72))
    T.set(color=c, rough=T.fmix(fill, T.fmix(rain, 0.84, T.fmix(soak, 0.58, 0.30)), 0.045), coat=soak * 0.40, coat_rough=0.24, normal=T.bumped(h, 0.0034, T.fmix(fill, T.fmix(soak, 1.0, 0.7), 0.04)))
    T.put(T.b.inputs["Coat IOR"], 1.33)
    return T.m


@keep("joints")
def joint_dirt():
    """What fills the joints of a pavement: black dirt, moss in the damp ones, a little sand."""
    T = Mat("joint dirt")
    P = T.pos()
    n = T.noise(P, 60, 4, 0.66)
    c = T.stops(n, (0.3, (0.012, 0.011, 0.009)), (0.55, (0.034, 0.030, 0.023)), (0.8, (0.085, 0.076, 0.060)))
    moss = T.noise(P, 1.9, 4, 0.62).ramp(0.48, 0.60) * n.ramp(0.35, 0.60)
    c = T.mix(moss * 0.9, c, T.stops(T.noise(P, 240, 2, 0.6), (0.3, (0.016, 0.030, 0.008)), (0.7, (0.050, 0.082, 0.022))))
    return finish(T, c, 0.95, None, T.bumped(n * 0.6 + T.noise(P, 300, 2, 0.6) * 0.4, 0.004), sheen=0.05)


@keep("soil")
def soil():
    T = Mat("soil")
    P = T.pos()
    n = T.noise(P, 26, 5, 0.66)
    c = T.stops(n, (0.25, (0.012, 0.010, 0.007)), (0.55, (0.030, 0.026, 0.015)), (0.8, (0.055, 0.050, 0.028)))
    return finish(T, c, 0.95, damp(T, 0.36, lie=(0.5, 0.95), mid=9.0), T.bumped(n, 0.020), film_rough=0.2, sheen=0.25)


@keep("grass")
def grass():
    """Winter grass, wet: green at the root, yellower up the blade; some dead straw."""
    T = Mat("grass")
    nd = T.n("ShaderNodeHairInfo")
    up = S(T, nd.outputs["Intercept"])
    tone = T.attr("tone")
    c = T.stops(tone, (0.0, lin("#223816")), (0.40, lin("#3D5A24")), (0.74, lin("#64773A")), (0.88, lin("#8D8554")), (1.0, lin("#A99B6E")))
    w = dial(T, "wet")
    c = T.times(c, up.ramp(0.0, 0.9, 0.50, 1.15) * T.fmix(w, 1.15, 0.80))
    T.set(color=c, rough=T.fmix(w, 0.58, 0.26), spec=T.fmix(w, 0.3, 0.6))
    tr = T.shader("ShaderNodeBsdfTranslucent", Color=c)
    T.surface(T.blend(0.28, T.b.outputs[0], tr))
    return T.m


@keep("leaf")
def leaf(kind="privet"):
    """Hedge leaves and ivy: dark, waxy, wet."""
    T = Mat(f"leaf {kind}")
    r, g, b, a = T.rnd()
    pal = dict(privet=("#16280F", "#243D18", "#3A5222", "#5C5B2B"), laurel=("#10240F", "#1B3A18", "#2E5426", "#4E6830"), dead=("#3A2415", "#5A3A20", "#7A5431", "#4A3322"))[kind]
    c = [lin(h) for h in pal]
    col = T.stops(r, (0.0, c[0]), (0.4, c[1]), (0.8, c[2]), (1.0, c[3]))
    w = dial(T, "wet")
    edge = T.attr("edge")
    col = T.times(col, edge.ramp(0.2, 1.0, 1.0, 1.25) * g.ramp(0, 1, 0.75, 1.15, False))
    T.set(color=col, rough=T.fmix(w, 0.42, 0.16), spec=T.fmix(w, 0.42, 0.62), normal=T.bumped(drops(T, T.pos(), 260.0, 0.5), 0.0010, w * T.dist().ramp(2.5, 8.0, 1.0, 0.0)))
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
    return finish(T, c, 0.9, damp(T, 0.40, lie=(0.1, 0.75), big=1.4), T.bumped(n, 0.010), film_rough=0.24)


@keep("twig")
def twig():
    """Twigs, drawn as hair: dark, wet, a line of light along them."""
    T = Mat("twig")
    tone = T.attr("tone")
    c = T.stops(tone, (0.0, lin("#241C1A")), (0.5, lin("#40322B")), (1.0, lin("#5A4A3F")))
    w = dial(T, "wet")
    T.set(color=T.times(c, T.fmix(w, 1.1, 0.75)), rough=T.fmix(w, 0.75, 0.24), spec=T.fmix(w, 0.3, 0.6))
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
    return finish(T, c, rough, damp(T, amount, lie=(0.35, 0.9), big=1.3), T.bumped(T.noise(P, 420, 2, 0.6), 0.0006), porous=0.0, beads=1.0)


@keep("galv")
def galvanised(hexa="#7D838A", metal=0.55):
    """Zinc gone dull: lamp columns, posts, dish arms."""
    T = Mat("galvanised " + hexa)
    P = T.pos()
    sp = T.vor(T.warp(P, 0.02, 20), 55, "Color")
    r, _, _ = T.sep(sp, rgb=True)
    c = T.times(lin(hexa), r.ramp(0, 1, 0.78, 1.14, False) * T.noise(T.stretch(P, (8, 8, 1.0)), 1.0, 3, 0.6).ramp(0.3, 0.8, 1.1, 0.62))
    return finish(T, c, 0.46, damp(T, 0.50, lie=(0.3, 0.85), big=1.3), T.bumped(T.noise(P, 90, 3, 0.6), 0.0008), porous=0.0, beads=0.6, metal=metal)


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
    return finish(T, c, 0.86, damp(T, amount, lie=(0.3, 0.85), big=1.0), T.bumped(gr, 0.0030), film_rough=0.2)


@keep("metalpaint")
def metal_painted(hexa="#22252A", rough=0.5):
    T = Mat("painted metal " + hexa)
    P = T.pos()
    rust = T.noise(P, 30, 5, 0.66).ramp(0.66, 0.72)
    c = T.mix(rust * 0.7, T.times(lin(hexa), T.noise(P, 9, 3).ramp(0.2, 0.8, 0.8, 1.2)), (0.085, 0.034, 0.014))
    return finish(T, c, rough, damp(T, 0.55, lie=(0.4, 0.9), big=1.0), T.bumped(T.noise(P, 120, 3), 0.0008), porous=0.0, beads=0.8)


@keep("castiron")
def cast_iron():
    """Gully grates and covers: iron polished by tyres on its ribs, black in between."""
    T = Mat("cast iron")
    P = T.pos()
    n = T.noise(P, 90, 4, 0.66)
    c = T.stops(n, (0.3, (0.012, 0.011, 0.011)), (0.6, (0.040, 0.034, 0.030)), (0.8, (0.085, 0.060, 0.042)))
    return finish(T, c, 0.38, damp(T, 0.44, lie=(0.5, 0.95)), T.bumped(n, 0.0016), porous=0.0, metal=0.55)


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


@keep("obscurelit")
def lit_obscure(strength):
    """The same patterned glass with a hall light on behind it."""
    T = Mat("obscure glass lit")
    x, y, z = T.sep(T.pos())
    d, c = T.vor(T.comb(x, z, 0.0), 62, ("Distance", "Color"))
    r, g, b = T.sep(c, rgb=True)
    u, v, _ = T.sep(T.uv())
    k = d.ramp(0.0, 0.62, 1.0, 0.30) * r.ramp(0, 1, 0.55, 1.30, False) * v.ramp(0.0, 1.0, 0.55, 1.15)
    T.surface(T.shader("ShaderNodeEmission", Color=(0.84, 1.0, 0.86), Strength=k * strength))
    return T.m


@keep("bluelens")
def blue_lens():
    T = Mat("blue lens")
    x, y, z = T.oxyz()
    rib = (y * 2 * math.pi / 0.012).sin() * 0.5 + 0.5
    T.set(color=(0.010, 0.040, 0.30), rough=0.12, spec=0.6, normal=T.bumped(rib, 0.0015))
    return T.m


@keep("tape")
def tape_cloth():
    """Thin plastic tape, blue and white bars on the slant, nothing printed."""
    T = Mat("police tape")
    u, v, _ = T.sep(T.uv())
    f = ((u + v * 0.070) / 0.155).fract()
    k = f.ramp(0.495, 0.505) * f.ramp(0.985, 0.995, 1.0, 0.0)
    c = T.mix(k, (0.62, 0.65, 0.68), (0.020, 0.085, 0.36))
    cr = T.noise(T.comb(u * 30.0, v * 2.0, 0.0), 1.0, 3, 0.6)
    nm = T.bumped(cr, 0.0022)
    df = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": c, "Roughness": 0.30, "Normal": nm})
    tl = T.shader("ShaderNodeBsdfTranslucent", Color=c)
    T.surface(T.blend(0.38, df, tl))
    return T.m


@keep("petal")
def petal(hexa):
    T = Mat("petal " + hexa)
    r, g, b, a = T.rnd()
    u, v, _ = T.sep(T.uv())
    c = T.mix(g.inv() * 0.5 + (1.0 - u) * 0.25, lin(hexa), lin("#C9C88A"))
    c = T.times(c, r.ramp(0, 1, 0.86, 1.08, False) * u.ramp(0.0, 0.6, 0.72, 1.0))
    df = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": c, "Roughness": 0.6, "Sheen Weight": 0.15})
    tl = T.shader("ShaderNodeBsdfTranslucent", Color=c)
    T.surface(T.blend(0.40, df, tl))
    return T.m


@keep("card")
def card(hexa, kind=1):
    """A card in its folder: soft colour, a faint shape, a few lines of pen that are only the look of writing."""
    T = Mat(f"card {hexa} {kind}")
    u, v, _ = T.sep(T.uv())
    q = T.comb(u, v, 0.0)
    base = T.times(lin(hexa), T.noise(q, 6, 3, 0.6).ramp(0.2, 0.8, 0.93, 1.03))
    row = v * 11.0
    wob = T.noise(T.comb(u * 34.0, row.floor() * 3.7, kind * 5.0), 1.0, 3, 0.7)
    pen = ((row.fract() - 0.5) * 0.5 - (wob - 0.5) * 0.62).abs().ramp(0.030, 0.060, 1.0, 0.0)
    words = T.noise(T.comb(u * 9.0, row.floor() * 1.9, kind * 3.0), 1.0, 1).ramp(0.36, 0.40)
    hi = 0.62 if kind != 3 else 0.84
    field = u.ramp(0.12, 0.13) * u.ramp(0.80, 0.84, 1.0, 0.0) * v.ramp(0.12, 0.13) * v.ramp(hi, hi + 0.02, 1.0, 0.0)
    c = T.mix(pen * words * field * 0.55, base, (0.05, 0.06, 0.13))
    if kind != 3:
        d = ((u - 0.5) * (u - 0.5) * 0.52 + (v - 0.79) * (v - 0.79)).sqrt() + (T.noise(q, 9, 3, 0.6) - 0.5) * 0.06
        c = T.mix(d.ramp(0.075, 0.105, 1.0, 0.0) * 0.7, c, lin("#A9545C" if kind == 1 else "#7E93B4"))
    T.set(color=c, rough=0.55)
    return T.m


@keep("sleeve")
def sleeve():
    """A clear plastic folder: nothing but its shine."""
    T = Mat("clear folder")
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.50
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.055)
    hz = T.shader("ShaderNodeBsdfDiffuse", Color=(0.66, 0.70, 0.74))
    tr = T.shader("ShaderNodeBsdfTransparent", Color=(0.94, 0.955, 0.965))
    T.surface(T.blend((S(T, fn.outputs[0]) * 1.5).clamp(), T.blend(0.07, tr, hz), gl))
    return T.m


# ---------------------------------------------------------------- the two cars
def _dirt(T, P, z):
    """Road film on a car in December: heavy at the sills and behind the wheels, thin above, washed into streaks by the rain."""
    n = T.noise(T.stretch(P, (3.0, 3.0, 1.4)), 1.0, 5, 0.64)
    run = T.noise(T.stretch(P, (26.0, 26.0, 1.5)), 1.0, 3, 0.6)
    return (z.ramp(0.20, 0.78, 0.92, 0.10) + (n - 0.5) * 0.85 - run.ramp(0.52, 0.70) * 0.30).ramp(0.22, 0.95)


def car_paint(name, hexa, metallic, dust=1.0, livery=False, shine=False, gloss=1.0):
    """Paint under lacquer, road film, and the rain on it: beads close together on what faces the sky, a few on the flanks,
    and the clean lines they have drawn running down."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    w = dial(T, "wet")
    base = T.times(lin(hexa), T.noise(P, 1400, 1).ramp(0.3, 0.7, 0.86, 1.14))
    if livery:                                                                     # two rows of squares along the flanks, no word
        tc = T.once("tc", lambda: T.n("ShaderNodeTexCoord"))
        _, ny, _ = T.sep(S(T, tc.outputs["Normal"]))
        row, colm = ((z - 0.500) / 0.205).floor(), (x / 0.340).floor()
        sq = ((row + colm) * 0.5).fract().over(0.25)
        on = ny.abs().over(0.55) * z.over(0.500) * z.under(0.910)
        base = T.mix(on, base, T.mix(sq, (0.60, 0.74, 0.03), (0.012, 0.050, 0.30)))
    d = _dirt(T, P, z) * dust
    col = T.mix(d * T.fmix(w, 0.66, 0.50), base, (0.060, 0.056, 0.050))
    lie = T.up().ramp(0.10, 0.80)
    near = T.dist().ramp(4.0, 13.0, 1.0, 0.0)
    run = T.noise(T.warp(T.stretch(P, (34.0, 34.0, 1.3)), 0.5, 0.8), 1.0, 2, 0.5).ramp(0.60, 0.66) * lie.inv()
    cover = T.fmix(lie, 0.20, 0.72) * (1.0 - run * 0.9)
    big = drops(T, P, 128.0, 1.0, (0.18, 0.46)) * T.white(T.vor(P, 128.0, "Color")).under(cover)
    small = drops(T, P, 340.0, 1.0, (0.20, 0.46)) * T.white(T.vor(P, 340.0, "Color")).under(cover * 1.15)
    bead = (big * 0.75 + small * 0.30) * w
    flat = T.bumped(T.noise(P, 46, 2, 0.5), 0.00016)
    nm = T.bumped(bead, 0.0021, near, flat)
    bloom = w * lie * near.inv() * 0.5                                            # from afar the beads are a soft bloom
    T.set(color=col, rough=T.fmix(d, 0.34 if gloss == 1.0 else 0.58, 0.62 if gloss == 1.0 else 0.80), metal=T.fmix(d, metallic, 0.05), coat=T.fmix(d, 1.0, T.fmix(w, 0.25, 0.80)) * gloss,
          coat_rough=(T.fmix(d, 0.018, T.fmix(w, 0.30, 0.10)) + bloom * 0.22), spec=0.5, normal=nm)
    T.put(T.b.inputs["Coat Normal"], nm)
    if shine:                                                                     # what the lacquer mirrors: a pale strip of sky along the shoulder, and one hard star of the lamp on the edge of the roof
        R = S(T, T.once("tc", lambda: T.n("ShaderNodeTexCoord")).outputs["Reflection"])
        rx, ry, rz = T.sep(R)
        band = rz.ramp(0.26, 0.40) * rz.ramp(0.50, 0.68, 1.0, 0.0) * T.noise(P, 1.7, 2).ramp(0.25, 0.7, 0.55, 1.0) * (1.0 - d * 0.75).clamp()
        star = (rx * dial(T, "star_x") + ry * dial(T, "star_y") + rz * dial(T, "star_z")).ramp(0.99990, 0.99998) * 90.0      # star_x..z: the way to the lamp, set for each camera (drive_night.star)
        add = T.n("ShaderNodeAddShader")
        T.nt.links.new(T.b.outputs[0], add.inputs[0])
        T.nt.links.new(T.shader("ShaderNodeEmission", Color=(0.74, 0.87, 1.0), Strength=band * 0.085 + star), add.inputs[1])
        T.surface(add.outputs[0])
        T.m.cycles.emission_sampling = "NONE"
    return T.m


@keep("patrol")
def patrol_paint():
    return car_paint("patrol paint", "#C9CDD0", 0.10, 0.75, True)


def car_glass(name, edge, tint, foot, tag, reach=0.30, runs=()):
    """Car glass with breath on its inside: a thin grey film, thicker towards the lower edge, where drops gather and run. Its
    outside stays clean: that is where the gold lies. `edge`: attribute with the distance to the rubber (negative inside);
    foot: height of the lower edge; the dial <tag>_mist says how much; runs: (y, top, start, speed) of the drops that come
    down as `run` is turned."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    inn = -T.attr(edge)
    m0 = dial(T, tag + "_mist")
    big, mid, fine = T.noise(P, 2.3, 3, 0.6), T.noise(P, 10, 4, 0.62), T.noise(P, 420, 2, 0.7)
    low = z.ramp(foot, foot + reach, 1.0, 0.0)
    rim = inn.ramp(0.0, 0.055, 1.0, 0.0)
    base = low * 0.72 + rim * 0.20 + (big - 0.5) * 0.60 + (mid - 0.5) * 0.28 - 0.66
    m = (base + m0 * 1.55).ramp(0.0, 0.80)
    thick = m * (low * 0.50 + 0.22 + m0 * 0.14)
    # drops that have run together along the foot, and the tracks they leave
    wet = low.ramp(0.45, 0.95) * m
    tk = T.noise(T.warp(T.stretch(P, (64.0, 64.0, 2.2)), 0.6, 0.9), 1.0, 2, 0.5).ramp(0.655, 0.685)
    dr0 = drops(T, P, 190.0, 0.6)
    dr = dr0 * wet
    for q, k in ((base, "base"), (low, "low"), (tk, "tracks"), (dr0, "drops"), (y, "xyz")):       # drive_night_breath.py reads these, to let the mist climb
        q.s.node.name = "breath " + k
    thick = thick * (1.0 - tk * wet.ramp(0.0, 0.6) * 0.75) * (1.0 - dr.ramp(0.25, 0.6) * 0.45)
    ht = dr
    for i, (y0, z0, t0, sp) in enumerate(runs):
        t = (dial(T, "run") - t0).max(0.0)
        yy = y0 + (T.noise(T.comb(z * 21.0, i * 7.3, 0.0), 1.0, 2) - 0.5) * 0.026
        head = z0 - t * sp
        dy = (y - yy).abs()
        on = t.over(0.0)
        trail = dy.ramp(0.0016, 0.0032, 1.0, 0.0) * z.over(head) * z.under(z0) * on
        q = (dy * dy + (z - head) * (z - head) * 1.7).sqrt()
        bead = q.ramp(0.0012, 0.0048, 1.0, 0.0) * on
        thick = thick * (1.0 - trail * 0.88) * (1.0 - bead)
        ht = ht.max(bead)
    pearl = drops(T, P, 270.0, 0.85, (0.25, 0.62)) * 0.75 + drops(T, P, 120.0, 0.30, (0.20, 0.48)) * 0.9     # breath is fine drops: each takes the light by itself
    c = T.times((0.50, 0.585, 0.66), fine.ramp(0.2, 0.8, 0.82, 1.12) * (pearl * 1.10 + 0.66).min(1.40))
    nm = T.bumped(ht, 0.0016)
    mist = T.blend(0.55, T.shader("ShaderNodeBsdfDiffuse", Color=c, Normal=nm), T.shader("ShaderNodeBsdfTranslucent", Color=c, Normal=nm))
    dropg = T.shader("ShaderNodeBsdfGlossy", Color=(0.9, 0.95, 1.0), Roughness=0.03, Normal=nm)
    see = T.shader("ShaderNodeBsdfTransparent", Color=tint)
    inside = T.blend(ht.ramp(0.05, 0.5) * 0.16, T.blend(thick.clamp(), see, mist), dropg)
    # the outer face: rain beads, sparse, and the street's own light lying on it
    w = dial(T, "wet")
    out = (drops(T, P, 150.0, 0.30) * 0.8 + drops(T, P, 420.0, 0.34) * 0.3) * w
    no = T.bumped(out, 0.0016, T.dist().ramp(3.0, 9.0, 1.0, 0.0))
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.60
    T.put(fn.inputs["Normal"], no)
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(0.96, 0.98, 1.0), Roughness=0.008, Normal=no)
    T.surface(T.blend(S(T, fn.outputs[0]), inside, gl))
    return T.m


def _lens(name, colours, rounds=(), ember=0.0):
    """A lamp lens, unlit: coloured plastic over its bowl, ribbed inside. colours: (height, colour) stops from below;
    rounds: (distance from the middle of the car, height, radius) of the round reflectors seen behind it."""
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
    for y0, z0, r in rounds:
        d = ((y.abs() - y0) * (y.abs() - y0) + (z - z0) * (z - z0)).sqrt()
        inside = d.ramp(r - 0.0015, r + 0.0015, 1.0, 0.0)
        ring = (d * 2 * math.pi / 0.0075).sin() * 0.5 + 0.5
        ribs = T.fmix(inside, ribs, ring)
        rim = d.ramp(r - 0.006, r, 0.0, 1.0) * d.ramp(r, r + 0.004, 1.0, 0.0)
        col = T.times(col, T.fmix(inside, 1.0, d.ramp(0.0, r, 1.55, 0.75)) * (1.0 - rim * 0.65))
    nm = T.bumped(ribs, 0.0022)
    no = T.bumped(drops(T, P, 170.0, 0.4), 0.0014, dial(T, "wet") * T.dist().ramp(3.0, 9.0, 1.0, 0.0))
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.50
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.02, Normal=no)
    tr = T.shader("ShaderNodeBsdfTransparent", Color=col)
    body = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": T.times(col, 0.55), "Roughness": 0.35, "Normal": nm})
    film = T.shader("ShaderNodeBsdfDiffuse", Color=(0.060, 0.056, 0.050))
    sh = T.blend(_dirt(T, P, z) * 0.45, T.blend(S(T, fn.outputs[0]), T.blend(0.62, tr, body), gl), film)
    if ember:                                                                     # unlit, but its reflector gives a little back: dull red
        em = T.shader("ShaderNodeEmission", Color=(1.0, 0.030, 0.016), Strength=z.ramp(0.822, 0.830) * (ribs * 0.7 + 0.45) * ember)
        add = T.n("ShaderNodeAddShader")
        T.nt.links.new(sh, add.inputs[0])
        T.nt.links.new(em, add.inputs[1])
        sh = add.outputs[0]
    T.surface(sh)
    return T.m


def _tail(name, ember=0.0):
    """A rear lamp, unlit: one piece of clear-topped plastic round the corner in a dark housing. Above: a round deep-red bowl
    and, going round the corner, flutes; below: a small clear bowl and smoked flutes. The mesh gives `ar` (metres round the
    end, from the middle of the car) and `tl` (to the outline, negative inside)."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    u, rim = T.attr("ar").abs(), -T.attr("tl")
    web = 0.838
    upper = z.over(web)
    house = rim.ramp(0.0055, 0.0095, 1.0, 0.0).max((z - web).abs().ramp(0.0045, 0.0080, 1.0, 0.0))             # what is not lens: the black frame, the bar across
    f = (z / 0.0205).fract() * 2.0 - 1.0
    flute = (1.0 - f * f).max(0.0).sqrt()
    bowl, glint, h = 0.0, 0.0, flute * 0.0055
    for u0, z0, r in ((0.694, 0.911, 0.0560), (0.690, 0.773, 0.0445)):
        d = ((u - u0) * (u - u0) + (z - z0) * (z - z0)).sqrt()
        k = d.ramp(r - 0.0012, r + 0.0012, 1.0, 0.0)
        house = house.max(d.ramp(r, r + 0.0015) * d.ramp(r + 0.0060, r + 0.0085, 1.0, 0.0))
        q = d / r
        dish = q * q * r * 0.34 + ((d * 2 * math.pi / 0.0115).sin() * 0.5 + 0.5) * 0.0007                          # hollow, in steps
        h = T.fmix(k, h, dish)
        bowl = k.max(bowl)
        glint = (d.ramp(0.0055, 0.0085, 1.0, 0.0)).max(glint)                                                   # the bulb, unlit
    red = T.fmix(bowl, flute * 0.70 + 0.22, 1.0)
    col = T.mix(upper, T.mix(bowl, T.times((0.060, 0.030, 0.030), flute * 0.7 + 0.3), (0.13, 0.14, 0.145)), T.times(T.mix(bowl, (0.155, 0.0040, 0.0045), (0.150, 0.0036, 0.0040)), red))
    col = T.mix(glint * 0.6, col, T.times(col, 1.5))
    col = T.mix(house, col, (0.0075, 0.0075, 0.0080))
    h = h * house.inv() - house * 0.0035
    inner = T.shader("ShaderNodeBsdfPrincipled", **{"Base Color": col, "Metallic": house.inv() * T.fmix(bowl, 0.45, T.fmix(upper, 0.75, 0.40)), "Roughness": T.fmix(house, T.fmix(bowl, 0.27, T.fmix(upper, 0.34, 0.50)), 0.55), "Normal": T.bumped(h, 1.0)})
    no = T.bumped(drops(T, P, 170.0, 0.4), 0.0014, dial(T, "wet") * T.dist().ramp(3.0, 9.0, 1.0, 0.0))
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.50
    sh = T.blend(S(T, fn.outputs[0]), inner, T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.03, Normal=no))
    sh = T.blend(_dirt(T, P, z) * 0.30, sh, T.shader("ShaderNodeBsdfDiffuse", Color=(0.040, 0.037, 0.033)))
    if ember:                                                                     # unlit, yet the bowl gives a little back: dull red, from its middle outwards
        em = T.shader("ShaderNodeEmission", Color=(1.0, 0.026, 0.014), Strength=upper * house.inv() * T.fmix(bowl, flute * 0.16, (1.0 - ((u - 0.694) * (u - 0.694) + (z - 0.905) * (z - 0.905)).sqrt() / 0.064).max(0.0)) * ember)
        add = T.n("ShaderNodeAddShader")
        T.nt.links.new(sh, add.inputs[0])
        T.nt.links.new(em, add.inputs[1])
        sh = add.outputs[0]
    T.surface(sh)
    return T.m


def _plate(name, ground=(0.54, 0.345, 0.016), mid=0.760, film=0.34, ink=0.80):
    """A British plate after a wet December: yellow at the back of a car, white at its front, a sheeting that throws light back;
    road film over it, splashed from below, in the shade of the bar above. Where the characters stand there are only smeared
    dark marks, seven of them in two groups: it is a plate, and there is nothing on it to read, near or far."""
    T = Mat(name)
    P = T.obj()
    x, y, z = T.oxyz()
    up = z.ramp(mid - 0.0555, mid + 0.0555, 0, 1, False)
    side = y.abs().ramp(0.17, 0.262)
    dy, dz, _ = T.sep(T.vec("SUBTRACT", S(T, T._noise(P, 38, 3, 0.6).outputs["Color"]), (0.5, 0.5, 0.5)), rgb=True)
    s, h = y * -1.0 + dy * 0.040, z - mid + dz * 0.030                                         # every outline wavers by more than a stroke is wide
    marks = None
    for s0, n in ((-0.219, 4), (0.047, 3)):
        u = (s - s0) / 0.061
        k = u.fract()
        one = k.ramp(0.00, 0.26) * (1.0 - k.ramp(0.56, 0.88)) * u.over(0.0) * u.under(float(n))
        marks = one if marks is None else marks + one
    marks = marks * (1.0 - h.abs().ramp(0.020, 0.044))
    patch = T.noise(T.stretch(P, (1.0, 40.0, 9.0)), 1.0, 2, 0.5).ramp(0.30, 0.62, 0.60, 1.0)     # no stroke across, no bow: soft blots, wiped downwards
    run = T.noise(T.stretch(P, (1.0, 46.0, 2.6)), 1.0, 4, 0.62)
    dirt = (film + (T.noise(P, 11, 5, 0.62) - 0.5) * 0.85 + up.ramp(0.0, 0.60, 0.34, 0.0) + side * 0.16 - run.ramp(0.50, 0.72) * 0.16).clamp()
    c = T.mix((marks * patch * ink).clamp(), ground, (0.016, 0.016, 0.015))
    c = T.mix(dirt * 0.80, c, T.mix(T.noise(P, 60, 3, 0.6).ramp(0.3, 0.7), (0.046, 0.041, 0.033), (0.090, 0.079, 0.062)))
    c = T.times(c, up.ramp(0.50, 1.0, 1.0, 0.45) * side.ramp(0, 1, 1.0, 0.82))
    T.set(color=c, rough=0.55, spec=0.30)
    return T.m


def car_mats(tag, hexa, metallic=0.45, dust=1.0, trim="#7F868C", feet=(0.950, 1.045, 0.947)):
    """Everything a car of drive_night_car needs. feet: height of the lower edge of its side, rear and front glass."""
    own = "her" if tag == "her" else "red"                                       # every other car shares the red one's mist
    def plain(name, c, rough, metal=0.0, spec=0.5, film=None, coat=0.0, beads=0.0, soil=0.5):
        T = Mat(f"{tag} {name}")
        P = T.obj()
        col = T.times(c, T.noise(P, 30, 3, 0.6).ramp(0.2, 0.8, 0.75, 1.25))
        if film is None and not beads:
            T.set(color=col, rough=rough, metal=metal, spec=spec, coat=coat, coat_rough=0.05)
            return T.m
        return finish(T, T.mix(_dirt(T, P, T.oxyz()[2]) * soil * dust, col, (0.050, 0.047, 0.042)), rough, damp(T, film or 0.3, P=P, lie=(0.3, 0.9), big=2.0, mid=9), None, porous=0.0, beads=beads, P=P, metal=metal, spec=spec)
    paint = car_paint(f"{tag} paint", hexa, metallic, dust, shine=tag == "her", gloss=0.22 if tag == "red" else 1.0)              # his stays a shape: no lamp stands in its bonnet
    k = (0.85, 0.88, 0.88) if tag == "her" else (0.36, 0.38, 0.39)                       # his lamps are off: clear glass over grey, a dull glint at most
    return dict(
        paint=paint, paint_low=paint, void=dark(0.003), black=plain("black", (0.016, 0.017, 0.018), 0.50, film=0.4, beads=0.8),
        black_gloss=plain("black gloss", (0.008, 0.008, 0.009), 0.12), rubber=plain("rubber", (0.012, 0.012, 0.013), 0.55),
        steel=plain("steel", (0.40, 0.40, 0.41), 0.4, 1.0), lamp_red=_tail(f"{tag} tail lens", 0.055 if tag == "her" else 0.0), lamp_high=_lens(f"{tag} high lens", [(0.66, (0.12, 0.005, 0.005)), (0.90, (0.16, 0.006, 0.006))]),
        lamp_clear=_lens(f"{tag} head lens", [(0.60, k), (0.95, k)], [(0.50, 0.700, 0.055), (0.66, 0.705, 0.040)]), lamp_bowl=plain("bowl", (0.55, 0.56, 0.57) if tag == "her" else (0.13, 0.135, 0.14), 0.22 if tag == "her" else 0.42, 1.0),
        lamp_bowl_red=plain("tail bowl", (0.50, 0.50, 0.50), 0.30, 0.9),
        glass_side=car_glass(f"{tag} side glass", "side", (0.62, 0.72, 0.70), feet[0], own, 0.26),
        glass_rear=car_glass(f"{tag} rear glass", "rg", (0.55, 0.66, 0.64), feet[1], own, 0.24),
        glass_front=car_glass(f"{tag} windscreen", "ws", (0.70, 0.80, 0.77), feet[2], own, 0.27, ((-0.22, 1.300, 0.08, 0.42), (0.17, 1.255, 0.36, 0.30), (-0.03, 1.340, 0.62, 0.36)) if tag == "her" else ()),
        plate_rear=_plate(f"{tag} plate"), plate_front=_plate(f"{tag} front plate", (0.62, 0.63, 0.60) if tag == "her" else (0.24, 0.245, 0.235), 0.470, 0.26, 0.80 if tag == "her" else 0.38), reflector=plain("reflector", (0.16, 0.006, 0.006), 0.15, coat=1.0),
        mirror=plain("mirror", (0.80, 0.82, 0.84), 0.02, 1.0), tyre=plain("tyre", (0.0048, 0.0048, 0.0052), 0.78, spec=0.22, film=0.04, soil=0.04),
        trim=plain("wheel trim", lin(trim), 0.34, 0.35, film=0.2, beads=0.5, soil=0.25), cloth=plain("seat cloth", (0.045, 0.050, 0.060), 0.95, spec=0.2),
        cabin=plain("cabin plastic", (0.022, 0.023, 0.025), 0.62))
