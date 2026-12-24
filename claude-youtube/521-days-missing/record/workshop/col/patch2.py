def sub(s, a, b, n=1):
    assert a in s, a[:80]; return s.replace(a, b) if n == 0 else s.replace(a, b, n)
OLD='  c+=vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);\n  return c;}'
NEW='''  c+=vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);
  vec3 n=mix(mix(vec3(.10,.12,.38),vec3(.42,.16,.36),az*az),vec3(.012,.03,.13),smoothstep(-.02,.25,z)); return mix(c,n,night);}'''
for f in('gfx3/shaders/land.glsl','gfx3/shaders/air.glsl'):
    s=open(f).read(); s=sub(s,OLD,NEW)
    if 'land' in f:
        s=sub(s,'uniform vec3 colA, colB;','uniform vec3 colA, colB; uniform float night;')
        s=sub(s,'vec3 warm=vec3(3.9,2.75,1.55), blue=vec3(.22,.36,.86)*(.55+.45*N.z);','vec3 warm=mix(vec3(3.75,2.95,1.95),vec3(.34,.56,1.25),night), blue=mix(vec3(.24,.36,.92),vec3(.075,.10,.30),night)*(.55+.45*N.z);')
        s=sub(s,'vec3 wcOl=A*(vec3(.5,.62,.8)+.9*vec3(1.2,1.,.75)*sun.z*sh);','vec3 wcOl=A*mix(vec3(.5,.62,.8)+.9*vec3(1.2,1.,.75)*sun.z*sh,vec3(.10,.16,.34),night);')
        s=sub(s,'+vec3(3.2,2.1,1.1)*pow(max(0.,dot(R,sun)),90.)*sh;','+mix(vec3(3.2,2.1,1.1),vec3(.5,.7,1.2),night)*pow(max(0.,dot(R,sun)),90.)*sh;')
        s=sub(s,'vec3 ink=vec3(1.75,1.68,1.55)*(.62+.38*sat(nl*1.4+.15));','vec3 ink=mix(vec3(1.75,1.68,1.55)*(.62+.38*sat(nl*1.4+.15)),vec3(.85,.88,1.05)*(.7+.3*sat(nl*1.4+.15)),night);')
        s=sub(s,'C=mix(C,vec3(1.1,1.,.86),th*(1.-w*.8));','C=mix(C,mix(vec3(1.1,1.,.86),vec3(.35,.42,.7),night),th*(1.-w*.8));')
    else:
        s=sub(s,'uniform float size, space;','uniform float size, space, night;'); s=sub(s,'vec3 C=mix(vec3(.34,.42,.80),vec3(2.9,2.05,1.45),c.g)+vec3(1.6,.7,.3)*fw*(1.-c.r*.6);','vec3 C=mix(mix(vec3(.34,.42,.80),vec3(2.9,2.05,1.45),c.g)+vec3(1.6,.7,.3)*fw*(1.-c.r*.6),mix(vec3(.05,.06,.20),vec3(.26,.34,.72),c.g),night);')
    open(f,'w').write(s)
p='gfx3/terrain.py'; s=open(p).read()
s=sub(s,'airh=60.0, space=0.0)','airh=60.0, space=0.0, night=0.0)'); s=sub(s,'com = dict(space=space,','com = dict(space=space, night=night,')
open(p,'w').write(s)
p='gfx3/geo_bake.py'; s=open(p).read()
s=sub(s,'sage, gold, tan = lin("#a9925a"), lin("#d3a24a"), lin("#c08a52")','sage, gold, tan = lin("#8f9a5c"), lin("#d8b25c"), lin("#b98a68")')
s=sub(s,'sm(-.18, .2, n1 + .5 * n2))\n','sm(-.22, .12, n1 + .5 * n2))\n')
open(p,'w').write(s)
p='gfx3/shots_map.py'; s=open(p).read()
s=sub(s,'    return {"v2-03-03": broad}[shot]','''    def drove(t, sub):
        """Prosecutors say he drove from Oregon to Utah. A light leaves Oregon and Utah answers it. No road is drawn."""
        at = Track((0, (-150., 5., 0)), (1.9, (40., -120., 0)), (3.5, (185., -330., 0)), (dur, (205., -372., 0)))
        logd = Track((0, np.log(330.)), (1.9, np.log(560.)), (3.5, np.log(930.)), (dur, np.log(1010.)))
        head = Track((0, -66.), (1.9, -46.), (3.5, -20.), (dur, -13.)); pitch = Track((0, 24.), (1.9, 33.), (3.5, 47.), (dur, 51.)); roll = Track((0, 6.), (1.9, -3.), (3.5, 0.), (dur, 0.))
        a, b, c = HUNT, np.array([-20., -20.]), np.array([120., -205.]); u = np.linspace(0, 1, 9)[:, None]; path = (1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c
        def draw(fbo, t, j):
            d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 40, roll(t)); rel = mixf(5., 15., cl((d - 250) / 700)); hd = io((t - .25) / 2.35, 1.7); hit = ss(2.45, 2.75, t)
            L.draw(fbo, cam, t, j, rel, A=(.9 * (1 - .65 * ss(1.6, 3., t)), 1, 9 * (1 - ss(.3, 2.2, t)), .10 * (1 - ss(.5, 2.4, t))), B=(1.05 * hit, io((t - 2.5) / 1.3, 2), 15 * out((t - 2.7) / 1.1), .20 * ss(2.8, 3.6, t)),
                   words=[dict(n=0, at=OR + (0, -10), half=205, turn=2, a=.9 * (1 - ss(1.4, 2.6, t))), dict(n=1, at=UT + (0, 6), half=150, turn=-4, a=ss(3.1, 3.35, t), **{"in": io((t - 3.05) / .6, 2)})],
                   trace=path, trace_k=(hd, max(1.0, d * .0024), 1.0 * (1 - ss(2.7, 3.6, t))), haze=.0011, cloud=.9 * ss(300, 520, d), zc=(26., 66.), exposure=.60, hole=(*(at(t)[:2] + (30, 10)), 300. + d * .12, 0), space=ss(500, 1000, d))
        return dict(hdr=g.frame(draw, t, sub), finish=dict(glow=.09))

    def tip(t, sub):
        """The tip: a wide area of eastern Oregon, closing in, never a point."""
        zc = np.array([-262., 66.])
        at = Track((0, (-150., -40., 0)), (1.5, (zc[0] + 12, zc[1] - 12, 0)), (dur, (*zc, 0))); logd = Track((0, np.log(1250.)), (1.5, np.log(520.)), (dur, np.log(395.)))
        head = Track((0, 34.), (1.5, 8.), (dur, -4.)); pitch = Track((0, 66.), (1.5, 50.), (dur, 44.)); roll = Track((0, 9.), (1.5, -2.), (dur, 0.))
        def draw(fbo, t, j):
            d = float(np.exp(logd(t))); cam = Camera(at(t), d, head(t), pitch(t), 38, roll(t)); rel = mixf(6., 15., cl((d - 300) / 900)); u = out((t - .25) / 1.7, 2.4); beat = .5 + .5 * np.cos(max(0, t - 1.5) * 4.6)
            L.draw(fbo, cam, t, j, rel, A=(.75 * ss(.05, .3, t), 1, 0, .05), colA=(.20, .55, 1.0), words=[dict(n=0, at=OR + (-30, -40), half=190, turn=2, a=.9 * ss(.1, .4, t) * (1 - ss(1.2, 1.7, t)))],
                   pin=(zc, 0, 1), ring=(mixf(520., 88., u), mixf(26., 4.2, u), .75 * ss(.15, .5, t), .42 * ss(1.0, 1.9, t) * (.75 + .25 * beat)), haze=.0010, cloud=.85 * ss(420, 800, d), zc=(26., 66.), exposure=.80,
                   hole=(*zc, 330., 0), space=ss(300, 900, d), night=1.0)
        return dict(hdr=g.frame(draw, t, sub), finish=dict(glow=.13))
    return {"v2-03-03": broad, "v2-03-04": drove, "v2-06-11": tip}[shot]''')
open(p,'w').write(s); print('ok')
