import py_compile, os, shutil, sys
p='tools/previs/previs.py'; s=open(p).read()
a=s.index('def b2_3(cam, P):'); b=s.index('def head(P, pos, yaw):')
new = '''def b2_3(cam, P):
    """Low in the forecourt, 28 mm, looking up: the arch below, the keel and its lens above.
    From the foot of a 35-degree stair the sky starts about 30 degrees up, so a 28 mm frame that holds the keel
    cannot hold the ground: Liora stands close to the lens (waist up, her back to us), the crouched civilians fall below frame."""
    cty, fl, pl = dawn_world(P, pale=0.0)
    blk = arch(P)
    rng = np.random.default_rng(23)
    crack = box("crack", (0.3, 0.3, 7.2), (1.2, ARCH_Y - 3.1, 11.4), hx(P["dark"]), rot=(0, R(9), 0), shadow=False)
    crack2 = box("crack2", (0.25, 0.3, 4.0), (-0.6, ARCH_Y - 3.1, 12.6), hx(P["dark"]), rot=(0, R(-40), 0), shadow=False)
    blocks = []
    for j in range(8):
        s = rng.uniform(1.1, 2.1)
        x = rng.uniform(-6.5, 7.0)
        z0 = rng.uniform(10.5, 14.2)
        t0 = 1.2 + 2.3 * j / 7.0 + rng.uniform(-0.15, 0.15)
        ob = box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 3.6, z0), hx(P["stone2"]), rot=(0, 0, 0))
        blocks.append((ob, x, z0, t0, rng.uniform(6.6, 9.6), rng.uniform(1.3, 2.3), rng.uniform(-1, 1), rng.uniform(2.0, 7.5)))
    cpos = (1.5, ARCH_Y - 24.0, 1.35)
    lp = (cpos[0] + 1.25, cpos[1] + 2.7, 1.0)
    lio = figure("liora", lp, 1.72, hx(P["robe"]), head=hx(P["skin"]))
    stole = box("stole", (0.34, 0.06, 1.7), (0.0, 0.22, 0.95), hx(P["green"]), parent=lio[0], shadow=False)
    stole2 = box("stole2", (0.3, 0.05, 1.25), (0.02, -0.2, 1.02), hx(P["green"]), parent=lio[0], shadow=False)
    arm = box("arm", (0.09, 0.09, 0.75), (-0.2, 0.0, 1.75), hx(P["robe"]), parent=lio[0])
    mirror = cyl("mirror", 0.17, 0.02, (-0.2, 0.02, 2.2), hx(P["silver"]), rot=(R(62), 0, 0), parent=lio[0])
    figure("boy", (lp[0] - 0.5, lp[1] + 0.15, 1.0), 1.2, mix(hx(P["robe"]), hx("#5b4634"), 0.8), head=hx(P["skin"]))
    for j in range(6):                                        # crouched by the arch (below this frame)
        cx, cyy = rng.uniform(-6, 6), ARCH_Y - 6 - rng.uniform(0, 4)
        box("civ", (0.6, 0.6, 0.95), (cx, cyy, 1.47), mix(hx(P["robe"]), hx("#5b4634"), 0.3 * (j % 3)))
        sphere("civh", 0.13, (cx, cyy - 0.1, 2.05), hx(P["skin"]))
    lens = fl[0]["lens"]
    lens.location = (0, 0, -46)                               # clear of the lowest step of the hull
    lens.scale = (70, 70, 10)
    sun(0, -70, 30)
    glints = (0.55, 0.95, 1.35, 1.75)

    def update(t):
        aim(cam, cpos, 0.0, 31.0, 28)
        cam.data.clip_start = 0.2
        kc = float(smooth(0.1, 0.9, t))
        crack.scale = (0.3, 0.3, max(0.01, 7.2 * kc))
        crack.location = (1.2 - 0.55 * (1 - kc), ARCH_Y - 3.1, 15.0 - 3.6 * kc)
        crack2.scale = (0.25, 0.3, max(0.01, 4.0 * float(smooth(0.6, 1.3, t))))
        kl = float(smooth(3.5, 4.2, t))                        # the lens brightens, the pillar falls
        lens.color = mix(hx(P["silver"]), hx("#ffffff"), kl)
        pl.color = hx(P["light"], 0.5 * kl)
        pl.scale = (13, 13, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)
        for ob, x, z0, t0, zs, D, sp, out in blocks:          # they break loose, fall, then slow and stop in the light
            tau = 4.5 - t0
            acc = (z0 - zs) / (0.5 * tau * tau + tau * D / 2)
            if t <= t0:
                drop = 0.0
            elif t <= 4.5:
                drop = 0.5 * acc * (t - t0) ** 2
            else:
                u = min(1.0, (t - 4.5) / D)
                drop = 0.5 * acc * tau * tau + acc * tau * D * (u - 0.5 * u * u)
            f = drop / (z0 - zs)
            ob.location = (x + 0.8 * sp * f, ARCH_Y - 3.6 - out * f, z0 - drop)
            ob.rotation_euler = (0.9 * sp * f, 0.6 * f, 0.3 * sp * f)
        for st in (stole, stole2):
            st.rotation_euler = (R(-12 * math.sin(t * 2.2) * kl - 4), 0, R(10 * math.sin(t * 1.7) * kl))
        arm.rotation_euler = (R(12), R(-6), 0)

    def post(img, t):
        d = ImageDraw.Draw(img, "RGBA")
        for g in glints:
            a = max(0.0, 1 - abs(t - g) / 0.085)
            if a > 0:
                mw = lio[0].matrix_world @ Vector((-0.2, 0.02, 2.2))
                x, y, _ = project(cam, mw)
                L = 46 * a + 6
                for dx, dy, wd in ((L, 0, 3), (0, L, 3), (L * 0.45, L * 0.45, 1), (L * 0.45, -L * 0.45, 1)):
                    d.line([x - dx, y - dy, x + dx, y + dy], fill=(255, 255, 250, int(255 * a)), width=wd)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255, int(255 * a)))
        return img
    return dict(update=update, post=post)


'''
s2 = s[:a] + new + s[b:]
tmp = p + '.new'
open(tmp,'w').write(s2)
py_compile.compile(tmp, doraise=True)
os.replace(tmp, p)
print('patched b2_3')
