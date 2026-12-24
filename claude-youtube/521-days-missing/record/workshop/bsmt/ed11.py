p="$WORK/bsmt/new/basement_room_close.py"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''and weft going over two and under two, each with its own thickness, dye and twist, and loose fibres on top. The blanket's
far edge is one fold; its other edges lie outside the frame."""''','''and weft going over two and under two, each with its own path, thickness, dye and twist, and loose fibres on top. The
blanket's far edge is one fold; its other edges lie outside the frame."""''')
r('RISE, ROUND = 0.19 * PITCH, 0.33 * PITCH           # a yarn\'s way up and down over the others; its own roundness','RISE, ROUND = 0.17 * PITCH, 0.36 * PITCH           # a yarn\'s way up and down over the others; its own roundness')
i=s.index("def yarns(u, v):"); j=s.index("def phone_distance(")
s=s[:i]+'''def yarns(u, v):
    """The weave at (u, v): height below its highest point, whether the warp lies on top, the yarn's number, the place on it
    (across: -0.5 to 0.5, along: in yarn widths). A yarn wanders, is thicker here and thinner there, swells where it lies on
    top of the others and narrows where it dives."""
    def sines(k, x, seed, a, b, slow=(0.55, 1.05), fast=(1.6, 2.4)):
        return a * np.sin(x * _table(k, seed, *slow) + _table(k, seed + 1, 0, 6.28)) + b * np.sin(x * _table(k, seed + 2, *fast) + _table(k, seed + 3, 0, 6.28))

    def way(x):                                                           # over two, under two
        x = np.clip(1.25 * np.cos(0.5 * math.pi * x), -1.0, 1.0)
        return x * (1.5 - 0.5 * x * x)

    def body(f, k, x, up, seed):
        half = _table(k, seed, 0.52, 0.62) * (1.0 + sines(k, x, seed + 70, 0.09, 0.05, (0.8, 1.5), (2.4, 3.6))) * (0.87 + 0.1755 * np.clip(0.5 + 0.5 * up, 0, 1))
        return RISE * up + ROUND * np.sqrt(np.maximum(1 - (f / half) ** 2, 0.0)) * _table(k, seed + 2, 0.88, 1.08)
    s, t = u / PITCH, v / PITCH
    s, t = s + sines(np.floor(s), t, 50, 0.09, 0.045), t + sines(np.floor(t), s, 60, 0.09, 0.045)
    i, j = np.floor(s), np.floor(t)
    fu, fv = s - i - 0.5, t - j - 0.5
    zw, zf = body(fu, i, t, way(t - 1.0 + i), 1), body(fv, j, s, way(s - 3.0 + j), 2)
    k = 0.20 * PITCH                                                      # felted: they run into each other a little
    d = np.clip(0.5 + 0.5 * (zw - zf) / k, 0.0, 1.0)
    z = zf + (zw - zf) * d + k * d * (1 - d)
    top = zw > zf
    return z - (RISE + 1.08 * ROUND), top, np.where(top, i, j + 2000.0), np.where(top, fu, fv), np.where(top, t, s)


'''+s[j:]
r('''def to_plan(u, v):''','''def in_view(P, margin=0.03):
    """Which plan points the camera sees."""
    p = math.radians(DOWN)
    eye = np.array(camera((0.0, 0.0, DISPLAY_Z)))
    eye = eye * (-1.0, -1.0, 1.0)                                          # back to the plan
    f = (eye[1] - eye[0]) / np.linalg.norm(eye[1] - eye[0])
    r = np.cross(f, (0.0, 0.0, 1.0)) / math.cos(math.asin(-f[2]))
    q = P - eye[0]
    d = q @ f
    return (np.abs(q @ r / d * LENS / 36.0) < 0.5 + margin) & (np.abs(q @ np.cross(r, f) / d * LENS / 20.25) < 0.5 + margin)


def to_plan(u, v):''')
s=s.replace('''    """Which plan points the camera sees."""
    p = math.radians(DOWN)
    eye = np.array''','''    """Which plan points the camera sees."""
    eye = np.array''')
r('''def fibres(g, at, per_mm2=1.35, seed=5):
    """The nap: loose fibres lying on the yarns, most of them flat; none under the phone."""''','''def fibres(g, at, per_mm2=2.2, seed=5):
    """The nap: loose fibres lying on the yarns, most of them flat; none under the phone or outside the frame."""''')
r('''    f = f[(phone_distance(P[f, 0], P[f, 1]) > 0.0006) & (N[f, 2] > -0.2)]
''','''    f = f[(phone_distance(P[f, 0], P[f, 1]) > 0.0006) & (N[f, 2] > -0.2) & in_view(P[f])]
''')
i=s.index("    # the fibres of one yarn, drawn out along it"); j=s.index("    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, uv, 5.0")
s=s[:i]+'''    # round the yarn (-0.5 to 0.5): its two plies lie along it as a slow screw, its fibres at the same slant, drawn out long
    turn = mt._mul(nt, mt._math(nt, "ARCSINE", mt._math(nt, "MINIMUM", mt._math(nt, "MAXIMUM", mt._mul(nt, across, 1.75), -0.98), 0.98)), 1 / math.pi)
    loose = mt._mul(nt, mt._noise(nt, mt._comb(nt, mt._mul(nt, along, 0.5), nr, 0.0), 1.0, 1.0), 0.35)
    ply = mt._add(nt, mt._add(nt, mt._mul(nt, along, 1 / 2.7), mt._mul(nt, nr, 3.1)), mt._math(nt, "SUBTRACT", loose, turn))
    ply = mt._mul(nt, mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", mt._math(nt, "FRACT", mt._mul(nt, ply, 2.0)), 0.5)), 2.0)
    ply = mt._mul(nt, mt._maprange(nt, ply, 0.40, 1.0, 0.0, 1.0, smooth=True), mt._maprange(nt, mt._noise(nt, mt._comb(nt, mt._mul(nt, along, 0.4), mt._add(nt, nr, 2.0), 0.0), 1.0, 1.0), 0.2, 0.8, 0.55, 1.09))
    slant = mt._add(nt, mt._mul(nt, turn, 1.6), mt._mul(nt, along, 0.36))
    strand = mt._noise(nt, mt._comb(nt, slant, mt._mul(nt, along, 0.20), nr), 6.0, 3.0, 0.62)
    hair = mt._noise(nt, mt._comb(nt, mt._add(nt, slant, mt._mul(nt, mt._math(nt, "SINE", mt._add(nt, mt._mul(nt, along, 1.7), nr)), 0.10)), mt._mul(nt, along, 0.13), mt._add(nt, nr, 4.0)), 13.0, 2.0, 0.70)
    col = mt._mix(nt, dye, c(0.82), c(1.18))
    col = mt._mix(nt, mt._maprange(nt, hgt, 0.50, 0.84, 0.62, 0.0), col, c(0.40))
    col = mt._mix(nt, mt._mul(nt, ply, 0.30), col, c(0.45))
    col = mt._mix(nt, mt._maprange(nt, strand, 0.30, 0.50, 0.45, 0.0), col, c(0.52))
    col = mt._mix(nt, mt._maprange(nt, strand, 0.52, 0.70, 0.0, 0.42), col, c(1.42))
    col = mt._mix(nt, mt._maprange(nt, hair, 0.36, 0.50, 0.55, 0.0), col, c(0.42))
    col = mt._mix(nt, mt._maprange(nt, hair, 0.53, 0.66, 0.0, 0.50), col, c(1.60))
'''+s[j:]
r('''    mt._bump(nt, b, nap, 0.50, 0.00042, normal=mt._bump(nt, None, tw, 0.75, 0.00040))
''','''    mt._bump(nt, b, mt._add(nt, strand, mt._math(nt, "SUBTRACT", mt._mul(nt, hair, 0.55), mt._mul(nt, ply, 0.28))), 1.0, 0.00020)
''')
open(p,"w").write(s)
