import re
P="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/house_exterior_mats.py"
s=open(P).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(s.count(a),a[:90]); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
def func(name,new):
    global s
    m=re.search(r"^def %s\(.*?(?=^(?:def |# -{10}|[A-Z_]+ = ))"%name,s,re.S|re.M); assert m,name
    s=s[:m.start()]+new.strip("\n")+"\n\n\n"+s[m.end():]

# ---- siding
func("siding",'''
def siding(name="siding", paint=(0.72, 0.52, 0.19), lap=0.2, windows=None):
    """Painted lap siding, pale yellow gone chalky: a sawtooth lap and a dark shadow line every course, board-to-board
    tone (each course is butted every 3.66 m, staggered), sun-bleached cream drifts and deeper ochre where the paint
    held, flakes gone to bare grey-brown wood low down and at the butts, rust weeping from a few nails, a red-brown
    dust band over the bottom 0.3 m, green-grey streaks under each window sill. `windows`: [(axis, a, b, sill_z, side)]
    for the streaks."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    u = _math(nt, "ADD", x, y)
    course = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, lap))
    board = _math(nt, "FLOOR", _math(nt, "ADD", _math(nt, "DIVIDE", u, 3.66), _math(nt, "MULTIPLY", course, 0.37)))
    bv = _maprange(nt, _wn(nt, course, board, 3.0), 0.0, 1.0, 0.86, 1.10)
    saw = _math(nt, "FRACT", _math(nt, "DIVIDE", z, lap))
    groove = _lines(nt, z, lap, 0.006)
    r, g, bl = paint
    deep = (r * 0.86, g * 0.76, bl * 0.58)
    pale = (min(1.0, r * 1.06), min(1.0, g * 1.18), min(1.0, bl * 1.75))
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.55, 5.0, 0.62), 0.32, 0.68, 0.0, 1.0), deep, paint)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 1.7, 5.0, 0.65), 0.44, 0.70, 0.0, 0.7), base, pale)
    base = _mix(nt, 1.0, base, bv, blend="MULTIPLY")
    warm = _maprange(nt, _wn(nt, course, board, 8.0), 0.55, 1.0, 0.0, 0.35)
    base = _mix(nt, warm, base, (r * 0.95, g * 0.80, bl * 0.75))
    chalk = _maprange(nt, _noise(nt, o, 22.0, 4.0, 0.65), 0.5, 0.78, 0.0, 0.25)
    base = _mix(nt, chalk, base, pale)
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.42)
    col = _mix(nt, streak, base, (r * 0.62, g * 0.58, bl * 0.62))
    if windows:
        acc = None
        drip = _maprange(nt, _noise(nt, o, 4.0, 3.0, 0.6, mapping=(16.0, 16.0, 0.5)), 0.35, 0.7, 0.45, 1.0)
        for axis, a, bb, sill, side in windows:
            along = x if axis == "x" else y
            lat = _band(nt, along, a + 0.02, bb - 0.02, 0.1)
            fall = _math(nt, "MULTIPLY", _maprange(nt, z, sill - 0.75, sill - 0.04, 0.0, 1.0, smooth=True),
                         _maprange(nt, z, sill - 0.04, sill, 1.0, 0.0))
            face = (_maprange(nt, y, 12.25, 12.2, 0.0, 1.0) if side == "front" else
                    _maprange(nt, x, -5.75, -5.8, 0.0, 1.0) if side == "left" else _maprange(nt, x, 5.75, 5.8, 0.0, 1.0))
            mk = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lat, fall), face)
            acc = mk if acc is None else _math(nt, "MAXIMUM", acc, mk)
        col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", acc, drip), 0.6), col, (0.22, 0.20, 0.10))
    # nails: a rust weep under a few of them, every 0.41 m along the course
    nu = _math(nt, "FRACT", _math(nt, "DIVIDE", u, 0.41))
    ncell = _math(nt, "FLOOR", _math(nt, "DIVIDE", u, 0.41))
    weep = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", nu, 0.5)), 0.0, 0.02, 1.0, 0.0),
                 _maprange(nt, saw, 0.05, 0.42, 0.35, 1.0))
    weep = _math(nt, "MULTIPLY", weep, _maprange(nt, saw, 0.42, 0.45, 1.0, 0.0))
    weep = _math(nt, "MULTIPLY", weep, _maprange(nt, _wn(nt, ncell, course, 6.0), 0.72, 0.95, 0.0, 0.8))
    col = _mix(nt, weep, col, (0.26, 0.085, 0.028))
    # flaked paint: bare weathered wood low on the wall and along the butt edges
    flake_n = _noise(nt, o, 7.0, 7.0, 0.72, mapping=(0.7, 0.7, 2.6))
    low = _maprange(nt, z, 1.0, 2.4, 0.06, 0.0, smooth=True)
    edge = _maprange(nt, saw, 0.0, 0.18, 0.035, 0.0)
    flake = _maprange(nt, _math(nt, "ADD", flake_n, _math(nt, "ADD", low, edge)), 0.655, 0.675, 0.0, 1.0)
    wood = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.7, mapping=(0.12, 0.12, 5.0)), 0.35, 0.65, 0.0, 1.0),
                (0.17, 0.115, 0.075), (0.36, 0.27, 0.19))
    col = _mix(nt, flake, col, wood)
    foot = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 6.0, 3.0, 0.6), 0.10)),
                     0.88, 1.30, 0.62, 0.0, smooth=True)
    col = _mix(nt, foot, col, (0.27, 0.155, 0.085))
    col = _mix(nt, _math(nt, "MULTIPLY", groove, 0.8), col, (0.07, 0.042, 0.025))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _math(nt, "ADD", _noise(nt, o, 6.0, 3.0, 0.6), _math(nt, "MULTIPLY", chalk, 0.8)),
                        0.3, 0.9, 0.62, 0.9), b.inputs["Roughness"])
    h = _math(nt, "ADD", saw, _math(nt, "MULTIPLY", _noise(nt, o, 140.0, 3.0, 0.6), 0.05))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", flake, 0.10))
    _bump(nt, b, h, 0.6, 0.012)
    return m
''')

# ---- shingles
rep('''    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.085, 0.087, 0.09), (0.115, 0.115, 0.118))
    col = _mix(nt, 1.0, col, tv, blend="MULTIPLY")''','''    # weathered red-brown shingles: each tab its own bake, from umber to brick to a plum grey
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.15, 0.072, 0.050), (0.25, 0.125, 0.082))
    col = _mix(nt, _maprange(nt, _wn(nt, tab, row, 11.0), 0.62, 0.70, 0.0, 0.7), col, (0.135, 0.095, 0.105))
    col = _mix(nt, _maprange(nt, _wn(nt, tab, row, 17.0), 0.80, 0.86, 0.0, 0.6), col, (0.33, 0.19, 0.12))
    col = _mix(nt, 1.0, col, tv, blend="MULTIPLY")''')
rep('col = _mix(nt, patch, col, (0.05, 0.052, 0.05))\n    worn','col = _mix(nt, patch, col, (0.085, 0.080, 0.038))\n    worn')
rep('col = _mix(nt, worn, col, (0.17, 0.17, 0.165))','col = _mix(nt, worn, col, (0.36, 0.24, 0.16))')
rep('slot), col, (0.02, 0.02, 0.022))','slot), col, (0.035, 0.020, 0.018))')
rep('col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.7), col, (0.03, 0.03, 0.03))','col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.7), col, (0.055, 0.045, 0.026))')

# ---- concrete
rep('def concrete(name="concrete", base=(0.26, 0.26, 0.255), board=0.2, top=0.75, ties=True):','def concrete(name="concrete", base=(0.34, 0.265, 0.175), board=0.2, top=0.75, ties=True, coat=None):')
rep('''    a sparse hairline crack, a dark splash band at the ground, fine pitting."""
    m, nt, b = _new(name)''','''    a sparse hairline crack, a dark splash band at the ground, fine pitting. Ochre-grey with green-grey blooms;
    `coat`: an old coat of paint over it, thinned to the grain and flaked off in maps."""
    m, nt, b = _new(name)''')
rep('''               tuple(c * 0.82 for c in base), tuple(c * 1.1 for c in base))
    col = _mix(nt, 1.0, col, bt, blend="MULTIPLY")
    joint''','''               tuple(c * 0.74 for c in base), tuple(c * 1.15 for c in base))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.3, 4.0, 0.6), 0.46, 0.68, 0.0, 0.55), col, (0.20, 0.215, 0.145))
    flake = None
    if coat is not None:
        cr, cg, cb = coat
        cc = _mix(nt, _maprange(nt, _noise(nt, o, 1.9, 5.0, 0.65), 0.32, 0.68, 0.0, 1.0), (cr * 0.72, cg * 0.76, cb * 0.80),
                  (cr * 1.35, cg * 1.22, cb * 1.15))
        fn = _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 2.6, 7.0, 0.68), 0.75),
                   _math(nt, "MULTIPLY", _noise(nt, o, 17.0, 5.0, 0.7), 0.25))
        fn = _math(nt, "ADD", fn, _maprange(nt, z, 0.05, 0.5, 0.085, 0.0, smooth=True))
        flake = _maprange(nt, fn, 0.525, 0.540, 1.0, 0.0)                       # 1 where the paint still holds
        halo = _math(nt, "MULTIPLY", _maprange(nt, fn, 0.49, 0.525, 0.0, 1.0), flake)
        cc = _mix(nt, _math(nt, "MULTIPLY", halo, 0.45), cc, (0.44, 0.42, 0.32))
        col = _mix(nt, _math(nt, "MULTIPLY", flake, 0.94), col, cc)
    col = _mix(nt, 1.0, col, bt, blend="MULTIPLY")
    joint''')
rep('_math(nt, "MULTIPLY", tie, 0.8), col, (0.06, 0.06, 0.06))','_math(nt, "MULTIPLY", tie, 0.8), col, (0.095, 0.045, 0.025))')
rep('''    col = _mix(nt, stain, col, tuple(c * 0.5 for c in base))
    crack''','''    col = _mix(nt, stain, col, (0.135, 0.095, 0.052))
    crack''')
rep('_math(nt, "MULTIPLY", crack, 0.9), col, (0.03, 0.03, 0.03))','_math(nt, "MULTIPLY", crack, 0.9), col, (0.042, 0.028, 0.020))')
rep('col = _mix(nt, splash, col, (0.095, 0.09, 0.082))','col = _mix(nt, splash, col, (0.22, 0.118, 0.062))')
rep('''    if tie is not None:
        h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", tie, 1.2))
''','''    if tie is not None:
        h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", tie, 1.2))
    if flake is not None:
        h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", flake, 0.7))
''')

# ---- stoop
rep('base=(0.27, 0.268, 0.258), top=0.73)','base=(0.36, 0.285, 0.195), top=0.73)')
rep('col = _mix(nt, grime, col, (0.11, 0.108, 0.1))','col = _mix(nt, grime, col, (0.17, 0.150, 0.095))')
rep('col = _mix(nt, path, col, (0.12, 0.118, 0.112))','col = _mix(nt, path, col, (0.22, 0.13, 0.075))')
rep('col = _mix(nt, wall, col, (0.09, 0.09, 0.085))','col = _mix(nt, wall, col, (0.13, 0.092, 0.055))')
rep('col, (0.035, 0.035, 0.033))\n    # the nosing','col, (0.045, 0.030, 0.022))\n    # the nosing')
rep('col = _mix(nt, chip, col, (0.36, 0.355, 0.34))','col = _mix(nt, chip, col, (0.50, 0.42, 0.31))')
rep('col = _mix(nt, seam, col, (0.05, 0.05, 0.048))','col = _mix(nt, seam, col, (0.075, 0.048, 0.030))')

# ---- painted wood
rep('''               tuple(c * 0.85 for c in rgb), tuple(min(1, c * 1.1) for c in rgb))
    chalk = _maprange(nt, _noise(nt, o, 30.0, 4.0, 0.65), 0.55, 0.8, 0.0, 0.15)
    col = _mix(nt, chalk, col, tuple(min(1, c * 1.25 + 0.02) for c in rgb))''','''               tuple(c * k for c, k in zip(rgb, (0.82, 0.76, 0.70))), tuple(min(1, c * 1.1) for c in rgb))
    chalk = _maprange(nt, _noise(nt, o, 30.0, 4.0, 0.65), 0.55, 0.8, 0.0, 0.2)
    col = _mix(nt, chalk, col, tuple(min(1, c * 1.25 + 0.02) for c in rgb))
    dirt = _maprange(nt, _noise(nt, o, 5.0, 6.0, 0.7, mapping=(3.0, 3.0, 0.6)), 0.54, 0.74, 0.0, 0.45)
    col = _mix(nt, dirt, col, tuple(c * k for c, k in zip(rgb, (0.60, 0.50, 0.42))))''')
rep('_math(nt, "MULTIPLY", rub, 0.75), col, (0.16, 0.165, 0.17))','_math(nt, "MULTIPLY", rub, 0.75), col, (0.40, 0.235, 0.15))')

# ---- pole wood
rep('(0.07, 0.065, 0.058), (0.13, 0.12, 0.105))\n    col = _mix(nt, cracks, col, (0.02, 0.02, 0.02))','(0.10, 0.060, 0.038), (0.25, 0.170, 0.110))\n    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.5, 0.7, 0.0, 0.6), col, (0.23, 0.205, 0.180))\n    col = _mix(nt, cracks, col, (0.030, 0.018, 0.013))')
# ---- hall floor
rep('(0.07, 0.066, 0.06), (0.12, 0.112, 0.1))','(0.22, 0.105, 0.042), (0.42, 0.225, 0.095))')
rep('_math(nt, "MULTIPLY", gap, 0.85), col, (0.015, 0.014, 0.013))','_math(nt, "MULTIPLY", gap, 0.85), col, (0.030, 0.015, 0.008))')
rep('col = _mix(nt, worn, col, (0.14, 0.14, 0.135))','col = _mix(nt, worn, col, (0.36, 0.25, 0.15))')
# ---- coir
rep('(0.035, 0.033, 0.03), (0.07, 0.066, 0.058))','(0.12, 0.062, 0.025), (0.27, 0.155, 0.062))')
rep('_math(nt, "MULTIPLY", edge, 0.7), col, (0.022, 0.022, 0.022))','_math(nt, "MULTIPLY", edge, 0.7), col, (0.045, 0.030, 0.024))')

# ---- ground
rep('def ground(name="ground", tint=(0.2, 0.182, 0.152)):','def ground(name="ground", tint=(0.40, 0.235, 0.125)):')
rep('"""Dry high-desert lot: tan-grey dusty dirt,','"""Dry high-desert lot: red-brown and ochre dirt,')
rep('col = _mix(nt, big, (0.14, 0.138, 0.13), tint)\n    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.8), col, (0.07, 0.068, 0.062))','col = _mix(nt, big, (0.27, 0.135, 0.072), tint)\n    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.75), col, (0.155, 0.085, 0.050))')
rep('_math(nt, "MULTIPLY", crust, 0.3), col, (0.23, 0.215, 0.19))','_math(nt, "MULTIPLY", crust, 0.4), col, (0.50, 0.335, 0.190))')
rep('pc = _mix(nt, cs.outputs[1], (0.1, 0.098, 0.092), (0.27, 0.26, 0.24))','pc = _mix(nt, cs.outputs[1], (0.155, 0.095, 0.075), (0.52, 0.40, 0.28))\n    pc = _mix(nt, _maprange(nt, cs.outputs[2], 0.70, 0.75, 0.0, 0.8), pc, (0.20, 0.215, 0.235))')
rep('col = _mix(nt, _maprange(nt, fine, 0.6, 1.0, 0.0, 0.12), col, (0.05, 0.05, 0.046))','col = _mix(nt, _maprange(nt, fine, 0.6, 1.0, 0.0, 0.12), col, (0.085, 0.048, 0.030))')
rep('_mix(nt, straw, (0.075, 0.07, 0.058), (0.13, 0.118, 0.092))','_mix(nt, straw, (0.20, 0.135, 0.050), (0.50, 0.345, 0.135))')
# ---- gravel
rep('def gravel(name="gravel", base=(0.2, 0.195, 0.182), scale=28.0):','def gravel(name="gravel", base=(0.32, 0.185, 0.115), scale=28.0):')
rep('''    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.45 for c in base))
    gap''','''    # red-brown cinder: brick, tan and a few slate-blue stones
    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.45 for c in base))
    col = _mix(nt, _maprange(nt, cs.outputs[1], 0.66, 0.70, 0.0, 0.85), col, (0.50, 0.355, 0.215))
    col = _mix(nt, _maprange(nt, cs.outputs[2], 0.80, 0.84, 0.0, 0.85), col, (0.170, 0.190, 0.225))
    gap''')
rep('_math(nt, "MULTIPLY", gap, 0.85), col, (0.035, 0.035, 0.033))','_math(nt, "MULTIPLY", gap, 0.85), col, (0.055, 0.030, 0.022))')
rep('0.0, 0.3), col, (0.27, 0.26, 0.245))','0.0, 0.3), col, (0.42, 0.29, 0.19))')
rep('col = _mix(nt, dirt, col, (0.15, 0.14, 0.125))','col = _mix(nt, dirt, col, (0.34, 0.190, 0.105))')
rep('col = _mix(nt, road, col, (0.06, 0.06, 0.058))','col = _mix(nt, road, col, (0.080, 0.068, 0.070))')
# ---- drive
rep('(0.13, 0.125, 0.112), (0.2, 0.185, 0.16))','(0.29, 0.155, 0.088), (0.43, 0.265, 0.155))')
rep('_mix(nt, cs.outputs[1], (0.09, 0.088, 0.082), (0.26, 0.25, 0.23))','_mix(nt, cs.outputs[1], (0.17, 0.095, 0.070), (0.50, 0.375, 0.255))')
rep('_math(nt, "MULTIPLY", rut, 0.65), col, (0.075, 0.072, 0.066))','_math(nt, "MULTIPLY", rut, 0.65), col, (0.165, 0.088, 0.052))')
# ---- asphalt
rep('(0.045, 0.046, 0.047), (0.1, 0.1, 0.098))','(0.030, 0.037, 0.050), (0.078, 0.090, 0.112))')
rep('_math(nt, "MULTIPLY", chip, 0.7), col, (0.16, 0.158, 0.152))','_math(nt, "MULTIPLY", chip, 0.7), col, (0.26, 0.205, 0.150))')
rep('col = _mix(nt, patch, col, (0.04, 0.04, 0.041))','col = _mix(nt, patch, col, (0.026, 0.032, 0.046))')
rep('col = _mix(nt, tracks, col, (0.13, 0.13, 0.128))','col = _mix(nt, tracks, col, (0.120, 0.128, 0.145))')
rep('col, (0.4, 0.41, 0.41))','col, (0.66, 0.62, 0.50))')
rep('col = _mix(nt, crum, col, (0.13, 0.125, 0.115))','col = _mix(nt, crum, col, (0.29, 0.165, 0.100))')

# ---- grass
func("grass",'''
def grass(name, root, mid, tip, translucent=0.3, rust=(0.44, 0.185, 0.075), bleach=(0.80, 0.66, 0.40), head=None):
    """Dry grass blades: per-blade tone (attribute "tone") from a rust-brown through the plant's own gold to bleached
    straw, dark at the root, paler toward the tip (attribute "h"), translucent, so the blades glow against a low
    light. `head` (rgb, from h): the flower or seed heads at the tips (rabbitbrush's old gold)."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    ht = _n(nt, "ShaderNodeAttribute")
    ht.attribute_name = "h"
    t, h = at.outputs["Fac"], ht.outputs["Fac"]
    col = _mix(nt, t, tuple(c * 0.75 for c in mid), tuple(min(1, c * 1.2) for c in mid))
    if rust is not None:
        col = _mix(nt, _maprange(nt, t, 0.22, 0.04, 0.0, 0.85), col, rust)
    if bleach is not None:
        col = _mix(nt, _maprange(nt, t, 0.78, 0.96, 0.0, 0.85), col, bleach)
    col = _mix(nt, _maprange(nt, h, 0.5, 1.0, 0.0, 0.65), col, tip)
    if head is not None:
        col = _mix(nt, _maprange(nt, h, head[1], head[1] + 0.14, 0.0, 0.95), col, head[0])
    col = _mix(nt, _maprange(nt, h, 0.0, 0.32, 0.9, 0.0), col, root)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.3
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    _link(nt, col, tl.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = translucent
    out = nt.nodes["Material Output"]
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m
''')
rep('col = _mix(nt, _maprange(nt, hh.outputs["Fac"], 0.0, 0.45, 0.75, 0.0), col, (0.03, 0.028, 0.025))','col = _mix(nt, _maprange(nt, hh.outputs["Fac"], 0.0, 0.45, 0.75, 0.0), col, (0.085, 0.052, 0.030))')
rep('return grass(name, (0.03, 0.03, 0.028),','return grass(name, (0.06, 0.045, 0.02),')
rep('col = _mix(nt, at.outputs["Fac"], (0.08, 0.078, 0.074), (0.3, 0.29, 0.27))\n    col = _mix(nt, _maprange(nt, _noise(nt, o, 40.0, 4.0, 0.6), 0.4, 0.7, 0.0, 0.4), col, (0.05, 0.05, 0.048))','col = _mix(nt, at.outputs["Fac"], (0.20, 0.095, 0.062), (0.52, 0.39, 0.27))\n    col = _mix(nt, _maprange(nt, _wn(nt, at.outputs["Fac"], 2.0, 5.0), 0.62, 0.66, 0.0, 0.8), col, (0.20, 0.215, 0.24))\n    col = _mix(nt, _maprange(nt, _noise(nt, o, 40.0, 4.0, 0.6), 0.4, 0.7, 0.0, 0.4), col, (0.075, 0.048, 0.036))')

# ---- glass, blinds, metal, tank
rep('pb.inputs["Base Color"].default_value = (0.9, 0.92, 0.93, 1)','pb.inputs["Base Color"].default_value = (0.86, 0.94, 0.92, 1)')
rep('df.inputs["Color"].default_value = (0.34, 0.335, 0.32, 1)','df.inputs["Color"].default_value = (0.36, 0.30, 0.215, 1)')
rep('tl.inputs["Color"].default_value = (0.55, 0.53, 0.5, 1)','tl.inputs["Color"].default_value = (0.58, 0.52, 0.42, 1)')
rep('col = _mix(nt, g, (0.32, 0.32, 0.31), (0.05, 0.05, 0.05))','col = _mix(nt, g, (0.60, 0.51, 0.35), (0.10, 0.065, 0.040))')
rep('''        col = _mix(nt, st, col, tuple(c * 0.6 for c in rgb))
    col = _mix(nt, _maprange(nt, z, 0.3, -0.6, 0.0, 0.6), col, (0.06, 0.058, 0.054))''','''        col = _mix(nt, st, col, tuple(c * k for c, k in zip(rgb, (0.75, 0.58, 0.50))))
        rn = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 1.1, 6.0, 0.7, mapping=(1.0, 1.0, 0.45)), 0.54, 0.66, 0.0, 0.9), rust)
        col = _mix(nt, rn, col, (0.28, 0.095, 0.035))
    col = _mix(nt, _maprange(nt, z, 0.3, -0.6, 0.0, 0.6), col, (0.18, 0.100, 0.058))''')
rep('rough=(0.4, 0.6), metal=0.6, streaks=True):','rough=(0.4, 0.6), metal=0.6, streaks=True, rust=0.35):')
rep('(0.36, 0.37, 0.37), (0.46, 0.47, 0.47))','(0.58, 0.55, 0.44), (0.74, 0.71, 0.58))')
rep('col = _mix(nt, st, col, (0.22, 0.22, 0.215))','col = _mix(nt, st, col, (0.36, 0.17, 0.07))')
rep('0.6), col, (0.12, 0.118, 0.11))\n    _link(nt, col, b.inputs["Base Color"])\n    b.inputs["Roughness"].default_value = 0.4','0.6), col, (0.26, 0.145, 0.080))\n    _link(nt, col, b.inputs["Base Color"])\n    b.inputs["Roughness"].default_value = 0.4')

# ---- hills
func("hills",'''
def hills(name, rgb):
    """Distant hills: red-brown earth and rock in drifts, ochre grass on the shoulders, plum-dark draws (the aerial haze
    is added by hills_haze per layer)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.01, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0),
               tuple(c * 0.62 for c in rgb), tuple(c * 1.25 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.0045, 5.0, 0.62), 0.48, 0.62, 0.0, 0.75), col, (0.46, 0.31, 0.13))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.03, 6.0, 0.65), 0.52, 0.68, 0.0, 0.7), col, (0.115, 0.072, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _noise(nt, o, 0.02, 6.0, 0.62), 0.7, 9.0)
    return m
''')
rep('''    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*fog_rgb, 1)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, src, mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    m["hazed"] = True
    return m''','''    em = _n(nt, "ShaderNodeEmission", name="haze_rgb")
    em.inputs["Color"].default_value = (*fog_rgb, 1)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, src, mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    m["hazed"] = True
    return m''')

# haze: one shared group, set per time
a=s.index("def haze_wrap("); b_=s.index("# ---------------------------------------------------------------- all of them")
s=s[:a]+'''def haze_group():
    """Aerial perspective without a volume, one node group for every surface: camera rays fade toward the air's colour
    with distance, f = k (1 - exp(-(d - d0) / dd)). Nothing nearer than d0 (the road_far lens to the house) changes, so
    the house stands clear of the hazed valley behind it. Light bounces are untouched. set_time() sets the air."""
    g = bpy.data.node_groups.get("house air")
    if g is not None:
        return g
    g = bpy.data.node_groups.new("house air", "ShaderNodeTree")
    g.interface.new_socket(name="Surface", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket(name="Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    lp = _n(g, "ShaderNodeLightPath")
    d = _math(g, "MAXIMUM", _math(g, "SUBTRACT", lp.outputs["Ray Length"], 900.0), 0.0)
    e = _math(g, "EXPONENT", _math(g, "DIVIDE", d, -1600.0))
    k = _n(g, "ShaderNodeValue", name="air_k")
    k.outputs[0].default_value = 0.9
    f = _math(g, "MULTIPLY", _math(g, "MULTIPLY", _math(g, "SUBTRACT", 1.0, e), k.outputs[0]), lp.outputs["Is Camera Ray"])
    em = _n(g, "ShaderNodeEmission", name="air_rgb")
    mx = _n(g, "ShaderNodeMixShader")
    _link(g, f, mx.inputs[0])
    _link(g, gi.outputs[0], mx.inputs[1])
    _link(g, em.outputs[0], mx.inputs[2])
    _link(g, mx.outputs[0], go.inputs[0])
    return g


NO_HAZE = ("street lens", "far window", "far lamp", "bar white", "bar blue", "basement glass", "phone screen")


def haze_all():
    for m in list(M.values()):
        nt = m.node_tree
        if m.name.split(".")[0] in NO_HAZE or m.get("hazed"):
            continue
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        if not out.inputs["Surface"].links:
            continue
        src = out.inputs["Surface"].links[0].from_socket
        gn = _n(nt, "ShaderNodeGroup")
        gn.node_tree = haze_group()
        _link(nt, src, gn.inputs[0])
        _link(nt, gn.outputs[0], out.inputs["Surface"])
        m["hazed"] = True


# the air: (valley colour, its share far off), then each ridge layer's own colour, near to far
AIR = @AIR@


def set_time(time):
    (rgb, k), layers = AIR[time]
    g = haze_group()
    g.nodes["air_rgb"].inputs["Color"].default_value = (*rgb, 1)
    g.nodes["air_k"].outputs[0].default_value = k
    for i, c in enumerate(layers):
        m = M.get(f"hills{i}")
        if m is not None:
            m.node_tree.nodes["haze_rgb"].inputs["Color"].default_value = (*c, 1)


# ---------------------------------------------------------------- sky (house_exterior_sky, built at render time)
def _toward(x, y, elev):
    n, e = math.hypot(x, y), math.radians(elev)
    return (x / n * math.cos(e), y / n * math.cos(e), math.sin(e))


# one direction for the low sun and the low moon (west-south-west, behind the wide camera's left shoulder), so the
# door's night and afternoon frames carry the same porch shadow
SUN_DIR = _toward(-0.80, -0.60, 17.0)
MOON_DIR = _toward(-0.80, -0.60, 18.0)
SKY = @SKY@


def build_world(world, time, camera=None, star_r=0.0007):
    sky.build_world(world, SKY["road_far"] if (time == "night" and camera == "road_far") else SKY[time], star_r)


'''+s[b_:]
s=s.replace('import bpy  # noqa: F401\n\nM = {}','import math\n\nimport bpy  # noqa: F401\n\nimport house_exterior_sky as sky\n\nM = {}',1)

# ---- the palette
rep('AMBER = (1.0, 0.42, 0.07)\nCOLD = (0.84, 0.92, 1.0)            # the streetlamp: a cold LED white (about 7000 K), never warm','AMBER = (1.0, 0.30, 0.03)            # the signal: the film\'s one deep orange, only in the AMBER=1 frames\nLAMP = (1.0, 0.74, 0.44)             # the streetlamp: an old lamp\'s pale gold, never the signal\'s orange')
i=s.index("def materials(time):"); 
s=s[:i]+'''def materials():
    M.clear()
    M["siding"] = siding(windows=FRONT_WINDOWS)
    M["siding_far"] = siding("siding far", paint=(0.42, 0.20, 0.15))
    M["siding_far2"] = siding("siding far 2", paint=(0.62, 0.36, 0.27), lap=0.25)       # the hip house: a dusty rose
    M["trim"] = painted_wood("trim paint", (0.80, 0.71, 0.52))
    M["post_paint"] = painted_wood("post paint", (0.80, 0.71, 0.52), scuff_z=1.05)
    M["door"] = painted_wood("door paint", (0.37, 0.058, 0.026), rough=(0.38, 0.6), wear_at=(0.365, -0.09, 0.13))
    M["door_panel"] = painted_wood("door panel paint", (0.34, 0.050, 0.023), rough=(0.38, 0.6))
    M["door_far"] = painted_wood("door far", (0.10, 0.23, 0.25))
    M["roof"] = shingles()
    M["concrete"] = concrete(coat=(0.175, 0.275, 0.235))                 # an old sage-green coat, flaking to ochre
    M["concrete_far"] = concrete("concrete far", ties=False)
    M["ground"] = ground()
    M["gravel"] = gravel()
    M["drive"] = drive()
    M["asphalt"] = asphalt()
    M["pole"] = pole_wood()
    M["post_wood"] = pole_wood("post wood")
    M["tpost"] = pbr("t-post steel", (0.075, 0.120, 0.075), rough=(0.45, 0.7), metal=0.4, nscale=20.0, cvar=0.35)
    M["wire"] = pbr("fence wire", (0.46, 0.38, 0.30), rough=(0.18, 0.3), metal=1.0, nscale=30.0)
    M["line"] = pbr("power line", (0.030, 0.034, 0.046), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    M["insulator"] = pbr("insulator", (0.13, 0.30, 0.31), rough=(0.1, 0.2), nscale=30.0)
    M["galv"] = pbr("galvanised", (0.40, 0.42, 0.43), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.2)
    M["dark_metal"] = pbr("dark metal", (0.062, 0.040, 0.030), rough=(0.4, 0.6), metal=0.5, nscale=12.0, cvar=0.35)
    M["grass"] = grass("dry grass", (0.085, 0.055, 0.022), (0.55, 0.36, 0.115), (0.82, 0.61, 0.27))
    M["grass_dark"] = grass("dry grass shade", (0.045, 0.050, 0.020), (0.37, 0.30, 0.095), (0.66, 0.51, 0.215))
    M["cheat"] = grass("cheatgrass", (0.13, 0.070, 0.030), (0.52, 0.275, 0.105), (0.74, 0.50, 0.225), rust=(0.42, 0.13, 0.055))
    M["rabbit"] = grass("rabbitbrush", (0.075, 0.075, 0.028), (0.235, 0.265, 0.085), (0.42, 0.36, 0.10), rust=None, bleach=None,
                        head=((0.80, 0.49, 0.045), 0.70))
    M["sprig"] = grass("sage sprigs", (0.10, 0.075, 0.045), (0.285, 0.340, 0.235), (0.52, 0.575, 0.435), rust=None, bleach=None)
    # sagebrush is silver green: lighter than the dirt's dark patches, so it never reads as holes in the ground
    M["sage"] = shrub("sage", (0.150, 0.195, 0.125), (0.375, 0.430, 0.315), translucent=0.12)
    M["sage_far"] = shrub("sage far", (0.150, 0.180, 0.110), (0.345, 0.375, 0.250), translucent=0.1, leaf=25.0)
    M["rabbit_far"] = shrub("rabbitbrush far", (0.30, 0.225, 0.055), (0.66, 0.44, 0.085), translucent=0.1, leaf=25.0)
    M["juniper"] = shrub("juniper", (0.028, 0.055, 0.026), (0.075, 0.125, 0.055), translucent=0.0, leaf=8.0)
    M["stone"] = stone()
    M["pane"] = pbr("dark pane", (0.008, 0.013, 0.020), rough=(0.04, 0.1), nscale=1.5, cvar=0.2, spec=0.9)
    M["blinds"] = blinds()
    M["bglass"] = dusty_glass()
    M["base_dark"] = pbr("basement walls", (0.090, 0.150, 0.140), rough=(0.85, 0.97), nscale=5.0, cvar=0.3, bump=0.3)
    M["joist"] = painted_wood("joist wood", (0.30, 0.185, 0.095), rough=(0.85, 0.95))
    M["interior"] = pbr("interior wall", (0.52, 0.47, 0.29), rough=(0.8, 0.95), nscale=3.0, cvar=0.14)
    M["floor_in"] = hall_floor()
    M["phone_body"] = pbr("phone body", (0.012, 0.012, 0.015), rough=(0.35, 0.45), nscale=40.0)
    M["phone_screen"] = emit("phone screen", AMBER, 6.0, sampling="NONE")
    # vehicles
    M["car_dark"] = car_paint("car paint dark", (0.020, 0.062, 0.050))      # bottle green, the road stage's vehicle
    M["car_white"] = pbr("car paint white", (0.74, 0.70, 0.60), rough=(0.2, 0.3), nscale=2.0, cvar=0.03, coat=1.0)
    M["car_glass"] = pbr("car glass", (0.004, 0.006, 0.009), rough=(0.02, 0.05), nscale=2.0, spec=1.0)
    M["tyre"] = pbr("tyre", (0.020, 0.018, 0.018), rough=(0.75, 0.9), nscale=20.0, bump=0.2, bscale=200.0)
    M["rim"] = pbr("rim", (0.30, 0.30, 0.30), rough=(0.3, 0.45), metal=1.0, nscale=20.0)
    M["plastic"] = pbr("black trim", (0.015, 0.016, 0.019), rough=(0.5, 0.7), nscale=10.0)
    M["lens_off"] = pbr("lamp lens off", (0.09, 0.08, 0.06), rough=(0.05, 0.1), nscale=5.0, spec=0.9)
    M["plate"] = pbr("blank plate", (0.42, 0.40, 0.33), rough=(0.4, 0.5), nscale=20.0)
    M["bar_white"] = light_bar("bar white", (0.86, 0.92, 1.0), 28.0)
    M["bar_blue"] = light_bar("bar blue", (0.08, 0.28, 1.0), 70.0)
    M["bar_housing"] = pbr("bar housing", (0.02, 0.02, 0.022), rough=(0.3, 0.4), nscale=10.0)
    # lamps
    M["streetlens"] = emit("street lens", LAMP, 90.0, sampling="FRONT")
    M["porch_globe"] = pbr("porch globe off", (0.52, 0.47, 0.36), rough=(0.15, 0.25), nscale=10.0, spec=0.7)
    # neighbours, lot dressing
    M["mobile"] = ribbed_metal("mobile home skin", (0.30, 0.52, 0.50), pitch=0.1, axis="z", rough=(0.45, 0.6), metal=0.2)
    M["skirting"] = ribbed_metal("mobile skirting", (0.44, 0.37, 0.25), pitch=0.08, axis="u", rough=(0.6, 0.75), metal=0.0)
    M["corrugated"] = ribbed_metal("corrugated", (0.36, 0.115, 0.060), pitch=0.076, axis="u", rough=(0.4, 0.6), metal=0.25, rust=0.8)
    M["tank"] = tank_paint()
    M["can"] = ribbed_metal("trash can", (0.40, 0.42, 0.43), pitch=0.09, axis="z", rough=(0.4, 0.6), metal=0.85, rust=0.5)
    # far
    M["hills"] = hills("hills", HILL)
    M["mat"] = coir()
    M["stoop"] = stoop()
    return M


HILL = (0.255, 0.125, 0.080)
'''
import sys; sys.path.insert(0,"$WORK/ext")
import specs2 as sp
from specs import L
def fmt(d,ind=4):
    out=[]
    for k,v in d.items():
        if k=="sun": v="@"
        if isinstance(v,dict): t="dict("+", ".join(f"{a}={c!r}" for a,c in v.items())+")"
        else: t=repr(v)
        out.append(f"{k}={t}")
    return out
def spec(name,sun):
    lines=[l.replace("sun='@'","sun="+sun) for l in fmt(sp.SKY[name])]
    import textwrap
    txt=",\n".join("        "+l for l in lines)
    return "dict(\n"+txt+")"
SKYT="{\n    # 1 November, late: a deep blue sky, white heaped cloud lit from the left, a warm pale rim on the plain\n    \"afternoon\": "+spec("house_day","SUN_DIR")+",\n    # a clear teal-blue night with a low moon behind the camera: thin moonlit cloud, stars, a paler band on the hills\n    \"night\": "+spec("house_night","MOON_DIR")+",\n    # the same night down the 135 mm lens, which sees only the lowest eight degrees of it: the same colours, closed up\n    \"road_far\": "+spec("house_far","MOON_DIR")+",\n}"
AIRT=("{\n    \"night\": ((%s, 0.90), (%s,\n                                                           %s,\n                                                           %s)),\n"%(L("1f4a66"),L("26345c"),L("27527a"),L("2b6c86"))
     +"    \"afternoon\": ((%s, 0.80), (%s,\n                                                               %s,\n                                                               %s)),\n}"%(L("a8b4bc"),L("8f7f92"),L("8f97b4"),L("9fb6c8")))
s=s.replace("@SKY@",SKYT).replace("@AIR@",AIRT)
open(P,"w").write(s)
