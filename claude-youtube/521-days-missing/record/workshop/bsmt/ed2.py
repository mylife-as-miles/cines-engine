D="$WORK/bsmt/new/"
p=D+"basement_room_mats.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''"""Materials for the basement room (Cycles, Principled BSDF): board-formed cast concrete walls, a worn trowelled slab,
the frosted window pane, old pine, cast iron, a felted grey wool blanket and its loose fibres, the slab phone.''',
'''"""Materials for the basement room (Cycles, Principled BSDF): cast concrete walls in green-blue and ochre-grey, one of them
under old mint-green paint that flakes off, a worn trowelled slab, the frosted window pane, honey-grey pine, rusted iron, a
felted ochre wool blanket with a dull red stripe and its loose fibres, the slab phone (design/COLOR_V2.md, basement row).''')
# wool
r('''def wool(name="wool", rgb=(0.235, 0.246, 0.262), pitch=0.0021):
    """Felted grey wool: a soft two-and-two twill (in the cloth's own UV metres, so it follows the folds), yarns of
    slightly different greys,''','''# the stripe woven across the blanket near both ends: (metres from the end, half width)
STRIPES, RED = ((0.103, 0.0235), (0.1405, 0.0032), (0.0655, 0.0032)), (0.330, 0.046, 0.034)


def wool(name="wool", rgb=(0.500, 0.262, 0.058), pitch=0.0021):
    """Felted ochre wool with a dull red stripe: a soft two-and-two twill (in the cloth's own UV metres, so it follows the
    folds), yarns of slightly different dye,''')
r('''    # hem: 14 mm turned edge''','''    # faded where it has been handled and lain on; then the stripe: red weft over the ochre warp, its edge on whole yarns
    col = _mix(nt, _maprange(nt, _noise(nt, uv, 2.6, 5.0, 0.6, offset=(3.0, 1.0, 0.0)), 0.48, 0.70, 0.0, 0.40), col, (0.560, 0.370, 0.140))
    vy = _math(nt, "MULTIPLY", _math(nt, "FLOOR", _math(nt, "DIVIDE", vv, pitch)), pitch)
    end = _math(nt, "MINIMUM", vy, _math(nt, "SUBTRACT", 2.0, vy))
    red = None
    for at, half in STRIPES:
        k_ = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", end, at)), half - 0.0004, half + 0.0004, 1.0, 0.0)
        red = k_ if red is None else _math(nt, "MAXIMUM", red, k_)
    red = _math(nt, "MULTIPLY", red, _maprange(nt, diag, 0.0, 1.0, 0.97, 0.66))
    col = _mix(nt, red, col, _mix(nt, 1.0, col, tuple(q / w for q, w in zip(RED, rgb)), blend="MULTIPLY"))
    # hem: 14 mm turned edge''')
r('''b.inputs["Sheen Tint"].default_value = (0.75, 0.82, 0.92, 1.0)''','''_link(nt, _mix(nt, red, (0.95, 0.74, 0.40), (0.85, 0.36, 0.28)), b.inputs["Sheen Tint"])''')
r('''def wool_fibre(name="wool fibre", rgb=(0.30, 0.315, 0.335)):''','''def wool_fibre(name="wool fibre", rgb=(0.560, 0.320, 0.092), red=(0.360, 0.070, 0.050)):''')
r('''    _link(nt, _mix(nt, r, tuple(c * 0.45 for c in rgb), tuple(c * 1.25 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8''','''    on = _n(nt, "ShaderNodeAttribute", attribute_name="red").outputs["Fac"]                  # 1 on fibres rooted in the stripe
    _link(nt, _mix(nt, on, _mix(nt, r, tuple(c * 0.45 for c in rgb), tuple(c * 1.25 for c in rgb)), _mix(nt, r, tuple(c * 0.5 for c in red), tuple(c * 1.2 for c in red))),
          b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8''')
r('''(0.030, 0.032, 0.036), (0.050, 0.053, 0.058))''','''(0.085, 0.092, 0.094), (0.130, 0.139, 0.142))''')
r('''    wall_concrete()
    floor''','''    wall_concrete()
    wall_concrete("wall mint", paint=True)
    floor''')
r('''(0.225, 0.200, 0.172), (0.105, 0.088, 0.073))''','''(0.430, 0.312, 0.168), (0.215, 0.134, 0.062))''')
r('''(0.115, 0.104, 0.092), (0.055, 0.048, 0.042), dirt''','''(0.265, 0.190, 0.108), (0.130, 0.084, 0.043), dirt''')
r('''    for k, rgb in (("wall concrete", (0.19, 0.195, 0.20)), ("floor concrete", (0.135, 0.138, 0.142)), ("crate pine", (0.12, 0.105, 0.09)),
                   ("joist pine", (0.06, 0.054, 0.048)), ("cast iron", (0.07, 0.072, 0.075)), ("wool", (0.17, 0.18, 0.19)), ("grit", (0.16, 0.16, 0.16))):''',
'''    # what each surface throws back into the room: its own colour, a little purer than its average
    for k, rgb in (("wall concrete", (0.150, 0.186, 0.162)), ("wall mint", (0.215, 0.352, 0.262)), ("floor concrete", (0.142, 0.138, 0.104)),
                   ("crate pine", (0.250, 0.170, 0.084)), ("joist pine", (0.135, 0.093, 0.050)), ("cast iron", (0.115, 0.052, 0.025)),
                   ("wool", (0.380, 0.192, 0.045)), ("grit", (0.190, 0.165, 0.118))):''')
r('''rgb=(0.62, 0.78, 1.0), pane=8.5, base=1.3)''','''rgb=(0.52, 0.87, 0.95), pane=17.0, base=1.6)''')
open(p,"w").write(s)

p=D+"basement_room_set.py"
s=open(p).read()
r('''CRATE = (-0.93, -1.10, 0.44, 0.32, 0.25, 38.0)     # x, y, size x, y, z, turn''','''CRATE = (-1.42, -0.72, 0.44, 0.32, 0.25, 26.0)     # x, y, size x, y, z, turn (in front of her, clear of the moon's shaft in the frame)''')
r('''PLY, ROLL = 0.0058, 0.0250 ''','''PLY, ROLL, WOOL = 0.0064, 0.0240, 0.0088 ''')
r('''# half the gap inside a doubled layer; height from one layer to the next''','''# half the way from ply to ply inside a doubled layer; height from one layer to the next; the cloth's own thickness''')
r('''so.thickness, so.offset = 0.0056, 0.0''','''so.thickness, so.offset = WOOL, 0.0''')
r('''    c, f = mt.M["wall concrete"], mt.M["floor concrete"]''','''    c, f, p = mt.M["wall concrete"], mt.M["floor concrete"], mt.M["wall mint"]''')
r('''WY - THICK, YB + THICK, 0, TOP, c)
    _panels("wall_left_face", "y", WX0, 1, WY, YB, c, seed=8)''','''WY - THICK, YB + THICK, 0, TOP, p)
    _panels("wall_left_face", "y", WX0, 1, WY, YB, p, seed=8)                                  # the painted one''')
r('''        o = sk.box(f"joist_{n}", (YB - WY + 0.4, 0.045, 0.19), (x, (WY + YB) / 2, TOP + 0.04 + 0.095), j,''','''        o = sk.box(f"joist_{n}", (YB - WY + 0.2, 0.045, 0.19), (x, (WY + YB) / 2 + 0.1, TOP + 0.04 + 0.095), j,''')
r('''    y = WY - THICK
    k = 0
''','''    # the band board that closes the joists' ends (without it the moon lit their last few centimetres outside the wall, and
    # each gap showed as a bright slit)
    bx("band_board", WX0 - THICK, WX1 + THICK, WY - 0.045, WY - 0.004, TOP + 0.04, TOP + 0.23, j, bevel=0.002)
    y = WY - THICK
    k = 0
''')
r('''    I = np.nonzero(k)[0][near]
''','''    I = np.nonzero(k)[0][near]
    vv = np.empty(nl * 2, np.float32)
    vv = V                                                                       # each face's way along the cloth, for the stripe
''')
s=s.replace('''    vv = np.empty(nl * 2, np.float32)
    vv = V                                                                       # each face's way along the cloth, for the stripe
''','')
r('''    C, N = C.reshape(-1, 3), N.reshape(-1, 3)
''','''    first, uv = np.empty(nf, np.int32), np.empty(len(me.loops) * 2, np.float32)
    me.polygons.foreach_get("loop_start", first)
    me.uv_layers["UVMap"].data.foreach_get("uv", uv)
    along = uv.reshape(-1, 2)[first, 1]                                          # each face's way along the cloth, for the stripe
    C, N = C.reshape(-1, 3), N.reshape(-1, 3)
''')
r('''    cu.materials.append(mt.M["wool fibre"])
''','''    end = np.minimum(along[pick], CLOTH[1] - along[pick])
    red = np.max([np.abs(end - at) < half for at, half in mt.STRIPES], axis=0)
    cu.attributes.new("red", "FLOAT", "CURVE").data.foreach_set("value", red.astype(np.float32))
    cu.materials.append(mt.M["wool fibre"])
''')
open(p,"w").write(s)
