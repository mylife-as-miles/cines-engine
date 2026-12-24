D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:90]); s=s.replace(a,b)
    open(D+f,"w").write(s)
edit("house_exterior_set.py",[
("import house_exterior_veg as veg\n","import house_exterior_veg as veg\nimport house_exterior_word as word\n"),
('''FENCE_N, FENCE_S = 6.6, -10.6''','''# the words that stand here (house_exterior_word): capitals' height (m), the middle (x, y), the turn from +X (degrees)
WORD_ARTICLES = ("THE ARTICLES", 0.54, (-16.2, -7.3), -40.0)      # in the grass of the south verge, before the wide lens
WORD_OCTOBER = ("OCTOBER 2026", 0.105, (3.0, 11.93), 0.0)         # on the steel cap over the basement window
WIDE_EYE, WIDE_AIM = (-20.5, -12.2, 1.1), (1.9, 7.75)
FENCE_N, FENCE_S = 6.6, -10.6'''),
('''    # basement: walls, floor, joists, one pipe''','''    bx("bwin_cap", x0 - 0.28, x1 + 0.28, HY0 - 0.105, HY0 - 0.03, CAP_Z - 0.012, CAP_Z, M["dark_metal"], bevel=0.002)
    # basement: walls, floor, joists, one pipe'''),
('BGLASS_Y = HY0 + 0.1 ','CAP_Z = 0.505                                     # top of the steel drip cap over it\nBGLASS_Y = HY0 + 0.1 '),
('fence("fence_south", -45.0, 40.0, FENCE_S, spacing=3.1, seed=3)','fence("fence_south", -45.0, 40.0, FENCE_S, spacing=3.1, seed=3, gaps=((-20.5, -19.9),))      # an open gateway by the lens'),
('''def _z(x, y):
    return ground_z(x, y) - 0.01
''','''def _z(x, y):
    return ground_z(x, y) - 0.01


def _below_word(x, y, k, height):
    """Clump scales k limited so that nothing between the wide lens and the place of its word rises above the foot of
    the letters (the grass gets shorter toward them), in every plate, with the word or without."""
    text, size, (cx, cy), yaw = WORD_ARTICLES
    f = np.array([WIDE_AIM[0] - WIDE_EYE[0], WIDE_AIM[1] - WIDE_EYE[1]])
    f /= np.linalg.norm(f)
    r = np.array([f[1], -f[0]])

    def cam(px, py):
        return (px - WIDE_EYE[0]) * f[0] + (py - WIDE_EYE[1]) * f[1], (px - WIDE_EYE[0]) * r[0] + (py - WIDE_EYE[1]) * r[1]
    half = word.layout(text)[1] * size / 2
    a = math.radians(yaw)
    (d0, t0), (d1, t1) = (cam(cx + s * half * math.cos(a), cy + s * half * math.sin(a)) for s in (-1.0, 1.0))
    d, t = cam(np.asarray(x, float), np.asarray(y, float))
    u = t / np.maximum(d, 0.05)
    # the depth of the word's line along each ray t = u d
    m = (d1 - d0) / (t1 - t0)
    dw = (d0 - m * t0) / np.maximum(1.0 - m * u, 1e-3)
    inside = (d > 0.0) & (u > t0 / d0 - 0.05) & (u < t1 / d1 + 0.05) & (d < dw + 0.12)
    room = np.maximum(WIDE_EYE[2] * (1.0 - d / dw) + 0.015, 0.0) / (height * 1.47)
    return np.where(inside, np.minimum(k, room), k)
'''),
('''    veg.bunchgrass("grass_south", pts(sx, sy), M["grass"], blades=(45, 100), seed=6)
''','''    k = _below_word(sx, sy, rng.uniform(0.5, 1.5, len(sx)), 0.6)
    veg.bunchgrass("grass_south", pts(sx, sy)[k > 0.3], M["grass"], blades=(45, 100), size=k[k > 0.3], seed=6)
'''),
('''    veg.bunchgrass("grass_fg", pts(fx, fy), M["grass"], scale=(1.0, 1.6), blades=(80, 150), height=(0.26, 0.60), heads=0.22, seed=9)
''','''    k = _below_word(fx, fy, rng.uniform(1.0, 1.6, 30), 0.60)
    veg.bunchgrass("grass_fg", pts(fx, fy)[k > 0.3], M["grass"], blades=(80, 150), height=(0.26, 0.60), heads=0.22, size=k[k > 0.3], seed=9)
'''),
('''    veg.bunchgrass("cheat_south", pts(qx, qy), M["cheat"], scale=(0.5, 1.2), blades=(9, 22), height=(0.08, 0.24),
                   heads=0.5, spread=3.0, lean=1.4, seed=32)
''','''    k = _below_word(qx, qy, rng.uniform(0.5, 1.2, len(qx)), 0.24)
    veg.bunchgrass("cheat_south", pts(qx, qy)[k > 0.08], M["cheat"], blades=(12, 26), height=(0.08, 0.24),
                   heads=0.5, spread=3.0, lean=1.4, size=k[k > 0.08], seed=32)
'''),
('& (np.abs(qx - CAR[0]) > 2.4)\n','& (np.abs(qx - CAR[0]) > 2.4) \\\n        & (_below_word(qx, qy, np.full(len(qx), 1.45), 0.52) > 1.4)\n'),
('scale=(0.8, 1.0), blades=(34, 52), height=(0.28, 0.48), seed=12)','size=np.array([0.42, 0.40, 1.0]), blades=(40, 60), height=(0.28, 0.48), seed=12)'),
('''    cx = np.array([3.05, 3.3, 3.95])
    cy = np.array([10.35, 10.0, 10.55])
''','''    cx = np.array([3.05, 3.3, 4.12])
    cy = np.array([10.35, 10.0, 10.62])
'''),
('two clumps left, one right, near the lens','two low clumps, one tall on the right edge'),
('''    OBJ["hills"] = far.hills_layers()
''','''    OBJ["hills"] = far.hills_layers()
    OBJ["word"] = {"wide": word.build("word_articles", *WORD_ARTICLES, gzf, seed=5),
                   "window": word.build("word_october", *WORD_OCTOBER, lambda x, y: CAP_Z, seed=8, sink=0.0, tilt=0.6,
                                        material=word.paint("word paint small", size=0.105))}
'''),
])
edit("house_exterior.py",[
('''CARS = os.environ.get("CARS", "0").strip() == "1" and TIME == "afternoon"
''','''CARS = os.environ.get("CARS", "0").strip() == "1" and TIME == "afternoon"
WORD = os.environ.get("WORD", "off").strip().lower() in ("on", "1")
'''),
('''CAMERAS.update({n + suffix: cfg for n, cfg in SHOTS.items() for suffix in STATES})
''','''CAMERAS.update({n + suffix: cfg for n, cfg in SHOTS.items() for suffix in STATES})
CAMERAS.update({n + "_word": CAMERAS[n] for n in ("wide_amber0", "window_amber1")})       # the same plate with its word
'''),
('''    """(shot, time, amber) of a camera name; a bare name takes the environment's TIME and AMBER."""
    for suffix, (time, amber) in STATES.items():
        if name and name.endswith(suffix):
            return name[:-len(suffix)], time, amber
    return name, TIME, AMBER
''','''    """(shot, time, amber, word) of a camera name; a bare name takes the environment's TIME, AMBER and WORD."""
    word = WORD
    if name and name.endswith("_word"):
        name, word = name[:-len("_word")], True
    for suffix, (time, amber) in STATES.items():
        if name and name.endswith(suffix):
            return name[:-len(suffix)], time, amber, word
    return name, TIME, AMBER, word
'''),
('def set_state(shot, time, amber):\n    """Night or afternoon, the window lit or dark: lights, lamp, door, vehicle, air. The sky follows in _pre."""','def set_state(shot, time, amber, word=False):\n    """Night or afternoon, the window lit or dark, the shot\'s word standing or not: lights, lamp, door, vehicle, air,\n    letters. The sky follows in _pre."""'),
('    STATE.update(shot=shot, time=time)\n','    for key, letters in st.OBJ["word"].items():\n        st.word.show(letters, word and key == shot)\n    STATE.update(shot=shot, time=time)\n'),
('shot, time, amber = state_of(name)','shot, time, amber, word = state_of(name)'),
('    set_state(shot, time, amber)\n','    set_state(shot, time, amber, word)\n'),
('({time}, amber {int(amber)})','({time}, amber {int(amber)}, word {int(word)})'),
('''CARS=1 (afternoon only) puts''','''Two shots carry a word as solid letters standing in the place (house_exterior_word.py): THE ARTICLES in the grass of the
verge before the wide lens, OCTOBER 2026 on the cap over the basement window. WORD=on (default off) with a bare name,
or the camera names wide_amber0_word and window_amber1_word, stand them there; nothing else changes, so the edit can
wipe from the plate to its word.

CARS=1 (afternoon only) puts'''),
('camera names carries' if False else 'house_exterior_sky.py. A wrapper','house_exterior_sky.py. A wrapper'),
])
edit("desert_road_set.py",[
("import desert_road_mats as mt\n","import desert_road_mats as mt\nimport house_exterior_word as word\n"),
('''def _density(x, y, near''','''# the word that stands at the stop (house_exterior_word): capitals' height (m), the middle (x, y), the turn from +X
WORD_ONTARIO = ("ONTARIO, OREGON", 0.47, (-3.2, 507.0), -12.0)
STOP_EYE = (-5.3, 496.0)


def _clear_of_word(x, y):
    """False for plants between the stop's lens and the place of its word (in every plate, with the word or without)."""
    text, size, (cx, cy), yaw = WORD_ONTARIO
    half, a = word.layout(text)[1] * size / 2 + 0.3, math.radians(yaw)
    ends = [math.atan2(cx + s * half * math.cos(a) - STOP_EYE[0], cy + s * half * math.sin(a) - STOP_EYE[1]) for s in (-1, 1)]
    dx, dy = np.asarray(x) - STOP_EYE[0], np.asarray(y) - STOP_EYE[1]
    ang = np.arctan2(dx, dy)
    return ~((ang > ends[0]) & (ang < ends[1]) & (dy > 0.0) & (dy < cy - STOP_EYE[1] + 1.2))


def _density(x, y, near'''),
('''    x, y = _sample(rng, -240, 240, -300, 900, 2.0, tuft_d)
''','''    x, y = _sample(rng, -240, 240, -300, 900, 2.0, tuft_d)
    keep = _clear_of_word(x, y)
    x, y = x[keep], y[keep]
'''),
('''    x, y = _sample(rng, -420, 420, -380, 1500, 0.17, rabbit_d)
''','''    x, y = _sample(rng, -420, 420, -380, 1500, 0.17, rabbit_d)
    keep = _clear_of_word(x, y)
    x, y = x[keep], y[keep]
'''),
])
edit("desert_road_mats.py",[
('STOP_SUN_DIR = _toward(-0.97, 0.24, 14.0)      # the stop: the same sun, further along the road\'s bend of the day','STOP_SUN_DIR = _toward(-0.88, -0.47, 14.0)     # the stop: a little further behind the lens, on the cars and the word'),
])
edit("desert_road.py",[
('''V = {}           # the vehicles''','''WORD = os.environ.get("WORD", "off").strip().lower() in ("on", "1")
CAMERAS["stop_word"] = dict(CAMERAS["stop"])          # the same plate with its word standing on the road

V = {}           # the vehicles'''),
('''    mt.set_air(**mt.AIR_BY_TIME[t])
''','''    mt.set_air(**mt.AIR_BY_TIME[t])
    word.show(OBJ["word"], name == "stop_word" or (WORD and name == "stop"))
'''),
('''    OBJ["moon"] = _sun("moon"''','''    OBJ["word"] = word.build("word_ontario", *st.WORD_ONTARIO, lambda x, y: max(
        float(st.terrain_z(x, y)), float(st.road_z(x)) if abs(x) <= st.ROAD_HW else -9.0), seed=3)
    OBJ["moon"] = _sun("moon"'''),
('import desert_road_cars as cars  # noqa: E402\n','import desert_road_cars as cars  # noqa: E402\nimport house_exterior_word as word  # noqa: E402\n'),
('''Cameras (beat):''','''The stop carries a word as solid letters standing across the shoulder and the near lane (house_exterior_word.py):
ONTARIO, OREGON. WORD=on (default off) with the camera stop, or the camera name stop_word, stands it there; nothing
else changes, so the edit can wipe from the plate to its word.

Cameras (beat):'''),
('horizon on the upper third (room in the sky for the ONTARIO, OREGON super)','horizon on the upper third'),
])
