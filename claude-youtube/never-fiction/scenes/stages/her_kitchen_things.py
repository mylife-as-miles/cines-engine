"""her_kitchen's things: a table for two with one dinner kept under a second plate, a telephone lying face up with nothing on it, two mugs,
washing on a line, magnets with no words. Small strip of the same woven border as on the table in Romania: she brought it with her.
"""
import math

import bpy  # first
import numpy as np

import her_kitchen_room as room
import romania_table_food as food
import romania_table_kit as k
import romania_table_layers as la
import romania_table_room as rr
import romania_table_shape as sh
import romania_table_soft as soft
import romania_table_ware as ware
from romania_table_kit import M, GOLD, fractal, smooth
from suitcase_hall_things import Hung, ruled

LINE = ((room.X0, 1.000, 2.205), (room.X1, 1.055, 2.215))          # where the cord is tied


# ---------------------------------------------------------------- materials
def runner_mat(L):
    """The strip of homespun down the middle of the table, the woven band across both of its ends. Flat metres: u across, v along."""
    m, nt, b = k.new("runner")
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    e = k.math_(nt, "MINIMUM", v, k.sub(nt, L, v))
    t = sh.LINEN_TILE
    lin, _ = k.image(nt, "linen", k.moved(nt, uv, scale=(1 / t, 1 / t, 1)), data=True)
    tone, lh, _ = k.xyz(nt, lin)
    c = k.shade(nt, k.mix(nt, k.ramp(nt, k.nz(nt, uv, 6.0, 3), 0.35, 0.7), (0.740, 0.700, 0.600), (0.650, 0.600, 0.500)), k.ramp(nt, tone, 0.55, 1.0, 0.74, 1.06))
    h = k.mul(nt, lh, 0.55)
    for name, at, depth in (("band", 0.030, sh.BAND_DEPTH), ("line", 0.125, 11 * sh.BAND_DEPTH / 45)):
        y = k.math_(nt, "DIVIDE", k.sub(nt, e, at), depth)
        p = k.vec(nt, k.math_(nt, "DIVIDE", u, sh.BAND_REPEAT * sh.BAND_REPEATS), y)
        col, al = k.image(nt, name, p)
        hb, _ = k.image(nt, name + "_h", p, data=True)
        al = k.mul(nt, al, k.mul(nt, k.math_(nt, "GREATER_THAN", y, 0.0), k.math_(nt, "LESS_THAN", y, 1.0)))
        c = k.mix(nt, al, c, col)
        h = k.add(nt, k.mul(nt, h, k.sub(nt, 1.0, al)), k.mul(nt, k.mul(nt, hb, al), 1.25))
    for q, up in ((0.25, 1.5), (0.5, -1.9), (0.75, 1.4)):          # it lay folded in a drawer
        d = k.math_(nt, "ABSOLUTE", k.sub(nt, k.add(nt, v, k.mul(nt, k.sub(nt, k.nz(nt, uv, 9.0, 2), 0.5), 0.004)), q * L))
        h = k.add(nt, h, k.mul(nt, k.ramp(nt, d, 0.0, 0.0065, 1.0, 0.0, soft=True), up))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.86, spec=0.22, sheen=0.12)
    k.bump(nt, b, h, 0.75, 0.0006)
    return m


def stripes(name, ground, line, pitch=0.030, width=0.011, axis=1):
    """A striped jersey or cotton, by its own flat metres."""
    m, nt, b = k.new(name)
    uv = k.uvs(nt)
    c = k.xyz(nt, uv)[axis]
    f = k.mul(nt, k.math_(nt, "FRACT", k.math_(nt, "DIVIDE", c, pitch)), pitch)
    s = k.mul(nt, k.ramp(nt, f, 0.0, 0.0008), k.ramp(nt, f, width, width + 0.0008, 1.0, 0.0))
    n = k.nz(nt, uv, 1.0, 3, 0.6, stretch=(700.0, 700.0, 1.0))
    col = k.shade(nt, k.mix(nt, s, ground, line), k.ramp(nt, n, 0.3, 0.7, 0.82, 1.10))
    k.put(nt, col, b.inputs["Base Color"])
    k.set_(b, rough=0.9, spec=0.15, sheen=0.25)
    k.bump(nt, b, n, 0.35, 0.0006)
    return m


def screen_mat():
    """A telephone's screen: black glass with the smears of a thumb on it. What is on it when it wakes is laid in at the desk (romania_table_alive.screen),
    so the glass stays glass and the picture on it can change without a new render."""
    m = bpy.data.materials.new("blank screen")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.0030, 0.0032, 0.0040, 1)
    k.set_(b, spec=0.22)
    o = k.obj(nt)
    x, y, _ = k.xyz(nt, o)
    smear = k.ramp(nt, k.nz(nt, k.moved(nt, o, rot=(0, 0, 0.5)), 1.0, 4, 0.62, stretch=(70.0, 24.0, 1.0)), 0.40, 0.74)
    k.put(nt, k.ramp(nt, smear, 0.0, 1.0, 0.050, 0.125), b.inputs["Roughness"])

    return m


def coffee_mat():
    """Black coffee in the cup: nearly black, brown where the rim is thin, a broken ring of pale froth."""
    m, nt, b = k.new("coffee")
    x, y, _ = k.xyz(nt, k.obj(nt))
    r = k.math_(nt, "SQRT", k.add(nt, k.math_(nt, "POWER", x, 2.0), k.math_(nt, "POWER", y, 2.0)))
    n = k.nz(nt, k.obj(nt), 160.0, 4, 0.6)
    foam = k.ramp(nt, k.add(nt, r, k.mul(nt, k.sub(nt, n, 0.5), 0.012)), 0.0330, 0.0370)
    c = k.mix(nt, k.ramp(nt, r, 0.020, 0.037), (0.0200, 0.0075, 0.0030), (0.0520, 0.0200, 0.0070))
    k.put(nt, k.mix(nt, k.mul(nt, foam, k.ramp(nt, n, 0.42, 0.56)), c, (0.330, 0.180, 0.080)), b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, foam, 0, 1, 0.03, 0.45), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    return m


def cigarette_mat():
    """White paper with the faint rings of its making, cork-coloured at one end, a grey ash at the other, a seam of fire between."""
    m, nt, b = k.new("cigarette")
    z = k.xyz(nt, k.obj(nt))[2]
    n = k.nz(nt, k.obj(nt), 900.0, 3, 0.7)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), (0.700, 0.680, 0.620), (0.560, 0.535, 0.470))
    c = k.mix(nt, k.math_(nt, "LESS_THAN", z, 0.0235), c, k.mix(nt, k.ramp(nt, n, 0.44, 0.60), (0.480, 0.230, 0.075), (0.330, 0.140, 0.040)))
    burn = k.add(nt, z, k.mul(nt, k.sub(nt, k.nz(nt, k.obj(nt), 420.0, 3), 0.5), 0.0035))
    c = k.mix(nt, k.ramp(nt, burn, 0.0535, 0.0560), c, (0.018, 0.012, 0.010))
    c = k.mix(nt, k.ramp(nt, burn, 0.0570, 0.0585), c, k.mix(nt, k.ramp(nt, n, 0.35, 0.65), (0.200, 0.195, 0.190), (0.420, 0.410, 0.400)))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.85, spec=0.2)
    fire = k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, burn, 0.0575)), 0.0016, 0.0), k.ramp(nt, n, 0.40, 0.60))
    b.inputs["Emission Color"].default_value = (1.0, 0.20, 0.030, 1)
    k.put(nt, k.mul(nt, fire, 5.0), b.inputs["Emission Strength"])
    k.bump(nt, b, k.mul(nt, n, k.ramp(nt, z, 0.053, 0.058, 0.15, 1.0)), 0.8, 0.0012)
    return m


def smoke(x, y, z, seed=5, height=0.46):
    """The thread of smoke from a cigarette left alone; the desk draws it (romania_table_alive.smoke)."""
    la.moving("smoke", "smoke", at=(x, y, z), wide=0.17, low=0.0, high=height, seed=seed, strength=0.16, colour=(0.52, 0.66, 0.92), speed=0.17)


def dial_mat():
    """The face of a kitchen clock, painted in this lane (kitchen_dial): cream enamel gone ivory, brown numerals."""
    m, nt, b = k.new("kitchen dial")
    c, _ = k.image(nt, "kitchen_dial", k.uvs(nt), extend="EXTEND")
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.30, spec=0.45)
    return m


def card(name, pic):
    m, nt, b = k.new(name)
    c, _ = k.image(nt, pic, k.uvs(nt), extend="EXTEND")
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.38, spec=0.4)
    return m


def paper_flake():
    m = bpy.data.materials.new("paper flake")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    a, _ = k.image(nt, "snowflake", k.uvs(nt), data=True, extend="CLIP")
    d, t, s, tr, out = (k.node(nt, q) for q in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    d.inputs[0].default_value = t.inputs[0].default_value = (0.78, 0.77, 0.73, 1)
    s.inputs[0].default_value = 0.45
    nt.links.new(d.outputs[0], s.inputs[1])
    nt.links.new(t.outputs[0], s.inputs[2])
    k.put(nt, k.ramp(nt, k.xyz(nt, a)[0], 0.4, 0.6), out.inputs[0])
    nt.links.new(tr.outputs[0], out.inputs[1])
    nt.links.new(s.outputs[0], out.inputs[2])
    nt.links.new(out.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def materials():
    k.textures(["snowflake", "hills", "pottery", "band", "line", "linen", "kitchen_dial"])
    p = ware.k_plain
    M.update({
        "runner": runner_mat(1.10), "screen": screen_mat(), "hills": card("postcard", "hills"), "flake": paper_flake(),
        "mug his": his_mug(), "mug cream": rr.glaze("mug cream", (0.620, 0.560, 0.420), (0.500, 0.430, 0.300), 0.10), "mug blue": rr.glaze("mug blue", (0.050, 0.135, 0.200), (0.022, 0.066, 0.110), 0.10),
        "coffee": coffee_mat(), "cigarette": cigarette_mat(), "dial": dial_mat(), "clock rim": rr.glaze("clock rim", (0.240, 0.036, 0.026), (0.120, 0.016, 0.012), 0.16), "clock hand": room.plastic("clock hand", (0.030, 0.016, 0.010), 0.35, 0.0),
        "clock pane": clock_glass(), "oat rib": soft.knit("oat rib", (0.440, 0.300, 0.160), (0.520, 0.370, 0.215), 0.0082), "horn": room.plastic("horn button", (0.120, 0.060, 0.028), 0.22, 0.2),
        "tea": ware.clear("tea", (0.420, 0.120, 0.022), 1.33, smear=0.0, shadow=0.6), "phone edge": ware.metal("phone edge", (0.420, 0.400, 0.370), 0.24, (0.300, 0.280, 0.250), 0.15, False), "phone rim": room.plastic("phone rim", (0.004, 0.0045, 0.006), 0.07, 0.2), "pottery small": ware.porcelain("pottery small", "pottery", 0.048, 0.14, gold=False),
        "table top": ware.varnish("table top lie", (0.430, 0.240, 0.105), (0.230, 0.105, 0.040), 0.30, (0.520, 0.330, 0.170)), "table leg": ware.varnish("table leg up", (0.430, 0.240, 0.105), (0.230, 0.105, 0.040), 0.34),
        "oat knit": soft.knit("oat knit", (0.420, 0.285, 0.150), (0.520, 0.370, 0.215), 0.0046), "jersey": stripes("striped jersey", (0.560, 0.520, 0.440), (0.030, 0.050, 0.095)),
        "pillow": stripes("pillowcase", (0.600, 0.540, 0.440), (0.420, 0.170, 0.150), 0.022, 0.005, 0), "tea towel": rr.cloth("tea towel", (0.600, 0.570, 0.490), (0.055, 0.170, 0.165), ((0.03, 0.05), (0.06, 0.066), (0.60, 0.62), (0.63, 0.636)), pitch=0.0016),
        "oven towel": rr.cloth("oven towel", (0.420, 0.110, 0.070), (0.620, 0.560, 0.450), ((0.05, 0.065), (0.08, 0.095)), pitch=0.0016), "cotton": rr.cloth("cotton top", (0.300, 0.400, 0.350), pitch=0.0010),
        "sock a": soft.wool("sock red", (0.400, 0.245, 0.070), 1.4), "sock b": soft.wool("sock grey blue", (0.120, 0.160, 0.210), 1.4), "sock c": soft.wool("sock oat", (0.480, 0.390, 0.260), 1.4), "sock d": soft.wool("sock green", (0.050, 0.120, 0.080), 1.4),
        "cord white": p("line", (0.560, 0.540, 0.470), 0.6), "peg wood": p("peg wood", (0.480, 0.320, 0.170), 0.7, scale=90.0), "peg blue": room.plastic("peg blue", (0.050, 0.150, 0.260), 0.4), "peg red": room.plastic("peg red", (0.360, 0.050, 0.040), 0.4),
        "soap": ware.clear("washing-up liquid", (0.280, 0.620, 0.200), 1.38, smear=0.0, shadow=0.7), "sponge": p("sponge", (0.620, 0.420, 0.080), 0.9, var=0.3, scale=420.0, bump=1.0, dist=0.003), "scourer": p("scourer", (0.030, 0.120, 0.060), 0.95, var=0.4, scale=600.0, bump=1.0, dist=0.002),
        "kettle": room.plastic("kettle", (0.520, 0.480, 0.380), 0.22, 0.6), "herb": soft.leaf("basil", (0.045, 0.130, 0.030), (0.080, 0.200, 0.045)), "basket": p("basket", (0.330, 0.200, 0.090), 0.7, var=0.4, scale=120.0, bump=0.9, dist=0.003),
        "magnet rose": room.plastic("magnet rose", (0.690, 0.400, 0.390), 0.25, 0.3), "magnet yellow": room.plastic("magnet yellow", (0.780, 0.640, 0.200), 0.3, 0.3), "magnet green": room.plastic("magnet green", (0.300, 0.470, 0.280), 0.3, 0.3),
        "magnet blue": room.plastic("magnet blue", (0.170, 0.340, 0.570), 0.3, 0.3), "magnet ochre": room.plastic("magnet ochre", (0.640, 0.420, 0.130), 0.35, 0.3), "magnet moss": room.plastic("magnet moss", (0.170, 0.290, 0.160), 0.3, 0.3),      # pale like the others: out of focus a dark one is a hole
        "magnet white": room.plastic("magnet white", (0.640, 0.620, 0.560), 0.3, 0.3), "pendant bulb": k.glow_mat("pendant bulb", GOLD, 34.0),
        "enamel white": rr.glaze("enamel white", (0.640, 0.620, 0.550), (0.540, 0.520, 0.440), 0.14)})


# ---------------------------------------------------------------- the table
def table():
    t = room.TABLE
    x, y = t["at"]
    h = t["h"]
    rows = []
    for e, z in ((-0.006, h - 0.024), (0.0, h - 0.019), (0.0, h - 0.006), (-0.0015, h - 0.002), (-0.006, h)):
        q = k.rrect(t["w"] + 2 * e, t["l"] + 2 * e, 0.040 + e, 8)
        rows.append(np.stack([q[:, 0] + x, q[:, 1] + y, np.full(len(q), z)], 1))
    R = np.array(rows)
    n = R.shape[1]
    o = k.mesh("k_table_top", R.reshape(-1, 3) - (x, y, 0), [k.grid_faces(n, 5, wrap=True), np.arange(n)[::-1][None].astype(np.int32), (np.arange(n) + 4 * n)[None].astype(np.int32)], M["table top"])
    o.location = (x, y, 0)
    k.soften(o, 0.0006, 1, 50)
    for s in (-1, 1):
        k.block("k_apron", (t["l"] - 0.16, 0.018, 0.085), (x + s * (t["w"] / 2 - 0.060), y, h - 0.068), M["table top"], 0.002, rot=(0, 0, math.pi / 2))
        k.block("k_apron", (t["w"] - 0.14, 0.018, 0.085), (x, y + s * (t["l"] / 2 - 0.070), h - 0.068), M["table top"], 0.002)
        for q in (-1, 1):
            px, py = x + s * (t["w"] / 2 - 0.066), y + q * (t["l"] / 2 - 0.076)
            k.sweep("k_leg", [(px, py, z) for z in np.linspace(h - 0.026, 0, 6)], k.rrect(0.046, 0.046, 0.008, 3), M["table leg"], scale=np.linspace(1, 0.66, 6), up=(0, 1, 0))


def runner():
    t = room.TABLE
    w, L = 0.335, 1.10
    V, F, uv, nu, nv = k.sheet(w, L, 0.0105, (t["at"][0] + 0.012, t["at"][1] - 0.006, t["h"] + 0.007), shake=0.003, seed=31)
    a = math.radians(-1.4)
    c = np.array(t["at"])
    V[:, :2] = (V[:, :2] - c) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + c
    top = k.join([k.block_geo((t["w"], t["l"] - 0.004, 0.024), (*c, t["h"] - 0.012))])
    P = k.drape("k_runner", V, F, [(top[0], top[1], 0.0015, 30.0)], frames=55, cloth=dict(mass=0.30, tension_stiffness=30.0, compression_stiffness=30.0, bending_stiffness=1.0, quality=8), collide=dict(distance_min=0.0015))
    P[:, 2] -= 0.0006
    ob = k.mesh("runner", P, F, M["runner"], uv=uv)
    k.solid(ob, 0.0011, 0.0)
    k.subdiv(ob)

    def on(x, y):
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        i = int(np.argmin(d))
        return float(P[i, 2]) + 0.0006 if d[i] < 0.012 else t["h"]
    return on


def his_mug():
    """The cream mug he has had for years: a thin blue line painted round its rim by hand and half rubbed away by drinking, the glaze gone thin on the
    lip, and one small old chip where the clay shows."""
    m = rr.glaze("mug his", (0.620, 0.560, 0.420), (0.500, 0.430, 0.300), 0.10)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    was = {n: b.inputs[n].links[0].from_socket for n in ("Base Color", "Roughness", "Normal")}
    o = k.obj(nt)
    x, y, z = k.xyz(nt, o)
    wob = k.mul(nt, k.sub(nt, k.nz(nt, o, 45.0, 3), 0.5), 0.0016)
    off = k.math_(nt, "ABSOLUTE", k.sub(nt, k.add(nt, z, wob), 0.0806))
    worn = k.ramp(nt, k.nz(nt, o, 95.0, 4, 0.65), 0.34, 0.56, 0.10, 0.92)
    c = k.mix(nt, k.mul(nt, k.ramp(nt, off, 0.00105, 0.00065), worn), was["Base Color"], (0.040, 0.075, 0.135))
    c = k.mix(nt, k.mul(nt, k.ramp(nt, k.add(nt, z, wob), 0.0838, 0.0856), k.ramp(nt, k.nz(nt, o, 60.0, 3), 0.35, 0.60, 0.25, 0.80)), c, (0.330, 0.215, 0.120))
    a, r = math.radians(-128), 0.0428
    d2 = 0.0
    for q, p, s in ((x, r * math.cos(a), 1.0), (y, r * math.sin(a), 1.0), (z, 0.0857, 1.35)):
        e = k.mul(nt, k.sub(nt, q, p), s)
        d2 = k.add(nt, d2, k.mul(nt, e, e))
    d = k.add(nt, k.math_(nt, "SQRT", d2), k.mul(nt, k.sub(nt, k.nz(nt, o, 330.0, 3), 0.5), 0.0016))
    chip, lip = k.ramp(nt, d, 0.0046, 0.0041), k.ramp(nt, d, 0.0054, 0.0046)
    c = k.mix(nt, k.mul(nt, lip, 0.6), c, (0.130, 0.082, 0.048))
    k.put(nt, k.mix(nt, chip, c, (0.480, 0.365, 0.240)), b.inputs["Base Color"])
    rough = k.node(nt, "ShaderNodeMix")
    k.put(nt, chip, rough.inputs[0])
    nt.links.new(was["Roughness"], rough.inputs[2])
    rough.inputs[3].default_value = 0.85
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    k.bump(nt, b, k.sub(nt, k.mul(nt, k.nz(nt, o, 420.0, 3), k.mul(nt, chip, 0.3)), chip), 0.8, 0.0012, was["Normal"])
    return m


def mug(name, loc, turn=0.0, m="mug cream", r=0.0405, h=0.091, fill=0.0):
    inner = k.curve([(0.0, 0.0078), (r * 0.70, 0.0074), (r * 0.895, 0.0150), (r * 0.920, h * 0.5), (r * 0.925, h - 0.0016)], 6)
    outer = k.curve([(r * 0.962, h), (r, h - 0.0016), (r, h * 0.5), (r * 0.985, 0.012), (r * 0.90, 0.0022), (r * 0.82, 0.0), (r * 0.74, 0.0), (r * 0.70, 0.0028), (0.0, 0.0028)], 6)
    g = k.empty(name + "_at", loc, turn)
    k.lathe(name, [(max(0.0, q[0]), q[1]) for q in np.concatenate([inner, outer])], M[m], 80, parent=g)
    p = k.curve([(r * 0.955, 0, h * 0.800), (r + 0.016, 0, h * 0.840), (r + 0.030, 0, h * 0.690), (r + 0.030, 0, h * 0.440), (r + 0.016, 0, h * 0.240), (r * 0.955, 0, h * 0.215)], 8)
    u = np.linspace(-1, 1, len(p))
    k.sweep(name + "_ear", p, k.rrect(0.0125, 0.0072, 0.0034, 4), M[m], scale=1 + 0.32 * np.abs(u) ** 4, up=(0, 1, 0), parent=g)
    if fill:
        k.lathe(name + "_tea", ware._fill(inner, 0.008 + (h - 0.012) * fill), M["tea"], 64, parent=g)
    return g


def phone(loc, turn):
    """A telephone lying on its back, its screen dark. Bare glass, no marks: a satin metal edge as round as a pencil, which is what the lamp
    draws its line along, and the glass let into it with a rim of its own."""
    g = k.empty("phone_at", loc, turn)
    w, l, t = 0.0716, 0.1480, 0.0084
    a = np.linspace(-math.pi / 2, math.pi / 2, 15)
    R = np.array([np.column_stack([q, np.full(len(q), t / 2 + t / 2 * math.sin(v))]) for v in a for q in (k.rrect(w - 2 * (t / 2) * (1 - math.cos(v)), l - 2 * (t / 2) * (1 - math.cos(v)), 0.0118 - (t / 2) * (1 - math.cos(v)), 10),)])
    n = R.shape[1]
    k.mesh("phone", R.reshape(-1, 3), [k.grid_faces(n, len(a), wrap=True), np.arange(n)[::-1][None].astype(np.int32), (np.arange(n) + (len(a) - 1) * n)[None].astype(np.int32)], M["phone edge"], parent=g)
    rows = []
    for e, z in ((0.0021, -0.0008), (0.0023, -0.0002), (0.0027, 0.0003), (0.0034, 0.0006), (0.0044, 0.00075)):
        q = k.rrect(w - 2 * e, l - 2 * e, 0.0118 - e, 10)
        rows.append(np.column_stack([q, np.full(len(q), t + z)]))
    k.mesh("phone_glass", np.array(rows).reshape(-1, 3), k.grid_faces(n, 5, wrap=True), M["phone rim"], parent=g)
    q = k.rrect(w - 0.0088, l - 0.0088, 0.0074, 10)
    k.mesh("phone_screen", np.column_stack([q, np.full(len(q), t + 0.00075)]), [np.arange(len(q))[None].astype(np.int32)], M["screen"], False, parent=g)
    return g


PHONE = (-1.015, -0.475, -12.0)


BOWL = (-1.232, -0.315)


def laid(on):
    """What is always there, and the two settings of the table: coffee for two on an afternoon, and the dinner kept warm that night."""
    o = lambda x, y, up=0.0005: on(x, y) + up
    # clementines, a few walnuts from home
    k.only("dusk set night street -near -place", lambda: fruit(o))
    for n, x, y, m in (("salt", -1.285, -0.120, "enamel white"), ("pepper", -1.270, -0.075, "mug blue")):
        k.lathe(n, k.curve([(0.0, 0.0), (0.017, 0.0), (0.0185, 0.004), (0.016, 0.040), (0.0125, 0.052), (0.0135, 0.058), (0.0100, 0.068), (0.0, 0.070)], 5), M[m], 48).location = (x, y, o(x, y))
    k.only("night street set", lambda: dinner_kept(o))
    k.only("night street set -near", lambda: mug("mug_hers", (-1.172, -0.115, o(-1.172, -0.115)), 145, "mug blue"))
    k.only("night street set -near", lambda: ware.knife("k_knife", -1.184, 0.034, o(-1.184, 0.034, -0.0009), 180 - 2))
    k.only("night street -place", lambda: waiting(o))
    k.only("set", lambda: other_place(o))
    k.only("dusk", lambda: coffee(o))


def fruit(o):
    bx, by = BOWL
    z = o(bx, by)
    ware.bowl("k_bowl", bx, by, z, 0.088, 0.052, turn=15)
    for i, (x, y, zz, r) in enumerate(((-0.030, -0.018, 0.040, 0.0270), (0.030, -0.020, 0.040, 0.0282), (0.002, 0.034, 0.040, 0.0275), (0.002, -0.004, 0.080, 0.0270))):
        food.orange(f"clementine_{i}", (bx + x, by + y, z + zz), r, tuple(np.random.default_rng(40 + i).uniform(-1, 1, 3)), seed=i + 5)


def other_place(o):
    """The table before the evening: the second place, across from hers, as plain as hers."""
    hx, hy = -1.036, -0.600
    ware.plate("plate_his", hx, hy, o(hx, hy), "plate", turn=-50)
    ware.fork("fork_his", hx - 0.176, hy - 0.006, o(hx - 0.176, hy - 0.006, -0.0003), -3)      # clear of the plate's rim and of the cloth's edge: one fork, not two things
    ware.knife("knife_his", hx + 0.158, hy - 0.008, o(hx + 0.158, hy - 0.008, -0.0002), 2)
    mug("mug_his", (hx + 0.142, hy + 0.148, o(hx + 0.142, hy + 0.148)), -20, "mug his", r=0.043, h=0.086)


def dinner_kept(o):
    """Her place: dinner under a second plate, knife and fork, a clean mug."""
    hx, hy = -1.022, 0.005
    z = o(hx, hy)
    ware.plate("dinner", hx, hy, z, "plate used", turn=20)
    up = ware.plate("cover", hx + 0.003, hy - 0.002, z + 0.0243 + 0.0236, "plate", turn=-35)
    up.rotation_euler = (math.pi + math.radians(0.9), math.radians(0.7), math.radians(35))
    k.empty("cover_mark", (hx, hy - 0.05, z + 0.045))
    ware.fork("k_fork", hx + 0.166, hy + 0.004, o(hx + 0.166, hy + 0.004) + 0.0072, 180 + 2)
    soft.folded_napkin("k_napkin", (hx + 0.168, hy + 0.002, o(hx + 0.168, hy + 0.002, 0.0)), 86, w=0.145, d=0.082)


def waiting(o):
    """Where somebody sat and waited: tea gone cold, and the telephone, face up and dark."""
    mug("mug_cold", (-0.800, -0.120, o(-0.800, -0.120)), -25, "mug his", r=0.043, h=0.086, fill=0.55)
    x, y, t = PHONE
    z = o(x, y, 0.0004)
    phone((x, y, z), t)
    a = math.radians(t)
    at = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z + 0.0084 + 0.0008)
    la.moving("screen", "phone_picture", at=(x, y, z + 0.0092), wide=0.07, low=-0.01, high=0.01, light="phone", strength=0.25, tint=[0.86, 1.0, 1.20], corners=[at(-0.0314, 0.0696), at(0.0314, 0.0696), at(0.0314, -0.0696), at(-0.0314, -0.0696)])
    k.empty("phone_mark", (x, y - 0.02, o(x, y) + 0.008))


def saucer(name, x, y, z):
    k.lathe(name, k.curve([(0.0, 0.0042), (0.022, 0.0040), (0.040, 0.0060), (0.056, 0.0118), (0.0575, 0.0118), (0.0570, 0.0100), (0.042, 0.0036), (0.030, 0.0), (0.027, 0.0), (0.0, 0.0014)], 5), M["enamel white"], 72).location = (x, y, z)


CUPS = ((-1.030, -0.315, 150.0), (-0.835, -0.095, -35.0))          # the two mugs of an afternoon
ASH = (-0.930, -0.200)


def coffee(o):
    """Two friends' coffee: both mugs full and steaming, the saucer that serves as an ashtray between them, a walnut already cracked."""
    for i, ((x, y, t), m, r, h) in enumerate(zip(CUPS, ("mug blue", "mug his"), (0.0405, 0.043), (0.091, 0.086))):
        z = o(x, y)
        mug(f"cup_{i}", (x, y, z), t, m, r=r, h=h)
        k.lathe(f"cup_coffee_{i}", [(0.0, h * 0.800), (r * 0.60, h * 0.800), (r * 0.900, h * 0.802), (r * 0.918, h * 0.812)], M["coffee"], 64).location = (x, y, z)
        la.moving("steam", f"steam_{i}", at=(x, y, z + h * 0.84), wide=0.135, low=0.0, high=0.215, seed=21 + 4 * i, strength=0.055 - 0.010 * i, colour=(0.80, 0.84, 0.95), foot=0.44, speed=0.13)
    k.empty("cups_mark", (CUPS[0][0], CUPS[0][1], o(*CUPS[0][:2]) + 0.08))
    x, y = ASH
    z = o(x, y)
    saucer("ash_saucer", x, y, z)
    a = math.radians(200)                                          # it lies across the rim, its fire over the saucer
    c = k.mesh("cigarette", *k.lathe_geo([(0.0, 0.0), (0.0039, 0.0), (0.0040, 0.0005), (0.0039, 0.0535), (0.0036, 0.0580), (0.0034, 0.0680), (0.0020, 0.0705), (0.0, 0.0708)], 28), M["cigarette"])
    c.location = (x - 0.066 * math.cos(a), y - 0.066 * math.sin(a), z + 0.0172)
    c.rotation_euler = (0, math.pi / 2 + math.radians(7.5), a)
    tip = (x + 0.000 * math.cos(a), y, z + 0.0125)
    smoke(tip[0] - 0.003 * math.cos(a), tip[1], tip[2], 5)
    stub = k.mesh("stub", *k.lathe_geo([(0.0, 0.0), (0.0039, 0.0), (0.0040, 0.0230), (0.0046, 0.0270), (0.0030, 0.0310), (0.0, 0.0318)], 20), M["cigarette"])
    stub.location, stub.rotation_euler = (x + 0.012, y + 0.020, z + 0.0090), (0.25, math.pi / 2, 2.1)
    food.crumbs([(x + 0.006, y - 0.004, z + 0.0046, 0.013, 26)], seed=4, m="wick")
    food.walnuts([(-1.095, -0.170, o(-1.095, -0.17) + 0.0162)], seed=17)
    for i, (px, py) in enumerate(((-1.060, -0.195), (-1.045, -0.160))):
        food.half_shell(f"k_shell_{i}", (px, py, o(px, py) + 0.0148), (1.6 + 0.3 * i, 0.1, 1.1 + 2.0 * i), seed=1 + i, kernel=i == 0)
    k.empty("hands_mark", (x, y, z + 0.02))


# ---------------------------------------------------------------- washing
def sag(x):
    a, b = np.array(LINE[0]), np.array(LINE[1])
    t = (x - a[0]) / (b[0] - a[0])
    p = a + (b - a) * t
    return np.array((x, p[1], p[2] - 0.055 * 4 * t * (1 - t)))


def peg(x, m, tilt=0.0):
    p = sag(x)
    h = k.empty("peg", p, 0, tilt=(0, tilt))
    for s in (-1, 1):
        o = k.block("peg_half", (0.0095, 0.0060, 0.070), (0, s * 0.0052, 0.004), M[m], 0.0016, rot=(s * 0.085, 0, 0), parent=h)
    k.tube("peg_spring", [(-0.0062, -0.006, 0.012), (-0.0062, 0.006, 0.012)], 0.0022, M["chrome"], 8, parent=h)
    return o


def hung(name, x, w, h, m, seed=1, pins=(-0.44, 0.44), over=0.02, step=0.0125, t=0.0011, mass=0.22, bend=0.5, gather=0.94):
    """A flat cloth on the line, held by its pegs at `pins` (fractions of its width from the middle)."""
    V, F, uv, nu, nv = k.sheet(w, h, step)
    s = V[:, 0] / w
    down = h / 2 - V[:, 1]
    q = np.empty_like(V)
    q[:, 0] = x + V[:, 0] * gather
    L = np.array([sag(a) for a in q[:, 0]])
    q[:, 1] = L[:, 1] + 0.016 * np.sin(s * 9.0 + seed) * smooth(down / 0.10) + 0.006 * fractal(s * 3, down * 3, 600 + seed, 2)
    q[:, 2] = L[:, 2] + over - down - 0.012 * np.cos(s * math.pi * (len(pins))) * (down < 0.01)
    top = np.arange((nv - 1) * nu, nv * nu)
    hold = [i for p in pins for i in top[np.argsort(np.abs(s[top] - p))[:2]]]
    P = k.drape("line_" + name, q, F, [], frames=60, pins=hold, rest=V, cloth=dict(mass=mass, tension_stiffness=16.0, compression_stiffness=16.0, shear_stiffness=5.0, bending_stiffness=bend, air_damping=2.5, quality=8))
    ob = k.mesh(name, P, F, M[m], uv=uv)
    k.solid(ob, t, 0.0)
    k.subdiv(ob)
    for i, p in enumerate(pins):
        peg(x + p * w * gather, ("peg wood", "peg blue", "peg wood", "peg red")[(seed + i) % 4], 3.0 * (-1) ** i)
    return ob


def shirt(x, m="jersey", seed=3):
    """A striped top, pegged by its hem, its sleeves hanging."""
    O = [(-0.235, 0.0), (0.235, 0.0), (0.232, 0.420), (0.330, 0.330), (0.415, 0.420), (0.215, 0.628), (0.095, 0.655), (0.055, 0.618), (0.0, 0.604), (-0.055, 0.618), (-0.095, 0.655), (-0.215, 0.628), (-0.415, 0.420), (-0.330, 0.330), (-0.232, 0.420)]
    U, L, F, _, _ = k.sewn(O, {0, 3, 6, 7, 8, 9, 12}, 0.0150, seed)
    flat = np.column_stack([U, 0.0006 * L])
    q = np.empty((len(U), 3))
    q[:, 0] = x + U[:, 0] * 0.95
    S = np.array([sag(a) for a in np.clip(q[:, 0], room.X0, room.X1)])
    lie = smooth(np.minimum(np.abs(U[:, 1]), 0.05) / 0.05)
    q[:, 1] = S[:, 1] + L * (0.004 + 0.010 * lie) + 0.012 * np.sin(U[:, 0] * 14 + seed) * lie
    q[:, 2] = S[:, 2] + 0.018 - U[:, 1]
    hold = [i for p in (-0.165, 0.165) for l in (1.0, -1.0) for i in np.nonzero((L == l) & (U[:, 1] < 1e-4))[0][np.argsort(np.abs(U[(L == l) & (U[:, 1] < 1e-4), 0] - p))[:2]]]
    P = k.drape("line_shirt", q, F, [], frames=70, pins=hold, rest=flat, cloth=dict(mass=0.18, tension_stiffness=14.0, compression_stiffness=14.0, shear_stiffness=4.0, bending_stiffness=0.35, air_damping=2.5, quality=8),
                collide=dict(use_self_collision=True, self_distance_min=0.003))
    ob = k.mesh("line_shirt", P, F, M[m], uv=U)
    k.solid(ob, 0.0012, 0.0)
    k.subdiv(ob)
    for i, p in enumerate((-0.165, 0.165)):
        peg(x + p * 0.95, ("peg red", "peg wood")[i], 2.0)


def sock(x, m, seed, flip=1, L=0.19):
    """One sock pegged by its cuff: a flat knitted tube that turns at the heel."""
    p0 = sag(x)
    path = k.curve([(0, 0, 0.012), (0.001, 0.0, -0.05), (-0.002 * flip, 0.003, -L * 0.62), (0.004 * flip, 0.004, -L * 0.95), (0.030 * flip, 0.006, -L - 0.035), (0.075 * flip, 0.008, -L - 0.075), (0.108 * flip, 0.010, -L - 0.115)], 7)
    n = len(path)
    t = np.linspace(0, 1, n)
    w = np.interp(t, (0, 0.10, 0.45, 0.60, 0.70, 0.92, 1.0), (0.076, 0.072, 0.068, 0.080, 0.072, 0.062, 0.030))
    th = np.interp(t, (0, 0.1, 0.6, 0.92, 1.0), (0.008, 0.007, 0.011, 0.010, 0.006)) * (1 + 0.25 * np.sin(t * 21 + seed))
    S = np.stack([k.rrect(a, b, b * 0.49, 5) for a, b in zip(w, th)])
    path[:, 1] += 0.004 * np.sin(t * 9 + seed)
    o = k.sweep("sock", path, S, M[m], up=(0, 1, 0))
    o.location, o.rotation_euler = p0, (0.03 * math.sin(seed), 0, 0.22 * math.sin(seed * 1.7))
    k.subdiv(o)
    peg(x, ("peg wood", "peg blue", "peg red")[seed % 3], 4.0 * math.sin(seed))


def washing():
    t = np.linspace(room.X0, room.X1, 60)
    k.tube("clothes_line", np.array([sag(x) for x in t]), 0.0021, M["cord white"], 8)
    for p in LINE:
        k.tube("line_hook", k.curve([(p[0], p[1], p[2] + 0.02), (p[0] - 0.02 * np.sign(p[0]), p[1], p[2] + 0.015), (p[0] - 0.03 * np.sign(p[0]), p[1], p[2]), (p[0] - 0.02 * np.sign(p[0]), p[1], p[2] - 0.012)], 5), 0.0026, M["chrome"], 8)
    hung("pillowcase", -1.010, 0.48, 0.46, "pillow", 2, mass=0.24)
    sock(-0.655, "sock a", 1)                                      # ochre (they were red once, and the material is still called so)
    sock(-0.545, "sock a", 2)
    hung("line_towel", -0.235, 0.45, 0.33, "tea towel", 5, pins=(-0.42, 0.0, 0.42))
    sock(0.125, "sock b", 3, -1)
    sock(0.240, "sock b", 4, -1)
    sock(0.385, "sock c", 5)
    sock(0.480, "sock d", 6)                                       # somebody never finds the other two
    shirt(0.965)


# ---------------------------------------------------------------- on the worktop, the sill, the fridge
def clutter():
    z = room.WORK["z"]
    # kettle
    x, y = 0.985, 1.215
    P = k.curve([(0.0, 0.020), (0.066, 0.018), (0.073, 0.024), (0.076, 0.060), (0.071, 0.120), (0.060, 0.175), (0.050, 0.196), (0.046, 0.200), (0.030, 0.208), (0.010, 0.212), (0.010, 0.222), (0.0, 0.224)], 6)
    k.lathe("kettle", [(max(0.0, q[0]), q[1]) for q in P], M["kettle"], 72).location = (x, y, z)
    k.lathe("kettle_base", [(0.0, 0.0), (0.078, 0.0), (0.082, 0.004), (0.080, 0.015), (0.070, 0.018), (0.0, 0.018)], M["black plastic"], 60).location = (x, y, z)
    p = np.array([(0.058, 0.168), (0.082, 0.188), (0.108, 0.178), (0.118, 0.130), (0.110, 0.070), (0.088, 0.045), (0.070, 0.045)])
    a = 0.6
    k.sweep("kettle_handle", k.curve(np.stack([x + p[:, 0] * math.cos(a), y - p[:, 0] * math.sin(a), z + p[:, 1]], 1), 6), k.rrect(0.022, 0.014, 0.006, 4), M["black plastic"], up=(math.sin(a), math.cos(a), 0))
    k.sweep("kettle_spout", k.curve([(x - 0.055 * math.cos(a), y + 0.055 * math.sin(a), z + 0.150), (x - 0.078 * math.cos(a), y + 0.078 * math.sin(a), z + 0.180), (x - 0.088 * math.cos(a), y + 0.088 * math.sin(a), z + 0.192)], 5), k.ring(1.0, 16), M["kettle"], scale=np.linspace(0.026, 0.012, 11))
    # jar of spoons
    x, y = 1.190, 1.300
    k.lathe("jar", k.curve([(0.0, 0.006), (0.044, 0.006), (0.048, 0.030), (0.046, 0.130), (0.050, 0.140), (0.053, 0.138), (0.051, 0.128), (0.053, 0.028), (0.048, 0.0), (0.0, 0.002)], 5), M["mug blue"], 64).location = (x, y, z)
    rng = np.random.default_rng(6)
    for i in range(6):
        b = rng.uniform(0, 6.28)
        tip = np.array((x + 0.075 * math.cos(b), y + 0.055 * math.sin(b), z + rng.uniform(0.26, 0.31)))
        foot = np.array((x - 0.030 * math.cos(b), y - 0.030 * math.sin(b), z + 0.0064))
        k.tube("wooden_spoon", [foot, foot + (tip - foot) * 0.80, tip], [0.0052, 0.0058, 0.0050], M["peg wood"], 10)
        o = k.mesh("spoon_head", *k.ball_geo(1.0, 20, 12), M["peg wood"])
        o.location, o.scale, o.rotation_euler = tip, (0.024, 0.007, 0.034), (0.15, 0.1, b + 1.57)
    # the rack with the washing-up of one dinner
    x, y, top = -0.390, 1.160, z
    z -= 0.0080                                                    # its wires stand on the worktop
    for i in range(9):
        xx = x - 0.160 + 0.040 * i
        k.tube("rack_wire", k.curve([(xx, y - 0.140, z + 0.030), (xx, y - 0.135, z + 0.012), (xx, y, z + 0.010), (xx, y + 0.135, z + 0.012), (xx, y + 0.140, z + 0.030)], 4), 0.0019, M["chrome"], 6)
        if i % 2 == 0:
            k.tube("rack_loop", k.curve([(xx, y - 0.080, z + 0.010), (xx, y - 0.078, z + 0.080), (xx, y - 0.060, z + 0.098), (xx, y - 0.042, z + 0.080), (xx, y - 0.040, z + 0.010)], 5), 0.0017, M["chrome"], 6)
    for zz in (0.030, 0.062):
        q = k.rrect(0.345, 0.290, 0.03, 5)
        k.tube("rack_rim", np.column_stack([q + (x, y), np.full(len(q), z + zz)]), 0.0025, M["chrome"], 8, closed=True)
    for i, (dx, r, m) in enumerate(((-0.095, 0.118, "plate"), (-0.015, 0.118, "plain white"))):
        o = ware.plate(f"rack_plate_{i}", x + dx, y + 0.005, z + 0.012 + r * 0.985, m, r)
        o.rotation_euler = (0, math.radians(82), 0.03 * i)
    g = mug("rack_mug", (x + 0.105, y + 0.055, z + 0.1045), 30, "mug cream")
    g.rotation_euler = (math.pi, 0, 0.5)
    o = ware.tumbler("rack_glass", x + 0.110, y - 0.055, z + 0.1121)
    o.rotation_euler = (math.pi, 0, 0)
    z = top
    # washing-up liquid, sponge
    x, y = 0.475, 1.375
    k.lathe("soap_bottle", k.curve([(0.0, 0.0), (0.027, 0.0), (0.030, 0.006), (0.030, 0.110), (0.022, 0.150), (0.012, 0.165), (0.012, 0.172), (0.0, 0.172)], 5), M["soap"], 48).location = (x, y, z)
    k.lathe("soap_cap", [(0.0, 0.172), (0.0135, 0.172), (0.0135, 0.188), (0.006, 0.194), (0.005, 0.206), (0.0, 0.206)], M["magnet white"], 24).location = (x, y, z)
    k.block("sponge", (0.095, 0.060, 0.026), (0.560, 1.300, z + 0.0173), M["sponge"], 0.006, rot=(0, 0, 0.35))
    k.block("scourer", (0.095, 0.060, 0.007), (0.560, 1.300, z + 0.0338), M["scourer"], 0.002, rot=(0, 0, 0.35))
    # on the sill: a pot of basil
    x, y, zs = -0.250, 1.493, room.WIN["z0"]
    k.lathe("herb_pot", k.curve([(0.0, 0.0), (0.034, 0.0), (0.045, 0.070), (0.049, 0.072), (0.049, 0.084), (0.044, 0.084), (0.042, 0.072), (0.0, 0.070)], 4), M["pot"], 44).location = (x, y, zs + 0.0049)
    parts = []
    for i in range(95):
        a, r = rng.uniform(0, 6.28), 0.065 * math.sqrt(rng.random())
        c = np.array((x + r * math.cos(a), y + 0.7 * r * math.sin(a), zs + 0.10 + rng.uniform(0.0, 0.085) * (1 - 6 * r)))
        d = np.array((math.cos(a), math.sin(a), rng.uniform(-0.2, 0.5)))
        d /= np.linalg.norm(d)
        s = np.cross(d, (0, 0, 1))
        s /= np.linalg.norm(s)
        u = np.cross(s, d)
        L = rng.uniform(0.018, 0.032)
        tt = np.linspace(0, 1, 7)[:, None]
        wd = 0.36 * L * np.sin(np.pi * (0.06 + 0.88 * tt)) ** 0.8
        mid = c + d * L * tt - u * L * 0.35 * tt ** 2
        parts.append((np.stack([mid - s * wd + u * wd * 0.35, mid, mid + s * wd + u * wd * 0.35], 1).reshape(-1, 3), [k.grid_faces(3, 7)]))
    k.mesh("herb_leaves", *k.join(parts), M["herb"])
    # cut-paper flakes stuck on the glass
    yg = room.Y1 + room.WIN["deep"] - 0.0385
    for i, (x, zc, s) in enumerate(((-0.215, 1.820, 0.155), (-0.020, 1.935, 0.110), (0.120, 1.845, 0.085), (-0.285, 1.665, 0.080))):
        o = k.mesh("paper_flake", [(-s / 2, 0, -s / 2), (s / 2, 0, -s / 2), (s / 2, 0, s / 2), (-s / 2, 0, s / 2)], np.array([[0, 1, 2, 3]]), M["flake"], False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        o.location, o.rotation_euler = (x, yg, zc), (0, 0.4 * i + 0.2, 0)
    k.only("night dusk set street -near", oven_towel)


def oven_towel():
    # tea towel over the oven's bar
    V, F, uv, nu, nv = k.sheet(0.34, 0.62, 0.0125)
    xb = room.X1 - 0.600 - 0.046
    s = V[:, 1] + 0.05
    q = np.stack([xb - np.sign(s) * (0.010 + 0.10 * np.abs(s)) * 0.8, 0.190 + V[:, 0] * 0.9, 0.672 - np.abs(s) * 0.97 + 0.004 * np.sin(V[:, 0] * 50)], 1)
    bar = k.sweep_geo([(xb, -0.2, 0.660), (xb, 0.2, 0.660), (xb, 0.6, 0.660)], k.ring(0.0078, 10))
    front = k.block_geo((0.03, 0.62, 0.55), (xb + 0.046 + 0.001, 0.20, 0.45))
    P = k.drape("oven_towel", q, F, [(bar[0], bar[1], 0.002, 40.0), (front[0], front[1], 0.002, 10.0)], frames=60, cloth=dict(mass=0.25, bending_stiffness=0.4, quality=9), collide=dict(use_self_collision=True, self_distance_min=0.002))
    o = k.mesh("oven_towel", P, F, M["oven towel"], uv=uv)
    k.solid(o, 0.0014, 0.0)
    k.subdiv(o)


def magnets(yf):
    """On the fridge: shapes only. A heart, a flower, a ladybird, a lemon, a little house, a saucer of folk pottery, and one picture of hills
    under snow."""
    def plate_of(name, P, x, z, m, t=0.005, turn=0.0):
        n = len(P)
        V = np.concatenate([np.column_stack([P[:, 0] * s, np.full(n, y), P[:, 1] * s]) for s, y in ((1.0, 0.0), (1.0, -t * 0.6), (0.86, -t))])
        o = k.mesh(name, V, [k.grid_faces(n, 3, wrap=True), (np.arange(n) + 2 * n)[::-1][None].astype(np.int32)], M[m])
        o.location, o.rotation_euler = (x, yf - 0.0004, z), (0, turn, 0)
        return o
    a = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    heart = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)], 1)[::-1] * 0.00115
    flower = np.stack([np.cos(a), np.sin(a)], 1) * (0.016 * (1 + 0.34 * np.cos(5 * a)))[:, None]
    oval = lambda r, s: np.stack([r * np.cos(a), r * s * np.sin(a)], 1)
    house = np.array([(-0.016, -0.015), (0.016, -0.015), (0.016, 0.006), (0.020, 0.006), (0.0, 0.024), (-0.020, 0.006), (-0.016, 0.006)])
    w, h = 0.148, 0.105
    o = k.mesh("postcard", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, -0.004, h / 2), (-w / 2, 0, h / 2)], np.array([[0, 1, 2, 3]]), M["hills"], False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    o.location, o.rotation_euler = (-1.130, yf - 0.0016, 1.290), (0, 0.035, 0)
    plate_of("m_heart", heart, -1.130, 1.338, "magnet rose", turn=0.1)
    plate_of("m_flower", flower, -0.965, 1.300, "magnet yellow")
    plate_of("m_flower_eye", oval(0.006, 1.0), -0.965, 1.300, "magnet white", 0.0075)
    plate_of("m_lemon", oval(0.017, 0.72), -0.925, 1.190, "magnet yellow", turn=0.5)
    plate_of("m_house", house, -1.240, 1.155, "magnet blue")
    plate_of("m_house_roof", house[2:] * (1.0, 1.0), -1.240, 1.155, "magnet white", 0.0068)
    plate_of("m_bird", oval(0.0125, 0.85), -1.020, 1.120, "magnet green", turn=0.2)
    plate_of("m_bird_head", oval(0.006, 0.8) + (0.0, 0.0115), -1.020, 1.120, "magnet moss", 0.004, turn=0.2)
    for dx, dz in ((-0.005, 0.003), (0.005, 0.003), (-0.004, -0.005), (0.004, -0.005)):
        plate_of("m_dot", oval(0.0022, 1.0), -1.020 + dx, 1.120 + dz, "magnet moss", 0.0062)
    o = k.lathe("m_saucer", k.curve([(0.0, 0.003), (0.012, 0.0032), (0.020, 0.0062), (0.0225, 0.0072), (0.0215, 0.0040), (0.012, 0.0), (0.0, 0.0)], 4), M["magnet ochre"], 48)
    o.location, o.rotation_euler = (-1.265, yf - 0.0004, 1.345), (math.pi / 2, 0, 0)
    # on top: a basket, a folded blanket of things nobody has a place for
    z = 1.520
    P = k.curve([(0.0, 0.006), (0.110, 0.004), (0.128, 0.050), (0.138, 0.120), (0.143, 0.122), (0.134, 0.050), (0.116, 0.0), (0.0, 0.0)], 5)
    k.lathe("fridge_basket", [(max(0.0, q[0]), q[1]) for q in P], M["basket"], 90, jitter=lambda a_, zz: 1 + 0.012 * np.sin(36 * a_ + 260 * zz)).location = (-1.110, 1.190, z)


CLOCK = (room.X0 + 0.004, 0.560, 1.800, 0.158)                     # on the lamp's wall, past her chair; as large as the one in the hospital


def clock_glass():
    """The clock's glass, seen through from everywhere: a twentieth of the room in it from the front, a tenth from the side. (As real glass its single skin was
    the inside of a block for whoever stood aside, and that is a full mirror: nobody saw a clock.)"""
    m = bpy.data.materials.new("clock pane")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, g, mx, lw = (k.node(nt, q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    t.inputs[0].default_value = (0.975, 0.975, 0.965, 1)
    g.inputs["Roughness"].default_value = 0.05
    k.put(nt, k.ramp(nt, lw.outputs["Facing"], 0.30, 0.95, 0.045, 0.13), mx.inputs[0])
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(g.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def clock():
    """A kitchen clock: pressed steel rim in old red, a cream face. set_clock(10.15) puts it at a quarter past ten."""
    x, y, z, r = CLOCK
    h = k.empty("k_clock", (x, y, z))
    h.rotation_euler = (math.pi / 2, 0, math.pi / 2)               # its own z looks into the room, its y is up
    P = k.curve([(0.0, 0.0), (r - 0.012, 0.0), (r - 0.003, 0.004), (r, 0.014), (r - 0.001, 0.028), (r - 0.007, 0.0385), (r - 0.014, 0.0400), (r - 0.0185, 0.0365), (r - 0.0200, 0.0280), (r - 0.0200, 0.0160)], 5)
    k.lathe("k_clock_rim", [(max(0.0, q[0]), q[1]) for q in P], M["clock rim"], 128, parent=h)
    R = r - 0.0195
    a = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    rr_ = np.linspace(0, 1, 9)[:, None]
    V = np.stack([R * rr_ * np.cos(a), R * rr_ * np.sin(a), 0.0172 - 0.0012 * np.broadcast_to(rr_, (9, 120)) ** 3], -1).reshape(-1, 3)
    k.mesh("k_clock_dial", V, k.grid_faces(120, 9, wrap=True), M["dial"], uv=np.stack([0.5 + 0.5 * (rr_ * np.cos(a)), 0.5 + 0.5 * (rr_ * np.sin(a))], -1).reshape(-1, 2), parent=h)
    V, F = k.lathe_geo([(0.0, 0.0440), (R * 0.4, 0.0434), (R * 0.8, 0.0405), (R + 0.001, 0.0362)], 96)
    g = k.mesh("k_clock_pane", V, F, M["clock pane"], parent=h)
    g.visible_shadow = False

    def hand(name, pts, zz, m="clock hand"):
        q = np.array(pts, float)
        n = len(q)
        V = np.concatenate([np.column_stack([q, np.full(n, zz)]), np.column_stack([q, np.full(n, zz + 0.0009)])])
        return k.mesh(name, V, [k.grid_faces(n, 2, wrap=True), (np.arange(n) + n)[None].astype(np.int32), np.arange(n)[::-1][None].astype(np.int32)], M[m], False, parent=h)
    spade = [(-0.0032, -0.020), (0.0032, -0.020), (0.0026, 0.046), (0.0088, 0.056), (0.0070, 0.066), (0.0, 0.084), (-0.0070, 0.066), (-0.0088, 0.056), (-0.0026, 0.046)]
    hand("k_hour", spade, 0.0232)
    hand("k_minute", [(-0.0028, -0.028), (0.0028, -0.028), (0.0024, 0.070), (0.0046, 0.084), (0.0, 0.1180), (-0.0046, 0.084), (-0.0024, 0.070)], 0.0268)
    hand("k_second", [(-0.0020, -0.034), (0.0020, -0.034), (0.0007, -0.008), (0.0004, 0.114), (-0.0004, 0.114), (-0.0007, -0.008)], 0.0302, "clock rim")
    k.lathe("k_clock_boss", [(0.0, 0.0330), (0.0046, 0.0326), (0.0056, 0.0312), (0.0056, 0.0228), (0.0, 0.0228)], M["clock hand"], 32, parent=h)
    k.empty("clock_mark", (x + 0.020, y, z))
    set_clock(10.15)


def set_clock(when, second=47):
    hh, mm = int(when), round((when - int(when)) * 100)
    for n, d in (("k_hour", 30 * (hh % 12) + 0.5 * (mm + second / 60)), ("k_minute", 6 * (mm + second / 60)), ("k_second", 6 * second + 0.4)):
        o = bpy.data.objects.get(n)
        if o is not None:
            o.rotation_euler[2] = -math.radians(d)


# ---------------------------------------------------------------- light
def pendant(watts=17.0):
    """The one lamp: a linen shade low over the table on its flex."""
    x, y = room.TABLE["at"][0] + 0.03, room.TABLE["at"][1]
    zb = 1.455
    n = 100
    V, F = k.lathe_geo([(0.178, 0.0), (0.160, 0.060), (0.136, 0.130), (0.108, 0.200)], n, jitter=lambda a, h: 1 + 0.006 * np.sin(34 * a))
    o = k.mesh("pendant_shade", V, F, M["shade"])
    o.location = (x, y, zb)
    o.rotation_euler = (math.radians(1.2), math.radians(-0.8), 0)
    k.solid(o, 0.0012, 0.0)
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for r, h in ((0.1785, 0.0), (0.1085, 0.200)):
        k.tube("pendant_rim", np.stack([x + r * np.cos(a), y + r * np.sin(a), np.full(72, zb + h)], 1), 0.0028, M["cord white"], 8, closed=True)
    for i in range(3):
        b = i * 2.094
        k.tube("pendant_wire", [(x + 0.016 * math.cos(b), y + 0.016 * math.sin(b), zb + 0.165), (x + 0.108 * math.cos(b), y + 0.108 * math.sin(b), zb + 0.198)], 0.0016, M["chrome"], 6)
    k.lathe("pendant_holder", [(0.0, 0.148), (0.017, 0.148), (0.019, 0.165), (0.016, 0.205), (0.007, 0.214), (0.0, 0.214)], M["cord white"], 32).location = (x, y, zb)
    k.tube("pendant_flex", k.curve([(x, y, zb + 0.212), (x + 0.004, y, zb + 0.45), (x + 0.001, y, room.TOP)], 8), 0.0032, M["cord white"], 8)
    k.lathe("pendant_rose", [(0.0, room.TOP - 0.022), (0.030, room.TOP - 0.020), (0.046, room.TOP - 0.004), (0.046, room.TOP + 0.01)], M["cord white"], 40).location = (x, y, 0)
    b = k.mesh("pendant_bulb", *k.ball_geo(0.029, 28, 18), M["pendant bulb"])
    b.location = (x, y, zb + 0.112)
    b.visible_shadow = b.visible_diffuse = False
    for n, s in (("pendant_light", -1), ("pendant_light2", 1)):    # the same lamp at two places a finger apart: it hangs, and the desk can let it swing between them
        o = k.light(n, "POINT", (x + 0.0062 * s, y + 0.0035 * s, zb + 0.108), GOLD, watts / 2, shadow_soft_size=0.030)
    return o


CARDIGAN = [(-0.262, 0.0), (0.262, 0.0), (0.258, 0.400), (0.452, 0.1425), (0.548, 0.1975), (0.232, 0.612), (0.085, 0.648), (0.050, 0.622), (0.0, 0.612), (-0.050, 0.622), (-0.085, 0.648), (-0.232, 0.612), (-0.548, 0.1975), (-0.452, 0.1425), (-0.258, 0.400)]


def over_the_wood(P, F, L, high):
    """The solver let the chair's back come through the wool in places. Push it out again, before and behind, and let its neighbours follow."""
    P = np.array(P, float)
    x, y, z = P.T
    back = np.interp(z, (0.40, 0.66, 0.88, high - 0.016, high - 0.006), (-0.195, -0.222, -0.276, -0.314, -0.310)) - 0.026 * (1 - np.clip(x / 0.196, -1, 1) ** 2) * smooth((z - 0.45) / 0.1)
    on = smooth((0.235 - np.abs(x)) / 0.030) * smooth((z - 0.47) / 0.02) * smooth((high - 0.004 - z) / 0.012)
    front = L > 0.5
    need = np.where(front, back + 0.034 + 0.0075 - y, y - (back - 0.0075)) * on
    need = np.where(np.abs(L) < 0.5, 0.0, np.maximum(need, 0.0))
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]), 1), axis=0)
    n = np.bincount(E.ravel(), minlength=len(P)).clip(1)
    d = need.copy()
    for _ in range(14):
        m = (np.bincount(E[:, 0], d[E[:, 1]], len(P)) + np.bincount(E[:, 1], d[E[:, 0]], len(P))) / n
        d = np.maximum(need, 0.90 * m)
    P[:, 1] += np.where(front, d, np.where(L < -0.5, -d, 0.0))
    return P


def cardigan(at, turn, high=0.93, seat_h=0.455):
    """Her cardigan, put over the back of her chair as over somebody's shoulders: the chair's back inside it, the front with its band and
    buttons toward the seat, the sleeves hanging. Sewn from two knitted pieces and let fall."""
    U, L, F, _, _ = k.sewn(CARDIGAN, {0, 3, 6, 7, 8, 9, 12}, 0.0160, 9)
    F = F[:, ::-1]
    x, y = U.T
    E = np.asarray(CARDIGAN, float)
    d = np.full(len(U), 9.0)
    for i, (a, b) in enumerate(zip(E, np.roll(E, -1, 0))):
        if i in (0, 3, 6, 7, 8, 9, 12):
            continue
        s = np.clip(((U - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.linalg.norm(U - a - s[:, None] * (b - a), axis=1))
    full = np.sqrt(np.clip(d / 0.060, 0, 1))
    body = smooth((0.262 - np.abs(x)) / 0.03)
    lie = lambda q: -0.297 - 0.026 * (1 - np.clip(q / 0.196, -1, 1) ** 2)                # the top rail, from above
    z = high + 0.034 - (0.648 - y)
    slab = np.interp(z, (0.40, 0.66, 0.88, 0.93), (-0.178, -0.205, -0.262, -0.297)) - 0.026 * (1 - np.clip(x / 0.196, -1, 1) ** 2)
    half = (0.020 + 0.040 * body) * full + 0.014 * body
    Y = np.where(z > 0.90, lie(x), slab) + np.where(L > 0, half, np.where(L < 0, -half, 0.0))
    Y = Y + 0.010 * np.sin(x * 26 + 1.0) * full * smooth((0.55 - y) / 0.2) * np.where(L > 0, 1.0, 0.4)
    c = np.stack([x * 0.97, Y, z], 1)
    bV, bF = ware.chair_back_geo((0, 0), 0, high, seat_h)
    seam = np.nonzero((np.abs(L) < 0.5) & (y > 0.612) & (np.abs(x) > 0.090) & (np.abs(x) < 0.190))[0]
    to = np.stack([x[seam] * 0.985, lie(x[seam]), np.full(len(seam), high + 0.0015) + 0.014 * np.exp(-((np.abs(x[seam]) - 0.182) / 0.020) ** 2)], 1)
    P = k.drape("cardigan", c, F, [(bV, bF, 0.003, 9.0)], frames=95, pins=seam, pin_to=to,
                cloth=dict(mass=0.48, tension_stiffness=14.0, compression_stiffness=14.0, shear_stiffness=5.0, bending_stiffness=1.3, air_damping=2.5, quality=9),
                collide=dict(distance_min=0.003, use_self_collision=True, self_distance_min=0.005, collision_quality=4))
    P = over_the_wood(P, F, L, high)
    W = k.place(P, (*at, 0), (0, 0, math.radians(turn)))
    vee = (L[F] > 0.5).all(1) & (y[F].mean(1) > 0.512) & (np.abs(x[F].mean(1)) < 0.006 + 0.074 * (y[F].mean(1) - 0.512) / 0.118)
    ob = k.mesh("cardigan", W, F[~vee], M["oat knit"], uv=np.stack([x + 1.3 * (L < 0), y], 1))
    k.solid(ob, 0.0034, 0.0)
    k.subdiv(ob)
    h = Hung(U, L, F, W)
    ln = np.linspace
    X, Y_ = ruled([(-0.018, 0.004), (-0.018, 0.512)], [(0.018, 0.004), (0.018, 0.512)], 7, 54)
    h.patch("cardigan_band", X, Y_, 0.0042, "oat rib", 0.0036)
    for s_ in (-1, 1):
        X, Y_ = ruled([(s_ * 0.002, 0.502), (s_ * 0.040, 0.572), (s_ * 0.076, 0.640)], [(s_ * 0.034, 0.486), (s_ * 0.076, 0.560), (s_ * 0.112, 0.630)], 7, 24)
        h.patch("cardigan_neck", X, Y_, 0.0050 + 0.0030 * np.sin(ln(0, 1, 7)[None] * math.pi), "oat rib", 0.0038)
        a, b = np.array((s_ * 0.452, 0.1425)), np.array((s_ * 0.548, 0.1975))
        ax = np.array((s_ * 0.5, -0.866))
        t, q = np.meshgrid(ln(0.03, 0.97, 11), ln(0.002, 0.058, 7))
        G = a + (b - a) * t[..., None] - ax * q[..., None]
        h.patch("cardigan_cuff", G[..., 0], G[..., 1], 0.0034, "oat rib", 0.0034)
        X, Y_ = np.meshgrid(ln(s_ * 0.085, s_ * 0.195, 12), ln(0.085, 0.205, 13))
        h.patch("cardigan_pocket", X, Y_, 0.0034 + 0.003 * smooth((Y_ - 0.18) / 0.02), "oat knit", 0.0034)
    X, Y_ = np.meshgrid(ln(-0.250, 0.250, 40), ln(0.002, 0.056, 6))
    h.patch("cardigan_hem", X, Y_, 0.0026, "oat rib", 0.0034)
    V, Fb = k.lathe_geo([(0.0, 0.0), (0.0096, 0.0), (0.0104, 0.0012), (0.0100, 0.0026), (0.0078, 0.0022), (0.0, 0.0018)], 24)
    for i, yy in enumerate(ln(0.045, 0.478, 6)):
        p, n = h.at(np.array([0.0]), np.array([yy]))
        o = k.mesh("cardigan_button", V, Fb, M["horn"])
        o.location = tuple(p[0] + n[0] * 0.0088)
        o.rotation_euler = k.Vector(n[0]).to_track_quat("Z", "Y").to_euler()


def chairs():
    """Hers stands straight, the long oat cardigan she left on it; the other is pushed back and turned from the table, where somebody got up.
    In the state `reach` it stands at the table and she sits on it."""
    t = room.TABLE["at"]
    ware.chair("k_chair_hers", (t[0] + 0.005, t[1] + 0.620), 180, "table leg", "table top", slats=4, high=0.93)
    cardigan((t[0] + 0.005, t[1] + 0.620), 180)
    la.moving("thread", "cardigan_thread", at=(-0.752, 0.4625, 0.4085), wide=0.03, low=-0.05, high=0.0, seed=2)      # a loose end at the cuff
    k.only("sat", lambda: ware.chair("k_chair_sat", (-0.426, -0.124), -15, "table leg", "table top", slats=4, high=0.93))
    k.only("night dusk street -reach -sat", lambda: ware.chair("k_chair_other", (t[0] + 0.235, t[1] - 0.730), -28, "table leg", "table top", slats=4, high=0.93))
    k.only("reach set", lambda: ware.chair("k_chair_hers_now", (-1.030, -0.985), 0, "table leg", "table top", slats=4, high=0.93))
