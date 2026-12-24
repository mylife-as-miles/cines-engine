D="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/"
def edit(f,reps):
    s=open(D+f).read()
    for a,b,*n in reps:
        c=s.count(a); want=n[0] if n else 1
        assert c==want,(f,c,a[:80]); s=s.replace(a,b)
    open(D+f,"w").write(s)

edit("house_exterior.py",[('''    for o in [car] + list(car.children_recursive):
        o.hide_render = day
''','''    for o in [car] + list(car.children_recursive):
        if not o.get("cutter"):
            o.hide_render = day
''')])
edit("house_exterior_cars.py",[("        cut.hide_render = True\n","        cut.hide_render = True\n        cut[\"cutter\"] = True\n")])

edit("house_exterior_veg.py",[
('''def bunchgrass(name, C, m, scale=(0.5, 1.5), blades=(30, 80), height=(0.2, 0.6), seed=1, lean=1.0, tone=(0.0, 1.0)):
    """C (n, 3) clump base points (x, y, z). Returns one mesh with every blade of every clump."""''',
'''def bunchgrass(name, C, m, scale=(0.5, 1.5), blades=(30, 80), height=(0.2, 0.6), seed=1, lean=1.0, tone=(0.0, 1.0),
               heads=0.10, spread=1.0, size=None):
    """C (n, 3) clump base points (x, y, z). Returns one mesh with every blade of every clump. `heads`: the share of
    blades that are taller stems carrying a seed or flower head; `spread`: the base's width; `size`: a scale per clump
    in place of a random one."""'''),
('''    k = rng.uniform(scale[0], scale[1], n)
    nb = rng.randint''','''    k = rng.uniform(scale[0], scale[1], n)
    if size is not None:
        k = np.asarray(size, float)
    nb = rng.randint'''),
('''    rmax = 0.07 * kk
    rr = np.minimum(np.abs(rng.normal(0, 0.032, N)) * kk, rmax)''','''    rmax = 0.07 * kk * spread
    rr = np.minimum(np.abs(rng.normal(0, 0.032, N)) * kk * spread, rmax)'''),
('''    w = rng.uniform(0.0022, 0.004, N) * (0.75 + 0.25 * kk)
''','''    w = rng.uniform(0.0022, 0.004, N) * (0.75 + 0.25 * kk)
    head = np.random.RandomState(seed + 900).uniform(size=N) < heads
    h = np.where(head, h * 1.28, h)
    bend = np.where(head, bend * 0.7, bend)
    wid = np.where(head[:, None], np.array([0.62, 0.55, 0.60, 2.3]), _WID)      # a stem that opens into a head
'''),
("        ww = w * _WID[j]\n","        ww = w * wid[:, j]\n"),
("""    bunchgrass(name, centres, m, ...)   dry high-desert bunchgrass: clumps of 30-80 curved, tapering blades that fan
                                         out from a tight base, outer blades leaning and drooping more; per-vertex
                                         "h" (0 root .. 1 tip) and "tone" attributes for the material""",
"""    bunchgrass(name, centres, m, ...)   dry high-desert bunchgrass: clumps of 30-80 curved, tapering blades that fan
                                         out from a tight base, outer blades leaning and drooping more, some of them
                                         stems with a head; per-vertex "h" (0 root .. 1 tip) and "tone" attributes for
                                         the material. Also cheatgrass (low, loose), rabbitbrush (a dome of flower
                                         heads) and the loose sprigs over a sagebrush, by its arguments"""),
])

edit("house_exterior_far.py",[
('''HAZE_RGB = {"night": (0.1, 0.115, 0.145), "afternoon": (1.55, 1.6, 1.66)}   # the sky just above the hills


def hills_layers(time="night"):
    rgb_fog = HAZE_RGB[time]
    base_rgb = (0.035, 0.035, 0.034) if time == "night" else (0.16, 0.155, 0.145)
''','''def hills_layers():
    """The three rings. Each carries its own share of air; mt.set_time() gives each layer's air its colour (violet near,
    blue and paler behind)."""
'''),
('''        m = mt.hills(f"hills {k}", base_rgb)
        mt.hills_haze(m, rgb_fog, k_top''','''        m = mt.hills(f"hills {k}", mt.HILL)
        mt.hills_haze(m, (0.0, 0.0, 0.0), k_top'''),
('''each with its own skyline and its own aerial haze (camera rays mix toward the night fog colour: the near ridge''','''each with its own skyline and its own aerial haze (camera rays mix toward that layer's air colour: the near ridge'''),
('''    veg.shrubs("sage_valley", np.column_stack([x, y, z, w, h]), M["sage_far"], seed=5, lumps=(3, 5), sub=1)
''','''    gold = (N.fbm(x / 40.0 + 60.0, y / 40.0, 3) > 0.56) & (rng.uniform(size=m) < 0.65)      # rabbitbrush, in drifts
    for nm, sel, mm, sd in (("sage_valley", ~gold, "sage_far", 5), ("rabbit_valley", gold, "rabbit_far", 15)):
        veg.shrubs(nm, np.column_stack([x, y, z, w, h])[sel], M[mm], seed=sd, lumps=(3, 5), sub=1)
'''),
('''                                 ("grass_bench_hi", ~lo, (0.25, 0.55), (0.85, 1.45), 52)):''','''                                 ("grass_bench_hi", ~lo, (0.25, 0.55), (0.85, 1.45), 52)):'''),
('''    veg.shrubs("scrub_lot", np.column_stack([x, y, st.ground_z(x, y), w, w * rng.uniform(0.6, 0.95, n)]), M["sage_far"],
               seed=8, lumps=(3, 6), sub=1)
''','''    P = np.column_stack([x, y, st.ground_z(x, y), w, w * rng.uniform(0.6, 0.95, n)])
    gold = (N.fbm(x / 18.0 + 60.0, y / 18.0, 3) > 0.55) & (rng.uniform(size=n) < 0.7)
    veg.shrubs("scrub_lot", P[~gold], M["sage_far"], seed=8, lumps=(3, 6), sub=1)
    veg.shrubs("scrub_rabbit", P[gold], M["rabbit_far"], seed=18, lumps=(4, 7), sub=1)
'''),
('''    gx, gy = veg.scatter(rng, (-90.0, 90.0, -70.0, 110.0), 0.6,''','''    gx, gy = veg.scatter(rng, (-90.0, 90.0, -70.0, 110.0), 0.9,'''),
])

edit("house_exterior_set.py",[
('sp.energy, sp.color = 3800.0, mt.COLD','sp.energy, sp.color = 5200.0, mt.LAMP'),
('sp2.energy, sp2.color = 2600.0, mt.COLD','sp2.energy, sp2.color = 700.0, mt.LAMP'),
('an arm over the road and a cobra head with a lit cold lens; a 70 degree pool straight','an arm over the road and a cobra head with an old pale-gold lamp; a 70 degree pool straight'),
('li.energy, li.color = 0.7, mt.AMBER','li.energy, li.color = 5.0, mt.AMBER'),
('l2.energy, l2.color = 0.25, mt.AMBER','l2.energy, l2.color = 1.1, mt.AMBER'),
('-W / 2 - 0.03, -W / 2 + 0.01, 1.05, 3.05, M["door"]','-W / 2 - 0.03, -W / 2 + 0.01, 1.05, 3.05, M["door_far"]'),
('-1.0, -0.1, -d / 2 - 0.03, -d / 2 + 0.01, 0.55, 2.6, M["door"]','-1.0, -0.1, -d / 2 - 0.03, -d / 2 + 0.01, 0.55, 2.6, M["door_far"]'),
('def build(time="night"):\n    global TIME\n    TIME = time\n    OBJ.clear()\n    mt.materials(time)\n','def build():\n    """The whole set, for every time of day: mt.set_time() and house_exterior.set_state() switch it."""\n    OBJ.clear()\n    mt.materials()\n'),
('far.hills_layers(time)','far.hills_layers()'),
('    mt.haze_all(time)\n    print(f"HOUSE set ({time}): ','    mt.haze_all()\n    print(f"HOUSE set: '),
# grass in the lot
('''    veg.bunchgrass("grass_lot", pts(gx[keep], gy[keep]), M["grass"], seed=2)
''','''    veg.bunchgrass("grass_lot", pts(gx[keep], gy[keep]), M["grass"], blades=(45, 100), seed=2)
'''),
('''    veg.bunchgrass("grass_south", pts(sx, sy), M["grass"], seed=6)
''','''    veg.bunchgrass("grass_south", pts(sx, sy), M["grass"], blades=(45, 100), seed=6)
'''),
('''M["grass"], scale=(1.1, 1.7), blades=(50, 90), height=(0.3, 0.62), seed=9)''','''M["grass"], scale=(1.0, 1.6), blades=(80, 150), height=(0.26, 0.60), heads=0.22, seed=9)

    # cheatgrass: a low loose rust-red and straw carpet between the bunches, in drifts, thickest along the fences, the
    # road's edge and near the wide lens
    def cheat_mask(x, y):
        drift = veg.smooth(0.40, 0.60, N.fbm(x / 9.0 + 40.0, y / 9.0 - 12.0, 4))
        verge = veg.smooth(3.0, 0.4, np.abs(np.abs(y) - ROAD_HW - SHOULDER - 0.6))
        return _excl(x, y) * np.clip(0.06 + 0.94 * drift + 0.5 * verge, 0.0, 1.0) * _sight(x, y, 0.5)
    qx, qy = veg.scatter(rng, (-42.0, 40.0, ROAD_HW + SHOULDER, 34.0), 4.5, cheat_mask)
    keep = _rect_dist(qx, qy, BWIN[0] - 0.5, BWIN[1] + 0.6, HY0 - 2.6, HY0) > 0.0
    veg.bunchgrass("cheat_lot", pts(qx[keep], qy[keep]), M["cheat"], scale=(0.5, 1.1), blades=(9, 20), height=(0.08, 0.22),
                   heads=0.5, spread=3.0, lean=1.4, seed=31)
    qx, qy = veg.scatter(rng, (-34.0, 22.0, -13.5, -ROAD_HW - SHOULDER), 16.0,
                         lambda x, y: cheat_mask(x, y) * veg.smooth(46.0, 6.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
                         * veg.smooth(0.7, 1.4, np.hypot(x - wide_cam[0], y - wide_cam[1])))
    veg.bunchgrass("cheat_south", pts(qx, qy), M["cheat"], scale=(0.5, 1.2), blades=(9, 22), height=(0.08, 0.24),
                   heads=0.5, spread=3.0, lean=1.4, seed=32)

    # rabbitbrush: rounded domes of old-gold flower heads, along the verges, the fences and here and there in the lot
    def rabbit_mask(x, y):
        edge = np.maximum(veg.smooth(2.2, 0.4, np.abs(np.abs(y) - ROAD_HW - SHOULDER - 1.4)), veg.smooth(1.4, 0.3, np.abs(y - FENCE_N)))
        near = veg.smooth(2.6, 4.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
        return _excl(x, y) * (0.10 + 0.5 * edge) * veg.smooth(0.42, 0.62, N.fbm(x / 7.0 - 25.0, y / 7.0, 3)) * _sight(x, y, 1.6) * near
    qx, qy = veg.scatter(rng, (-45.0, 45.0, -14.0, 40.0), 0.9, rabbit_mask)
    keep = (_rect_dist(qx, qy, *winbox) > 1.2) & (_rect_dist(qx, qy, HX0, HX1, HY0, HY1) > 1.0) & (np.abs(qx - CAR[0]) > 2.4)
    qx, qy = qx[keep], qy[keep]
    veg.bunchgrass("rabbit_lot", pts(qx, qy), M["rabbit"], scale=(0.75, 1.45), blades=(150, 230), height=(0.30, 0.52), heads=0.62,
                   spread=1.6, lean=1.15, seed=33)'''),
('M["grass"], scale=(0.8, 1.0), blades=(40, 60), height=(0.3, 0.5), seed=12)','M["grass"], scale=(0.8, 1.0), blades=(34, 52), height=(0.28, 0.48), seed=12)'),
('''    # small stones: along both shoulders''','''    # loose silver sprigs over the sagebrush near the cameras, so a bush has an edge of leaves, not a smooth lump
    for nm, px, py, psz, sd in (("lot", ax_, ay_, asz, 35), ("south", bx_, by_, wsz, 36)):
        near = np.minimum(np.hypot(px - wide_cam[0], py - wide_cam[1]), np.hypot(px - 9.0, py - 3.6)) < 34.0
        px, py, psz = px[near], py[near], psz[near]
        if not len(px):
            continue
        rep = np.repeat(np.arange(len(px)), 9)
        a = rng.uniform(0, 2 * math.pi, len(rep))
        r = psz[rep] * 0.40 * np.sqrt(rng.uniform(0, 1, len(rep)))
        sxx, syy = px[rep] + r * np.cos(a), py[rep] + r * np.sin(a)
        szz = _z(sxx, syy) + psz[rep] * rng.uniform(0.22, 0.50, len(rep))
        veg.bunchgrass(f"sprigs_{nm}", np.column_stack([sxx, syy, szz]), M["sprig"], blades=(26, 44), height=(0.16, 0.34),
                       heads=0.55, spread=1.8, lean=1.5, size=psz[rep] * rng.uniform(0.8, 1.2, len(rep)), seed=sd)
    # small stones: along both shoulders'''),
('''    n = len(ax_)
    wsz = rng.uniform(0.35, 1.2, n)
    veg.shrubs("sage_lot"''','''    n = len(ax_)
    wsz = asz = rng.uniform(0.35, 1.2, n)
    veg.shrubs("sage_lot"'''),
])
