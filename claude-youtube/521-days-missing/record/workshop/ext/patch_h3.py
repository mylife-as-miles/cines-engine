D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
import os
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:100]); s=s.replace(a,b)
    compile(s,f,"exec"); open(D+f+".tmp","w").write(s); os.replace(D+f+".tmp",D+f)

# ------------------------------------------------------------------ materials
edit("house_exterior_mats.py",[
('''    d = _math(g, "MAXIMUM", _math(g, "SUBTRACT", lp.outputs["Ray Length"], 900.0), 0.0)
''','''    d0 = _n(g, "ShaderNodeValue", name="air_d0")
    d0.outputs[0].default_value = 900.0
    d = _math(g, "MAXIMUM", _math(g, "SUBTRACT", lp.outputs["Ray Length"], d0.outputs[0]), 0.0)
'''),
('''with distance, f = k (1 - exp(-(d - d0) / dd)). Nothing nearer than d0 (the road_far lens to the house) changes, so
    the house stands clear of the hazed valley behind it.''','''with distance, f = k (1 - exp(-(d - d0) / dd)). Nothing nearer than d0 (for road_far, the lens to the house) changes,
    so the house stands clear of the hazed valley behind it.'''),
('NO_HAZE = ("street lens",','NO_HAZE = ("street lens", "lamp halo",'),
('def set_time(time):\n    (rgb, k), layers = AIR[time]\n    g = haze_group()\n','def set_time(time, air_from=900.0):\n    (rgb, k), layers = AIR[time]\n    g = haze_group()\n    g.nodes["air_d0"].outputs[0].default_value = air_from\n'),
('LAMP = (1.0, 0.74, 0.44)             # the streetlamp: an old lamp\'s pale gold, never the signal\'s orange','LAMP = (1.0, 0.79, 0.52)             # the streetlamps: an old lamp\'s pale gold, never the signal\'s orange'),
('''def _wn(nt, a, b, c=0.0):''','''def halo(name, rgb, strength):
    """The dusty air round a lamp: a card (radius 1 in its own XY, turned to the camera by the stage) that only adds
    light, falling off smoothly to nothing at its rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ln = _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
    _link(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"], ln.inputs[0])
    f = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", 1.0, ln.outputs["Value"]), 0.0)
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "POWER", f, 2.6), 0.30), _math(nt, "MULTIPLY", _math(nt, "POWER", f, 14.0), 0.70))
    em, tr, ad = _n(nt, "ShaderNodeEmission"), _n(nt, "ShaderNodeBsdfTransparent"), _n(nt, "ShaderNodeAddShader")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    _link(nt, _math(nt, "MULTIPLY", f, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], ad.inputs[0])
    _link(nt, tr.outputs[0], ad.inputs[1])
    _link(nt, ad.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def _wn(nt, a, b, c=0.0):'''),
('''    M["insulator"] = pbr(''','''    M["line_moon"] = pbr("power line in the moon", (0.42, 0.50, 0.62), rough=(0.35, 0.45), metal=0.25, nscale=30.0)
    M["ridge"] = pbr("ridge flashing", (0.47, 0.52, 0.56), rough=(0.38, 0.52), nscale=3.0, cvar=0.18)
    M["insulator"] = pbr('''),
('M["streetlens"] = emit("street lens", LAMP, 90.0, sampling="FRONT")','M["streetlens"] = emit("street lens", LAMP, 5.0, sampling="NONE")                       # the light itself is a lamp object\n    M["halo"] = halo("lamp halo", LAMP, 1.1)'),
])

# ------------------------------------------------------------------ the set
s=open(D+"house_exterior_set.py").read()
a=s.index("        # the streetlamp: an arm over the road and a cobra head"); b=s.index("    return tops\n\n\ndef lines():")
s=s[:a]+'''        OBJ["lamp_east"] = street_lamp(name, x, y, z0 + h - 3.0, -1.0, 11000.0, house=8600.0)
'''+s[b:]
s=s.replace('''def pole(name, x, y, lamp=False):''','''def street_lamp(name, x, y, z, side, power, house=0.0):
    """A cobra head on an arm over the road (side: -1 or +1 along Y) with an old pale-gold lamp in a drop glass, so the
    lamp itself is seen from the road and from the valley. Its light: a wide pool that is clear under the lamp and thins
    out over 15 m, and (house) what it throws toward the front of the house. Its halo: a card of dusty air."""
    parts = [tube(f"{name}_lamparm", (x, y + 0.12 * side, z), (x, y + 2.3 * side, z + 0.35), 0.035, M["galv"]),
             tube(f"{name}_lampbrace", (x, y + 0.12 * side, z - 0.5), (x, y + 1.3 * side, z + 0.2), 0.02, M["galv"])]
    head = sk.box(f"{name}_lamphead", (0.32, 0.66, 0.13), (x, y + 2.62 * side, z + 0.37), M["galv"], bevel=0.045)
    head.rotation_euler = (math.radians(6.0 * side), 0, 0)
    glass = sk.sphere(f"{name}_lamplens", 0.15, (x, y + 2.68 * side, z + 0.31), M["streetlens"])
    glass.scale = (0.92, 1.45, 1.05)
    glass.visible_shadow = False
    parts += [head, glass]
    at = (x, y + 2.68 * side, z + 0.24)
    lights = []

    def spot(nm, w, cone, blend, soft, d):
        li = bpy.data.lights.new(nm, "SPOT")
        li.energy, li.color = w, mt.LAMP
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(cone), blend, soft
        ob = _link(bpy.data.objects.new(nm, li))
        ob.location = at
        _aim(ob, d)
        lights.append(ob)
    spot(f"{name}_pool", power, 158.0, 0.45, 0.22, (0.0, 0.0, -1.0))
    if house:
        spot(f"{name}_house", house, 58.0, 1.0, 0.22, (0.0 - x, 13.0 - at[1], 1.4 - at[2]))
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    card = mesh_obj(f"{name}_halo", [(math.cos(t), math.sin(t), 0.0) for t in a], [tuple(range(48))], M["halo"])
    card.location = (at[0], at[1], at[2] + 0.06)
    for k in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(card, f"visible_{k}", False)
    return dict(parts=parts, lights=lights, halo=card, glass=glass)


def pole(name, x, y, lamp=False):''')
s=s.replace('''def mailbox():''','''def west_lamp():
    """The next street lamp along the road, on its own pole at the south shoulder a few metres outside the wide frame's
    left edge: its pool comes into that frame over the road and the verge, on the word's faces and thinly on the gable."""
    x, y = WEST_LAMP
    z0 = gzf(x, y)
    p = sk.cyl("lamp_west_pole", 0.10, 9.4, (x, y, z0 + 3.9), M["pole"], verts=16, r2=0.075)
    OBJ["lamp_west"] = street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 12200.0)
    OBJ["lamp_west"]["parts"].append(p)


def mailbox():''')
open(D+"house_exterior_set.py","w").write(s)
edit("house_exterior_set.py",[
('POLE_Y = 5.4\n','POLE_Y = 5.4\nWEST_LAMP = (-30.0, -5.6)                          # the lamp just outside the wide frame, on the south shoulder\n'),
('CAP_Z = 0.505                                     # top of the steel drip cap over it','CAP_Z = 0.505                                     # top of the steel ledge over it'),
('WORD_ARTICLES = ("THE ARTICLES", 0.52, (-16.55, -7.3), -40.0) ','WORD_ARTICLES = ("THE ARTICLES", 0.50, (-17.0, -7.25), -50.0) '),
('# on the steel cap over the basement window','# on the steel ledge over the basement window'),
('bx("bwin_cap", x0 - 0.28, x1 + 0.28, HY0 - 0.105, HY0 - 0.03,','bx("bwin_cap", x0 - 0.28, x1 + 0.28, HY0 - 0.094, HY0 - 0.03,'),
('RIDGE + 0.04, RIDGE + 0.1, M["roof"], bevel=0.02)','RIDGE + 0.04, RIDGE + 0.1, M["ridge"], bevel=0.02)'),
('''    OBJ["amber"] = [lo, lo2]
''','''    # and what the lit sill and the ground before it throw back up: onto the ledge, the undersides and the lower faces
    # of whatever stands on it
    l3 = bpy.data.lights.new("amber_up", "AREA")
    l3.shape, l3.size, l3.size_y = "RECTANGLE", 0.72, 0.03
    l3.energy, l3.color = 0.55, mt.AMBER
    lo3 = _link(bpy.data.objects.new("amber_up", l3))
    lo3.location = ((x0 + x1) / 2, HY0 - 0.185, z0 + 0.02)
    _aim(lo3, (0.0, 0.26, 1.0))
    lo3.visible_camera = lo3.visible_glossy = lo3.visible_transmission = False
    OBJ["amber"] = [lo, lo2, lo3]
'''),
('sag(tops[a][k], tops[b][k], 0.55 + 0.1 * k, n=28), 0.007, M["line"])','sag(tops[a][k], tops[b][k], 0.55 + 0.1 * k, n=28), 0.010, M["line"])'),
('    lines()\n','    lines()\n    west_lamp()\n'),
('mobile_home("nb_mobile", 14.6, 200.4, 86.0)','mobile_home("nb_mobile", *NB_MOBILE, 86.0)'),
('    # far behind the lot, a little left in the long lens (only road_far sees it): end-on-ish, low and hazed\n','    # far behind the lot, a little left in the long lens (rendered for road_far only): end-on-ish, low and hazed\n'),
('FENCE_N, FENCE_S = 6.6, -10.6','NB_MOBILE = (41.0, 206.0)                          # the mobile home behind the lot\nFENCE_N, FENCE_S = 6.6, -10.6'),
('the pole down the road carries the one cold streetlamp','the pole down the road carries a pale-gold streetlamp'),
])

# ------------------------------------------------------------------ the long lens, nearer
edit("house_exterior_far.py",[
('FAR_DIST = 900.0\n','FAR_DIST = 520.0                            # 900 m until the colour pass: the house is 1.7 times larger in the frame now\n'),
('about 900 m south-south-west of the house','about 520 m south-south-west of the house'),
('((s > 640.0) & (s < 1000.0) & (np.abs(t) < 0.018 * s))','((s > FAR_DIST - 260.0) & (s < FAR_DIST + 100.0) & (np.abs(t) < 16.0))'),
('    s = 150.0 + 1500.0 * rng.uniform(0, 1, n) ** 1.6 ','    s = 105.0 + 1300.0 * rng.uniform(0, 1, n) ** 1.6 '),
('dist = rng.uniform(1500.0, 2900.0, n)','dist = rng.uniform(FAR_DIST + 600.0, FAR_DIST + 2000.0, n)'),
('    s = 150.0 + u * (FAR_DIST - 150.0 - 22.0)\n','    s = 110.0 + u * (FAR_DIST - 110.0 - 22.0)\n'),
('    t = -14.0 - 38.0 * u * u + 9.0 * np.sin(u * 5.0)\n','    t = -9.0 - 30.0 * u * u + 6.0 * np.sin(u * 5.0)\n'),
('enumerate(((380.0, 430.0, -160.0, 170.0), (640.0, 610.0, -190.0, 150.0)))','enumerate(((216.0, 246.0, -100.0, 110.0), (372.0, 352.0, -120.0, 100.0)))'),
('(14.6, 200.4, 12.0)','(*st.NB_MOBILE, 12.0)'),
])

# ------------------------------------------------------------------ the stage
edit("house_exterior.py",[
('SCREEN = 5.0\n','MOON_TRIM = {"road_far": 1.35}        # the valley floor sees the low moon at a graze: a little more, so its colours show\nSCREEN = 5.0\n'),
('    mt.set_time(time)\n','    mt.set_time(time, far.FAR_DIST if shot == "road_far" else 900.0)\n'),
('''    for key in ("streetlamp", "streetlamp_spill"):
        st.OBJ[key].hide_render = day
    for o in bpy.data.objects:
        if o.name.startswith("pole_21_lamplens"):
            o.active_material = st.M["lens_off" if day else "streetlens"]
''','''    bpy.data.objects["moon"].data.energy = MOON_W * MOON_TRIM.get(shot, 1.0)
    for key, here in (("lamp_east", True), ("lamp_west", shot == "wide" and not day)):      # the west lamp: the wide's own
        lamp = st.OBJ[key]
        for o in lamp["parts"]:
            o.hide_render = not here
        for o in lamp["lights"]:
            o.hide_render = day or not here
        lamp["halo"].hide_render = day or not here
        lamp["glass"].active_material = st.M["lens_off" if day else "streetlens"]
        face_camera(lamp["halo"], 1.5 if shot == "road_far" else 1.15)
    for o in bpy.data.objects:
        if o.name.startswith("line_") or o.name.startswith("service_drop"):
            o.data.materials[0] = st.M["line" if day else "line_moon"]
        elif o.name.startswith("nb_mobile_"):
            o.hide_render = shot != "road_far"
'''),
('''def set_state(shot, time, amber, word=False):''','''def face_camera(card, radius):
    """Turn a halo card (unit disc in XY) to the camera, just in front of its lamp."""
    cam = bpy.context.scene.camera
    if cam is None:
        return
    at = card.get("at") or tuple(card.location)
    card["at"] = at
    d = (cam.location - Vector(at)).normalized()
    card.location = Vector(at) + d * 0.35
    card.rotation_mode = "QUATERNION"
    card.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    card.scale = (radius, radius, radius)


def set_state(shot, time, amber, word=False):'''),
])
