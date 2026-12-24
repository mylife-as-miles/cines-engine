import py_compile, os
p='tools/previs/previs.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:90])
    s=s.replace(a,b)
# ---- B1-6: close behind Cael, far nearer the city, looking up at it
rep('''    cy = -880.0
    guns(P, cy + 62, (-34, -26, -18, 18, 26, 34), raise_deg=14)
    cael(P, (0, cy, 0))
    bt = battle_static(P, seed=3, n=2600, u_half=420, pale=0.2, fires=22)
''','''    cy = 250.0                                 # far nearer the city than the city still: the Crown stands 18 degrees up
    guns(P, cy + 62, (-34, -26, -18, 18, 26, 34), raise_deg=14)
    cael(P, (0, cy, 0))
''')
rep('''        aim(cam, (0, cy - 4.6, 1.93), 0, 6.6, 40)''','''        aim(cam, (0, cy - 2.6, 1.55), 0, 12.0, 40)          # shoulder height, close behind him, looking up''')
# ---- B1-8: several times farther out, the city a third of the frame under an empty sky
rep('''        aim(cam, (0, -3000, 4.0), 0, 5.2, 40)''','''        aim(cam, (0, -5600, 4.0), 0, 6.5, 40)''')
# ---- B2-3: pulled back, low tilt: the arch whole, Liora small at its foot, the stones, the shaft
rep('''        ob = box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 3.6, z0), hx(P["stone2"]), rot=(0, 0, 0))
        blocks.append((ob, x, z0, t0, rng.uniform(6.6, 9.6), rng.uniform(1.3, 2.3), rng.uniform(-1, 1), rng.uniform(2.0, 7.5)))
    cpos = (1.5, ARCH_Y - 24.0, 1.35)
    lp = (cpos[0] + 0.95, cpos[1] + 2.7, 1.0)''','''        ob = box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 3.6, z0), hx(P["stone2"]), rot=(0, 0, 0))
        blocks.append((ob, x, z0, t0, rng.uniform(4.4, 7.2), rng.uniform(1.3, 2.3), rng.uniform(-1, 1), rng.uniform(1.5, 5.5)))
    cpos = (1.5, ARCH_Y - 38.0, 1.35)
    lp = (4.2, ARCH_Y - 6.5, 1.0)''')
rep('''    for j in range(6):                                        # crouched by the arch (below this frame)
        cx, cyy = rng.uniform(-6, 6), ARCH_Y - 6 - rng.uniform(0, 4)''','''    for j in range(6):                                        # crouched at the arch's foot
        cx, cyy = (-6.5, -4.6, -2.4, -0.3, 1.9, 6.4)[j] + rng.uniform(-0.4, 0.4), ARCH_Y - 5 - rng.uniform(0, 4)''')
rep('''        aim(cam, cpos, 0.0, 31.0, 28)''','''        aim(cam, cpos, 0.0, 12.0, 28)''')
rep('''        pl.color = hx(P["light"], 0.5 * kl)
        pl.scale = (13, 13, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)''','''        pl.color = light_col(P, 0.42 * kl)
        pl.scale = (7, 7, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)''')
i=s.index('def b2_3(cam, P):'); j=s.index('    cty, fl, pl = dawn_world(P, pale=0.0)', i)
s = s[:i] + '''def b2_3(cam, P):
    """Low in the forecourt, 28 mm, locked off. From the foot of a 35-degree stair the sky starts about 30 degrees up,
    so a 28 mm frame cannot hold the people at the arch's foot and the keel together. This frame keeps the arch whole,
    Liora small at its foot, the stones and the shaft of light; the keel is above the top of the frame."""
''' + s[j:]
# ---- B2-6: Cael's shoulder and jaw in the left third, the captain right of centre, sharp, eyes on the upper third
rep('''    root, pup = head(P, Vector((0.57, CAEL_Y + 0.25, 1.87)), 0)
    cp = Vector((-0.2, CAEL_Y - 0.85, 0))''','''    root, pup = head(P, Vector((0.5, CAEL_Y + 0.15, 1.87)), 0)
    cp = Vector((-0.16, CAEL_Y - 0.45, 0))''')
rep('''        aim(cam, (0.25, CAEL_Y + 1.75, 1.72), 180, -0.3, 50)
        cam.data.clip_start = 0.2
        k = float(smooth(0.9, 1.5, t))            # he looks along the ranks, then at his king
        hdr.rotation_euler = (0, 0, R(-38 * (1 - k) + 16 * k))''','''        aim(cam, (0.0, CAEL_Y + 1.75, 1.61), 180, 0.0, 50)
        cam.data.clip_start = 0.2
        k = float(smooth(0.9, 1.5, t))            # he looks along the ranks (frame right), then at his king (frame left)
        hdr.rotation_euler = (0, 0, R(40 * (1 - k) - 46 * k))''')
tmp=p+'.new'; open(tmp,'w').write(s); py_compile.compile(tmp, doraise=True); os.replace(tmp,p); print('patched 6')
