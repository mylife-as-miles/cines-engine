p="$WORK/bsmt/new/basement_room_mats.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# ---- walls
r('''def wall_concrete(name="wall concrete", base=(0.225, 0.23, 0.236), win=(-1.95, -1.15, 1.80), wall_y=-2.1):''',
'''def wall_concrete(name="wall concrete", base=(0.150, 0.212, 0.203), win=(-1.95, -1.15, 1.80), wall_y=-2.1, paint=False):''')
r('''runs from the top and under the window sill, tide marks, lime bloom, a damp foot with a broken line of salts."""''',
'''runs from the top and under the window sill, tide marks, lime bloom, a damp foot with a broken line of salts. The
    concrete is green-blue where the damp sits in it and ochre-grey where it has dried out. paint: the same wall under an
    old coat of mint-green, most of it still on, flaking off to a cream undercoat and the bare concrete."""''')
r('''    lime = _maprange(nt, _noise(nt, o, 2.3, 6.0, 0.7, offset=(9.0, 4.0, 2.0)), 0.56, 0.74, 0.0, 0.42)
    col = _mix(nt, lime, col, (0.37, 0.38, 0.385))''',
'''    # dried-out ground: ochre-grey, in wide ragged fields
    dry = _maprange(nt, _noise(nt, o, 0.80, 7.0, 0.62, offset=(5.2, 1.4, 8.8)), 0.45, 0.60, 0.0, 0.88, smooth=True)
    col = _mix(nt, dry, col, _mix(nt, _maprange(nt, blot, 0.30, 0.72, 0.0, 1.0), (0.330, 0.245, 0.128), (0.200, 0.142, 0.072)))
    lime = _maprange(nt, _noise(nt, o, 2.3, 6.0, 0.7, offset=(9.0, 4.0, 2.0)), 0.56, 0.74, 0.0, 0.40)
    col = _mix(nt, lime, col, (0.36, 0.385, 0.325))''')
r('''_mix(nt, tone, (0.86, 0.86, 0.86), (1.10, 1.10, 1.10)), blend="MULTIPLY")
    # tide''','''_mix(nt, tone, (0.80, 0.89, 0.93), (1.15, 1.07, 0.98)), blend="MULTIPLY")
    # tide''')
r('''col = _mix(nt, _maprange(nt, tide, 0.55, 0.62, 0.0, 0.30, smooth=True), col, dark(0.60))
    col = _mix(nt, _math(nt, "MULTIPLY", ring, 0.20), col, dark(0.45))''',
'''stain = (0.058, 0.098, 0.088)
    col = _mix(nt, _maprange(nt, tide, 0.55, 0.62, 0.0, 0.46, smooth=True), col, stain)
    col = _mix(nt, _math(nt, "MULTIPLY", ring, 0.38), col, (0.120, 0.078, 0.036))''')
r('''col = _mix(nt, _math(nt, "MULTIPLY", leak, 0.42), col, dark(0.58))''','''col = _mix(nt, _math(nt, "MULTIPLY", leak, 0.46), col, (0.165, 0.112, 0.055))''')
r('''    # air holes
    big =''','''    # the ties' stubs have rusted: a brown weep below some of the holes
    weep = None
    for zt in (0.58, 1.60):
        under = _math(nt, "SUBTRACT", zt, z)
        k = _mul(nt, _maprange(nt, under, -0.004, 0.006, 0.0, 1.0), _maprange(nt, under, 0.02, 0.46, 1.0, 0.0, smooth=True))
        weep = k if weep is None else _math(nt, "MAXIMUM", weep, k)
    sway = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, o, 6.0, 3.0, 0.6), 0.5), 0.030)
    weep = _mul(nt, weep, _maprange(nt, _math(nt, "ABSOLUTE", _add(nt, du, sway)), 0.004, 0.017, 1.0, 0.0, smooth=True),
                _maprange(nt, _wn(nt, _math(nt, "FLOOR", _math(nt, "MULTIPLY", s, 2.0)), row, 4.4), 0.35, 0.55, 0.0, 1.0),
                _maprange(nt, _noise(nt, p, 1.0, 5.0, 0.65, mapping=(60.0, 0.02, 2.2)), 0.36, 0.60, 0.25, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", weep, 0.62), col, (0.150, 0.062, 0.026))
    # air holes
    big =''')
r('''    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.50), col, dark(0.46))
    col = _mix(nt, _math(nt, "MULTIPLY", salt, 0.42), col, (0.40, 0.41, 0.415))''',
'''    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.62), col, (0.054, 0.088, 0.072))
    alga = _mul(nt, wet, _maprange(nt, _noise(nt, o, 4.2, 7.0, 0.70, offset=(3.0, 9.0, 5.0)), 0.48, 0.62, 0.0, 0.70))
    col = _mix(nt, alga, col, (0.066, 0.120, 0.050))
    col = _mix(nt, _math(nt, "MULTIPLY", salt, 0.45), col, (0.42, 0.42, 0.35))''')
r('''    col = _mix(nt, top, col, dark(0.46))
    col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.62), col, dark(0.34))
''','''    col = _mix(nt, top, col, (0.062, 0.100, 0.092))
    col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.62), col, _mix(nt, _maprange(nt, _noise(nt, p, 1.0, 2.0, 0.5, mapping=(11.0, 0.02, 0.1)), 0.50, 0.60, 0.0, 1.0),
                                                              (0.050, 0.078, 0.070), (0.115, 0.054, 0.025)))
''')
r('''    _link(nt, col, b.inputs["Base Color"])
    rough = _add(nt, _maprange(nt, blot, 0.3, 0.7, 0.78, 0.94), _math(nt, "MULTIPLY", wet, -0.26))
    _link(nt, rough, b.inputs["Roughness"])
''','''    rough = _add(nt, _maprange(nt, blot, 0.3, 0.7, 0.78, 0.94), _math(nt, "MULTIPLY", wet, -0.26))
''')
r('''    n1 = _bump(nt, None, h, 0.75, 0.0024)
    _bump(nt, b, grit, 0.32, 0.0007, normal=n1)
    return m


def floor''','''    if paint:
        # the loss: ragged fields, worse at the damp foot, under the joists and along the joints; small chips around them
        loss = _add(nt, _noise(nt, o, 1.55, 10.0, 0.60, offset=(4.0, 2.5, 7.0)), _maprange(nt, z, 0.0, 0.62, 0.150, 0.0), _maprange(nt, z, 1.95, 2.34, 0.0, 0.055),
                    _math(nt, "MULTIPLY", leak, 0.035))
        chip = _add(nt, _noise(nt, o, 9.5, 7.0, 0.62, offset=(1.0, 5.0, 2.0)), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", loss, 0.5), 0.55))
        off = _math(nt, "MAXIMUM", _maprange(nt, loss, 0.5480, 0.5520, 0.0, 1.0), _maprange(nt, chip, 0.672, 0.682, 0.0, 1.0))
        bare = _math(nt, "MAXIMUM", _maprange(nt, loss, 0.5600, 0.5640, 0.0, 1.0), _maprange(nt, chip, 0.694, 0.704, 0.0, 1.0))
        age = _noise(nt, o, 1.1, 5.0, 0.6, offset=(8.0, 3.0, 1.0))
        mint = _mix(nt, _maprange(nt, age, 0.34, 0.66, 0.0, 1.0), (0.205, 0.420, 0.310), (0.330, 0.540, 0.410))
        mint = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 6.0, 0.66, offset=(2.0, 2.0, 6.0)), 0.52, 0.72, 0.0, 0.50), mint, (0.390, 0.440, 0.230))   # yellowed
        roll = _noise(nt, p, 1.0, 4.0, 0.6, mapping=(150.0, 0.02, 9.0))
        mint = _mix(nt, _maprange(nt, roll, 0.36, 0.66, 0.0, 0.16), mint, (0.150, 0.300, 0.225))
        mint = _mix(nt, _maprange(nt, blot, 0.44, 0.74, 0.0, 0.42), mint, (0.120, 0.215, 0.150))                                                    # grime
        mint = _mix(nt, _math(nt, "MULTIPLY", top, 0.95), mint, (0.085, 0.150, 0.110))
        mint = _mix(nt, _math(nt, "MULTIPLY", weep, 0.55), mint, (0.190, 0.090, 0.040))
        mint = _mix(nt, _math(nt, "MULTIPLY", wet, 0.55), mint, (0.075, 0.150, 0.105))
        mint = _mix(nt, _math(nt, "MULTIPLY", seam, 0.35), mint, (0.070, 0.130, 0.095))
        lip = _maprange(nt, loss, 0.5360, 0.5480, 0.0, 0.45)                                                                                    # lifting edge, paler
        mint = _mix(nt, lip, mint, (0.420, 0.600, 0.480))
        coat = _mix(nt, off, mint, _mix(nt, _maprange(nt, grain, 0.35, 0.7, 0.0, 1.0), (0.430, 0.385, 0.270), (0.300, 0.255, 0.165)))
        shade = _maprange(nt, loss, 0.5640, 0.5760, 0.42, 0.0)                                                                                  # the step's own shadow
        col = _mix(nt, bare, coat, _mix(nt, shade, col, (0.045, 0.060, 0.050)))
        rough = _mix_f(nt, bare, _maprange(nt, blot, 0.3, 0.7, 0.42, 0.66), rough)
        h = _add(nt, _math(nt, "MULTIPLY", h, _maprange(nt, bare, 0.0, 1.0, 0.45, 1.0)), _math(nt, "MULTIPLY", _inv(nt, off), 0.75), _math(nt, "MULTIPLY", _inv(nt, bare), 0.35),
                 _math(nt, "MULTIPLY", _mul(nt, roll, _inv(nt, off)), 0.14), _math(nt, "MULTIPLY", _mul(nt, lip, _inv(nt, off)), 0.9))
        grit = _math(nt, "MULTIPLY", grit, _maprange(nt, bare, 0.0, 1.0, 0.25, 1.0))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, rough, b.inputs["Roughness"])
    n1 = _bump(nt, None, h, 0.75, 0.0024)
    _bump(nt, b, grit, 0.32, 0.0007, normal=n1)
    return m


def floor''')
r('''def _world(nt):''','''def _mix_f(nt, fac, a, b):
    """a to b by fac, for plain numbers."""
    return _add(nt, _math(nt, "MULTIPLY", a, _inv(nt, fac)), _math(nt, "MULTIPLY", b, fac))


def _world(nt):''')
# ---- floor
r('''base=(0.165, 0.168, 0.172), joints=''','''base=(0.198, 0.168, 0.112), joints=''')
r('''damp darker and smoother patches that hold the window's light, old spills, dust, hairlines and saw cuts."""''',
'''damp darker and smoother patches that hold the window's light, old spills, dust, saw cuts. Ochre-grey where it is dry
    and walked on, green-blue where the ground's water comes up."""''')
r('''    col = _mix(nt, _maprange(nt, mid, 0.34, 0.70, 0.0, 0.6), col, dark(0.60))
''','''    cool = _maprange(nt, _noise(nt, o, 0.62, 7.0, 0.60, offset=(3.7, 8.1, 0.0)), 0.44, 0.58, 0.0, 0.86, smooth=True)
    col = _mix(nt, cool, col, _mix(nt, mid, (0.082, 0.128, 0.122), (0.150, 0.208, 0.196)))
    col = _mix(nt, _maprange(nt, mid, 0.34, 0.70, 0.0, 0.42), col, (0.095, 0.092, 0.066))
''')
r('''0.46, 0.72, 0.0, 0.32), col, dark(1.32))''','''0.46, 0.72, 0.0, 0.26), col, (0.255, 0.232, 0.168))''')
r('''_mix(nt, gr, dark(0.55), dark(1.55)))''','''_mix(nt, gr, dark(0.70), dark(1.34)))''')
r('''(0.07, 0.072, 0.078), (0.30, 0.30, 0.30)))''','''(0.066, 0.076, 0.070), (0.310, 0.272, 0.198)))''')
r('''col = _mix(nt, _math(nt, "MULTIPLY", damp, 0.62), col, dark(0.40))''','''col = _mix(nt, _math(nt, "MULTIPLY", damp, 0.70), col, (0.046, 0.074, 0.066))''')
r('''col = _mix(nt, spill, col, dark(0.42))''','''col = _mix(nt, spill, col, (0.096, 0.058, 0.030))''')
r('''(0.34, 0.34, 0.335))
    holes''','''(0.350, 0.302, 0.212))
    holes''')
r('''    hair = _mul(nt, _cracks(nt, o, 0.62, 1.5, 0.55, 0.0024), _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.6, offset=(1, 2, 0)), 0.44, 0.52, 0.0, 1.0))
    cut = None
''','''    line = 0.0
''')
r('''        cut = k if cut is None else _math(nt, "MAXIMUM", cut, k)
    line = _math(nt, "MAXIMUM", hair, cut) if cut is not None else hair
    col = _mix(nt, _math(nt, "MULTIPLY", line, 0.92), col, (0.012, 0.012, 0.013))''','''        line = _math(nt, "MAXIMUM", line, k)
    col = _mix(nt, _math(nt, "MULTIPLY", line, 0.92), col, (0.014, 0.013, 0.010))''')
r('''_math(nt, "MULTIPLY", mid, 0.85), _math(nt, "MULTIPLY", cloud, 2.4),''','''_math(nt, "MULTIPLY", mid, 0.60), _math(nt, "MULTIPLY", cloud, 2.0),''')
r('''n1 = _bump(nt, None, h, 0.6, 0.0022)''','''n1 = _bump(nt, None, h, 0.6, 0.0013)''')
r('''(0.09, 0.092, 0.096), (0.27, 0.27, 0.268))''','''(0.105, 0.092, 0.066), (0.300, 0.258, 0.182))''')
# ---- window
r('''rgb=(0.56, 0.74, 1.0), strength=1.0):''','''rgb=(0.50, 0.85, 0.94), low=(0.30, 0.66, 0.50), strength=1.0):''')
r('''    em.inputs["Color"].default_value = (*rgb, 1.0)
    _link(nt, _math(nt, "MULTIPLY", lum, g.outputs[0]), em.inputs["Strength"])''','''    _link(nt, _mix(nt, _maprange(nt, gz, 0.0, 0.62, 0.0, 1.0, smooth=True), low, rgb), em.inputs["Color"])       # greener low down, off the grass
    _link(nt, _math(nt, "MULTIPLY", lum, g.outputs[0]), em.inputs["Strength"])''')
r('''    rust = _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.7), 0.54, 0.64, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), (0.055, 0.058, 0.062), (0.095, 0.10, 0.105))
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", rust, 0.6), col, (0.050, 0.043, 0.039)), b.inputs["Base Color"])''',
'''    rust = _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.7), 0.47, 0.58, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), (0.070, 0.105, 0.090), (0.130, 0.180, 0.150))                    # what is left of its green paint
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", rust, 0.9), col, _mix(nt, n, (0.070, 0.030, 0.015), (0.185, 0.080, 0.034))), b.inputs["Base Color"])''')
# ---- iron
r('''def iron(name="cast iron", rgb=(0.075, 0.079, 0.084)):
''','''def iron(name="cast iron", rgb=(0.052, 0.062, 0.057)):
    """Rust-brown all over in several ages of rust, some of the black varnish still on."""
''')
r('''    scale = _maprange(nt, _noise(nt, o, 30.0, 6.0, 0.72), 0.52, 0.66, 0.0, 1.0)
''','''    scale = _maprange(nt, _noise(nt, o, 11.0, 8.0, 0.70, offset=(3.0, 1.0, 2.0)), 0.40, 0.54, 0.0, 1.0)
    fresh = _maprange(nt, _noise(nt, o, 34.0, 6.0, 0.70), 0.42, 0.66, 0.0, 1.0)
''')
r('''_math(nt, "MULTIPLY", scale, 0.7), col, (0.058, 0.050, 0.046)), b.inputs["Base Color"])''','''_math(nt, "MULTIPLY", scale, 0.95), col, _mix(nt, fresh, (0.092, 0.038, 0.018), (0.215, 0.092, 0.038))), b.inputs["Base Color"])''')
r('''(0.035, 0.033, 0.032, 1)''','''(0.085, 0.040, 0.022, 1)''')
open(p,"w").write(s)
