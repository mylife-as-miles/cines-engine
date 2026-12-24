def sub(s, a, b, n=1):
    assert a in s, a[:80]; return s.replace(a, b) if n == 0 else s.replace(a, b, n)
p='gfx3/terrain.py'; s=open(p).read()
s=sub(s,'class Land:\n','''def cached(name, make):
    """Slow one-off bakes, kept in out/gfx3/geo (delete the .npy to redo one)."""
    f = GEO / f"bake_{name}.npy"
    if not f.exists(): np.save(f, make())
    return np.load(f)


class Land:
''')
s=sub(s,'b, p = s._borders();','q = cached("borders", lambda: np.concatenate(s._borders(), -1)); b, p = q[..., :3], q[..., 3:];')
a=s.index('        vb = c.vertex_array(bk, []);'); b=s.index('s.cloudT.build_mipmaps()')
s=s[:a]+'''        def clouds():
            vb = c.vertex_array(bk, []); fb = g.target(1536, 1536, f="f1"); s.bind(bk, s.T); s.put(bk, sun=s.sun); lay = []; c.disable(moderngl.DEPTH_TEST)
            for i in range(s.CL): fb.use(); s.put(bk, lay0=(i + .5) / s.CL); vb.render(moderngl.TRIANGLES, 3); lay.append(np.frombuffer(fb.read(components=2, alignment=1), np.uint8))
            return np.stack(lay)
        key = f"{sun_az:.0f}_{sun_el:.0f}"; s.cloudT.write(cached(f"cloud3_{key}", clouds).tobytes())
        '''+s[b:]
s=sub(s,'''        for i, r in enumerate(reliefs): s.S[f"sh{i}"] = s._shadow("wide", r, (2466, 1966), .3)
        s.S["nsh"] = s._shadow("near", reliefs[0] * 1.15, (1480, 1380), .05)''','''        for n, k, r, z, st in (("sh0", "wide", reliefs[0], (2466, 1966), .3), ("sh1", "wide", reliefs[1], (2466, 1966), .3), ("nsh", "near", reliefs[0] * 1.15, (1480, 1380), .05)):
            s.S[n] = g.tex(cached(f"{n}_{key}_{r:.1f}", lambda: s._shadow(k, r, z, st)))''')
s=sub(s,'''t = f.color_attachments[0]
        t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); return t''','''return np.frombuffer(f.read(components=1, alignment=1), np.uint8).reshape(size[1], size[0])''')
s=sub(s,'hole=None, airh=60.0)','hole=None, airh=60.0, space=0.0)'); s=sub(s,'com = dict(eye=cam.eye,','com = dict(space=space, eye=cam.eye,')
s=sub(s,'    def bind(s, p, tex):','''    def height(s, p):
        """Height above the sea in km at a map point (near sheet where it reaches)."""
        for k in ("near", "wide"):
            x0, y0, x1, y1 = SHEETS[k]["box"]; km = SHEETS[k]["km"]; x, y = (p[0] - x0) / km, (-p[1] - y0) / km
            if 0 <= x < (x1 - x0) / km and 0 <= y < (y1 - y0) / km: return float(np.load(GEO / f"{k}_h.npy", mmap_mode="r")[int(y), int(x)])
        return 0.0

    def bind(s, p, tex):''')
open(p,'w').write(s)
SKY='''vec3 sky(vec3 d){ float s=max(0.,dot(d,sun)); float z=max(d.z,0.);
  vec3 c=mix(vec3(1.05,.62,.38),vec3(.36,.50,.78),smoothstep(-.02,.16,z)); c=mix(c,vec3(.06,.17,.46),smoothstep(.1,.55,z));
  return c+vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);}'''
NEW='''vec3 sky(vec3 d){ float s=max(0.,dot(d,sun)), az=.5+.5*dot(normalize(d.xy+1e-5),normalize(sun.xy)); float z=max(d.z,0.);
  vec3 c=mix(mix(vec3(.50,.52,.86),vec3(1.25,.66,.36),az*az),vec3(.24,.42,.88),smoothstep(-.02,.17,z)); c=mix(c,vec3(.035,.12,.42),smoothstep(.1,.55,z));
  c+=vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);
  return c;}'''
for f in('gfx3/shaders/land.glsl','gfx3/shaders/air.glsl'):
    s=open(f).read(); s=sub(s,SKY,NEW)
    if 'air' in f:
        s=sub(s,'o=vec4(sky(d)*exposure,1.); }','vec3 c=sky(vec3(d.xy,abs(d.z))); float dn=smoothstep(.02,-.12,d.z); c=mix(c,vec3(.012,.022,.075),space*max(dn,smoothstep(.0,.5,d.z)*.8)); o=vec4(c*exposure,1.); }')
        s=sub(s,'uniform float size;','uniform float size, space;')
        s=sub(s,'float s=base(u+vec2(.0008,.0004)*k)+.05*(nz(u*31.+k*.37)-.5)+.16*(cover-.5);','float s=base(u+vec2(.0008,.0004)*k)+.045*(nz(u*31.+k*.37)-.5)+.46*(cover-.62);')
        s=sub(s,'return .40*nz(u*2.)+.26*nz(u*5.+.3)+.17*nz(u*11.+.7)+.10*nz(u*23.+.1)+.07*nz(u*47.+.6);','return .46*nz(u)+.27*nz(u*3.+.3)+.14*nz(u*7.+.7)+.08*nz(u*17.+.1)+.05*nz(u*43.+.6);')
    else:
        s=sub(s,'vec3 warm=vec3(3.25,2.35,1.42), blue=vec3(.30,.44,.86)*(.55+.45*N.z);','vec3 warm=vec3(3.9,2.75,1.55), blue=vec3(.22,.36,.86)*(.55+.45*N.z);'); s=sub(s,'A=mix(vec3(l),A,1.18);','A=max(vec3(0.),mix(vec3(l),A,1.28));')
        s=sub(s,'C+=A*vec3(.55,.30,.14)*.22*(1.-sh);','')
    open(f,'w').write(s)
p='gfx3/shots_map.py'; s=open(p).read()
a=s.index('        def draw(fbo, t, j):'); b=s.index('    return {"v2-03-03"')
s=s[:a]+'''        def view(t):
            d = float(np.exp(logd(t))); return Camera(at(t), d, head(t), pitch(t), 38, roll(t)), d, mixf(3.2, 15., cl((d - 90) / 900) ** .8)
        def draw(fbo, t, j):
            cam, d, rel = view(t)
            L.draw(fbo, cam, t, j, rel, A=(1.0 * ss(.15, .5, t) * (1 - .92 * ss(1.9, 2.7, t)), io((t - .15) / 1.25, 2), 14 * out((t - .55) / .9) * (1 - ss(1.75, 2.6, t)), .16 * ss(.8, 1.4, t) * (1 - ss(1.8, 2.5, t))),
                   words=[dict(n=0, at=OR + (0, -10), half=205, turn=2, a=ss(.7, .95, t) * (1 - ss(1.95, 2.45, t)), **{"in": io((t - .7) / .6, 2)})],
                   pin=(HUNT, 1.3 * ss(2.3, 2.8, t), max(.35, d * .008)), haze=mixf(.0024, .0011, cl((d - 80) / 700) ** .6), cloud=ss(140, 330, d), zc=(26., 66.), exposure=.60,
                   hole=(-400., 60., 330.), space=ss(300, 900, d))
        def pinned(t):
            a = out((t - 2.75) / .45); cam, d, rel = view(t); h = L.height(HUNT) * rel
            return (lambda im: standard(im, cam, (*HUNT, h), "HUNTINGTON", a, out((t - 2.9) / .5))) if a > 0 else None
        return dict(hdr=g.frame(draw, t, sub), over=pinned(t), finish=dict(glow=.09))
'''+s[b:]
s=sub(s,'from terrain import Land, place','from terrain import Land, face, place, tracked\nimport skia')
s=sub(s,'def make(shot','''def standard(im, cam, p, text, a, b, rise=.17):
    """A town's name on a thin upright of light, standing where the town is."""
    h, w = im.shape[:2]; k = h / 1080; q, z = cam.ndc(p, w / h); x, y = float((q[0] * .5 + .5) * w), float((.5 - q[1] * .5) * h)
    top = y - rise * h * a; rgba = np.dstack([im, np.full((h, w), 255, np.uint8)]).copy(); srf = skia.Surface(rgba, colorType=skia.kRGBA_8888_ColorType)
    with srf as c:
        ln = skia.Paint(AntiAlias=True, StrokeWidth=2.2 * k, Style=skia.Paint.kStroke_Style, Color=skia.Color(255, 250, 238, 235)); c.drawLine(x, y, x, top, ln)
        gl = skia.Paint(AntiAlias=True, Color=skia.Color(255, 244, 225, int(255 * a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7 * k)); c.drawCircle(x, y, 9 * k, gl)
        c.drawCircle(x, y, 4.6 * k, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * a))))
        if b > 0:
            f = face(58 * k, 620, 106); tr = 6 * k; W = sum(f.getWidths(f.textToGlyphs(text))) + tr * (len(text) - 1); tx = x - W / 2 + (1 - b) * 26 * k; ty = top - 20 * k
            sh = skia.Paint(AntiAlias=True, Color=skia.Color(18, 10, 24, int(150 * b)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12 * k)); tracked(c, text, tx, ty + 2 * k, f, sh, tr)
            tracked(c, text, tx, ty, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 251, 243, int(255 * min(1, b * 1.6)))), tr)
    return rgba[..., :3]


def make(shot''')
open(p,'w').write(s)
print('ok')
