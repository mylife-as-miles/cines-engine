"""Wear, marks and age: what years of hands, shoes, cloths and weather do to each material (points 2, 3 and 5 of the author's list).

Worn(mat) stands between an existing material and its shader, without touching the owner's file: the shader is copied, the camera sees
the worn copy, bounced light still meets the old one. So the light of the place cannot change, and only what is seen costs time.

    for T in worn("gloss"): T.knocked(...); T.dusty(...)        # from the shape: convex edges (AO node looking inward), corners (looking outward)
    W = Marks(); W.put("scuff", at, size, out=(0, -1, 0), on=("gloss",)); W.lay()     # boxes that project a drawn mark on what is inside them

A mark has colour, gloss, relief and metal together, a soft edge and a facing test. rides="<empty>" ties it to a thing that moves.
The drawings are in surface_art.py, the two streets' ground in surface_ground.py, the other places in surface_rooms.py.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "stages"), os.path.join(HERE, "..")):
    if p not in sys.path:
        sys.path.insert(0, p)
from drive_night_nodes import Mat, S, lin  # noqa: E402
from detail import surface_art  # noqa: E402

GREASE, DUST, RUBBER, FILLER = (0.085, 0.074, 0.055), (0.20, 0.19, 0.17), (0.022, 0.023, 0.025), (0.60, 0.59, 0.55)


def fits(name, names):
    """A material's name, or its first word(s); "=name" means this one only (and its numbered copies)."""
    return any(name == n.lstrip("=") or name.startswith(n[1:] + "." if n[0] == "=" else (n + " ", n + ".")) for n in ((names,) if isinstance(names, str) else names))


def called(names):
    return [m for m in bpy.data.materials if m.use_nodes and m.users and fits(m.name, names)]


class Worn(Mat):
    """An existing material with a second skin for the camera. Everything of drive_night_nodes.Mat works on it."""
    def __init__(self, m):
        self.m, self.nt, self._c, self.h = m, m.node_tree, {}, None
        self.out = next(n for n in self.nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        old = max((n for n in self.nt.nodes if n.type == "BSDF_PRINCIPLED"), key=lambda n: bool(n.outputs[0].is_linked))
        new = self.nt.nodes.new("ShaderNodeBsdfPrincipled"); new.distribution, new.subsurface_method = old.distribution, old.subsurface_method
        for a, b in zip(old.inputs, new.inputs):
            if a.is_linked: self.nt.links.new(a.links[0].from_socket, b)
            elif hasattr(a, "default_value"): b.default_value = a.default_value
        ways = [l.to_socket for l in old.outputs[0].links]; mx = self.nt.nodes.new("ShaderNodeMixShader")
        self.nt.links.new(self.nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], mx.inputs[0])
        self.nt.links.new(old.outputs[0], mx.inputs[1]); self.nt.links.new(new.outputs[0], mx.inputs[2])
        for w in ways: self.nt.links.new(mx.outputs[0], w)
        self.b = new

    def now(self, key):
        """What feeds this input at the moment: a socket, or its number."""
        i = self.b.inputs[self.NAMES[key]]
        return S(self, i.links[0].from_socket) if i.is_linked else (tuple(i.default_value)[:3] if hasattr(i.default_value, "__len__") else i.default_value)

    def lay(self, k, color=None, tint=None, rough=None, gloss=None, metal=None, spec=None, coat=None, sheen=None, height=None, depth=0.0005):
        """Lay something over the surface where k is 1. rough: becomes this; gloss: is added to the roughness; height: 0..1 or signed, times depth in metres."""
        if tint is not None: self.set(color=self.mix(k, self.now("color"), tint, blend="MULTIPLY"))
        if color is not None: self.set(color=self.mix(k, self.now("color"), color))
        for key, v in (("rough", rough), ("metal", metal), ("spec", spec), ("coat", coat), ("sheen", sheen)):
            if v is not None: self.put(self.b.inputs[self.NAMES[key]], self.fmix(k, self.now(key), v))
        if gloss is not None: self.set(rough=self.math("ADD", self.now("rough"), gloss).max(0.04).min(1.0))
        if height is not None: self.h = height * depth if self.h is None else self.h + height * depth
        return self

    def done(self):
        """One relief for everything laid on: a bump costs three looks at whatever feeds it."""
        if self.h is not None:
            i = self.b.inputs["Normal"]; self.bump(self.h, 1.0, normal=S(self, i.links[0].from_socket) if i.is_linked else None); self.h = None
        return self

    # ---- where
    def at(self, rides=None):
        """Position in the world, or in a moving thing's own space."""
        if not rides: return self.pos()
        def make():
            n = self.n("ShaderNodeTexCoord"); n.object = bpy.data.objects[rides]; return S(self, n.outputs["Object"])
        return self.once(("at", rides), make)

    def face(self, rides=None):
        """The true normal, in the world or turned with the thing that moves."""
        def make():
            t = S(self, self.geo().outputs["True Normal"])
            if rides:
                v = self.n("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT"); self.put(v.inputs[0], t); t = S(self, v.outputs[0])
            return t
        return self.once(("face", rides), make)

    def ball(self, c, r, rides=None):
        """1 in the middle of an egg-shaped place, 0 at its rim. c: world place at rest; r: half sizes."""
        if rides: c = np.array(c, float) - np.array(bpy.data.objects[rides].matrix_world.translation)
        n = self.n("ShaderNodeMapping", vector_type="TEXTURE"); self.put(n.inputs["Vector"], self.at(rides)); n.inputs["Location"].default_value = tuple(c); n.inputs["Scale"].default_value = (r,) * 3 if np.isscalar(r) else tuple(r)
        return self.vec("LENGTH", S(self, n.outputs[0])).ramp(0.25, 1.0, 1.0, 0.0)

    def edge(self, r=0.005, samples=4):
        """1 on a convex edge, 0 from r metres on: rays sent into the thing soon come out of its other side."""
        return self.once(("edge", r), lambda: self._ao(r, True, samples).ramp(0.08, 0.46))

    def nook(self, r=0.02, samples=4):
        """1 in corners and under rims, 0 in the open."""
        return self.once(("nook", r), lambda: self._ao(r, False, samples).ramp(0.12, 0.62))

    def _ao(self, r, inside, samples):
        n = self.n("ShaderNodeAmbientOcclusion", samples=samples, inside=inside, only_local=inside); n.inputs["Distance"].default_value = r
        return S(self, n.outputs["AO"]).inv()

    def broken(self, big=5.0, small=70.0):
        """Two noises, a large and a small one, about 0..1: what breaks up every edge."""
        return self.once(("broken", big, small), lambda: self.noise(self.pos(), big, 3, 0.6) * 0.5 + self.noise(self.pos(), small, 4, 0.66) * 0.5)

    # ---- how materials grow old
    def knocked(self, r=0.005, much=0.5, under=(0.44, 0.42, 0.36), wood=(0.30, 0.20, 0.115), where=None):
        """Paint on wood: gone along the edges that get knocked, the older coat first, then the wood. much 0..1."""
        n = self.broken(); k = self.edge(r) * 0.62 + n * 0.75
        if where is not None: k = k + (where - 1.0) * 0.22
        a = 1.02 - 0.34 * much; off = k.ramp(a, a + 0.05); core = k.ramp(a + 0.07, a + 0.12)
        return self.lay(off, color=self.mix(core, under, self.times(wood, self.noise(self.pos(), 240, 2).ramp(0.2, 0.8, 0.7, 1.25))), rough=0.68, coat=0.0)

    def rubbed(self, k, color=GREASE, much=0.5, rough=0.30):
        """Hands: darker and smoother."""
        return self.lay((k * self.broken(9.0, 48.0).ramp(0.28, 0.66)) * much, color=color, rough=rough)

    def dusty(self, r=0.02, much=0.6, color=DUST, grime=(0.055, 0.048, 0.037)):
        """What a cloth does not reach: grime in the corners, dust on what looks up, close to them."""
        k = self.nook(r) * self.broken(4.0, 60.0).ramp(0.22, 0.62); up = self.up().ramp(0.7, 0.95)
        return self.lay(k * much, color=self.mix(up, grime, color), rough=0.88)

    def low(self, z0, top, much=0.5, color=(0.15, 0.135, 0.11)):
        """Walls and doors get greyer toward the floor: shoes, mops, the vacuum cleaner."""
        z = self.xyz()[2]; k = ((z - z0) / top + (self.broken(3.0, 26.0) - 0.5) * 0.9).ramp(0.05, 1.0, 1.0, 0.0)
        return self.lay(k * much, color=color, gloss=k * 0.12 * much)

    def yellow(self, much=0.4, tint=(1.0, 0.93, 0.72)):
        """Old plastic and old gloss: yellower, and dull."""
        k = self.noise(self.pos(), 2.3, 3, 0.6).ramp(0.2, 0.8, 0.5, 1.0) * much
        return self.lay(k, tint=tint, gloss=k * 0.18)

    def scratched(self, much=0.4, scale=900.0, r=0.003):
        """Metal: hair scratches in two directions, brighter along the edges where it is handled."""
        P = self.pos(); a = self.noise(self.warp(self.stretch(P, (1.0, 1.0, 0.03)), 0.004, 30), scale, 1, 0.5).ramp(0.66, 0.72); b = self.noise(self.warp(self.stretch(P, (0.04, 0.04, 1.0)), 0.004, 24), scale * 0.8, 1, 0.5).ramp(0.67, 0.73)
        k = a.max(b) * self.noise(P, 30, 2).ramp(0.35, 0.65) * much; e = self.edge(r) * much
        return self.lay(k.max(e), tint=(1.35, 1.34, 1.30), gloss=k * 0.16 - e * 0.10)


def worn(*names):
    return [Worn(m) for m in called([n for q in names for n in ((q,) if isinstance(q, str) else q)])]


class Marks:
    """Collects marks and lays each on the materials named, once."""
    def __init__(self): self.all, self.pics = [], {}

    def put(self, art, at, size, out=(0, -1, 0), on=(), color=RUBBER, light=None, much=1.0, turn=0.0, deep=0.0004, metal=None, seed=1, rides=None, thick=0.012, shine=1.0):
        """at: middle of the mark on the surface, metres in the world at rest; size: width, height; out: the way the surface faces; turn: degrees, to the left.
        color: of the mark; light: of its pale parts (tone +); thick: how far in front of and behind the surface it reaches."""
        n = Vector(out).normalized(); up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0)); u = up.cross(n).normalized(); v = n.cross(u); a = math.radians(turn)
        self.all.append(dict(art=art, at=Vector(at), size=size, n=n, u=u * math.cos(a) + v * math.sin(a), v=v * math.cos(a) - u * math.sin(a), on=(on,) if isinstance(on, str) else on,
                             color=color, light=light, much=much, deep=deep, metal=metal, seed=seed, rides=rides, thick=thick, shine=shine))
        return self

    def _pic(self, m):
        key = (m["art"], *m["size"], m["seed"])
        if key not in self.pics:
            q = surface_art.ARTS[m["art"]](*m["size"], m["seed"]); im = bpy.data.images.new("mark " + " ".join(map(str, key)), q.shape[1], q.shape[0], alpha=True, float_buffer=True, is_data=True)
            im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(q.ravel()); im.update(); self.pics[key] = im
        return self.pics[key]

    def lay(self, skins):
        """skins: the Worn materials of the place. Call it last."""
        for T in skins:
            for m in self.all:
                if not fits(T.m.name, m["on"]): continue
                at = m["at"] - (bpy.data.objects[m["rides"]].matrix_world.translation if m["rides"] else Vector((0, 0, 0))); w, h = m["size"]
                mp = T.n("ShaderNodeMapping", vector_type="TEXTURE"); T.put(mp.inputs["Vector"], T.at(m["rides"])); mp.inputs["Location"].default_value = at - m["u"] * w / 2 - m["v"] * h / 2
                mp.inputs["Rotation"].default_value = Matrix((m["u"], m["v"], m["n"])).transposed().to_euler("XYZ"); mp.inputs["Scale"].default_value = (w, h, m["thick"])
                tx = T.n("ShaderNodeTexImage", image=self._pic(m), interpolation="Linear", extension="CLIP"); T.put(tx.inputs["Vector"], S(T, mp.outputs[0]))
                c, g, r = T.sep(S(T, tx.outputs["Color"]), rgb=True); tone = S(T, tx.outputs["Alpha"]); near = T.sep(S(T, mp.outputs[0]))[2].abs().ramp(0.7, 1.0, 1.0, 0.0)
                near = near * T.vec("DOT_PRODUCT", T.face(m["rides"]), tuple(m["n"])).ramp(0.55, 0.85); k = (c * near * m["much"]).clamp(); col = T.times(m["color"], (tone * 0.35 + 1.0).max(0.15))
                if m["light"] is not None: col = T.mix(tone.ramp(0.35, 1.0), col, m["light"])
                T.lay(k, color=col, gloss=g * near * m["shine"], metal=m["metal"], coat=None if m["rides"] else 0.0, height=r * near, depth=m["deep"])
            T.done()


# ---------------------------------------------------------------- the places
WHITE_OLD, CHIP_PALE = (0.50, 0.49, 0.43), (0.17, 0.175, 0.16)


def shared_hall(cam=None):
    """Lodgers for years: bags, shoes, hands on the same six places; nobody has painted since."""
    W, LONG, UP = 1.87, 5.40, 2.60
    gloss, paper, green, rail, carpet, vinyl, plug, steel = (worn(n) for n in ("gloss", "woodchip", "door green inside", "varnish", "carpet", "floor vinyl", "plastic in #D8D3C4", "metal in"))
    for T in gloss:
        z = T.xyz()[2]; shin = T.math("MODULO", z, UP).ramp(0.45, 1.25, 1.0, 0.25)                         # cases and shoes: the lower half gets it
        y = LONG + 0.077; hand = T.ball((0.99, y, UP + 1.0), (0.12, 0.06, 0.24)).max(T.ball((W + 0.077, 5.11, UP + 1.0), (0.06, 0.12, 0.24)))          # the door edges beside the two handles upstairs
        T.yellow(0.45).dusty(0.018, 0.75).knocked(0.005, 0.60, where=shin.max(hand))
        T.lay(T.ball((1.085, y, UP + 0.96), (0.085, 0.03, 0.13)) * T.broken(22.0, 130.0).ramp(0.53, 0.60) * 0.75, color=(0.34, 0.31, 0.245), rough=0.66)             # keys and nails have been through the paint beside the plate
        T.low(0.0, 0.20, 0.35)
    for T in paper:
        z = T.math("MODULO", T.xyz()[2], UP); T.dusty(0.05, 0.40)
        T.lay((z - 0.97).abs().ramp(0.10, 0.34, 1.0, 0.0) * T.broken(2.6, 34.0).ramp(0.46, 0.66) * 0.30, color=(0.22, 0.20, 0.16), gloss=-0.10)       # shoulders and sleeves in a narrow passage
        T.lay((T.math("MODULO", T.xyz()[2], UP) / 0.42 + (T.broken(4.0, 40.0) - 0.5)).ramp(0.1, 1.0, 1.0, 0.0) * 0.28, color=(0.20, 0.185, 0.155))
    for T in green:
        T.dusty(0.012, 0.8, color=(0.13, 0.135, 0.12)).knocked(0.005, 0.62, under=(0.33, 0.33, 0.28), wood=(0.24, 0.16, 0.09)).lay(T.ball((0.43, -0.016, 1.27), (0.16, 0.05, 0.30), "front_hinge") * T.broken(9, 48).ramp(0.3, 0.7) * 0.55, color=(0.070, 0.078, 0.066), rough=0.24)
    for T in rail:
        T.rubbed(T.up().ramp(0.2, 0.9), color=(0.050, 0.028, 0.014), much=0.55, rough=0.20).lay(T.edge(0.006) * T.broken().ramp(0.45, 0.62) * 0.7, color=(0.33, 0.215, 0.115), rough=0.5)
    for T in carpet: T.lay(T.nook(0.075) * T.broken(6.0, 90.0).ramp(0.34, 0.60) * 0.72, color=(0.155, 0.15, 0.135))
    for T in vinyl: T.lay(T.nook(0.06) * T.broken(6.0, 90.0).ramp(0.30, 0.62) * 0.8, color=(0.085, 0.078, 0.065), rough=0.8)
    for T in plug: T.yellow(0.9).dusty(0.006, 0.8)
    for T in steel: T.scratched(0.45)
    M = Marks(); door, side, wall, low = ("gloss #D3CDBA",), ("gloss #D3CDBA",), ("woodchip",), ("gloss #D3CDBA", "gloss #D8D3C2")
    # upstairs: the shut door, and the one beside it
    y = LONG + 0.077
    M.put("grime", (1.085, y, UP + 0.99), (0.26, 0.34), (0, -1, 0), door, GREASE, much=1.0, seed=3)
    M.put("scuff", (1.27, y, UP + 0.085), (0.40, 0.13), (0, -1, 0), door, (0.045, 0.045, 0.045), seed=5).put("scuff", (1.55, y, UP + 0.13), (0.30, 0.16), (0, -1, 0), door, (0.05, 0.05, 0.05), much=0.8, turn=8, seed=8)
    M.put("scrape", (1.50, y, UP + 0.58), (0.34, 0.08), (0, -1, 0), door, (0.16, 0.14, 0.11), much=0.6, turn=-5, seed=4)
    x = W + 0.077; M.put("grime", (x, 5.02, UP + 0.99), (0.24, 0.32), (-1, 0, 0), side, GREASE, much=1.0, seed=9).put("scuff", (x, 4.74, UP + 0.11), (0.40, 0.14), (-1, 0, 0), side, (0.05, 0.05, 0.05), seed=10)
    M.put("holes", (0.60, LONG, UP + 1.58), (0.12, 0.09), (0, -1, 0), wall, (0.20, 0.19, 0.17), FILLER, deep=0.0012, seed=2).put("scrape", (0.52, LONG, UP + 0.74), (0.55, 0.12), (0, -1, 0), wall, (0.13, 0.12, 0.10), turn=4, seed=12)
    M.put("dents", (0.62, LONG - 0.016, UP + 0.045), (0.42, 0.07), (0, -1, 0), low, (0.28, 0.20, 0.12), deep=0.002, seed=5).put("scuff", (0.45, LONG - 0.016, UP + 0.045), (0.34, 0.07), (0, -1, 0), low, (0.05, 0.05, 0.05), seed=15)
    # downstairs: the light switch, the front room's door, where a bicycle is pushed past, the front door inside
    M.put("grime", (W, 1.243, 1.10), (0.27, 0.30), (-1, 0, 0), wall, (0.105, 0.092, 0.070), much=1.0, seed=21).put("fingers", (W - 0.0100, 1.243, 1.082), (0.075, 0.034), (-1, 0, 0), ("plastic in #D8D3C4",), (0.11, 0.095, 0.070), much=0.55, seed=3)
    M.put("grime", (W + 0.077, 0.40, 0.99), (0.24, 0.32), (-1, 0, 0), side, GREASE, seed=22).put("scuff", (W + 0.077, 0.66, 0.11), (0.42, 0.14), (-1, 0, 0), side, (0.05, 0.05, 0.05), seed=23)
    M.put("bicycle", (0.0, 0.52, 0.90), (0.86, 0.44), (1, 0, 0), wall, (0.040, 0.040, 0.042), FILLER, deep=0.0010, seed=31).put("bicycle", (0.0, 4.10, 0.92), (1.10, 0.46), (1, 0, 0), wall, (0.040, 0.040, 0.042), FILLER, deep=0.0010, seed=32)
    M.put("scuff", (0.56, -0.016, 0.125), (0.36, 0.15), (0, 1, 0), ("door green inside",), CHIP_PALE, seed=41, rides="front_hinge").put("scuff", (0.90, -0.016, 0.105), (0.34, 0.12), (0, 1, 0), ("door green inside",), CHIP_PALE, much=0.8, turn=-7, seed=42, rides="front_hinge")
    M.put("dents", (0.74, -0.016, 0.085), (0.50, 0.08), (0, 1, 0), ("door green inside",), (0.33, 0.33, 0.28), deep=0.002, seed=43, rides="front_hinge").put("scrape", (0.52, -0.016, 1.02), (0.24, 0.07), (0, 1, 0), ("door green inside",), CHIP_PALE, turn=-12, seed=44, rides="front_hinge")
    M.lay([T for g in (gloss, paper, green, rail, carpet, vinyl, plug, steel) for T in g])


from detail import surface_rooms  # noqa: E402  (it needs everything above)

PLACES = {"shared_hall": shared_hall, **surface_rooms.PLACES}
