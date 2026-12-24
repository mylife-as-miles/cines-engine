import sys,re; sys.path.insert(0,"$WORK/ext")
from specs import L
import specs2 as sp
D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:90]); s=s.replace(a,b)
    open(D+f,"w").write(s)
def cut(f,a,b,new):
    s=open(D+f).read(); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]; open(D+f,"w").write(s)
import textwrap
def spec(name,sun):
    d=dict(sp.SKY[name]); out=[]
    for k,v in d.items():
        t=sun if k=="sun" else ("dict("+", ".join(f"{a}={c!r}" for a,c in v.items())+")" if isinstance(v,dict) else repr(v))
        out.append(f"        {k}={t}")
    return "dict(\n"+",\n".join(out)+")"

m="desert_road_mats.py"
edit(m,[
('CENTRE_PAINT = (0.36, 0.357, 0.345)    # faded and near neutral: no yellow anywhere (amber only on the signal)\nEDGE_WHITE = (0.50, 0.505, 0.50)',
 'CENTRE_PAINT = (0.70, 0.37, 0.022)     # road yellow, worn: a pigment under the sky, never a light (the signal is a light)\nEDGE_WHITE = (0.66, 0.61, 0.48)'),
('tar snakes, a milled rumble strip on each shoulder only, a faded near-neutral dashed centre line (3.05 m on,\n    9.15 off) and worn white edge lines."""',
 'tar snakes, a milled rumble strip on each shoulder only, a worn yellow centre line (one solid, one dashed 3.05 m on,\n    9.15 off) and cream edge lines. Blue-black binder, ochre and rust chips, red-brown dust blown in at the edges."""'),
('(0.058, 0.058, 0.061),\n                (0.088, 0.087, 0.088))','(0.040, 0.049, 0.068),\n                (0.070, 0.083, 0.108))'),
('0.0, 0.6), base, (0.155, 0.153, 0.149))','0.0, 0.55), base, (0.215, 0.180, 0.145))'),
('col = _mix(nt, gaps, col, (0.028, 0.028, 0.03))','col = _mix(nt, gaps, col, (0.017, 0.021, 0.031))'),
('0.55), col, (0.045, 0.045, 0.047))','0.55), col, (0.026, 0.033, 0.050))'),
('0.5), col, (0.036, 0.036, 0.038))','0.5), col, (0.022, 0.028, 0.041))'),
('col = _mix(nt, seal, col, (0.016, 0.016, 0.017))','col = _mix(nt, seal, col, (0.009, 0.011, 0.018))'),
('               (0.035, 0.035, 0.037))\n    # paint, worn','               (0.024, 0.027, 0.037))\n    # paint, worn'),
('''    cen = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _band(nt, x, 0.0, 0.05, 0.008), dash), wear)''',
 '''    dash = _math(nt, "MULTIPLY", _band(nt, x, 0.11, 0.052, 0.008), dash)
    cen = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", dash, _band(nt, x, -0.11, 0.052, 0.008)), wear)'''),
('_math(nt, "MULTIPLY", edge, 0.55), col, (0.15, 0.145, 0.135))','_math(nt, "MULTIPLY", edge, 0.6), col, (0.33, 0.190, 0.108))'),
('''    rough = _mixf(nt, seal, rough, 0.3)
''','''    sheen = _n(nt, "ShaderNodeValue", name="sheen")          # night: the traffic polish takes the low light as a sheen
    M["_sheen"] = sheen
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", sheen.outputs[0], _mixf(nt, wheel, 0.6, 1.0)))
    rough = _mixf(nt, seal, rough, 0.3)
'''),
('def gravel(name="gravel", base=(0.19, 0.182, 0.165)):\n    """Crushed rock on the shoulder: mixed-tone stones, dark gaps, a few weeds\' dust."""',
 'def gravel(name="gravel", base=(0.36, 0.205, 0.125)):\n    """Crushed red-brown rock on the shoulder: brick, tan and a few slate-blue stones, dark gaps, ochre dust."""'),
('''tuple(c * 0.55 for c in base), tuple(c * 1.35 for c in base))
    gap = _maprange(nt, _voronoi(nt, o, 30.0''','''tuple(c * 0.55 for c in base), tuple(c * 1.35 for c in base))
    col = _mix(nt, _maprange(nt, cs.outputs[1], 0.66, 0.70, 0.0, 0.85), col, (0.55, 0.395, 0.235))
    col = _mix(nt, _maprange(nt, cs.outputs[2], 0.78, 0.82, 0.0, 0.85), col, (0.175, 0.195, 0.235))
    gap = _maprange(nt, _voronoi(nt, o, 30.0'''),
('_math(nt, "MULTIPLY", gap, 0.8), col, (0.04, 0.04, 0.038))','_math(nt, "MULTIPLY", gap, 0.8), col, (0.060, 0.034, 0.024))'),
('col = _mix(nt, fine, col, (0.16, 0.152, 0.138))','col = _mix(nt, fine, col, (0.40, 0.245, 0.135))'),
('"""Pale high-desert soil: dusty silt, dark patches of crust, pebbles;','"""High-desert soil: ochre silt over red-brown earth, dark patches of crust, pebbles;'),
('col = _mix(nt, big, (0.15, 0.143, 0.128), (0.205, 0.195, 0.172))','col = _mix(nt, big, (0.36, 0.185, 0.095), (0.52, 0.335, 0.165))'),
('_math(nt, "MULTIPLY", mid, 0.65), col, (0.085, 0.082, 0.074))','_math(nt, "MULTIPLY", mid, 0.65), col, (0.205, 0.105, 0.060))'),
('_math(nt, "MULTIPLY", pebm, 0.5), col, (0.24, 0.232, 0.215))','_math(nt, "MULTIPLY", pebm, 0.5), col, (0.60, 0.45, 0.30))'),
('_math(nt, "MULTIPLY", dots, far), col, (0.095, 0.1, 0.088))','_math(nt, "MULTIPLY", dots, far), col, (0.200, 0.215, 0.125))'),
('(0.05, 0.048, 0.043),\n               (0.11, 0.105, 0.095))','(0.120, 0.068, 0.040),\n               (0.250, 0.145, 0.080))'),
('(each clump +/-15 % round silver grey-green, darker','(each clump +/-15 % round silver green, darker'),
('b.inputs["Sheen Tint"].default_value = (0.85, 0.88, 0.9, 1)','b.inputs["Sheen Tint"].default_value = (0.86, 0.92, 0.80, 1)'),
('(0.06, 0.056, 0.05), (0.16, 0.152, 0.138))','(0.105, 0.066, 0.045), (0.270, 0.195, 0.140))'),
('dark grey-brown, long checks','weathered brown, long checks'),
('(0.075, 0.07, 0.062),\n               (0.15, 0.14, 0.125))\n    col = _mix(nt, cracks, col, (0.02, 0.02, 0.02))','(0.105, 0.062, 0.040),\n               (0.260, 0.175, 0.112))\n    col = _mix(nt, cracks, col, (0.030, 0.018, 0.013))'),
('faded green-grey paint, a white-painted top','faded green paint, a cream-painted top'),
('(0.05, 0.062, 0.055),\n               (0.085, 0.1, 0.09))','(0.052, 0.110, 0.060),\n               (0.105, 0.185, 0.105))'),
('col = _mix(nt, rust, col, (0.08, 0.06, 0.05))','col = _mix(nt, rust, col, (0.270, 0.095, 0.038))'),
('at.outputs["Fac"]), col, (0.45, 0.45, 0.44))','at.outputs["Fac"]), col, (0.68, 0.63, 0.50))'),
('A film of grey road dust' if False else 'a film of grey road dust','a film of ochre road dust'),
('(0.01, 0.01, 0.012), (0.2, 0.2, 0.205))','(0.007, 0.011, 0.015), (0.36, 0.245, 0.150))'),
('col = _mix(nt, low, col, (0.19, 0.18, 0.165))','col = _mix(nt, low, col, (0.42, 0.255, 0.140))'),
('''    """Distant hills: matt scrub and rock, darker in the draws; the shared air does the rest."""''','''    """Distant hills: red-brown earth and rock, ochre grass on the shoulders, plum-dark draws, a pale ledge of rock here
    and there along the contours; the shared air does the rest."""'''),
('''    rim = _maprange(nt, _noise(nt, o, 0.012, 4.0, 0.6, mapping=(1.0, 1.0, 6.0)), 0.55, 0.7, 0.0, 0.5)
    col = _mix(nt, rim, col, tuple(c * 0.55 for c in rgb))
''','''    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.0022, 5.0, 0.62), 0.47, 0.60, 0.0, 0.8), col, (0.52, 0.335, 0.130))
    ledge = _maprange(nt, _noise(nt, o, 0.0035, 4.0, 0.6, mapping=(1.0, 1.0, 9.0)), 0.60, 0.68, 0.0, 0.55)
    col = _mix(nt, ledge, col, (0.50, 0.315, 0.200))
    rim = _maprange(nt, _noise(nt, o, 0.012, 4.0, 0.6, mapping=(1.0, 1.0, 6.0)), 0.55, 0.7, 0.0, 0.65)
    col = _mix(nt, rim, col, (0.120, 0.070, 0.085))
'''),
('''    b.inputs["Base Color"].default_value = (0.22, 0.23, 0.25, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Emission Color"]''','''    # the unlit cell: coloured plastic over a reflector, a paler dot at every diode
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Emission Color"]'''),
('''    dot = _maprange(nt, d, 0.16, 0.4, 1.0, 0.03, smooth=True)
''','''    dot = _maprange(nt, d, 0.16, 0.4, 1.0, 0.03, smooth=True)
    _link(nt, _mix(nt, dot, cell, tuple(min(1.0, c * 1.5 + 0.04) for c in cell)), b.inputs["Base Color"])
'''),
('def led(name, rgb, strength):\n    """A light-bar module seen through its clear lens: a grid of LED dots, hot in the middle, on a chrome\n    reflector. Strength is a value node named \'strength\'."""',
 'def led(name, rgb, strength, cell):\n    """A light-bar module seen through its lens: a grid of LED dots, hot in the middle, in a cell whose unlit colour is\n    `cell`. Strength is a value node named \'strength\' (0: dark, as the film shows it)."""'),
])
s=open(D+m).read()
# blades
i=s.index("def blades(name, a, c):"); j=s.index("def bark(",i)
s=s[:i]+'''def blades(name, a, c, bleach=(0.82, 0.68, 0.42), root=(0.10, 0.062, 0.026), head=None, translucent=0.3):
    """Dry grass, or the stems of a rabbitbrush: per-blade tone from a (rust and brown) through c (gold) to bleached
    straw, darker at the root, translucent, so blades glow against a low sun. `head`: the colour of flower heads
    (faces with the 'head' attribute)."""
    m, nt, b = _new(name)

    def attr(key):
        at = _n(nt, "ShaderNodeAttribute")
        at.attribute_name = key
        return at.outputs["Fac"]
    t = attr("tone")
    col = _mix(nt, _maprange(nt, t, 0.05, 0.55, 0.0, 1.0), a, c)
    if bleach is not None:
        col = _mix(nt, _maprange(nt, t, 0.70, 0.95, 0.0, 0.85), col, bleach)
    col = _mix(nt, _maprange(nt, attr("root"), 0.0, 1.0, 0.0, 0.7), col, root)
    if head is not None:
        hc = _mix(nt, t, tuple(k * 0.72 for k in head), tuple(min(1.0, k * 1.2) for k in head))
        col = _mix(nt, attr("head"), col, hc)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Specular IOR Level"].default_value = 0.3
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    _link(nt, col, tl.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = translucent
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = aired(m)
    return M[name]


'''+s[j:]
# lens
i=s.index('def clear_lens(name="bar lens"):'); j=s.index("# ---------------------------------------------------------------- the sky",i)
s=s[:i]+'''def bar_lens(name="bar lens"):
    """The light bar's cover: polycarbonate, red over the driver's end, blue over the other, clear in the middle. Part
    of it scatters daylight in its own colour, so an unlit bar still reads red and blue from any side; a Fresnel gloss."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    gy = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Generated"])[1]
    red, blue = _maprange(nt, gy, 0.645, 0.65, 0.0, 1.0), _maprange(nt, gy, 0.35, 0.355, 1.0, 0.0)
    ends = _math(nt, "MAXIMUM", red, blue)
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    _link(nt, _mix(nt, blue, _mix(nt, red, (0.92, 0.93, 0.92), (0.90, 0.045, 0.030)), (0.045, 0.16, 0.92)), tr.inputs["Color"])
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    body = _mix(nt, blue, _mix(nt, red, (0.60, 0.58, 0.52), (0.62, 0.016, 0.012)), (0.012, 0.060, 0.60))
    body = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 4.0, 0.6), 0.45, 0.75, 0.0, 0.25), body, (0.40, 0.26, 0.16))     # dust
    _link(nt, body, df.inputs["Color"])
    skin = _n(nt, "ShaderNodeMixShader")
    _link(nt, _mixf(nt, ends, 0.10, 0.55), skin.inputs[0])
    _link(nt, tr.outputs[0], skin.inputs[1])
    _link(nt, df.outputs[0], skin.inputs[2])
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6), 0.3, 0.7, 0.03, 0.1), gl.inputs["Roughness"])
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = _n(nt, "ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.12
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, _maprange(nt, fr.outputs["Fresnel"], 0.0, 1.0, 0.05, 0.8), mx.inputs[0])
    _link(nt, skin.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = m
    return m


# ---------------------------------------------------------------- the sky and the air (house_exterior_sky, rebuilt at
# render time)
def _toward(x, y, elev):
    n, e = math.hypot(x, y), math.radians(elev)
    return (x / n * math.cos(e), y / n * math.cos(e), math.sin(e))


SUN_DIR = _toward(-0.96, -0.28, 14.0)          # late afternoon, low over the left verge and a little behind the lens
STOP_SUN_DIR = _toward(-0.97, 0.24, 14.0)      # the stop: the same sun, further along the road's bend of the day
MOON_DIR = _toward(-0.80, 0.60, 22.0)          # ahead and to the left: its light rakes the road
SKY = {
    # a clear blue night: violet low on the hills, stars, thin moonlit cloud
    "night": @N@,
    # 1 November, late afternoon: blue going to gold at the plain's edge, a low bank of lit cloud, high streaks
    "afternoon": @A@,
}
SKY["stop"] = dict(SKY["afternoon"], sun=STOP_SUN_DIR)
AIR_BY_TIME = {
    # the air between the lens and the hills is violet at both times of day; the far bands take the most of it
    "night": dict(distance=5200.0, maximum=0.82, colour=@AN@),
    "afternoon": dict(distance=11000.0, maximum=0.80, colour=@AA@),
}
AIR_BY_TIME["stop"] = AIR_BY_TIME["afternoon"]


def build_world(world, time, star_r=0.0007):
    sky.build_world(world, SKY[time], star_r)


'''.replace("@N@",spec("road_night","MOON_DIR")).replace("@A@",spec("road_day","SUN_DIR")).replace("@AN@",repr(L("3a3d74"))).replace("@AA@",repr(L("a893a6")))+s[s.index("# ---------------------------------------------------------------- all of them",i):]
s=s.replace("import bpy","import bpy",1)
i=s.index('COLD = (0.80, 0.88, 1.0)\nBLUE'); 
s=s[:i]+'''COLD = (0.80, 0.88, 1.0)
BLUE = (0.05, 0.20, 1.0)
RED = (1.0, 0.030, 0.016)
TAIL = (1.0, 0.022, 0.012)


def materials():
    M.clear()
    air_group()
    set_air(**AIR_BY_TIME["night"])
    asphalt()
    gravel()
    ground()
    litter()
    leaves("sage leaves", (0.135, 0.180, 0.105), (0.425, 0.490, 0.345))     # silver green
    bark()
    blades("dry grass", (0.46, 0.205, 0.075), (0.70, 0.455, 0.140))
    blades("rabbitbrush", (0.165, 0.200, 0.065), (0.330, 0.350, 0.115), bleach=None, root=(0.085, 0.070, 0.030),
           head=(0.80, 0.475, 0.040), translucent=0.25)
    pole_wood()
    pole_wood("post wood")
    tpost()
    pbr("fence wire", (0.44, 0.35, 0.27), rough=(0.35, 0.55), metal=1.0, nscale=30.0)
    pbr("barb", (0.36, 0.22, 0.14), rough=(0.4, 0.6), metal=1.0, nscale=30.0)
    pbr("power line", (0.030, 0.034, 0.046), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    pbr("insulator", (0.13, 0.30, 0.31), rough=(0.2, 0.3), nscale=30.0)
    pbr("galv", (0.42, 0.43, 0.42), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    pbr("delineator", (0.70, 0.66, 0.55), rough=(0.45, 0.6), nscale=6.0, cvar=0.15)
    reflector()
    hills("hills near", (0.330, 0.140, 0.075))
    hills("hills far", (0.300, 0.140, 0.095))
    # vehicles (no air on these); each vehicle's paint is made by desert_road_cars with its own panel gaps
    car_glass()
    pbr("tyre", (0.030, 0.027, 0.026), rough=(0.55, 0.68), nscale=20.0, bump=0.2, bscale=200.0, air=False)
    pbr("rim", (0.30, 0.30, 0.29), rough=(0.3, 0.45), metal=1.0, nscale=20.0, air=False)
    pbr("steel wheel", (0.040, 0.042, 0.050), rough=(0.35, 0.5), metal=0.6, nscale=20.0, air=False)
    pbr("black trim", (0.015, 0.016, 0.020), rough=(0.45, 0.65), nscale=10.0, air=False)
    pbr("rubber", (0.011, 0.010, 0.011), rough=(0.6, 0.75), nscale=10.0, air=False)
    pbr("chrome", (0.58, 0.58, 0.57), rough=(0.12, 0.2), metal=1.0, nscale=10.0, air=False)
    pbr("interior", (0.020, 0.015, 0.012), rough=(0.7, 0.9), nscale=6.0, air=False)
    pbr("lens off", (0.12, 0.11, 0.085), rough=(0.05, 0.1), nscale=5.0, spec=0.9, air=False)
    pbr("tail off", (0.26, 0.010, 0.007), rough=(0.10, 0.15), nscale=5.0, cvar=0.12, spec=0.7, air=False)      # red plastic
    pbr("plate", (0.44, 0.42, 0.34), rough=(0.4, 0.5), nscale=20.0, air=False)
    pbr("bar housing", (0.020, 0.021, 0.026), rough=(0.3, 0.42), metal=0.5, nscale=10.0, air=False)
    pbr("module back", (0.012, 0.012, 0.015), rough=(0.45, 0.55), metal=0.2, nscale=10.0, air=False)
    bar_lens()
    lamp_lens("tail lamp", TAIL, 1.5)
    lamp_lens("head lamp", (1.0, 0.90, 0.72), 40.0, ribs=40.0)
    led("led white", COLD, 0.0, cell=(0.52, 0.53, 0.50))
    led("led white side", COLD, 0.0, cell=(0.52, 0.53, 0.50))
    led("led red", RED, 0.0, cell=(0.60, 0.014, 0.010))
    led("led blue", BLUE, 0.0, cell=(0.010, 0.050, 0.58))
    return M
'''
s=s.replace("import desert_road","import desert_road") 
assert "import math" in s
s=s.replace("import bpy","import bpy",1)
k=re.search(r"^import bpy.*$",s,re.M); s=s[:k.end()]+"\n\nimport house_exterior_sky as sky"+s[k.end():]
open(D+m,"w").write(s)

c="desert_road_cars.py"
edit(c,[
('dict(SEDAN, paint=(0.66, 0.665, 0.67), band=(0.50, 0.74, -1.30, 1.0), dust=0.3)','dict(SEDAN, paint=(0.78, 0.71, 0.56), band=None, dust=0.55)'),
('dict(UTE, paint=(0.66, 0.665, 0.67), band=(0.60, 0.86, -1.50, 0.98), dust=0.3)','dict(UTE, paint=(0.022, 0.060, 0.135), band=None, dust=0.5)'),
('dict(UTE, paint=(0.03, 0.035, 0.04), band=None, dust=0.35)','dict(UTE, paint=(0.020, 0.064, 0.050), band=None, dust=0.55)'),
('            mname = ("led blue a" if y > 0 else "led blue b") if kindc == "blue" else "led white"','            mname = ("led red" if y > 0 else "led blue") if kindc == "blue" else "led white"        # +y: the driver\'s side'),
('(("bar_blue_a", 0.47, mt.BLUE), ("bar_blue_b", -0.47, mt.BLUE), ("bar_white"','(("bar_red", 0.47, mt.RED), ("bar_blue", -0.47, mt.BLUE), ("bar_white"'),
('b = dict(blue_a=0.0, blue_b=0.0, white=0.0,','b = dict(red=0.0, blue=0.0, white=0.0,'),
('{"led blue a": "blue_a", "led blue b": "blue_b", "led white": "white"}','{"led red": "red", "led blue": "blue", "led white": "white"}'),
('tot = max(b["blue_a"] + b["blue_b"] + b["white"], 1e-6)','tot = max(b["red"] + b["blue"] + b["white"], 1e-6)'),
('(("blue_a", "bar_blue_a"), ("blue_b", "bar_blue_b"), ("white", "bar_white"))','(("red", "bar_red"), ("blue", "bar_blue"), ("white", "bar_white"))'),
('dict(blue_a, blue_b, white, side, lights, spill)','dict(red, blue, white, side, lights, spill)'),
('''    """Roof light bar: feet clamped to the roof, a black extrusion, LED modules in a front and a rear row behind a
    clear lens, dark bezels between the cells. A still shows one moment of the flash: the blues on one side hot, the
    other side between flashes. A soft cold spill light under its front edge lights the roof, the windscreen top
    and the hood."""''','''    """Roof light bar: feet clamped to the roof, a black extrusion, LED modules in a front and a rear row behind the
    lens (red over the driver's end, blue over the other, clear between), dark bezels between the cells. The film shows
    it unlit; set_lamps can light it."""'''),
('li.energy, li.color = 0.0, (0.88, 0.92, 1.0)','li.energy, li.color = 0.0, (1.0, 0.90, 0.72)'),
])

st="desert_road_set.py"
edit(st,[
('''# where the cameras live: the field is densest''','''def rabbit_mesh(name, rng, H, W, stems):
    """A rabbitbrush in late-autumn flower: a rounded dome of thin green-gold stems from one crown, each ending in a
    ragged flat head of old-gold flowers."""
    V, F, tone, root, head = [], [], [], [], []
    t0 = rng.uniform(0.3, 0.7)

    def face(f, t, r, hd):
        F.append(f)
        tone.append(min(1.0, max(0.0, t)))
        root.append(r)
        head.append(hd)
    for _ in range(stems):
        a = rng.uniform(0, 2 * math.pi)
        u = math.sqrt(rng.uniform(0, 1))
        r1 = 0.5 * W * u * rng.uniform(0.85, 1.12)
        z1 = H * (0.52 + 0.48 * math.sqrt(max(0.0, 1.0 - u * u))) * rng.uniform(0.82, 1.08)
        lx, ly = math.cos(a), math.sin(a)
        r0 = 0.10 * W * u
        b = rng.uniform(0, 2 * math.pi)
        wx, wy = math.cos(b), math.sin(b)
        w = rng.uniform(0.0025, 0.0045)
        tv = t0 + rng.normal(0, 0.2)
        k = len(V)
        for s in (0.0, 0.5, 1.0):
            r = r0 + (r1 - r0) * s ** 1.25
            z = z1 * s - 0.02 * (s == 0)
            V.append((r * lx - wx * w, r * ly - wy * w, z))
            V.append((r * lx + wx * w, r * ly + wy * w, z))
        face((k, k + 1, k + 3, k + 2), tv, 1.0, 0.0)
        face((k + 2, k + 3, k + 5, k + 4), tv, 0.25, 0.0)
        hs = rng.uniform(0.014, 0.030)
        for q in range(3):                                        # the head: three small leaves of flower at odd angles
            n = rng.normal(0, 1, 3) + np.array([0.6 * lx, 0.6 * ly, 0.9])
            n /= np.linalg.norm(n)
            e1 = np.cross(n, rng.normal(0, 1, 3))
            e1 /= np.linalg.norm(e1) + 1e-9
            e2 = np.cross(n, e1)
            c = np.array([r1 * lx, r1 * ly, z1]) + rng.normal(0, 0.010, 3)
            k = len(V)
            V.extend(tuple(c + hs * p) for p in (e1, 0.8 * e2, -e1, -0.8 * e2))
            face((k, k + 1, k + 2, k + 3), rng.uniform(0, 1), 0.0, 1.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    for key, vals in (("tone", tone), ("root", root), ("head", head)):
        at = me.attributes.new(key, "FLOAT", "FACE")
        at.data.foreach_set("value", np.asarray(vals, np.float32))
    me.materials.append(M["rabbitbrush"])
    return bpy.data.objects.new(name, me)


# where the cameras live: the field is densest'''),
('def tuft_mesh(name, rng, per=(14, 30), h=(0.15, 0.5), spread=0.06, lean=0.7):','def tuft_mesh(name, rng, per=(26, 52), h=(0.15, 0.5), spread=0.06, lean=0.7):'),
('''        [(0.15, 0.3), (0.2, 0.4), (0.25, 0.5), (0.12, 0.25), (0.3, 0.55), (0.18, 0.35)])]
''','''        [(0.15, 0.3), (0.2, 0.4), (0.25, 0.5), (0.12, 0.25), (0.3, 0.55), (0.18, 0.35)])]
    # and low loose cheatgrass, wider than it is tall, that fills between the bunches
    tufts += [tuft_mesh(f"v{k:03d}_tuft", rng, per=(40, 70), h=hh, spread=sp, lean=1.3) for k, hh, sp in
              ((6, (0.08, 0.16), 0.20), (7, (0.10, 0.20), 0.26), (8, (0.07, 0.14), 0.16))]
'''),
('''    x, y = _sample(rng, -240, 240, -300, 900, 1.3, tuft_d)
''','''    # rabbitbrush: along the ditch and the fence, where the road's water runs, and scattered in drifts beyond
    gold = [rabbit_mesh(f"v{k:03d}_rabbit", rng, H, W, n) for k, (H, W, n) in enumerate(
        [(0.62, 0.80, 330), (0.80, 1.05, 460), (0.48, 0.62, 240), (0.70, 0.95, 380)])]
    gold_coll = _variants_collection("rabbitbrush variants", gold)

    def rabbit_d(x, y):
        dn, dist = _density(x, y, 1.0, 0.012, 160.0, 1500.0)
        ax = np.abs(x)
        row = np.where(ax < 7.2, 0.0, np.where(ax < 12.0, 0.085, np.where(ax < FENCE_X + 3.0, 0.11, 0.060)))
        patch = np.clip(0.35 + 1.5 * fbm(x, y, 26.0, 2, 47), 0.0, 1.5)
        return dn * row * patch
    x, y = _sample(rng, -420, 420, -380, 1500, 0.17, rabbit_d)
    n = len(x)
    rot = np.column_stack((rng.normal(0, 0.06, n), rng.normal(0, 0.06, n), rng.uniform(0, 2 * math.pi, n)))
    OBJ["rabbit"] = instance_field("rabbit_field", gold_coll, np.column_stack((x, y, terrain_z(x, y) - 0.02)), rot,
                                   rng.uniform(0.7, 1.3, n), rng.randint(0, len(gold), n))
    print(f"ROAD rabbitbrush instances {n}", flush=True)

    x, y = _sample(rng, -240, 240, -300, 900, 2.0, tuft_d)
'''),
('_density(x, y, 0.9, 0.0, 70.0, 500.0)','_density(x, y, 1.45, 0.0, 70.0, 500.0)'),
])

d="desert_road.py"
s=open(D+d).read()
i=s.index("A dead-straight two-lane highway"); j=s.index("Cameras (beat):")
s=s[:i]+'''A dead-straight two-lane highway across the high desert of eastern Oregon: blue-black worn chip seal (aggregate,
newer-seal patches, dark wheel tracks, tar snakes) with a yellow centre line and cream edge lines, red-brown gravel
shoulders, delineator posts with blank reflectors, a barbed-wire right-of-way fence on green steel T-posts, a wooden
pole line, ochre soil under silver-green sagebrush, gold bunchgrass and rabbitbrush in old-gold flower to the far
rims, three bands of red-brown hills going violet with distance, a huge sky. Vehicles are generic (no make, no badge,
no insignia, no livery, blank plates): a bottle-green utility vehicle, a cream patrol sedan and a deep-blue patrol
utility. Their light bars are dark: red lenses over the driver's end, blue over the other, unlit. No signal orange in
this stage, no text, no people (`cast` is ignored).

Dial (environment): TIME = night | afternoon | stop. Unset, each camera renders in its own time (below). Set, every
camera renders at that time (for registered pairs: the camera, lens and seed stay fixed; only the light and the
vehicles change).
  night      a blue night, stars, a low moon ahead-left raking the road, violet hills; one dark vehicle well ahead going
             away: a pair of red tail lamps with their glow running back along the road, its headlights on the road
             beyond it ('the vehicle continued toward Oregon')
  afternoon  a low warm sun over the left verge and blue shade, the sky blue into gold; two patrol vehicles (a sedan
             and a utility) driving toward the horizon
  stop       the same afternoon elsewhere on the road: the dark vehicle pulled onto the gravel shoulder, a patrol sedan
             stopped behind it (offset toward the road, the usual stop position), doors closed, nobody

'''+s[j:]
open(D+d,"w").write(s)
edit(d,[
('low on the centre line, 50 mm; the tail lamps small in the dark at the\n                vanishing point, the far hills a silhouette against the horizon glow','low on the centre line, 50 mm; the red tail lamps near the vanishing\n                point, the far hills violet against the horizon'),
('the night and overcast skies, the per-time albedo dial)','the per-time dials), house_exterior_sky.py (the sky)'),
('EXPOSURE = -1.0\nEXPOSURE_BY_TIME = {"night": -0.35, "afternoon": -1.35, "stop": -1.35}','EXPOSURE = 0.0                  # every light, sky and pigment is set for an exposure of 0\nEXPOSURE_BY_TIME = {"night": 0.0, "afternoon": 0.0, "stop": 0.0}'),
('NIGHT_CAR = (1.85, 450.0, 90.0)','NIGHT_CAR = (1.85, 175.0, 90.0)'),
('''BAR_LIT = dict(blue_a=9.0, blue_b=1.0, white=5.0, side=0.0, lights=10.0, spill=8.0)
BAR_LIT_B = dict(blue_a=1.0, blue_b=9.0, white=5.0, side=0.0, lights=10.0, spill=8.0)      # the other flash phase
BAR_STOP = dict(blue_a=9.0, blue_b=1.2, white=5.0, side=0.0, lights=30.0, spill=20.0)
ALBEDO_BY_TIME = {"night": dict(asphalt=0.7, ground=0.7, gravel=0.75, litter=0.8),''','''BAR_DARK = None                 # the film never lights a bar; cars.set_lamps takes dict(red, blue, white, ...) to light one
ALBEDO_BY_TIME = {"night": dict(asphalt=1.0, ground=1.0, gravel=1.0, litter=1.0),'''),
('cars.set_lamps(car, head=30.0, tail=22.0, beam=40000.0, tailglow=4.0)','cars.set_lamps(car, head=30.0, tail=7.0, beam=60000.0, tailglow=260.0)'),
('for key, (x, y, hd), bar in zip(("patrol_a", "patrol_b"), placing, (BAR_LIT, BAR_LIT_B)):','for key, (x, y, hd) in zip(("patrol_a", "patrol_b"), placing):'),
('head=6.0, tail=0.0, beam=0.0, tailglow=0.0, bar=bar)','head=6.0, tail=0.0, beam=0.0, tailglow=0.0, bar=BAR_DARK)'),
('head=6.0, tail=0.0, beam=0.0, tailglow=0.0, bar=BAR_STOP)','head=0.0, tail=0.0, beam=0.0, tailglow=0.0, bar=BAR_DARK)'),
('''def set_light(t):
    moon, sun = OBJ["moon"], OBJ["sun"]
    moon.hide_render = t != "night"
    sun.hide_render = t == "night"
    mt.set_albedo(**ALBEDO_BY_TIME[t])
''','''# the close plate of the light bar looks back along the road: its sun stands a little further round, on the car's front
SUN_BY_CAMERA = {"stop_bar": (-0.74, 0.67)}


def set_light(t, name=None):
    moon, sun = OBJ["moon"], OBJ["sun"]
    moon.hide_render = t != "night"
    sun.hide_render = t == "night"
    d = mt.STOP_SUN_DIR if t == "stop" else mt.SUN_DIR
    if name in SUN_BY_CAMERA:
        d = mt._toward(*SUN_BY_CAMERA[name], 16.0)
    sun.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d))
    mt.set_albedo(**ALBEDO_BY_TIME[t])
    mt.M["_sheen"].outputs[0].default_value = 0.30 if t == "night" else 0.0
'''),
('    set_light(t)\n    mt.set_air','    set_light(t, name)\n    mt.set_air'),
('gl.inputs["Threshold"].default_value = 1.6 if t == "night" else 9.0','gl.inputs["Threshold"].default_value = 0.9 if t == "night" else 14.0'),
('gl.inputs["Strength"].default_value = 0.5 if t == "night" else 0.3','gl.inputs["Strength"].default_value = 0.9 if t == "night" else 0.2'),
('gl.inputs["Saturation"].default_value = 0.85','gl.inputs["Saturation"].default_value = 1.0'),
('    mt.build_world(w, t)\n','    lens = sc.camera.data.lens if sc.camera else 40.0\n    mt.build_world(w, t, star_r=1.7 * 36.0 / lens / 1920.0)\n'),
('def _sun(name, toward, elev_deg, energy, colour, angle_deg):','def _sun(name, d, energy, colour, angle_deg):'),
('''    e = math.radians(elev_deg)
    d = Vector((toward[0] * math.cos(e), toward[1] * math.cos(e), math.sin(e))).normalized()
''',''),
('rotation_difference(d)\n    ob.visible_camera','rotation_difference(Vector(d))\n    ob.visible_camera'),
('''    # a low cold moon ahead and to the left of the night camera; the afternoon sun low in the same quarter behind a
    # thin overcast (the cars drive toward it), soft but directional so the frames have shape
    OBJ["moon"] = _sun("moon", (-0.62, 0.78), 20.0, 0.85, (0.7, 0.8, 1.0), 0.6)
    OBJ["sun"] = _sun("overcast sun", (-0.6, 0.8), 16.0, 1.5, (0.95, 0.97, 1.0), 12.0)
''','''    OBJ["moon"] = _sun("moon", mt.MOON_DIR, 1.75, (0.80, 0.89, 1.0), 1.2)
    OBJ["sun"] = _sun("sun", mt.SUN_DIR, 6.8, (1.0, 0.635, 0.315), 0.9)
'''),
])
