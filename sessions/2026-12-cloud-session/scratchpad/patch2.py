p='tools/previs/previs.py'; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, (s.count(a), a[:90])
    s=s.replace(a,b)
rep('fire="#ff9a40", fire2="#ffd58a", smoke="#526B7D",','fire="#ff8a22", fire2="#ffc45a", smoke="#526B7D",')
rep('fire="#ff9a40", fire2="#ffd58a", smoke="#8c9291",','fire="#ff8a22", fire2="#ffc45a", smoke="#8c9291",')
# lighting fixed to the world, brighter at dawn
rep('''def new_scene():
    global SC''','''def new_scene(night=True):
    global SC''')
rep('''    sh.studiolight_intensity = 1.45''','''    sh.studiolight_intensity = 1.45 if night else 1.8
    sh.use_world_space_lighting = True''')
rep('''    cam = new_scene()
    ctx = BUILD''','''    cam = new_scene(night)
    ctx = BUILD''')
# the arch at human scale
rep('''    blk = box("arch", (30, 10, 26), (0, ARCH_Y, 13), col)
    cut = cyl("archcut", 7.5, 14, (0, ARCH_Y, 6.5), col, rot=(math.pi / 2, 0, 0))''','''    blk = box("arch", (18, 6, 15), (0, ARCH_Y, 7.5), col)
    cut = cyl("archcut", 4.5, 9, (0, ARCH_Y, 3.6), col, rot=(math.pi / 2, 0, 0))''')
rep('''FIRST = Vector((0.0, CY, 450.0))''','''FIRST = Vector((0.0, 1900.0, 450.0))      # the first ship's keel: over the lower terraces and the arch''')
rep('''                sh.update(rank=k, pos=Vector((sx * x, CY + 1500.0 * k, 450.0 + 800.0 * k)))''','''                sh.update(rank=k, pos=Vector((sx * x, FIRST.y + 1500.0 * k, 450.0 + 800.0 * k)))''')
rep('''    ob = cyl("pillar", 24, d.length, (top + bot) / 2, hx(P["light"], a))''','''    ob = cyl("pillar", 13, d.length, (top + bot) / 2, hx(P["light"], a))''')
# B1-7
rep('''    sphere("lamp", 0.55, (0, ARCH_Y - 1.0, 9.5), hx(P["fire2"]))
    box("lampchain", (0.08, 0.08, 4.2), (0, ARCH_Y - 1.0, 12.1), hx(P["dark"]), shadow=False)
    box("flagpole", (0.25, 0.25, 12), (19.5, ARCH_Y - 4, 6), hx(P["dark"]))
    box("boundflag", (0.7, 0.7, 5.5), (19.5, ARCH_Y - 4, 9.0), hx(P["green"]))''','''    sphere("lamp", 0.4, (0, ARCH_Y - 1.0, 6.3), hx(P["fire2"]))
    box("lampchain", (0.06, 0.06, 1.6), (0, ARCH_Y - 1.0, 7.3), hx(P["dark"]), shadow=False)
    box("flagpole", (0.2, 0.2, 9), (11.5, ARCH_Y - 4, 5.5), hx(P["dark"]))
    box("boundflag", (0.55, 0.55, 4.2), (11.5, ARCH_Y - 4, 7.6), hx(P["green"]))''')
rep('''    lag = np.sort(rng.uniform(0.0, 26.0, nciv))                 # metres behind the leader along the path''','''    lag = np.sort(rng.uniform(0.0, 8.0, nciv))                  # metres behind the leader along the path''')
rep('''        aim(cam, (0, ARCH_Y - 78, 2.7), 0, 8.6, 35)
        lead = -14.0 + 7.4 * t                                   # the leader's place along the way''','''        aim(cam, (0, ARCH_Y - 40, 2.7), 0, 8.6, 35)
        lead = -16.0 + 8.6 * t                                   # the leader's place along the way''')
rep('''            spreadx = side[i] * (1.0 if y > ARCH_Y + 6 else 0.75)''','''            spreadx = side[i] * (0.75 + 2.45 * float(smooth(ARCH_Y + 6, ARCH_Y + 21, y)))''')
rep('''        sl = min(lead - 29.0, 21.0)                              # Liora last, looking back, the boy at her robe
        y, z = path(sl)
        lio[0].location = (4.6, y, z)''','''        sl = min(lead - 9.0, 21.0)                               # Liora last, looking back, the boy at her robe
        y, z = path(sl)
        lx = 2.4 + 5.0 * float(smooth(ARCH_Y + 6, ARCH_Y + 21, y))
        lio[0].location = (lx, y, z)''')
rep('''        boy[0].location = (5.4, y - 0.25, z - 0.0)''','''        boy[0].location = (lx + 0.7, y - 0.25, z - 0.0)''')
rep('''    ax, ay, az = rng.uniform(-14, 14, 90), rng.uniform(ARCH_Y - 30, ARCH_Y + 6, 90), rng.uniform(0, 24, 90)''','''    ax, ay, az = rng.uniform(-12, 12, 90), rng.uniform(ARCH_Y - 30, ARCH_Y - 4, 90), rng.uniform(0, 24, 90)''')
# B2-1: the shadow is laid over the frame (far side of its edge), fires small
rep('''    fires = [Burst(P, (rng.uniform(-150, 200), rng.uniform(200, 480), 0), rng.uniform(2, 5), -3.0, life=99) for _ in range(6)]
    cap = figure("captain", (33.6, 129.5, 0), 1.84, hx(P["black"]), head=hx(P["skin"]))''','''    fires = [Burst(P, (rng.uniform(-150, 200), rng.uniform(200, 480), 0), rng.uniform(1.0, 2.4), -3.0, smoke=False, life=99) for _ in range(6)]
    cap = figure("captain", (32.7, 129.5, 0), 1.84, hx(P["black"]), head=hx(P["skin"]))''')
rep('''    slab = box("slab", (60000, 5000, 200), (0, 0, 2600), hx(P["ship"]), shadow=True)
    ld = sun(0, -72, 30)
''','''    sun(0, -72, 30)

    def edge_at(t):
        return 3000.0 - 3150.0 * float(smooth(2.0, 4.5, t))     # the shadow's leading edge (world y), far to near
''')
rep('''        edge = 2600.0 - 2750.0 * float(smooth(2.0, 4.5, t)) if t >= 2.0 else 9000.0     # the shadow's leading edge (world y)
        off = ld * (2600.0 / ld.z)                           # the slab stands this far toward the sun from its shadow
        slab.location = (off.x, edge + 2500.0 + off.y, 2600.0)
        slab.scale = (60000, 5000, 200) if t >= 2.0 else (0.001, 0.001, 0.001)
''','''        edge = edge_at(t) if t >= 2.0 else 9000.0
''')
rep('''    return dict(update=update, veil=0.4)


def b2_2(cam, P):''','''    return dict(update=update, veil=0.4, shade=lambda t: (edge_at(t), float(smooth(1.9, 2.5, t))))


def b2_2(cam, P):''')
# B2-3: beside the arch, looking up at the keel
rep('''    crack = box("crack", (0.5, 0.4, 15), (4.5, ARCH_Y - 5.1, 18.0), hx(P["dark"]), rot=(0, R(13), 0), shadow=False)
    crack2 = box("crack2", (0.4, 0.4, 7), (2.0, ARCH_Y - 5.1, 22.0), hx(P["dark"]), rot=(0, R(-38), 0), shadow=False)''','''    crack = box("crack", (0.3, 0.3, 9), (5.5, ARCH_Y - 3.1, 10.5), hx(P["dark"]), rot=(0, R(13), 0), shadow=False)
    crack2 = box("crack2", (0.25, 0.3, 4.5), (4.2, ARCH_Y - 3.1, 12.5), hx(P["dark"]), rot=(0, R(-38), 0), shadow=False)''')
rep('''        s = rng.uniform(2.4, 4.2)
        x = rng.uniform(-11, 12)
        blocks.append((box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 6.5, 27), hx(P["stone2"]), rot=(rng.uniform(-.4, .4), rng.uniform(-.4, .4), 0)),
                       x, 26.5 + rng.uniform(0, 3), rng.uniform(0.5, 1.6), rng.uniform(8.0, 15.5), rng.uniform(-1, 1)))
    lio = figure("liora", (17.5, ARCH_Y - 8, 1.0), 1.72, hx(P["robe"]), head=hx(P["skin"]))''','''        s = rng.uniform(1.2, 2.2)
        x = rng.uniform(8.0, 14.5)
        blocks.append((box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 4.5, 16), hx(P["stone2"]), rot=(rng.uniform(-.4, .4), rng.uniform(-.4, .4), 0)),
                       x, 15.5 + rng.uniform(0, 2.5), rng.uniform(0.5, 1.6), rng.uniform(4.6, 7.4), rng.uniform(-1, 1)))
    lio = figure("liora", (12.3, ARCH_Y - 8.5, 1.0), 1.72, hx(P["robe"]), head=hx(P["skin"]))''')
rep('''"boy", (18.2, ARCH_Y - 8.3, 1.0)''','''"boy", (12.95, ARCH_Y - 8.7, 1.0)''')
rep('''        cx, cyy = 11.5 + rng.uniform(-9, 14), ARCH_Y - 7 - rng.uniform(0, 4)''','''        cx, cyy = 10.5 + rng.uniform(-1.5, 5), ARCH_Y - 5 - rng.uniform(0, 3)''')
rep('''    box("flagpole", (0.25, 0.25, 12), (-19.5, ARCH_Y - 4, 6), hx(P["dark"]))
    box("boundflag", (0.7, 0.7, 5.5), (-19.5, ARCH_Y - 4, 9.0), hx(P["green"]))
    lens = fl[0]["lens"]''','''    lens = fl[0]["lens"]''')
rep('''    cpos = (5.0, ARCH_Y - 78, 1.7)''','''    cpos = (11.0, ARCH_Y - 12.0, 1.6)''')
rep('''        aim(cam, cpos, -3.0, 14.0, 28)
        kc = float(smooth(0.1, 0.9, t))
        crack.scale = (0.5, 0.4, max(0.01, 15 * kc))
        crack.location = (4.5 - 1.7 * (1 - kc), ARCH_Y - 5.1, 25.5 - 7.5 * kc)
        crack2.scale = (0.4, 0.4, max(0.01, 7 * float(smooth(0.6, 1.3, t))))''','''        aim(cam, cpos, 0.0, 30.0, 28)
        cam.data.clip_start = 0.2
        kc = float(smooth(0.1, 0.9, t))
        crack.scale = (0.3, 0.3, max(0.01, 9 * kc))
        crack.location = (5.5 - 1.0 * (1 - kc), ARCH_Y - 3.1, 15.0 - 4.5 * kc)
        crack2.scale = (0.25, 0.3, max(0.01, 4.5 * float(smooth(0.6, 1.3, t))))''')
rep('''        pl.scale = (24, 24, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)''','''        pl.scale = (13, 13, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)''')
rep('''            ob.location = (x + sp * dt * 0.6, ARCH_Y - 6.5 - 0.6 * dt, z)''','''            ob.location = (x + sp * dt * 0.3, ARCH_Y - 4.5 - 0.4 * min(dt, 3.0), z)''')
# B2-6: Cael cut by the left edge
rep('''    root, pup = head(P, Vector((0.60, CAEL_Y + 0.25, 1.87)), 0)''','''    root, pup = head(P, Vector((0.57, CAEL_Y + 0.25, 1.87)), 0)''')
rep('''        sphere("shell", (0.2, 0.2, 0.15), (sx * 0.33, -0.01, -0.3), blk, parent=root, shadow=True)''','''        sphere("shell", (0.15, 0.16, 0.12), (sx * 0.27, -0.01, -0.3), blk, parent=root, shadow=True)''')
rep('''    box("chest", (0.66, 0.36, 0.5), (0, -0.01, -0.54), blk, parent=root)''','''    box("chest", (0.58, 0.34, 0.5), (0, -0.01, -0.56), blk, parent=root)''')
rep('''    box("mantle", (0.86, 0.3, 0.07), (0, -0.14, -0.285), hx(P["red"]), parent=root)''','''    box("mantle", (0.8, 0.26, 0.06), (0, -0.16, -0.3), hx(P["red"]), parent=root)''')
# main: the shadow pass
rep('''        if ctx.get("veil"):
            fr = veil(fr, cam, P, ctx["veil"])''','''        if ctx.get("shade"):                 # a shadow over everything beyond its leading edge (not the sky)
            edge, k = ctx["shade"](t)
            if k > 0:
                _, row, _ = project(cam, (cam.location.x, max(edge, cam.location.y + 2.0), 0.0))
                rows = np.arange(H, dtype=np.float32)[:, None]
                m = (1 - np.clip((rows - (row - 9)) / 18.0, 0, 1)) * (np.asarray(img)[:, :, 3] > 0) * k
                arr = np.asarray(fr.convert("RGB"), dtype=np.float32)
                dark = arr * np.array([0.5, 0.54, 0.6], np.float32)
                arr = arr + (dark - arr) * m[:, :, None]
                fr = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
        if ctx.get("veil"):
            fr = veil(fr, cam, P, ctx["veil"])''')
open(p,'w').write(s)
print('patched')
