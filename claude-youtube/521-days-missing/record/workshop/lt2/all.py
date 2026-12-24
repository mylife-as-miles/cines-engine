# ---------------------------------------------------------------- all of them
def materials(time):
    M.clear()
    sky_group(time)
    night = time == "night"
    wet = 1.0 if night else 0.55
    M["asphalt"] = asphalt("asphalt street", wet=wet)
    M["asphalt_far"] = asphalt("asphalt far streets", base=(0.075, 0.076, 0.078), wet=0.35, patches=False)
    M["walk"] = slab("walk concrete", wet=0.95 if night else 0.5)
    M["drive"] = slab("drive concrete", base=(0.310, 0.310, 0.303), wet=0.50 if not night else 0.9,
                      stains=((-3.55, -1.7, 0.42, 0.75), (-3.1, -2.5, 0.16, 0.6), (-4.4, -5.9, 0.12, 0.5)), tracks=(-4.95, -3.45, -1.85))
    M["kerb"] = slab("kerb concrete", base=(0.265, 0.265, 0.258), wet=0.6)
    M["foundation"] = slab("foundation concrete", base=(0.20, 0.20, 0.196), wet=0.2)
    M["cap"] = slab("cast stone", base=(0.36, 0.355, 0.345), wet=0.35)
    M["soil"] = soil()
    M["mulch"] = mulch()
    M["field"] = field()
    M["range"] = range_rock()
    M["blade"] = foliage("lawn blades", (0.040, 0.062, 0.030), (0.120, 0.150, 0.072), spec=0.5, rough=0.42, trans=0.28)
    M["blade_dry"] = foliage("dry stems", (0.110, 0.105, 0.080), (0.235, 0.225, 0.180), spec=0.3, rough=0.6, trans=0.3)
    M["leaf"] = foliage("tree leaves", (0.030, 0.046, 0.026), (0.080, 0.105, 0.056), spec=0.5, rough=0.45, trans=0.35)
    M["leaf_shrub"] = foliage("shrub leaves", (0.026, 0.042, 0.026), (0.078, 0.104, 0.060), spec=0.5, rough=0.40, trans=0.25)
    M["needle"] = foliage("spruce needles", (0.018, 0.030, 0.028), (0.052, 0.072, 0.066), spec=0.3, rough=0.6, trans=0.12)
    M["bloom"] = foliage("pale bloom", (0.52, 0.53, 0.55), (0.80, 0.80, 0.80), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bark"] = pbr("bark", (0.060, 0.057, 0.053), rough=(0.8, 0.95), nscale=8.0, bump=0.8, bscale=34.0)
    # the family house
    M["lap_x"] = painted_boards("house siding x", (0.400, 0.425, 0.445), axis="x")
    M["lap_y"] = painted_boards("house siding y", (0.400, 0.425, 0.445), axis="y")
    M["trim"] = painted_boards("house trim", (0.640, 0.650, 0.650), axis="z", cvar=0.06, dirt_z=(0.4, 1.0))
    M["trim_x"] = painted_boards("house trim x", (0.640, 0.650, 0.650), axis="x", cvar=0.06, dirt_z=(0.4, 1.0))
    M["ceiling"] = painted_boards("porch ceiling", (0.520, 0.540, 0.555), axis="x", cvar=0.08, dirt_z=(-2.0, -1.0))
    M["floor"] = painted_boards("porch floor", (0.210, 0.218, 0.226), axis="y", rough=(0.34, 0.58), dirt_z=(-2.0, -1.0), cvar=0.22)
    M["door"] = painted_boards("door paint", (0.060, 0.082, 0.098), axis="z", rough=(0.36, 0.5), cvar=0.08, dirt_z=(0.6, 1.0))
    M["gdoor"] = painted_boards("garage door", (0.560, 0.575, 0.585), axis="x", rough=(0.42, 0.6), cvar=0.05, dirt_z=(0.1, 0.75))
    M["swing"] = painted_boards("swing wood", (0.260, 0.255, 0.245), axis="x", cvar=0.25, dirt_z=(-2.0, -1.0))
    M["shingle"] = shingle_tabs()
    M["brick"] = brick()
    M["mortar"] = mortar()
    M["dark_metal"] = pbr("dark metal", (0.022, 0.024, 0.027), rough=(0.34, 0.5), metal=0.6, nscale=12.0)
    M["galv"] = pbr("galvanised", (0.34, 0.35, 0.36), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    M["brass"] = pbr("worn nickel", (0.42, 0.42, 0.42), rough=(0.25, 0.42), metal=1.0, nscale=20.0, cvar=0.1)
    M["pot"] = pbr("glazed pot", (0.105, 0.112, 0.120), rough=(0.25, 0.5), nscale=6.0, cvar=0.2, bump=0.2, bscale=40.0)
    M["mat"] = pbr("coir mat", (0.060, 0.055, 0.047), rough=(0.9, 0.97), nscale=30.0, cvar=0.3, bump=1.0, bscale=420.0)
    M["interior"] = pbr("interior dark", (0.014, 0.014, 0.015), rough=(0.8, 0.9))
    M["wglass"] = window_glass()
    M["glass"] = glass()
    M["room_wall"] = pbr("room wall", (0.40, 0.41, 0.42), rough=(0.7, 0.85), nscale=2.0)
    M["curtain"] = curtain()
    M["curtain_dark"] = curtain("dark curtain", rgb=(0.17, 0.175, 0.18), lit=False)
    # the neighbours (seen from 15 m and more, and from the air)
    for k, p in enumerate(((0.40, 0.41, 0.41), (0.21, 0.225, 0.235), (0.30, 0.295, 0.28), (0.50, 0.505, 0.50))):
        M[f"nsiding{k}"] = siding(f"neighbour siding {k}", paint=p, lap=0.16)
    M["nbrick"] = block_wall("neighbour block", paint=(0.16, 0.135, 0.122))
    for k, (a, c) in enumerate((((0.030, 0.032, 0.036), (0.085, 0.088, 0.094)), ((0.060, 0.058, 0.056), (0.135, 0.130, 0.124)),
                                ((0.020, 0.021, 0.024), (0.060, 0.062, 0.067)), ((0.095, 0.098, 0.102), (0.190, 0.195, 0.200)))):
        M[f"nroof{k}"] = roof_far(f"neighbour roof {k}", a, c)
    M["ntrim"] = painted_boards("neighbour trim", (0.58, 0.59, 0.59), axis="z", cvar=0.08, dirt_z=(-3.0, -2.0))
    M["ndoor"] = pbr("neighbour door", (0.055, 0.06, 0.066), rough=(0.4, 0.6), nscale=3.0)
    M["pole"] = pole_wood()
    M["wire"] = pbr("power line", (0.022, 0.022, 0.024), rough=(0.35, 0.45), metal=0.5, nscale=30.0)
    M["insulator"] = pbr("insulator", (0.2, 0.22, 0.23), rough=(0.15, 0.25), nscale=30.0)
    M["lamp_body"] = pbr("lamp housing", (0.12, 0.125, 0.13), rough=(0.4, 0.55), metal=0.4, nscale=20.0)
    M["fence"] = painted_boards("fence boards", (0.150, 0.147, 0.140), axis="z", cvar=0.3, dirt_z=(0.0, 0.7))
    # vehicles
    M["car_paint_a"] = pbr("car paint dark blue", (0.030, 0.036, 0.046), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_b"] = pbr("car paint black", (0.016, 0.017, 0.019), rough=(0.22, 0.30), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_c"] = pbr("car paint slate", (0.090, 0.096, 0.100), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_d"] = pbr("car paint silver", (0.260, 0.268, 0.275), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_glass"] = glass("car glass", tint=(0.004, 0.0045, 0.005), rough=0.02)
    M["tyre"] = pbr("tyre", (0.018, 0.018, 0.018), rough=(0.8, 0.9), nscale=20.0, bump=0.3, bscale=60.0)
    M["black_trim"] = pbr("black trim", (0.012, 0.012, 0.013), rough=(0.45, 0.6), nscale=20.0)
    M["rim"] = pbr("wheel rim", (0.22, 0.22, 0.23), rough=(0.28, 0.4), metal=1.0, nscale=20.0)
    M["plate"] = pbr("blank plate", (0.30, 0.30, 0.29), rough=(0.5, 0.6), nscale=20.0)
    M["lens_off"] = pbr("lamp lens off", (0.085, 0.088, 0.092), rough=(0.05, 0.12), nscale=20.0, coat=1.0)
    M["tail_off"] = pbr("tail lens off", (0.030, 0.026, 0.027), rough=(0.08, 0.13), nscale=20.0, coat=1.0)
    # the jacket
    M["jacket"] = cloth("jacket cotton", (0.026, 0.030, 0.038))
    M["lining"] = cloth("jacket lining", (0.150, 0.155, 0.162), weave=0.0016, twill=False, sheen=0.1, var=0.12)
    M["rib"] = knit("jacket rib", (0.020, 0.023, 0.029))
    M["zip"] = pbr("zip teeth", (0.40, 0.41, 0.42), rough=(0.25, 0.4), metal=1.0, nscale=40.0, bump=1.0, bscale=600.0)
    # the vigil
    M["jar"] = jar_glass()
    M["jar_base"] = pbr("jar foot", (0.35, 0.37, 0.38), rough=(0.05, 0.12), nscale=30.0, spec=0.8)
    M["wax"] = wax()
    M["wick"] = pbr("wick", (0.02, 0.018, 0.017), rough=(0.8, 0.9))
    M["flame"] = flame()
    M["petal"] = foliage("white petals", (0.60, 0.60, 0.61), (0.86, 0.855, 0.845), spec=0.25, rough=0.55, trans=0.38, back=0.95)
    M["petal_b"] = foliage("pale petals", (0.50, 0.49, 0.53), (0.74, 0.72, 0.76), spec=0.25, rough=0.55, trans=0.38, back=0.95)
    M["stamen"] = pbr("flower eye", (0.33, 0.32, 0.24), rough=(0.7, 0.9), nscale=200.0, bump=0.8, bscale=900.0)
    M["stem"] = foliage("stems", (0.035, 0.060, 0.034), (0.090, 0.130, 0.072), spec=0.45, rough=0.45, trans=0.2)
    M["paper"] = pbr("plain wrap", (0.46, 0.455, 0.44), rough=(0.7, 0.85), nscale=9.0, cvar=0.08, bump=0.4, bscale=70.0)
    M["ribbon"] = pbr("pale ribbon", (0.62, 0.63, 0.65), rough=(0.3, 0.45), nscale=9.0, cvar=0.06)
    # the drone
    M["shell"] = pbr("drone shell", (0.235, 0.240, 0.248), rough=(0.38, 0.5), nscale=14.0, cvar=0.06, bump=0.08, bscale=300.0)
    M["shell_dark"] = pbr("drone parts", (0.030, 0.031, 0.034), rough=(0.4, 0.55), nscale=20.0)
    M["prop"] = blur_disc()
    # emitters (no haze)
    M["lens"] = emit("street lamp lens", COLD, 60.0, sampling="NONE")
    M["porch_glass"] = emit("porch lamp glass", PORCH, 9.0, sampling="NONE")
    M["porch_bulb"] = emit("porch lamp bulb", PORCH, 60.0, sampling="NONE")
    M["town_light"] = emit("town light", COLD, 26.0, sampling="NONE")
    M["window_dim"] = emit("a lit room far off", ROOM, 0.42, sampling="NONE")
    M["strobe"] = emit("drone strobe", (0.86, 0.93, 1.0), 90.0, sampling="NONE")
    M["halo"] = halo("lamp halo", COLD, 0.55, 7.0)
    M["halo_porch"] = halo("porch halo", PORCH, 0.30, 5.0)
    M["halo_strobe"] = halo("strobe halo", (0.86, 0.93, 1.0), 1.5, 9.0)
    M["halo_flame"] = halo("flame halo", (1.0, 0.92, 0.81), 0.10, 4.0)
    return M


def roof_far(name, a, c):
    """A shingled roof seen from 15 m or from the air: courses and tabs as tone, weather patches, a tone per house."""
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    o = _world(nt)
    x, y, z = _xyz(nt, tc)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, y), cc.inputs[0])
    _link(nt, _math(nt, "MULTIPLY", z, 1.9), cc.inputs[1])
    br = _n(nt, "ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Brick Width"].default_value = 0.34
    br.inputs["Row Height"].default_value = 0.15
    br.inputs["Color1"].default_value = (*a, 1)
    br.inputs["Color2"].default_value = (*c, 1)
    br.inputs["Mortar"].default_value = (*(v * 0.35 for v in a), 1)
    _link(nt, cc.outputs[0], br.inputs["Vector"])
    col = br.outputs["Color"]
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 5.0, 0.65), 0.42, 0.7, 0.0, 0.55), col, a)
    col = _mix(nt, _maprange(nt, _obj_random(nt), 0.0, 1.0, 0.0, 0.5), col, tuple(v * 1.25 for v in c))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 2.0, 0.6), 0.3, 0.7, 0.6, 0.85), b.inputs["Roughness"])
    _bump(nt, b, br.outputs["Fac"], 0.5, 0.006)
    return m


def blur_disc(name="spinning propeller"):
    """A propeller caught turning: a faint grey disc, denser in two broad opposed sweeps, clear at the hub."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.052, 0.056, 1)
    b.inputs["Roughness"].default_value = 0.4
    x, y, z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"])
    an = _math(nt, "ARCTAN2", y, x)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y)))
    sw = _math(nt, "POWER", _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", an, 2.0)), -1.0, 1.0, 0.0, 1.0), 2.5)
    a = _maprange(nt, sw, 0.0, 1.0, 0.10, 0.62)
    a = _math(nt, "MULTIPLY", a, _maprange(nt, r, 0.055, 0.105, 0.35, 1.0))
    _link(nt, a, b.inputs["Alpha"])
    return m
