p='tools/previs/previs.py'; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, (s.count(a), a[:90])
    s=s.replace(a,b)
rep('NIGHT = dict(ground="#34434b", stone="#52646c", stone2="#42535b", black="#0a0c0e", robe="#8b8e84",\n             green="#2f6e58", red="#9a2319", fire="#F4B477", fire2="#ffe1b0", smoke="#526B7D",',
    'NIGHT = dict(ground="#2a373e", stone="#52646c", stone2="#42535b", black="#07090a", robe="#a6a99e",\n             green="#2f7a60", red="#a3251a", fire="#ff9a40", fire2="#ffd58a", smoke="#526B7D",')
rep('bandage="#201c1b", glove="#101214", sky_top="#04070a"','bandage="#2a2523", glove="#2c3136", sky_top="#04070a"')
rep('green="#2A7A50", red="#9a2319", fire="#F4B477", fire2="#ffe1b0", smoke="#8c9291",','green="#2A7A50", red="#a3251a", fire="#ff9a40", fire2="#ffd58a", smoke="#8c9291",')
rep('bandage="#221b18", glove="#161614", sky_top="#75888e"','bandage="#221b18", glove="#2b2a27", sky_top="#75888e"')
rep("""    a, e = R(heading + az_rel), R(elev)
    SC.display.light_direction = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))""",
"""    a, e = R(heading + az_rel), R(elev)
    L = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    SC.display.light_direction = (L.x, L.z, -L.y)     # Workbench's own axes: (x, z, -y) of the world vector (measured)
    return L""")
rep('box("causeway", (60, 350, 4), (0, 1275, 2), mix(hx(P["pave"]), sky, pale))','box("causeway", (60, 228, 4), (0, 1214, 2), mix(hx(P["pave"]), sky, pale))')
rep("""        self.s = sphere("smk", 0.001, pos, hx(P["smoke"], 0.0)) if smoke else None""",
"""        self.s = [sphere("smk", 0.001, pos, hx(P["smoke"], 0.0)) for _ in range(3)] if smoke else None""")
rep("""            if self.s:
                self.s.scale = (0.001,) * 3
            return""","""            for o in self.s or []:
                o.scale = (0.001,) * 3
            return""")
rep("""        if self.s:
            rs = self.rad * (0.7 + 0.55 * dt)
            self.s.scale = (rs, rs, rs * 1.2)
            self.s.location = self.pos + Vector((0.8 * dt, 0.5 * dt, rs * 0.8 + 2.5 * dt))
            self.s.color = hx(self.P["smoke"], 0.5 * float(smooth(0.1, 0.6, dt)) * (1 - 0.5 * float(smooth(2.5, 6, dt))))""",
"""        for j, o in enumerate(self.s or []):
            rs = self.rad * (0.45 + 0.12 * j + (0.32 + 0.1 * j) * dt)
            o.scale = (rs * (1.2 - 0.15 * j), rs, rs * (0.9 + 0.2 * j))
            o.location = self.pos + Vector(((0.9 + j) * dt + (j - 1) * self.rad * 0.5, 0.5 * dt + (1 - j) * self.rad * 0.3,
                                            rs * 0.7 + (1.5 + 1.6 * j) * dt))
            o.color = hx(self.P["smoke"], 0.34 * float(smooth(0.1, 0.6, dt)) * (1 - 0.5 * float(smooth(2.5, 6, dt))))""")
rep("""    A = Boxes("aeth", uv_world(au, av), SOLDIER, hx(P["black"]))
    S = Boxes("solf", uv_world(su, sv), SOLDIER, hx(P["robe"]))
    St = Boxes("stole", uv_world(su, sv), (0.34, 0.5, 1.95), hx(P["green"]))""",
"""    A = Boxes("aeth", uv_world(au, av), (0.8, 0.6, 1.8), hx(P["black"]))
    S = Boxes("solf", uv_world(su, sv), (0.8, 0.6, 1.8), hx(P["robe"]))
    St = Boxes("stole", uv_world(su, sv), (0.45, 0.6, 1.95), hx(P["green"]))""")
rep("""    puffs = [sphere("puff", 0.001, (0, 0, 0), hx(P["wsmoke"], 0.4)) for _ in range(26)]
    pu = np.linspace(-235, 235, 26) + rng.uniform(-6, 6, 26)""",
"""    puffs = [sphere("puff", 0.001, (0, 0, 0), hx(P["wsmoke"], 0.3)) for _ in range(40)]
    pu = np.linspace(-240, 240, 40) + rng.uniform(-7, 7, 40)
    pr = rng.uniform(0.5, 1.5, 40)""")
rep("""            r = 0.001 if dt < 0 else 2.0 + 2.6 * dt
            p.scale = (r, r, r * 0.7)""","""            r = 0.001 if dt < 0 else (1.2 + 1.3 * min(dt, 3.0)) * pr[i]
            p.scale = (r * 1.7, r, r * 0.5)""")
rep("""            p.color = hx(P["wsmoke"], 0.42 * (1 - float(smooth(2.0, 5.0, dt))))""","""            p.color = hx(P["wsmoke"], 0.3 * (1 - 0.8 * float(smooth(1.5, 4.0, dt))))""")
rep("""    for (u, v, base_r, rise) in [(-120, -25, 9, 4.0), (40, 18, 12, 3.0), (-260, 5, 14, 3.0), (-30, -70, 7, 5.0), (150, 30, 10, 3.5),
                                 (-420, -10, 22, 2.0), (-560, 30, 26, 2.0)]:
        p = uv_world(np.array([u]), np.array([v]))[0]
        for k in range(7):
            cols.append((sphere("col", 1, (0, 0, 0), hx(P["smoke"], 0.42)), p, base_r, k, rise))""",
"""    for (u, v, base_r, rise) in [(-95, -30, 5, 4.0), (60, 22, 6, 3.0), (-270, 5, 8, 3.0), (-440, -10, 12, 2.0), (-640, 30, 15, 2.0)]:
        p = uv_world(np.array([u]), np.array([v]))[0]
        for k in range(7):
            cols.append((sphere("col", 1, (0, 0, 0), hx(P["smoke"], 0.24)), p, base_r, k, rise))""")
rep("""            r = br * (0.75 + 0.22 * kk)
            ob.location = (p[0] + kk * 3.0 + 1.5 * t, p[1] + kk * 1.5, z + br * 0.5)
            ob.scale = (r, r, r * 1.15)""","""            r = br * (0.7 + 0.16 * kk)
            ob.location = (p[0] + kk * kk * 0.9 + 1.5 * t, p[1] + kk * 1.5, z + br * 0.5)
            ob.scale = (r, r, r * 1.3)""")
rep("""aim(cam, (c0[0] - 14 * k, c0[1] + 38 * k, c0[2] - 40 * k), -20, -9.5 + 2.0 * k, 28)""","""aim(cam, (c0[0] - 14 * k, c0[1] + 38 * k, c0[2] - 40 * k), -20, -6.5 + 2.5 * k, 28)""")
rep("""        close_smoke.color = hx(P["smoke"], 0.75 * kc)""","""        close_smoke.color = hx("#6f8796", 0.62 * kc)""")
rep("""                r = 1.8 + (3.4 + 1.3 * (j % 2)) * dt
                s.scale = (r * 1.3, r, r * 0.8)
                s.location = (tips[i].x + (j % 2) * 2 + 1.6 * dt, tips[i].y + 3.0 * dt + (j % 2) * 3, tips[i].z - 1.2 + 0.5 * dt)
                s.color = hx(P["wsmoke"], 0.5 * (1 - 0.6 * float(smooth(2.5, 4.5, dt))))""",
"""                r = 1.6 + (2.6 + 0.9 * (j % 2)) * min(dt, 1.6) + 0.25 * dt
                s.scale = (r * 1.5, r, r * 0.62)
                s.location = (tips[i].x + (j % 2) * 2 + 2.6 * dt, tips[i].y + 3.0 * dt + (j % 2) * 3, tips[i].z - 1.6 - 0.25 * dt)
                s.color = hx(P["wsmoke"], 0.46 * (1 - 0.8 * float(smooth(0.8, 2.6, dt))))""")
rep("""    te = empty("h_te", (-0.05, 0, 0.022), root)
    box("h_t", (0.025, 0.024, 0.066), (0, 0, 0.033), skin, parent=te)""","""    te = empty("h_te", (-0.043, 0, 0.03), root)
    box("h_t", (0.026, 0.024, 0.072), (0, 0, 0.036), skin, parent=te)""")
rep("""        e.rotation_euler = (R(-112 * curl), R((-15, -5, 4, 14)[i] * spread * (1 - curl)), 0)""","""        e.rotation_euler = (R(-87 * curl), R((-15, -5, 4, 14)[i] * spread * (1 - curl)), 0)""")
rep("""        aim(cam, (0, cy - 1.85, 1.98), 0, 7.5, 40)""","""        aim(cam, (0, cy - 4.6, 1.93), 0, 6.6, 40)""")
rep("""    emb = Boxes("embers", np.zeros((40, 3)), (0.012, 0.012, 0.012), hx(P["fire2"]))
    ex, ez, ey, es = rng.uniform(-1.6, 1.6, 40), rng.uniform(1.2, 2.9, 40), rng.uniform(0.3, 4.0, 40), rng.uniform(0.2, 0.6, 40)""",
"""    emb = Boxes("embers", np.zeros((22, 3)), (0.016, 0.016, 0.016), hx(P["fire"]))
    ex, ez, ey, es = rng.uniform(-1.6, 1.6, 22), rng.uniform(1.4, 2.6, 22), rng.uniform(-2.5, 2.0, 22), rng.uniform(0.2, 0.6, 22)""")
rep("""        z = max(0.0, (y - 1450.0) * math.tan(ang)) + (3.5 if y > 1450 else 0.0)
        return y, z""","""        z = (y - 1450.0) * math.tan(ang) + 4.5 if y > 1450 else 1.0
        return y, z""")
rep("""        aim(cam, (0, ARCH_Y - 78, 1.7), 0, 9.0, 35)""","""        aim(cam, (0, ARCH_Y - 78, 2.7), 0, 8.6, 35)""")
rep("""            rr = max(0.001, r * (0.3 + 1.5 * kd) * (1 if kd > 0 else 0))
            ob.location = (x * (0.5 + 0.9 * kd), y, z)
            ob.scale = (rr * 1.5, rr, rr * 0.85)
            ob.color = hx("#7d8a90", 0.55 * float(smooth(0, 0.3, kd)))""",
"""            rr = max(0.001, r * (0.25 + 0.75 * kd) * (1 if kd > 0 else 0))
            ob.location = (x * (0.5 + 0.9 * kd), y, z * 0.8)
            ob.scale = (rr * 1.5, rr, rr * 0.6)
            ob.color = hx("#7d8a90", 0.3 * float(smooth(0, 0.3, kd)))""")
rep("""    battle_static(P, seed=3, n=3200, u_half=520, pale=0.25, fires=30)
    bloom = sphere("bloom", (128, 12, 128), (0, CY - 6, LV * LH + 150), hx(P["fire2"]))""",
"""    bt = battle_static(P, seed=3, n=3200, u_half=520, pale=0.25, fires=30)
    bt["F"].set(uv_world(bt["fu"], bt["fv"]), (11, 11, 13))
    bloom = sphere("bloom", (128, 12, 128), (0, CY - 6, LV * LH + 150), hx(P["fire2"]))""")
rep("""    for j in range(5):            # smoke and dust where the Crown stood
        r = 110 + 40 * j
        sphere("ruinsmoke", (r, r, r * 1.3), (-60 + 50 * j, CY + 40 * j, 6 * LH + 120 + 130 * j), hx(P["smoke"], 0.3))""",
"""    for j in range(4):            # smoke and dust where the Crown stood
        r = 60 + 14 * j
        sphere("ruinsmoke", (r * 1.6, r, r * 0.8), (-150 + 95 * j, CY - 60 + 30 * j, 6 * LH + 30 + 14 * j), hx(P["smoke"], 0.22))""")
rep("""    slab = box("slab", (60000, 16000, 200), (0, 0, 2600), hx(P["ship"]), shadow=True)
    sun(0, -72, 30)
    ld = Vector(SC.display.light_direction)""","""    slab = box("slab", (60000, 5000, 200), (0, 0, 2600), hx(P["ship"]), shadow=True)
    ld = sun(0, -72, 30)""")
rep("""        off = -ld * (2600.0 / ld.z)                          # where the slab's shadow falls relative to the slab
        slab.location = (-off.x, edge + 8000.0 - off.y, 2600.0)""",
"""        off = ld * (2600.0 / ld.z)                           # the slab stands this far toward the sun from its shadow
        slab.location = (off.x, edge + 2500.0 + off.y, 2600.0)
        slab.scale = (60000, 5000, 200) if t >= 2.0 else (0.001, 0.001, 0.001)""")
rep("""    cpos = (5.0, ARCH_Y - 78, 0.75)""","""    cpos = (5.0, ARCH_Y - 78, 1.7)""")
rep('''"liora", (17.5, ARCH_Y - 8, 0)''','''"liora", (17.5, ARCH_Y - 8, 1.0)''')
rep('''"boy", (18.2, ARCH_Y - 8.3, 0)''','''"boy", (18.2, ARCH_Y - 8.3, 1.0)''')
rep('''box("civ", (0.6, 0.6, 0.95), (cx, cyy, 0.47)''','''box("civ", (0.6, 0.6, 0.95), (cx, cyy, 1.47)''')
rep('''sphere("civh", 0.13, (cx, cyy - 0.1, 1.05)''','''sphere("civh", 0.13, (cx, cyy - 0.1, 2.05)''')
rep("""        sphere("eye", 0.0165, (sx * 0.037, 0.087, 0.012), hx("#d8d2c8"), parent=root)
        pup.append(sphere("pupil", 0.0085, (sx * 0.037, 0.1, 0.012), hx("#1a1c1e"), parent=root))""",
"""        sphere("eye", (0.0165, 0.012, 0.0085), (sx * 0.037, 0.09, 0.012), hx("#cfc8bc"), parent=root)
        pup.append(sphere("pupil", (0.0066, 0.004, 0.0066), (sx * 0.037, 0.1, 0.012), hx("#1a1c1e"), parent=root))""")
rep("""            p.location = (sx * 0.037 + 0.0052 * along, 0.1, 0.012 + 0.0055 * up)""","""            p.location = (sx * 0.037 + 0.0072 * along, 0.1005, 0.012 + 0.0032 * up)""")
rep("""    root, pup = head(P, Vector((-0.42, CAEL_Y, 1.86)), 0)
    cp = Vector((0.36, CAEL_Y - 0.85, 0))""","""    root, pup = head(P, Vector((0.60, CAEL_Y + 0.25, 1.87)), 0)
    cp = Vector((-0.2, CAEL_Y - 0.85, 0))""")
rep("""        sphere("k_sh", (0.17, 0.17, 0.13), (sx * 0.3, 0, 1.47), blk, parent=cr, shadow=True)""","""        sphere("k_sh", (0.12, 0.14, 0.09), (sx * 0.25, 0, 1.47), blk, parent=cr, shadow=True)""")
rep("""            x = bx[b] + out[b] * (0.45 + s01 * L * 0.92)
            y = by[b] + s01 * L * 0.38 + w * 0.8""","""            x = bx[b] + out[b] * (0.45 + s01 * L * 0.62)
            y = by[b] + s01 * L * 0.78 + w * 0.8""")
rep("""    Lb, Db = 17.0, 7.5""","""    Lb, Db = 17.0, 6.2""")
open(p,'w').write(s)
print('patched')
