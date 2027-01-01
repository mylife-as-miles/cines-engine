"""A small way to write Cycles materials as sums: sockets that add, multiply and ramp like numbers.

    T = Mat("brick")
    spots = T.noise(T.pos(), 40, 3).ramp(0.45, 0.6)
    T.set(color=T.mix(spots, (0.3, 0.1, 0.06), (0.1, 0.03, 0.02)), rough=0.8 - spots * 0.2)
    T.bump(spots, 0.002)

Used by every material of this lane (drive_night, shared_hall, plain_room). Colours are linear; lin("#aabbcc") reads sRGB.
"""
import warnings

import bpy

warnings.filterwarnings("ignore", category=DeprecationWarning)


def lin(h):
    v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


class S:
    """A socket with arithmetic."""
    __slots__ = ("T", "s")

    def __init__(self, T, s):
        self.T, self.s = T, s

    def __add__(self, o): return self.T.math("ADD", self, o)
    def __radd__(self, o): return self.T.math("ADD", o, self)
    def __sub__(self, o): return self.T.math("SUBTRACT", self, o)
    def __rsub__(self, o): return self.T.math("SUBTRACT", o, self)
    def __mul__(self, o): return self.T.math("MULTIPLY", self, o)
    def __rmul__(self, o): return self.T.math("MULTIPLY", o, self)
    def __truediv__(self, o): return self.T.math("DIVIDE", self, o)
    def __rtruediv__(self, o): return self.T.math("DIVIDE", o, self)
    def __pow__(self, o): return self.T.math("POWER", self, o)
    def __neg__(self): return self.T.math("MULTIPLY", self, -1.0)
    def max(self, o): return self.T.math("MAXIMUM", self, o)
    def min(self, o): return self.T.math("MINIMUM", self, o)
    def abs(self): return self.T.math("ABSOLUTE", self)
    def fract(self): return self.T.math("FRACT", self)
    def floor(self): return self.T.math("FLOOR", self)
    def sin(self): return self.T.math("SINE", self)
    def sqrt(self): return self.T.math("SQRT", self)
    def over(self, v): return self.T.math("GREATER_THAN", self, v)
    def under(self, v): return self.T.math("LESS_THAN", self, v)
    def clamp(self): return self.T.math("ADD", self, 0.0, True)
    def inv(self): return self.T.math("SUBTRACT", 1.0, self, True)

    def ramp(self, a, b, c=0.0, d=1.0, smooth=True):
        """From a..b to c..d, held at the ends, eased."""
        n = self.T.n("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        n.clamp = True
        if a > b:
            a, b, c, d = b, a, d, c
        for k, v in (("Value", self), ("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self.T.put(n.inputs[k], v)
        return S(self.T, n.outputs["Result"])


class Mat:
    def __init__(self, name, kind="surface"):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.out = next(n for n in self.nt.nodes if n.type == "OUTPUT_MATERIAL")
        self.b = self.nt.nodes.get("Principled BSDF")
        self._c = {}

    # ---- plumbing
    def n(self, kind, **kw):
        nd = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def put(self, inp, v):
        if isinstance(v, S):
            self.nt.links.new(v.s, inp)
        elif hasattr(v, "is_output"):
            self.nt.links.new(v, inp)
        elif isinstance(v, (tuple, list)):
            inp.default_value = tuple(v[:3]) + (1.0,) if inp.type == "RGBA" else tuple(v[:3])
        elif v is not None:
            inp.default_value = (v, v, v, 1.0) if inp.type == "RGBA" else ((v, v, v) if inp.type == "VECTOR" else v)

    def math(self, op, a, b=0.0, clamp=False):
        nd = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(nd.inputs[0], a)
        if op not in ("ABSOLUTE", "FRACT", "FLOOR", "SINE", "SQRT"):
            self.put(nd.inputs[1], b)
        return S(self, nd.outputs[0])

    def once(self, key, make):
        if key not in self._c:
            self._c[key] = make()
        return self._c[key]

    # ---- where we are
    def geo(self):
        return self.once("geo", lambda: self.n("ShaderNodeNewGeometry"))

    def pos(self):
        return S(self, self.geo().outputs["Position"])

    def obj(self):
        return S(self, self.once("tc", lambda: self.n("ShaderNodeTexCoord")).outputs["Object"])

    def uv(self):
        return S(self, self.once("tc", lambda: self.n("ShaderNodeTexCoord")).outputs["UV"])

    def up(self):
        """How far the surface faces the sky (-1..1)."""
        return self.once("up", lambda: self.sep(S(self, self.geo().outputs["Normal"]))[2])

    def facing(self):
        """1 facing the camera, 0 at a graze."""
        return self.once("fac", lambda: S(self, self._lw().outputs["Facing"]).inv())

    def _lw(self):
        nd = self.n("ShaderNodeLayerWeight")
        nd.inputs[0].default_value = 0.5
        return nd

    def back(self):
        return S(self, self.geo().outputs["Backfacing"])

    def dist(self):
        """Distance from the camera (view ray length)."""
        return self.once("dist", lambda: S(self, self.n("ShaderNodeCameraData").outputs["View Distance"]))

    def attr(self, name, out="Fac"):
        nd = self.once(("at", name), lambda: self._attr(name))
        return S(self, nd.outputs[out])

    def _attr(self, name):
        nd = self.n("ShaderNodeAttribute")
        nd.attribute_name = name
        return nd

    def rnd(self):
        """The part's four random numbers."""
        def make():
            nd = self._attr("rnd")
            r, g, b = self.sep(S(self, nd.outputs["Color"]), rgb=True)
            return r, g, b, S(self, nd.outputs["Alpha"])
        return self.once("rnd", make)

    def sep(self, v, rgb=False):
        if rgb:
            nd = self.n("ShaderNodeSeparateColor")
        else:
            nd = self.n("ShaderNodeSeparateXYZ")
        self.put(nd.inputs[0], v)
        return S(self, nd.outputs[0]), S(self, nd.outputs[1]), S(self, nd.outputs[2])

    def xyz(self):
        return self.once("xyz", lambda: self.sep(self.pos()))

    def oxyz(self):
        return self.once("oxyz", lambda: self.sep(self.obj()))

    def comb(self, x, y, z=0.0):
        nd = self.n("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.put(nd.inputs[i], v)
        return S(self, nd.outputs[0])

    def vec(self, op, a, b=None, scale=None):
        nd = self.n("ShaderNodeVectorMath", operation=op)
        self.put(nd.inputs[0], a)
        if b is not None:
            self.put(nd.inputs[1], b)
        if scale is not None:
            self.put(nd.inputs["Scale"], scale)
        return S(self, nd.outputs["Value" if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else "Vector"])

    def stretch(self, v, s):
        return self.vec("MULTIPLY", v, s)

    def warp(self, v, amount, scale, detail=2):
        """Shake coordinates by a noise, so straight things waver."""
        nd = self._noise(v, scale, detail, 0.5)
        return self.vec("ADD", v, self.vec("SCALE", self.vec("SUBTRACT", S(self, nd.outputs["Color"]), (0.5, 0.5, 0.5)), scale=amount))

    # ---- textures
    def _noise(self, v, scale, detail, rough, lac=2.0, dist=0.0):
        nd = self.n("ShaderNodeTexNoise")
        self.put(nd.inputs["Vector"], v)
        self.put(nd.inputs["Scale"], scale)
        nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough
        nd.inputs["Lacunarity"].default_value = lac
        nd.inputs["Distortion"].default_value = dist
        return nd

    def noise(self, v, scale, detail=2.0, rough=0.5, dist=0.0):
        return S(self, self._noise(v, scale, detail, rough, dist=dist).outputs[0])

    def vor(self, v, scale, out="Distance", feature="F1", rand=1.0, dims="3D"):
        nd = self.n("ShaderNodeTexVoronoi", voronoi_dimensions=dims, feature=feature)
        self.put(nd.inputs["Vector"], v)
        self.put(nd.inputs["Scale"], scale)
        nd.inputs["Randomness"].default_value = rand
        if isinstance(out, str):
            return S(self, nd.outputs[out])
        return tuple(S(self, nd.outputs[o]) for o in out)

    def white(self, v, out="Value"):
        nd = self.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.put(nd.inputs["Vector"], v)
        return S(self, nd.outputs[out])

    # ---- colour
    def mix(self, f, a, b, blend="MIX"):
        nd = self.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        nd.clamp_factor = True
        ins = {(i.name, i.type): i for i in nd.inputs}
        self.put(ins[("Factor", "VALUE")], f)
        self.put(ins[("A", "RGBA")], a)
        self.put(ins[("B", "RGBA")], b)
        return S(self, next(o for o in nd.outputs if o.type == "RGBA"))

    def fmix(self, f, a, b):
        """Between two numbers or sockets."""
        nd = self.n("ShaderNodeMix", data_type="FLOAT")
        nd.clamp_factor = True
        ins = {(i.name, i.type): i for i in nd.inputs}
        self.put(ins[("Factor", "VALUE")], f)
        self.put(ins[("A", "VALUE")], a)
        self.put(ins[("B", "VALUE")], b)
        return S(self, next(o for o in nd.outputs if o.type == "VALUE"))

    def times(self, c, k):
        """A colour (or vector) times a number."""
        return self.vec("SCALE", c, scale=k)

    def stops(self, f, *st):
        """A colour ramp: stops (position, colour)."""
        nd = self.n("ShaderNodeValToRGB")
        cr = nd.color_ramp
        while len(cr.elements) < len(st):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, st):
            e.position, e.color = p, (*c[:3], 1.0)
        self.put(nd.inputs[0], f)
        return S(self, nd.outputs[0])

    # ---- the surface
    NAMES = dict(color="Base Color", rough="Roughness", metal="Metallic", spec="Specular IOR Level", ior="IOR", coat="Coat Weight", coat_rough="Coat Roughness",
                 coat_normal="Coat Normal", sheen="Sheen Weight", sheen_rough="Sheen Roughness", trans="Transmission Weight", alpha="Alpha", emit="Emission Strength",
                 emit_color="Emission Color", normal="Normal", sss="Subsurface Weight", sss_r="Subsurface Radius", sss_s="Subsurface Scale", aniso="Anisotropic")

    def set(self, **kw):
        for k, v in kw.items():
            self.put(self.b.inputs[self.NAMES[k]], v)
        return self

    def bumped(self, height, dist, strength=1.0, normal=None):
        """A normal from a height given 0..1 and its depth in metres."""
        nd = self.n("ShaderNodeBump")
        self.put(nd.inputs["Height"], height)
        self.put(nd.inputs["Distance"], dist)
        self.put(nd.inputs["Strength"], strength)
        if normal is not None:
            self.put(nd.inputs["Normal"], normal)
        return S(self, nd.outputs["Normal"])

    def bump(self, height, dist, strength=1.0, normal=None):
        nm = self.bumped(height, dist, strength, normal)
        self.put(self.b.inputs["Normal"], nm)
        return nm

    def surface(self, shader):
        self.nt.links.new(shader, self.out.inputs["Surface"])
        return self

    def shader(self, kind, **kw):
        nd = self.n(kind)
        for k, v in kw.items():
            self.put(nd.inputs[k], v)
        return nd.outputs[0]

    def blend(self, f, a, b):
        nd = self.n("ShaderNodeMixShader")
        self.put(nd.inputs[0], f)
        self.nt.links.new(a, nd.inputs[1])
        self.nt.links.new(b, nd.inputs[2])
        return nd.outputs[0]

    def done(self):
        return self.m


def emitter(name, rgb, strength, sample=False):
    """A plain emitting surface."""
    T = Mat(name)
    T.surface(T.shader("ShaderNodeEmission", Color=rgb, Strength=strength))
    T.m.cycles.emission_sampling = "AUTO" if sample else "NONE"
    return T.m
