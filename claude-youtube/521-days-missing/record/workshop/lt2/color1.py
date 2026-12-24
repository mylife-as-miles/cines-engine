import re
def load(p): return open(p).read()
def save(p,s): open(p,'w').write(s)
def R(s,x,y,n=1):
    c=s.count(x); assert c==n,(c,x[:90]); return s.replace(x,y)
p='lake_town_mats.py'; s=load(p)
a=s.index("# the set's colours (sRGB)"); b=s.index("def P(k):")
s=s[:a]+'''# the set's colours (sRGB): design/COLOR_V2.md, "Family street and porch", "Town at dawn", "Vigil"
PAL = dict(
    # the family house: butter-yellow clapboard, cream trim, a teal door, red-brown shingles
    siding="#E3C277", trim="#F2E8D2", ceiling="#A7CBD2", floor="#7D5743", door="#14727A", gdoor="#EFE3C8", swing="#8E6A4B",
    roof_dark="#3A2321", roof_light="#8C5446", brick_dark="#55261F", brick="#A84F3B", brick_pale="#C98F74", mortar="#A09281",
    pot="#2F6E9E", curtain="#F5E9D2", curtain_dark="#7E6A84", room="#EBD5AE", mat="#7D6242",
    # the neighbours: barn red, sage, pale blue, cream (and a second paint for each design)
    n0="#9A3B32", n1="#8FA581", n2="#9DBDD3", n3="#EBDDBB", n0b="#5F7C9C", n1b="#C98F87", n2b="#E0C98C", n3b="#7C9A93",
    nroof0="#4C5668", nroof1="#7B4A3C", nroof2="#6A5347", nroof3="#6C7C66", nroof0b="#8A5546", nroof1b="#54687C", nroof2b="#93604A", nroof3b="#5A5560",
    ntrim="#F1E8D5", ndoor0="#E6D9BC", ndoor1="#23545F", ndoor2="#7C2F3A", nbrick="#9A5540", fence="#8C684A",
    # ground: asphalt is blue-black, concrete is ochre-grey
    asphalt="#3F4654", walk="#B9AA8E", drive="#BFAF91", kerb="#ADA088", foundation="#93876F", cap="#C6B493",
    lawn_dark="#215A22", lawn_light="#7DB043", dry_dark="#75662F", dry_light="#CBB568", soil_dark="#2A3F1B", soil_light="#4C7029",
    # planting
    leaf_dark="#1F4F22", leaf_light="#6FA23B", leaf_dark2="#3E5A1C", leaf_light2="#9CB044", shrub_dark="#184A28", shrub_light="#5A9A48",
    needle_dark="#123F37", needle_light="#3F8070", bloom_a="#D13F80", bloom_b="#F9A9C8", bloom_w="#EFE6EE", bloom_wb="#FFFBF4",
    bloom_h="#6F74C9", bloom_hb="#C2B7EE", bark="#65503E", pole="#6E543D", pole_light="#97795A",
    # vehicles: dark green, red-brown, silver-blue, sand
    car_a="#1E4D38", car_b="#6B2C20", car_c="#8AA4BA", car_d="#CDBF9F", suv="#14233F", tail="#7A1418",
    # the jacket: denim blue, tan lining
    jacket="#3A6296", lining="#C49D6E", rib="#24406A",
    # the vigil
    white_a="#EDE6DC", white_b="#FFFCF4", pink_a="#E0528C", pink_b="#FBB9CF", magenta_a="#A8145F", magenta_b="#E24A9B", yellow_a="#E9BE2C", yellow_b="#FBE78B",
    purple_a="#4E2C97", purple_b="#A07FE0", eye="#D9A928", stem_dark="#265C28", stem_light="#74AC48", wax="#F1E3C6",
    paper="#EBDDBF", ribbon0="#E4A6BE", ribbon1="#A9B6E6",
    # the range, the river, and the town from the air
    sage_dark="#5E6B3E", sage_light="#A99A66", scrub="#47582F", rock="#A97F78", timber="#1C4032", snow="#F3EEF4",
    lot_dry="#AFA05C", lot_green="#4B8433", lot_mid="#7E9448", dirt="#B0916A", lot_dark="#2C5A26", gravel="#A99A84",
)


'''+s[b:]
# ---- skies
a=s.index("SKYS = {"); b=s.index("def sky_group(time):")
s=s[:a]+'''SKYS = {
    # a clear night with the moon up: violet-blue overhead, bluer and lighter low down, so roofs stand dark on it
    "night": dict(zenith=(0.0150, 0.0185, 0.0640), mid=(0.0300, 0.0480, 0.1400), horizon=(0.0740, 0.1120, 0.2350), top=0.80, glow_az=-62.0,
                  glow=(0.050, 0.060, 0.105), glow_w=80.0, glow_h=0.45, cloud=(0.075, 0.085, 0.165), cloud_k=0.35),
    # first light: blue-violet overhead, then mauve, then rose and peach low down, all the way round, warmest in the east
    "dawn": dict(zenith=(0.115, 0.185, 0.400), mid=(0.330, 0.300, 0.440), horizon=(0.780, 0.470, 0.375), top=0.62, glow_az=88.0,
                 glow=(0.340, 0.200, 0.080), glow_w=120.0, glow_h=0.35, cloud=(0.950, 0.560, 0.440), cloud_k=0.60),
}


'''+s[b:]
s=R(s,'''    hz = _math(nt, "POWER", _maprange(nt, dzc, 0.0, s["top"], 1.0, 0.0), 1.7)
    col = _mix(nt, hz, s["zenith"], s["horizon"])
''','''    col = _mix(nt, _maprange(nt, dzc, s["top"] * 0.30, s["top"], 1.0, 0.0, smooth=True), s["zenith"], s["mid"])
    col = _mix(nt, _math(nt, "POWER", _maprange(nt, dzc, 0.0, s["top"] * 0.62, 1.0, 0.0), 1.5), col, s["horizon"])
    # long thin high cloud, low in the sky only (higher up the sky stays plain: it carries the film's words)
    st = _noise(nt, d, 2.3, 6.0, 0.58, mapping=(1.0, 1.0, 9.0))
    st = _math(nt, "MULTIPLY", _maprange(nt, st, 0.50, 0.72, 0.0, s["cloud_k"], smooth=True),
               _math(nt, "MULTIPLY", _maprange(nt, dzc, 0.02, 0.10, 0.0, 1.0, smooth=True), _maprange(nt, dzc, 0.16, 0.42, 1.0, 0.0, smooth=True)))
    col = _mix(nt, st, col, s["cloud"])
''')
s=R(s,'''    _link(nt, _sky_node(nt, tc.outputs["Generated"]), bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    _link(nt, bg.outputs[0], out.inputs["Surface"])
''','''    sky = _sky_node(nt, tc.outputs["Generated"])
    bg.inputs["Strength"].default_value = 1.0
    if time == "night":
        # stars: few, small, most of them faint, fading out toward the horizon; seen, never a light
        gen = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
        _link(nt, tc.outputs["Generated"], gen.inputs[0])
        sky_ = sky
        for scale, size, keep, k in ((46.0, 0.050, 0.66, 1.0), (90.0, 0.070, 0.80, 0.42)):
            vo = _n(nt, "ShaderNodeTexVoronoi")
            vo.inputs["Scale"].default_value = scale
            _link(nt, gen.outputs[0], vo.inputs["Vector"])
            cs = _n(nt, "ShaderNodeSeparateColor")
            _link(nt, vo.outputs["Color"], cs.inputs[0])
            on = _maprange(nt, cs.outputs[0], keep, 1.0, 0.0, 1.0)
            pt = _maprange(nt, vo.outputs["Distance"], size * 0.35, size, 1.0, 0.0, smooth=True)
            up = _maprange(nt, _xyz(nt, gen.outputs[0])[2], 0.12, 0.45, 0.0, 1.0, smooth=True)
            f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "POWER", on, 2.2), pt), _math(nt, "MULTIPLY", up, k))
            f = _math(nt, "MULTIPLY", f, _n(nt, "ShaderNodeLightPath").outputs["Is Camera Ray"])
            sky_ = _mix(nt, f, sky_, _mix(nt, cs.outputs[1], (0.55, 0.68, 1.0), (1.0, 0.86, 0.72)))
        sky = sky_
    _link(nt, sky, bg.inputs["Color"])
    _link(nt, bg.outputs[0], out.inputs["Surface"])
''')
s=R(s,'H=9.0, tint=0.80)','H=9.0, tint=(0.62, 0.64, 0.86))'); s=R(s,'H=38.0, tint=0.88)','H=38.0, tint=(0.60, 0.66, 1.02))')
s=R(s,'''    _link(nt, fog, em.inputs["Color"])
    em.inputs["Strength"].default_value = h["tint"]
''','''    tn = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY")        # distance is bluer and more violet than the sky over it
    tn.inputs[1].default_value = h["tint"]
    _link(nt, fog, tn.inputs[0])
    _link(nt, tn.outputs[0], em.inputs["Color"])
''')
# ---- foliage with a second hue
s=R(s,'def foliage(name, a, c, spec=0.35, rough=0.55, trans=0.3, back=0.75):','def foliage(name, a, c, spec=0.35, rough=0.55, trans=0.3, back=0.75, a2=None, c2=None):')
s=R(s,'''    col = _mix(nt, tone(nt), a, c)
    rt = _n(nt, "ShaderNodeAttribute")
''','''    col = _mix(nt, tone(nt), a, c)
    if a2 is not None:                                             # some plants lean to a second hue
        col = _mix(nt, _maprange(nt, _obj_random(nt), 0.35, 0.95, 0.0, 1.0), col, _mix(nt, tone(nt), a2, c2))
    rt = _n(nt, "ShaderNodeAttribute")
''')
# ---- second paints on the neighbours
s=R(s,'def siding(name="lap siding", paint=(0.30, 0.31, 0.31), lap=0.15, axis="z"):','def siding(name="lap siding", paint=(0.30, 0.31, 0.31), lap=0.15, axis="z", paint2=None):')
s=R(s,'''    col = _mix(nt, streak, base, tuple(c * 0.74 for c in paint))
    if axis == "z":''','''    col = _mix(nt, streak, base, tuple(c * 0.74 for c in paint))
    if paint2 is not None:                                         # half the houses of a design are painted another colour
        col = _mix(nt, _math(nt, "GREATER_THAN", _obj_random(nt), 0.5), col, _mix(nt, streak, paint2, tuple(c * 0.74 for c in paint2)))
    if axis == "z":''')
s=R(s,'def roof_far(name, a, c):','def roof_far(name, a, c, c2=None):')
s=R(s,'''    col = br.outputs["Color"]
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 5.0, 0.65), 0.42, 0.7, 0.0, 0.55), col, a)''','''    col = br.outputs["Color"]
    if c2 is not None:                                             # and roofed with another shingle
        k = _math(nt, "GREATER_THAN", _math(nt, "FRACT", _math(nt, "MULTIPLY", _obj_random(nt), 7.0)), 0.5)
        t2 = _mix(nt, _maprange(nt, _noise(nt, tc, 5.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), dim(c2, 0.6), dim(c2, 1.15))
        col = _mix(nt, k, col, _mix(nt, _math(nt, "MULTIPLY", br.outputs["Fac"], 0.7), t2, dim(c2, 0.3)))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 5.0, 0.65), 0.42, 0.7, 0.0, 0.40), col, a)''')
s=R(s,'M[f"nsiding{k}"] = siding(f"neighbour siding {k}", paint=p, lap=0.16)','M[f"nsiding{k}"] = siding(f"neighbour siding {k}", paint=p, lap=0.16, paint2=P(f"n{k}b"))')
s=R(s,'        a = dim(c, 0.42)\n','        a = dim(c, 0.50)\n')
s=re.sub(r'M\[f"nroof\{k\}"\] = roof_far\((.*?)\)', r'M[f"nroof{k}"] = roof_far(\1, P(f"nroof{k}b"))', s)
i=s.index('    M["ndoor"]'); j=s.index("\n",i)
s=s[:i]+'''    for k in range(3):
        M[f"ndoor{k}"] = pbr(f"neighbour door {k}", P(f"ndoor{k}"), rough=(0.4, 0.6), nscale=3.0)'''+s[j:]
s=R(s,'P("leaf_dark"), P("leaf_light"), spec=0.5, rough=0.45, trans=0.35)','P("leaf_dark"), P("leaf_light"), spec=0.5, rough=0.45, trans=0.35, a2=P("leaf_dark2"), c2=P("leaf_light2"))')
s=R(s,'P("bloom_a"), P("bloom_b"), spec=0.25, rough=0.6, trans=0.35, back=0.9)','''P("bloom_a"), P("bloom_b"), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bloom_white"] = foliage("white bloom", P("bloom_w"), P("bloom_wb"), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bloom_blue"] = foliage("hydrangea bloom", P("bloom_h"), P("bloom_hb"), spec=0.25, rough=0.6, trans=0.35, back=0.9)''')
# names of the paints
for x,y in (('"car paint blue"','"car paint green"'),('"car paint green", P("car_b")','"car paint red-brown", P("car_b")'),('"car paint wine"','"car paint silver-blue"')):
    s=R(s,x,y)
# ---- the vigil's petals
s=R(s,'P("petal_a"), P("petal_b")','P("white_a"), P("white_b")')
s=R(s,'for k in ("lilac", "yellow", "blue"):','for k in ("magenta", "yellow", "purple"):')
i=s.index("    for k in range(3):\n        M[f\"paper{k}\"]"); j=s.index("    for k in range(2):\n        M[f\"ribbon{k}\"]")
s=s[:i]+'''    M["paper"] = pbr("cream wrap", P("paper"), rough=(0.7, 0.85), nscale=9.0, cvar=0.08, bump=0.4, bscale=70.0)
'''+s[j:]
# ---- a lit window far off: a drawn curtain with the lamp behind it, not a flat card
i=s.index('    M["window_dim"] ='); j=s.index("\n",i)
s=s[:i]+'    M["window_dim"] = lit_window()'+s[j:]
s=R(s,'def roof_far(name, a, c, c2=None):','''def lit_window(name="a lit room far off", strength=1.5):
    """A neighbour's lit window: the lamp's warmth pools on drawn curtains; their folds stripe it, the rail end is darker."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    x, y, z = _xyz(nt, tc)
    folds = _noise(nt, tc, 11.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.03))
    pool = _noise(nt, tc, 0.9, 1.0, 0.5)
    k = _math(nt, "MULTIPLY", _maprange(nt, folds, 0.3, 0.7, 0.55, 1.15), _maprange(nt, pool, 0.3, 0.7, 0.45, 1.25))
    k = _math(nt, "MULTIPLY", k, _maprange(nt, _obj_random(nt), 0.0, 1.0, 0.6, 1.2))
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*ROOM, 1)
    _link(nt, _math(nt, "MULTIPLY", k, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    m["emitter"] = True
    return m


def river_water(name="river"):
    """The river from the air (UV: metres along, -1..1 across): a pale bed seen through clear blue-green shallows at the
    edges, dark teal where it is deep, small wind and current ripples in three sizes, riffles, the sky lying in it."""
    m, nt, b = _new(name)
    u, v, _ = _xyz(nt, _uv(nt))
    o = _world(nt)
    wob = _maprange(nt, _noise(nt, o, 0.05, 4.0, 0.6), 0.3, 0.7, -0.22, 0.22)
    vv = _math(nt, "ADD", v, wob)
    depth = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", vv), 1.0, 0.25, 0.0, 1.0, smooth=True), 2.6)
    cs = _n(nt, "ShaderNodeCombineColor")
    for i, k in enumerate((0.95, 0.40, 0.46)):                      # water takes red first, then blue, green last
        _link(nt, _math(nt, "EXPONENT", _math(nt, "MULTIPLY", depth, -k * 1.6)), cs.inputs[i])
    grav = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 5.0, 0.7), 0.3, 0.7, 0.0, 1.0), dim(P("gravel"), 0.45), dim(P("gravel"), 0.95))
    bed = _mix(nt, 1.0, grav, cs.outputs[0], blend="MULTIPLY")
    body = _mix(nt, _maprange(nt, depth, 0.0, 2.6, 0.0, 1.0), (0.010, 0.060, 0.055), (0.004, 0.040, 0.052))
    col = _mix(nt, 1.0, bed, body, blend="ADD")
    # riffles: broken white water over the shallow bars, stretched along the current
    uvw = _uv(nt)
    run = _noise(nt, uvw, 0.45, 5.0, 0.7, mapping=(0.35, 6.0, 1.0))
    zone = _maprange(nt, _noise(nt, uvw, 0.010, 2.0, 0.5, mapping=(1.0, 0.0, 1.0)), 0.55, 0.64, 0.0, 1.0)
    foam = _math(nt, "MULTIPLY", _maprange(nt, run, 0.56, 0.68, 0.0, 0.8), zone)
    col = _mix(nt, foam, col, (0.78, 0.80, 0.84))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["IOR"].default_value = 1.33
    _link(nt, _maprange(nt, foam, 0.0, 1.0, 0.045, 0.6), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 0.55, 3.0, 0.55, mapping=(0.6, 1.0, 1.0)), 1.0),
              _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 1.9, 3.0, 0.6), 0.30), _math(nt, "MULTIPLY", foam, 0.5)))
    _bump(nt, b, h, 0.35, 0.10)
    return m


def roof_far(name, a, c, c2=None):''')
s=R(s,'    # the drone\n','''    M["river"] = river_water()
    M["bank"] = bank()
    # the drone
''')
s=R(s,'def river_water(name="river"):','''def bank(name="river bank"):
    """The river's green strip: grass, darker scrub, gravel where the ground drops to the water."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    f = _noise(nt, o, 0.9, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.045, 5.0, 0.62), 0.32, 0.68, 0.0, 1.0), P("lot_green"), P("lot_mid"))
    col = _mix(nt, _maprange(nt, f, 0.45, 0.7, 0.0, 0.7), col, P("lot_dark"))
    col = _mix(nt, _maprange(nt, z, -1.75, -0.95, 1.0, 0.0), col, _mix(nt, _maprange(nt, f, 0.35, 0.65, 0.0, 1.0), dim(P("gravel"), 0.7), P("gravel")))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.93
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, f, 0.6, 0.12)
    return m


def river_water(name="river"):''')
save(p,s)

p='lake_town_set.py'; s=load(p)
s=R(s,'M["leaf_shrub"], 30 + k, n=1500, leaf=0.085, lumps=6, bloom=(M["bloom"], 19, 0.085)) for k in range(2)]','M["leaf_shrub"], 30 + k, n=1500, leaf=0.085, lumps=6, bloom=(M[("bloom_blue", "bloom_white")[k]], 19, 0.085)) for k in range(2)]')
s=R(s,'(c - 0.5, 0.020, 0.55 * r + 0.012), 4, f2)','(c - 0.5, 0.020, 0.55 * r + 0.012), 5, f2)')
s=R(s,'[M[f"{n_}{seed % 4}"] if n_ in ("nsiding", "nroof") else M[n_] for n_ in NM]','[M[f"{n_}{seed % 4}"] if n_ in ("nsiding", "nroof") else M[f"ndoor{seed % 3}"] if n_ == "ndoor" else M[n_] for n_ in NM]')
s=R(s,'"car_paint_c", 24.6','"car_paint_a", 24.6'); s=R(s,'"car_paint_b", -24.8','"car_paint_c", -24.8'); s=R(s,'"car_paint_a", -44.0','"car_paint_b", -44.0')
# the river's row: no block there, no street through it but on two bridges
s=R(s,'def build_streets(i0, i1, j0, j1):','def build_streets(i0, i1, j0, j1, river=None, bridges=()):')
s=R(s,'''        for j in range(j0, j1 + 1):
            x0, x1 = SX + HW + i * BX, SX + (i + 1) * BX - HW''','''        for j in range(j0, j1 + 1):
            if j == river:
                continue
            x0, x1 = SX + HW + i * BX, SX + (i + 1) * BX - HW''')
s=R(s,'''        ys = np.arange(ys_, yn + 0.1, 3.0 if near else 40.0)
        g.ribbon(f"street_ns{i}", [(x, float(b)) for b in ys], v, lambda a, b: -0.151, M["asphalt"] if near else M["asphalt_far"], crown=0.075, hw=HW)
''','''        parts = [(ys_, yn)] if river is None or i in bridges else [(ys_, SY + river * BY + HW), (SY + (river + 1) * BY - HW, yn)]
        for q, (ya, yb) in enumerate(parts):
            ys = np.append(np.arange(ya, yb - 1.0, 3.0 if near else 40.0), yb)
            g.ribbon(f"street_ns{i}_{q}", [(x, float(b)) for b in ys], v, lambda a, b: -0.151, M["asphalt"] if near else M["asphalt_far"], crown=0.075, hw=HW)
''')
save(p,s)

p='lake_town_house.py'; s=load(p)
s=R(s,'''    sb = g.shrub_mesh("pot_bloom", 0.21, 0.30, M["leaf_shrub"], 8, n=520, leaf=0.055, lumps=4, bloom=(M["bloom"], 15, 0.040))
''','''    sb = g.shrub_mesh("pot_bloom", 0.21, 0.30, M["leaf_shrub"], 8, n=460, leaf=0.050, lumps=4, bloom=(M["bloom"], 30, 0.046))
    sw = g.shrub_mesh("pot_bloom_w", 0.21, 0.30, M["leaf_shrub"], 9, n=460, leaf=0.050, lumps=4, bloom=(M["bloom_white"], 30, 0.046))
''')
s=R(s,'(STEP[1] + 0.12, PY - 1.02, FF - 0.06, 0.82, sb)','(STEP[1] + 0.12, PY - 1.02, FF - 0.06, 0.82, sw)')
s=R(s,'(3.62, -0.42, FF, 0.95, sm)','(3.62, -0.42, FF, 0.95, sb)')
# the front room's windows: cream curtains drawn, its lamp on only where the camera's trim says so
s=R(s,'window("win_east", trim, dark, FRONT, 8.35, FF + 0.62, 0.72, 1.52, n=3)]','window("win_east", trim, dark, FRONT, 8.35, FF + 0.62, 0.72, 1.52, n=3, room="front")]')
s=R(s,'M["curtain"] if room == "lit" else M["curtain_dark"], gap=0.0 if room == "lit" else 0.16)','M["curtain_dark"] if room == "dark" else M["curtain"], gap={"dark": 0.16, "front": 0.05, "lit": 0.0}[room])')
s=R(s,'''    if room == "dark":
        for A, B in''','''    if room == "front":
        dark = Buf()
        for q, f in ((a + W * 0.30, 1.0), (a + W * 0.74, 0.55)):
            p_ = fr(q, -0.50, zs + h * 0.62)
            g.light(f"{name}_lamp{f}", "POINT", tuple(p_), 9.0 * f, mt.ROOM, "front", size=0.10, falloff=1.0)
    if room != "lit":
        for A, B in''')
s=R(s,'''            dark.box(A, B, 0, fr)
    H[name]''','''            dark.box(A, B, 0, fr)
    if room == "front":
        dark.obj(f"{name}_room", M["room_wall"])
    H[name]''')
s=R(s,'loc, 74.0, mt.PORCH','loc, 96.0, mt.PORCH')
s=R(s,'46.0, mt.ROOM, "room"','58.0, mt.ROOM, "room"'); s=R(s,'14.0, mt.ROOM, "room"','18.0, mt.ROOM, "room"')
save(p,s)

p='lake_town.py'; s=load(p)
s=R(s,'"porch": dict(room=0.0), "street": dict(room=1.0, porch=0.8), "window": dict(room=1.0), "driveway": dict(room=0.0, porch=0.35),','"porch": dict(room=0.0), "street": dict(room=1.0, porch=0.8), "window": dict(room=1.0, front=0.0), "driveway": dict(room=0.0, front=0.0, porch=0.0),')
s=R(s,'1.25, mt.MOON','1.9, mt.MOON'); s=R(s,'0.9, mt.SUNRISE, "moon"','4.2, mt.SUNRISE, "moon"'); s=R(s,'size=11.0)','size=1.6)')
s=R(s,'st.cottage(k, dim=False)','st.cottage(k, dim=TIME == "night")')
save(p,s)

p='lake_town_vigil.py'; s=load(p)
s=R(s,'def bouquet(name, seed, kinds, n, wrap=True, spread=0.42, length=0.30):','def bouquet(name, seed, kinds, n, wrap=True, spread=0.42, length=0.30, petals=("petal", "petal_b"), ribbon=0):')
s=R(s,'[M["petal"], M["petal_b"], M["stamen"], M["stem"], M["paper"], M["ribbon"]]','[M[petals[0]], M[petals[1]], M["stamen"], M["stem"], M["paper"], M[f"ribbon{ribbon}"]]')
i=s.index('        B = [bouquet("bq0"'); j=s.index("        for k, (b, x, y, hd, pt, rl, s) in enumerate((")
s=s[:i]+'''        W_, K, G_, Y_, U = "petal", "petal_b", "petal_magenta", "petal_yellow", "petal_purple"
        B = [bouquet("bq0", 1, ("carnation",), 11, petals=(K, G_)), bouquet("bq1", 2, ("mum", "daisy"), 13, petals=(Y_, W_), ribbon=1),
             bouquet("bq2", 3, ("daisy",), 15, wrap=False, petals=(W_, W_)), bouquet("bq3", 4, ("carnation", "mum"), 12, petals=(G_, K)),
             bouquet("bq4", 5, ("mum",), 10, wrap=False, spread=0.36, petals=(U, U)), bouquet("bq5", 6, ("carnation", "daisy"), 13, petals=(W_, K), ribbon=1),
             bouquet("bq6", 7, ("mum",), 11, wrap=False, spread=0.38, petals=(K, K)), bouquet("bq7", 8, ("daisy", "mum"), 12, wrap=False, spread=0.40, petals=(Y_, Y_))]
'''+s[j:]
s=R(s,'''(1, 1.72, -0.17, 200, 14, 150, 1.0), (0, 1.86''','''(7, 1.72, -0.17, 200, 14, 150, 1.0), (0, 1.86''')
s=R(s,'(1, -0.70, -0.14, 205, 16, 20, 1.0)','(6, -0.70, -0.14, 205, 16, 20, 1.0)')
s=R(s,'(4, 0.80, 0.17, 172, 8, 40, 0.9)','(6, 0.80, 0.17, 172, 8, 40, 0.9)')
s=R(s,'((22.5, 8.0, 2.75), (14.3, 8.7, 2.05), (18.6, 19.8, 3.0), (33.0, 9.5, 3.6))','((22.5, 8.0, 2.75), (33.0, 9.5, 3.6))')
save(p,s)
