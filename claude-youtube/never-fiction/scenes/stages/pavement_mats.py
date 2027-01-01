"""Materials of the street: wet asphalt, granite kerb, flags, Black Country brick, slate, painted stone, and a car without a name.

It has rained. Water is a second skin (the coat of each surface) with its own, calmer relief: it lies flat in the hollows and
along the gutter, thin over the stones. Red brick drinks blue light, its pale joints do not: that is how the beacon finds the wall.
"""
import math

from hospital_bay_kit import M, Mat
from hospital_bay_mats import enamel, k, metal, plastic

LAMP = (0.86, 0.95, 1.00)                                                           # the town's LED lanterns: cold white, the same as in the street of the first pictures (drive_night)
BLUE = (0.045, 0.205, 1.000)
SKY = (0.050, 0.150, 0.215)


def coat_normal(m, height, strength, dist, normal=None):
    n = m.bump(height, strength, dist, normal=normal, last=False)
    m.nt.links.new(n, m.b.inputs["Coat Normal"])
    return n


def asphalt():
    """Hot-rolled asphalt of some age: chippings of four greys in black, a trench cut and filled, a tar line, water in the low places."""
    m = Mat("asphalt", (0.030, 0.034, 0.038), 0.55)
    p = m.world()
    x, y, _ = m.xyz(p)
    cell = m.vor(p, 105.0)
    r, g, b = m.xyz(m.vor(p, 105.0, out="Color"))
    stone = m.mr(cell, 0.30, 0.46, 1.0, 0.0)
    col = m.ramp(r, [(0.0, (0.020, 0.024, 0.027)), (0.35, (0.040, 0.046, 0.052)), (0.66, (0.070, 0.078, 0.086)), (0.88, (0.105, 0.112, 0.118)), (0.96, (0.060, 0.046, 0.040))], "CONSTANT")
    col = m.mix(stone, (0.0090, 0.0100, 0.0115), col)
    broad = m.noise(p, 0.55, 5.0, 0.6)
    col = m.mix(m.mr(broad, 0.34, 0.68, 0.0, 0.45), col, k((0.030, 0.034, 0.038), 0.45))
    # a service trench, filled with newer, closer stuff
    edge = m.mul(m.sub(m.noise(p, 5.0, 3.0, 0.6), 0.5), 0.03)
    tx = m.band(m.add(x, edge), 2.42, 0.31, 0.006)
    t2 = m.mul(m.band(m.add(y, edge), 6.4, 0.46, 0.006), m.mr(x, 2.1, 2.11, 0.0, 1.0))
    trench = m.hi(tx, t2)
    fine = m.noise(p, 190.0, 3.0, 0.65)
    col = m.mix(m.mul(trench, 0.88), col, m.mix(m.mr(fine, 0.40, 0.66, 0.0, 1.0), (0.0105, 0.0120, 0.0135), (0.040, 0.045, 0.050)))
    tar = m.hi(m.hi(m.band(m.add(x, edge), 2.11, 0.016, 0.006), m.band(m.add(x, edge), 2.73, 0.018, 0.006)), m.mul(m.hi(m.band(m.add(y, edge), 5.94, 0.016, 0.006), m.band(m.add(y, edge), 6.86, 0.018, 0.006)), m.mr(x, 2.1, 2.11, 0.0, 1.0)))
    col = m.mix(m.mul(tar, 0.9), col, (0.0060, 0.0066, 0.0074))
    # cracks, a little
    q = m.vadd(p, m.noise(p, 2.2, 4.0, 0.6, color=True), 0.5)
    crack = m.mul(m.mr(m.vor(q, 0.62, feature="DISTANCE_TO_EDGE"), 0.0008, 0.0040, 1.0, 0.0), m.mr(m.noise(p, 0.7, 2.0), 0.50, 0.58, 0.0, 1.0))
    col = m.mix(m.mul(crack, 0.85), col, (0.006, 0.006, 0.006))
    # where the water stands: hollows, both gutters
    low = m.noise(p, 0.62, 4.0, 0.52, map=(1.0, 0.42, 1.0), at=(3.1, 1.7, 0.0))
    gut = m.hi(m.mr(x, 0.05, 0.62, 0.17, 0.0), m.mr(x, 5.10, 5.72, 0.0, 0.17))
    lvl = m.add(low, gut, m.mul(m.sub(m.noise(p, 9.0, 4.0, 0.6), 0.5), 0.07), m.mul(trench, 0.030))
    pool = m.mr(lvl, 0.575, 0.625, 0.0, 1.0, soft=True)
    wet = m.mr(lvl, 0.40, 0.58, 0.45, 1.0, soft=True)
    col = m.mix(m.mul(wet, 0.45), col, k((0.030, 0.034, 0.038), 0.34))
    m.set(base=m.mix(m.mul(pool, 0.55), col, (0.0095, 0.0112, 0.0125)), rough=m.add(0.62, m.mul(wet, -0.18)), spec=0.4,
          coat=m.clip(m.add(m.mul(wet, 0.78), m.mul(pool, 0.5))), coat_rough=m.clip(m.add(0.47, m.mul(wet, -0.06), m.mul(pool, -0.36), m.mul(m.sub(fine, 0.5), 0.10)), 0.015, 0.6))
    relief = m.add(m.mul(stone, 1.0, m.lerp(trench, 1.0, 0.35)), m.mul(r, 0.5), m.mul(fine, 0.35), m.mul(crack, -2.0), m.mul(tar, 0.25))
    n0 = m.bump(m.mul(m.noise(p, 2.1, 3.0, 0.5), 1.0), 0.8, 0.010, last=False)
    m.bump(relief, 0.85, 0.0032, normal=n0)
    dry = m.inv(pool)
    ripple = m.noise(p, 7.0, 2.0, 0.5)
    coat_normal(m, m.add(m.mul(relief, dry, 0.42), m.mul(ripple, 0.10), m.mul(m.noise(p, 1.4, 2.0, 0.5), 0.9, dry)), 0.72, 0.0030)
    return m.cheap((0.030, 0.034, 0.038)).m


def stone_wet(name, rgb, speck=0.5, scale=1.0, rough=0.5, dirt=0.5, warm=(1.0, 1.0, 1.0)):
    """Granite or cast stone under rain: grains, worn smooth on top, black in the joints, a film of water."""
    m = Mat(name, rgb, rough)
    p = m.world()
    o = m.obj()
    rnd = m.rnd()
    r, g, b = m.xyz(m.vor(p, 260.0 * scale, out="Color"))
    col = m.ramp(r, [(0.0, k(rgb, 0.34)), (0.16, k(rgb, 0.78)), (0.50, rgb), (0.80, k(rgb, 1.35)), (0.93, tuple(min(1, c * 1.9 + 0.03) for c in rgb))], "CONSTANT")
    col = m.mix(1 - speck, col, rgb)
    a = m.noise(p, 3.2, 6.0, 0.64)
    col = m.mix(m.mr(a, 0.34, 0.70, 0.0, 0.5), col, k(rgb, 0.48))
    col = m.mix(m.mr(rnd, 0.0, 1.0, 0.0, 0.42), col, k(rgb, 0.52))
    spots = m.mr(m.noise(p, 46.0, 3.0, 0.6), 0.645, 0.685, 0.0, 1.0)                                                 # trodden gum and lichen
    col = m.mix(m.mul(spots, 0.42), col, k(rgb, 1.7))
    gr = m.mr(m.ao(0.030, 3), 0.30, 0.95, dirt, 0.0)
    col = m.mix(gr, col, (0.010, 0.013, 0.012))
    moss = m.mul(m.mr(m.ao(0.020, 3), 0.40, 0.80, 1.0, 0.0), m.mr(m.noise(p, 6.0, 4.0, 0.6), 0.50, 0.66, 0.0, 1.0))
    col = m.mix(m.mul(moss, 0.55), col, (0.022, 0.052, 0.020))
    low = m.noise(p, 2.3, 4.0, 0.55, at=(5.0, 2.0, 0.0))
    nz = m.xyz(m.true_normal())[2]
    film = m.mul(m.mr(low, 0.34, 0.60, 0.35, 1.0, soft=True), m.mr(nz, 0.2, 0.9, 0.55, 1.0))
    pool = m.mul(m.mr(low, 0.585, 0.615, 0.0, 1.0, soft=True), m.mr(nz, 0.97, 0.995, 0.0, 1.0))
    col = m.mix(m.mul(film, 0.48), col, k(rgb, 0.36))
    m.set(base=col, rough=m.add(rough, m.mul(m.sub(a, 0.5), 0.2)), coat=m.clip(m.add(m.mul(film, 0.85), pool)), coat_rough=m.clip(m.add(0.46, m.mul(film, -0.08), m.mul(pool, -0.33)), 0.015, 0.6))
    f = m.noise(p, 320.0 * scale, 4.0, 0.68)
    pit = m.mr(m.vor(p, 70.0 * scale), 0.0, 0.20, 1.0, 0.0)
    pit = m.mul(pit, m.mr(m.noise(p, 20.0), 0.50, 0.62, 0.0, 1.0))
    h = m.add(m.mul(f, 0.8), m.mul(r, 0.4), m.mul(pit, -1.6))
    n0 = m.bump(m.noise(p, 11.0, 4.0, 0.55), 0.55, 0.0042, last=False)
    m.bump(h, 0.6, 0.0012, normal=n0)
    coat_normal(m, m.add(m.mul(h, m.inv(pool), 0.28), m.mul(m.noise(p, 8.0, 2.0), 0.9, m.inv(pool))), 0.6, 0.0018)
    del o
    return m.cheap(k(rgb, 0.7)).m


def brick():
    """The red brick of these towns, and the blue. "tone" is the brick's own number, "kind" 0 red, 1 blue, 2 painted; "age" the house's dirt."""
    m = Mat("brick", (0.26, 0.11, 0.085), 0.84, spec=0.3)
    p = m.world()
    x, y, z = m.xyz(p)
    tone, kind, age = m.attr("tone"), m.attr("kind"), m.attr("age")
    own = m.vadd(p, m.comb(m.mul(tone, 61.0), m.mul(tone, 37.0), m.mul(tone, 83.0)))
    red = m.ramp(tone, [(0.0, (0.120, 0.060, 0.062)), (0.14, (0.200, 0.084, 0.072)), (0.40, (0.275, 0.108, 0.082)), (0.66, (0.330, 0.138, 0.096)), (0.86, (0.400, 0.185, 0.125)), (1.0, (0.220, 0.100, 0.092))])
    a = m.noise(own, 15.0, 5.0, 0.66)
    red = m.mix(m.mr(a, 0.32, 0.70, 0.0, 0.75), red, m.tint(red, (0.50, 0.52, 0.60)))
    f = m.noise(own, 240.0, 4.0, 0.7)
    red = m.mix(m.mr(f, 0.44, 0.68, 0.0, 0.40), red, (0.42, 0.24, 0.19))
    grit = m.mr(m.vor(own, 330.0), 0.10, 0.22, 1.0, 0.0)
    red = m.mix(m.mul(grit, m.mr(m.noise(own, 30.0), 0.48, 0.60, 0.0, 0.8)), red, (0.075, 0.045, 0.045))
    blue = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), (0.042, 0.052, 0.072), (0.088, 0.100, 0.128))
    blue = m.mix(m.mr(tone, 0.0, 1.0, 0.0, 0.5), blue, (0.060, 0.050, 0.060))
    flake = m.mr(m.noise(own, 26.0, 6.0, 0.72), 0.545, 0.565, 0.0, 1.0)
    white = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), (0.440, 0.480, 0.455), (0.580, 0.610, 0.575))
    white = m.mix(m.mul(flake, 0.85), white, red)
    col = m.mix(m.mr(kind, 0.45, 0.55, 0.0, 1.0), red, blue)
    col = m.mix(m.mr(kind, 1.45, 1.55, 0.0, 1.0), col, white)
    # soot from above, splash from below, salts
    big = m.noise(p, 1.1, 5.0, 0.62)
    soot = m.mul(age, m.mr(m.add(big, m.mul(m.mr(z, 2.0, 5.6, 0.0, 1.0), 0.12)), 0.42, 0.74, 0.0, 0.72))
    col = m.mix(soot, col, (0.032, 0.033, 0.036))
    splash = m.mul(m.mr(m.add(z, m.mul(m.sub(m.noise(p, 2.6, 4.0, 0.6), 0.5), 0.7)), 0.20, 0.95, 1.0, 0.0, soft=True), 0.62)
    col = m.mix(splash, col, m.tint(col, (0.36, 0.42, 0.44)))
    salt = m.mul(m.mr(m.noise(p, 2.1, 5.0, 0.66, at=(7, 3, 1)), 0.60, 0.72, 0.0, 1.0), m.mr(f, 0.38, 0.6, 0.0, 1.0), m.mr(kind, 0.4, 0.6, 1.0, 0.0))
    col = m.mix(m.mul(salt, 0.42), col, (0.44, 0.42, 0.40))
    edge = m.mr(m.pointy(), 0.52, 0.60, 0.0, 0.5)
    col = m.mix(edge, col, m.tint(col, (1.5, 1.45, 1.4)))
    wet = m.clip(m.add(m.mul(splash, 1.3), m.mr(big, 0.52, 0.66, 0.0, 0.35)))
    rough = m.lerp(m.mr(kind, 0.45, 0.55, 0.0, 1.0), 0.86, 0.48)
    m.set(base=col, rough=m.add(rough, m.mul(wet, -0.24)), coat=m.mul(wet, 0.42), coat_rough=0.22)
    n0 = m.bump(m.noise(own, 20.0, 5.0, 0.62), 0.75, 0.0030, last=False)
    m.bump(m.add(f, m.mul(grit, -1.3), m.mul(m.mr(m.noise(own, 75.0, 3.0), 0.60, 0.68, 0.0, 1.0), -1.5), m.mul(flake, m.mr(kind, 1.45, 1.55, 0.0, 1.0), -1.2)), 0.70, 0.0012, normal=n0)
    return m.cheap((0.20, 0.10, 0.085)).m


def mortar():
    """Lime and ash between the bricks, struck flush once, washed out since."""
    m = Mat("mortar", (0.30, 0.31, 0.29), 0.95, spec=0.2)
    p = m.world()
    _, _, z = m.xyz(p)
    a = m.noise(p, 4.0, 6.0, 0.66)
    f = m.noise(p, 260.0, 4.0, 0.74)
    col = m.mix(m.mr(a, 0.30, 0.70, 0.0, 1.0), (0.165, 0.175, 0.170), (0.385, 0.395, 0.365))
    col = m.mix(m.mr(f, 0.40, 0.66, 0.0, 0.6), col, (0.10, 0.10, 0.095))
    col = m.mix(m.mr(z, 0.2, 0.9, 0.55, 0.0), col, (0.045, 0.058, 0.050))
    m.set(base=col)
    m.bump(m.add(m.mul(m.noise(p, 34.0, 4.0, 0.6), 2.0), f), 0.9, 0.0030)
    return m.cheap((0.26, 0.27, 0.25)).m


def coursed():
    """Brick far enough away, or in the return of a window: courses by rule, the same colours."""
    m = Mat("coursed brick", (0.22, 0.10, 0.082), 0.88, spec=0.25)
    p = m.obj()
    x, y, z = m.xyz(p)
    u = m.add(x, y)
    row = m.floor(m.math("DIVIDE", z, 0.075))
    fz = m.fract(m.math("DIVIDE", z, 0.075))
    us = m.add(u, m.mul(m.math("MODULO", row, 2.0), 0.1125))
    fu = m.fract(m.math("DIVIDE", us, 0.225))
    t = m.white(m.floor(m.math("DIVIDE", us, 0.225)), row, 3.0)
    joint = m.hi(m.mr(fz, 0.845, 0.875, 0.0, 1.0), m.mr(fu, 0.945, 0.957, 0.0, 1.0))
    col = m.ramp(t, [(0.0, (0.120, 0.060, 0.062)), (0.2, (0.200, 0.084, 0.072)), (0.5, (0.275, 0.108, 0.082)), (0.8, (0.340, 0.145, 0.100)), (1.0, (0.210, 0.095, 0.088))])
    w = m.world()
    col = m.mix(m.mr(m.noise(w, 1.1, 5.0, 0.62), 0.42, 0.74, 0.0, 0.65), col, (0.034, 0.035, 0.038))
    col = m.mix(joint, col, (0.24, 0.25, 0.235))
    m.set(base=col)
    m.bump(m.add(m.mul(joint, -1.0), m.mul(m.noise(w, 160.0, 3.0, 0.7), 0.2)), 0.7, 0.0050)
    return m.cheap((0.19, 0.095, 0.082)).m


def dressing(name="lintel stone", rgb=(0.430, 0.455, 0.425)):
    """Painted stone over and under a window: rain has drawn black tears down from every edge."""
    m = Mat(name, rgb, 0.72)
    p = m.world()
    x, y, z = m.xyz(p)
    a = m.noise(p, 5.0, 6.0, 0.66)
    run = m.noise(p, 1.0, 5.0, 0.68, map=(34.0, 34.0, 1.6))
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), k(rgb, 0.78), k(rgb, 1.10))
    col = m.mix(m.mr(run, 0.50, 0.72, 0.0, 0.72), col, (0.050, 0.055, 0.052))
    chip = m.mr(m.add(m.noise(p, 30.0, 6.0, 0.72), m.mr(m.pointy(), 0.52, 0.62, 0.0, 0.10)), 0.655, 0.67, 0.0, 1.0)
    col = m.mix(m.mul(chip, 0.8), col, (0.22, 0.18, 0.145))
    m.set(base=col)
    m.bump(m.add(m.mul(m.noise(p, 130.0, 4.0, 0.66), 0.5), m.mul(chip, -1.4)), 0.5, 0.0018)
    return m.cheap(k(rgb, 0.8)).m


def slate():
    m = Mat("slate", (0.060, 0.068, 0.082), 0.42)
    uv = m.uv()
    u, v, _ = m.xyz(uv)
    row = m.floor(m.math("DIVIDE", v, 0.20))
    us = m.add(u, m.mul(m.math("MODULO", row, 2.0), 0.125))
    c = m.floor(m.math("DIVIDE", us, 0.25))
    t = m.white(c, row, 1.0)
    fu = m.fract(m.math("DIVIDE", us, 0.25))
    gap = m.hi(m.mr(fu, 0.975, 0.985, 0.0, 1.0), m.mr(m.fract(m.math("DIVIDE", v, 0.20)), 0.0, 0.05, 1.0, 0.0))
    col = m.mix(t, (0.036, 0.042, 0.054), (0.092, 0.100, 0.118))
    col = m.mix(m.mr(m.noise(uv, 1.6, 5.0, 0.64), 0.50, 0.70, 0.0, 0.5), col, (0.045, 0.062, 0.040))
    m.set(base=m.mix(gap, col, (0.006, 0.007, 0.008)), rough=m.add(0.24, m.mul(t, 0.25)), coat=0.5, coat_rough=0.12)
    m.bump(m.add(m.mul(t, 0.8), m.mul(gap, -1.5), m.mul(m.noise(uv, 22.0, 4.0, 0.6), 0.5)), 0.8, 0.0050)
    return m.m


def upvc():
    return plastic("upvc", (0.600, 0.630, 0.610), 0.30, 0.10, 400.0, dirt=0.55, age=0.25)


def window_glass(name="house glass", tint=(0.86, 0.90, 0.88)):
    """An old double pane: it mirrors the street a little crooked, rain stands on it."""
    m = Mat(name)
    o = m.obj()
    t, g = m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeBsdfGlossy")
    t.inputs["Color"].default_value = (*tint, 1)
    g.inputs["Roughness"].default_value = 0.012
    drops = m.mr(m.vor(o, 120.0), 0.10, 0.30, 1.0, 0.0, soft=True)
    drops = m.mul(drops, m.mr(m.noise(o, 9.0, 3.0), 0.44, 0.58, 0.0, 1.0))
    wave = m.noise(o, 1.3, 2.0, 0.5)
    n = m.bump(wave, 0.5, 0.010, last=False)
    n = m.bump(drops, 0.5, 0.0012, normal=n, last=False)
    m.nt.links.new(n, g.inputs["Normal"])
    fr = m.n("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.62
    a = m.n("ShaderNodeMixShader")
    m.nt.links.new(m.clip(m.add(m.mul(fr.outputs[0], 1.25), 0.02)), a.inputs[0])
    m.nt.links.new(t.outputs[0], a.inputs[1])
    m.nt.links.new(g.outputs[0], a.inputs[2])
    m.surface(a.outputs[0])
    return m.m


def drape(name, rgb, share=0.25):
    m = Mat(name, rgb, 0.95, spec=0.1)
    o = m.obj()
    f = m.noise(o, 1.0, 3.0, 0.6, map=(420.0, 420.0, 60.0))
    m.set(base=m.mix(m.mr(f, 0.4, 0.62, 0.0, 0.5), rgb, k(rgb, 0.55)))
    m.bump(f, 0.3, 0.0008)
    return m.m


def lit_cloth(name, rgb, strength):
    """A curtain with a light on behind it: brighter low down, where the lamp stands, darker in its folds and towards its edges. It lights its sill, no more."""
    m = Mat(name)
    o = m.obj()
    x, _, z = m.xyz(m.gen())
    f = m.noise(o, 1.0, 3.0, 0.6, map=(46.0, 46.0, 0.6))
    f2 = m.noise(o, 1.0, 3.0, 0.6, map=(420.0, 420.0, 60.0))
    s = m.mul(m.mr(z, 0.0, 1.0, 1.15, 0.45), m.mr(m.abs(m.sub(x, 0.42)), 0.0, 0.6, 1.0, 0.35, soft=True), m.mr(f, 0.3, 0.7, 0.45, 1.2), m.mr(f2, 0.3, 0.7, 0.85, 1.1))
    e = m.n("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    m.put(e.inputs["Strength"], m.mul(s, strength))
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    return m.m


def shutter():
    """A roller shutter's galvanised laths: dull zinc, white rust, a paint once rolled over something."""
    m = Mat("shutter", (0.31, 0.34, 0.345), 0.44, 0.55)
    p = m.world()
    a = m.noise(p, 1.4, 6.0, 0.66)
    run = m.noise(p, 1.0, 5.0, 0.66, map=(26.0, 26.0, 0.9))
    col = m.mix(m.mr(a, 0.35, 0.68, 0.0, 1.0), (0.20, 0.225, 0.235), (0.40, 0.43, 0.43))
    col = m.mix(m.mr(run, 0.54, 0.72, 0.0, 0.6), col, (0.075, 0.080, 0.080))
    m.set(base=col, rough=m.add(0.36, m.mul(a, 0.25)))
    return m.m


def pole_wood():
    m = Mat("pole wood", (0.090, 0.082, 0.074), 0.86)
    o = m.obj()
    g = m.noise(o, 1.0, 5.0, 0.66, map=(70.0, 70.0, 2.2))
    m.set(base=m.mix(m.mr(g, 0.34, 0.66, 0.0, 1.0), (0.040, 0.037, 0.035), (0.150, 0.138, 0.122)))
    m.bump(g, 0.8, 0.0040)
    return m.m


# ---------------------------------------------------------------- the car
def car_paint(name, rgb, seams, checks=None, wet=1.0):
    """Two-coat paint with the shut lines of doors, bonnet and bumper drawn in the car's own space, and the night's rain on it.
    seams: side [(x, z0, z1)], sill [(z, x0, x1)], top [(y, x0, x1)], across [(x, half)], face [z]. checks: (z0, z1, x0, x1)."""
    m = Mat(name, rgb, 0.34)
    tc = m.n("ShaderNodeTexCoord")
    o = tc.outputs["Object"]
    nx, ny, nz = m.xyz(tc.outputs["Normal"])
    x, y, z = m.xyz(o)
    ay, sidef, topf, facef = m.abs(y), m.mr(m.abs(ny), 0.55, 0.62, 0.0, 1.0), m.mr(nz, 0.55, 0.62, 0.0, 1.0), m.mr(m.abs(nx), 0.50, 0.58, 0.0, 1.0)
    line = 0.0

    def within(v, a, b):
        return m.mul(m.mr(v, a - 0.004, a, 0.0, 1.0), m.mr(v, b, b + 0.004, 1.0, 0.0))
    for sx, z0, z1 in seams.get("side", []):
        lean = m.add(x, m.mul(m.sub(z, 0.6), 0.03))
        line = m.hi(line, m.mul(m.band(lean, sx, 0.0024, 0.0020), within(z, z0, z1), sidef))
    for sz, x0, x1 in seams.get("sill", []):
        line = m.hi(line, m.mul(m.band(z, sz, 0.0024, 0.0020), within(x, x0, x1), sidef))
    for sy, x0, x1 in seams.get("top", []):
        line = m.hi(line, m.mul(m.band(ay, sy, 0.0026, 0.0020), within(x, x0, x1), topf))
    for sx, half in seams.get("across", []):
        line = m.hi(line, m.mul(m.band(x, sx, 0.0026, 0.0020), m.mr(ay, half, half + 0.004, 1.0, 0.0), topf))
    for sz in seams.get("face", []):
        line = m.hi(line, m.mul(m.band(z, sz, 0.0026, 0.0020), facef))
    col = rgb
    if checks:
        z0, z1, x0, x1 = checks
        sz = (z1 - z0) / 2
        on = m.mul(within(z, z0, z1), within(x, x0, x1), sidef)
        par = m.math("MODULO", m.add(m.floor(m.math("DIVIDE", m.add(x, 20.0), sz * 2.1)), m.floor(m.math("DIVIDE", m.sub(z, z0), sz))), 2.0)
        col = m.mix(on, col, m.mix(par, (0.012, 0.045, 0.290), (0.500, 0.560, 0.580)))
    road = m.mul(m.mr(z, 0.25, 0.95, 1.0, 0.0, soft=True), m.mr(m.noise(o, 3.0, 6.0, 0.7), 0.30, 0.70, 0.25, 1.0))
    col = m.mix(m.mul(road, 0.62), col, (0.060, 0.064, 0.062))
    col = m.mix(line, col, (0.0035, 0.004, 0.004))
    bead = m.mr(m.vor(o, 150.0), 0.12, 0.34, 1.0, 0.0, soft=True)
    size = m.xyz(m.vor(o, 150.0, out="Color"))[0]
    bead = m.mul(bead, m.mr(size, 0.30, 0.40, 0.0, 1.0), m.mr(m.noise(o, 14.0, 3.0), 0.36, 0.54, 0.0, 1.0))
    m.set(base=col, rough=m.add(0.34, m.mul(road, 0.3)), coat=m.mul(m.inv(line), m.lerp(road, 1.0, 0.35)), coat_rough=m.add(0.03, m.mul(road, 0.22)))
    m.bump(m.mul(line, -1.0), 0.8, 0.0040)
    coat_normal(m, m.mul(bead, wet), 0.55, 0.0016)
    return m.m


def car_glass():
    m = Mat("car glass")
    o = m.obj()
    t, g, d = m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfDiffuse")
    t.inputs["Color"].default_value = (0.58, 0.66, 0.64, 1)
    g.inputs["Roughness"].default_value = 0.02
    d.inputs["Color"].default_value = (0.5, 0.55, 0.55, 1)
    bead = m.mr(m.vor(o, 95.0), 0.10, 0.32, 1.0, 0.0, soft=True)
    bead = m.mul(bead, m.mr(m.noise(o, 8.0, 4.0), 0.36, 0.56, 0.0, 1.0))
    n = m.bump(bead, 0.8, 0.0020, last=False)
    m.nt.links.new(n, g.inputs["Normal"])
    fr = m.n("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    a, b = m.n("ShaderNodeMixShader"), m.n("ShaderNodeMixShader")
    m.put(a.inputs[0], m.add(0.015, m.mul(bead, 0.07)))
    m.nt.links.new(t.outputs[0], a.inputs[1])
    m.nt.links.new(d.outputs[0], a.inputs[2])
    m.nt.links.new(m.clip(m.mul(fr.outputs[0], 1.1)), b.inputs[0])
    m.nt.links.new(a.outputs[0], b.inputs[1])
    m.nt.links.new(g.outputs[0], b.inputs[2])
    m.surface(b.outputs[0])
    return m.m


def led(name, rgb, strength, seen=0.2, pitch=0.0125, glossy=1.0):
    """A field of small lamps behind a clear cover: what the lens sees is less than what the street gets."""
    m = Mat(name)
    o = m.obj()
    x, y, z = m.xyz(o)
    fy, fz = m.sub(m.fract(m.math("DIVIDE", m.add(y, 5.0), pitch)), 0.5), m.sub(m.fract(m.math("DIVIDE", m.add(z, 5.0), pitch)), 0.5)
    d = m.math("SQRT", m.add(m.mul(fy, fy), m.mul(fz, fz)))
    cell = m.mr(d, 0.10, 0.48, 1.5, 0.35, soft=True)
    lp = m.n("ShaderNodeLightPath")
    em = m.n("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    gain = m.lerp(lp.outputs["Is Camera Ray"], m.lerp(lp.outputs["Is Glossy Ray"], 1.0, glossy), seen)
    m.put(em.inputs["Strength"], m.mul(strength, cell, gain))
    m.surface(em.outputs[0])
    m.m.cycles.emission_sampling = "NONE"                                           # its spot does the lighting; the eye and the wet road see the cells
    return m.m


def build():
    asphalt()
    stone_wet("granite kerb", (0.205, 0.222, 0.240), 0.75, 1.0, 0.46, 0.55)
    stone_wet("flag", (0.215, 0.228, 0.222), 0.30, 1.3, 0.62, 0.65)
    stone_wet("blue paver", (0.062, 0.078, 0.104), 0.22, 1.2, 0.34, 0.75)
    stone_wet("step stone", (0.300, 0.318, 0.300), 0.35, 1.1, 0.60, 0.6)
    brick()
    mortar()
    coursed()
    dressing()
    dressing("render", (0.400, 0.440, 0.425))
    slate()
    shutter()
    pole_wood()
    upvc()
    window_glass()
    drape("nets", (0.420, 0.460, 0.450))
    for n, c in (("drape teal", (0.030, 0.110, 0.120)), ("drape plum", (0.110, 0.030, 0.060)), ("drape grey", (0.170, 0.190, 0.200)), ("drape blue", (0.040, 0.080, 0.190))):
        drape(n, c)
    for n, c in (("door green", (0.018, 0.085, 0.055)), ("door red", (0.235, 0.022, 0.028)), ("door blue", (0.020, 0.062, 0.190)), ("door white", (0.560, 0.600, 0.580)), ("door black", (0.016, 0.018, 0.021))):
        enamel(n, c, 0.26, 0.25, dirt=0.45)
    metal("cast iron", (0.135, 0.138, 0.140), 0.42, dull=0.2)
    metal("zinc", (0.42, 0.45, 0.46), 0.42, dull=0.2)
    metal("chrome", (0.62, 0.64, 0.64), 0.14, dull=0.2)
    enamel("gutter black", (0.014, 0.016, 0.018), 0.36, 0.1, dirt=0.3)
    enamel("lamp column", (0.100, 0.125, 0.130), 0.42, 0.3, dirt=0.4)
    enamel("cabinet green", (0.022, 0.080, 0.058), 0.40, 0.5, dirt=0.5)
    plastic("bin green", (0.016, 0.066, 0.044), 0.42, 0.5, 260.0, dirt=0.45)
    plastic("bin grey", (0.075, 0.085, 0.092), 0.44, 0.5, 260.0, dirt=0.45)
    plastic("bin blue", (0.018, 0.075, 0.240), 0.40, 0.5, 260.0, dirt=0.35)
    plastic("dark plastic", (0.014, 0.016, 0.018), 0.46, 0.3, dirt=0.2)
    plastic("plate blank", (0.560, 0.600, 0.590), 0.30, 0.05, dirt=0.3)
    plastic("dish grey", (0.330, 0.355, 0.355), 0.5, 0.2, dirt=0.5)
    plastic("lens smoke", (0.020, 0.024, 0.028), 0.12, 0.05, dirt=0.1)
    plastic("lens red", (0.150, 0.006, 0.010), 0.14, 0.05, dirt=0.1)
    plastic("seat cloth", (0.022, 0.026, 0.032), 0.9, 0.6, 400.0, dirt=0.1)
    leaf = Mat("leaf", (0.070, 0.042, 0.020), 0.45)
    o = leaf.obj()
    leaf.set(base=leaf.mix(leaf.rnd(), (0.040, 0.026, 0.016), (0.135, 0.062, 0.026)), coat=0.6, coat_rough=0.12)
    leaf.bump(leaf.noise(o, 90.0, 4.0, 0.6), 0.5, 0.0008)
    plastic("packet", (0.120, 0.160, 0.170), 0.22, 0.2, dirt=0.3)
    void = Mat("void", (0.004, 0.005, 0.006), 0.9, spec=0.1)
    del void
    car_glass()
    t = Mat("car tyre", (0.020, 0.021, 0.022), 0.62)
    t.set(coat=0.35, coat_rough=0.25)
    t.bump(t.noise(t.obj(), 60.0, 4.0), 0.3, 0.001)
    metal("alloy", (0.44, 0.47, 0.48), 0.30, dull=0.25)
    assert M
