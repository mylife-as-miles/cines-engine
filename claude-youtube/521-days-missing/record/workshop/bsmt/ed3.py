D="$WORK/bsmt/new/"
p=D+"basement_room.py"
s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''MOON_RGB = (0.66, 0.80, 1.0)
GLOW_RGB = (0.60, 0.77, 1.0)
AMBER = (1.0, 0.19, 0.0)          # deep: AgX and the grade pull it back to the film's amber
''','''MOON_RGB = (0.54, 0.84, 0.94)      # blue-green
GLOW_RGB = (0.47, 0.82, 0.92)
AMBER = (1.0, 0.30, 0.03)          # the film's reserved orange (design/COLOR_V2.md): the phone's, and nothing else's here
AMBER_ON = (1.0, 0.40, 0.055)      # the same orange on her: plum cloth and brown hair take the green out of it, this gives it back
BACK_RGB = (0.90, 0.92, 1.0)       # the room's own light on her back: near white, so her clothes keep their colours
''')
r('''"call": dict(moon=(30.0, 38.0), sun=17.0, lift=0.12, glow=210.0, spill=54.0, rim=330.0, haze=0.018, air=140.0, show=("crate", "teen"), amber=1.0),''',
'''"call": dict(moon=(30.0, 38.0), sun=17.0, lift=0.12, glow=225.0, spill=60.0, spill_x=0.75, rim=800.0, back=150.0, room=16.0, haze=0.014, air=185.0,
                 show=("crate", "teen"), amber=1.0),''')
r('''sun=17.0, lift=0.12, glow=235.0, spill=60.0, rim=360.0, haze=0.017, air=140.0,
                      show=("crate", "teen", "column"), amber=1.15),''','''sun=19.0, lift=0.12, glow=310.0, spill=80.0, spill_x=0.75, rim=900.0, back=180.0, room=24.0, haze=0.0135, air=195.0,
                      show=("crate", "teen", "column"), amber=1.15),''')
r('''sun=7.0, lift=0.34, glow=165.0, spill=54.0, haze=0.018, air=120.0, show=()),''','''sun=8.0, lift=0.34, glow=180.0, spill=58.0, room=8.0, haze=0.014, air=150.0, show=()),''')
r('''haze=0.0, rake=150.0, show''','''haze=0.0, rake=175.0, edge=5.0, show''')
r('''colour=(0.86, 0.92, 1.0))''','''colour=(0.80, 1.0, 0.98))''')
r('''("wall_rim", (2.3, -1.3, 2.1), 0.33, 0.30), ("room_fill", (2.0, 2.8, 2.3), 0.065, 0.5)):
        q = _light(nm, "POINT", at, GLOW_RGB, shadow_soft_size=size)''','''("wall_rim", (2.3, -1.3, 2.1), 0.28, 0.30), ("room_fill", (2.0, 2.8, 2.3), 0.0, 0.5)):
        q = _light(nm, "POINT", at, BACK_RGB if nm == "room_fill" else GLOW_RGB, shadow_soft_size=size)''')
r('''a third as much from the other side, off the bare wall; and a breath of the room on her back''','''a third as much from the other side, off the bare wall; and the room itself on her back (its own strength, `back`)''')
r('''    # the phone frame's key''','''    # what the window's light becomes after it has been round the room: one wide weak source high behind the camera
    m = _light("room_bounce", "AREA", (0.3, 3.4, 2.25), (0.52, 0.86, 0.84), shape="RECTANGLE", size=4.2, size_y=3.0)
    _aim(m, (-0.10, -0.80, -0.60))
    m.visible_glossy = m.visible_volume_scatter = False
    G["room"] = m
    # the phone frame's key''')
r('''    # the lit display's halo on the wool''','''    # a strip low on the window's side, only for the phone's metal band: the line of light along its edge
    e = _light("phone_edge", "AREA", at + Vector((0.45, -0.95, 0.52)), GLOW_RGB, shape="RECTANGLE", size=0.90, size_y=0.12)
    _aim(e, at + Vector((0, 0, 0.09)) - e.location)
    _linked(e, "receiver", "phone band", [o for o in st.OBJ["phone"] if o.name != "screen_phone"])
    G["edge"] = e
    # the lit display's halo on the wool''')
r('''    a["watts"] = 0.6
''','''    a["watts"] = 1.5
''')
r('''    room = [o for o in bpy.data.objects if o.name in ("floor", "grit")] + st.OBJ["crate"]
''','''    slab = [o for o in bpy.data.objects if o.name in ("floor", "grit")]
''')
r('''    for nm, at, watts, on in (("amber_face", c + f * 0.10 + up * 0.08, 2.4, who.objects), ("amber_right", c + f * 0.02 + right * 0.40 + up * 0.22, 2.4, who.objects),
                              ("amber_left", c + f * 0.05 - right * 0.40 + up * 0.18, 2.0, who.objects), ("amber_floor", c + f * 0.42 - up * 0.10, 4.5, room)):
        q = _light(nm, "POINT", at, AMBER, shadow_soft_size=0.05)
        q.visible_glossy = False
''','''    for nm, at, watts, on in (("amber_face", c + f * 0.10 + up * 0.08, 6.0, who.objects), ("amber_right", c + f * 0.02 + right * 0.40 + up * 0.22, 7.0, who.objects),
                              ("amber_left", c + f * 0.05 - right * 0.40 + up * 0.18, 6.5, who.objects), ("amber_floor", c + f * 0.42 - up * 0.10, 16.0, slab),
                              ("amber_crate", c + f * 0.42 - up * 0.02, 45.0, st.OBJ["crate"])):
        q = _light(nm, "POINT", at, AMBER_ON if on is who.objects else AMBER, shadow_soft_size=0.05)
        q.visible_glossy = q.visible_volume_scatter = False      # (in the haze their orange would only grey the blue-green)
''')
r('''    G["spill"].data.energy = L["spill"]
''','''    G["spill"].data.energy = L["spill"]
    G["spill"].location.x = G["spill"].get("x0", G["spill"].location.x) + L.get("spill_x", 0.0)
    G["room"].data.energy = L.get("room", 0.0)
    G["edge"].data.energy = L.get("edge", 0.0)
''')
r('''    s.visible_glossy = False
    _linked(s,''','''    s.visible_glossy = False
    s["x0"] = s.location.x
    _linked(s,''')
r('''        o.data.energy = o["share"] * L.get("rim", 0.0) if G.get("teen") else 0.0
''','''        o.data.energy = (L.get("back", 0.0) if o.name == "room_fill" else o["share"] * L.get("rim", 0.0)) if G.get("teen") else 0.0
''')
r('''G["glow"], G["spill"], G["rake"], *G["rim"]''','''G["glow"], G["spill"], G["room"], G["rake"], G["edge"], *G["rim"]''')
r('''        kw["noise_threshold"] = min(kw.get("noise_threshold", 0.03), 0.02)
        return orig(*args, **kw)
''','''        kw["noise_threshold"] = min(kw.get("noise_threshold", 0.03), 0.02)
        done = orig(*args, **kw)
        # shoot.py writes the screen's corners only for a file named final_*; the colour finals are named color_*
        stem, name = os.path.splitext(args[0])[0], which_camera()
        if os.path.basename(stem).startswith("color_") and name.startswith("phone"):
            sc = bpy.context.scene
            with open(stem + ".corners.json", "w") as f:
                json.dump(frame_metadata(name, sc, (sc.render.resolution_x, sc.render.resolution_y)), f, indent=2)
                f.write("\\n")
        return done
''')
open(p,"w").write(s)
