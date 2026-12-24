def sub(s, a, b, n=1):
    assert a in s, a[:90]; return s.replace(a, b, n)
p='gfx3/shaders/land.glsl'; s=open(p).read()
s=sub(s,'uniform vec3 colA, colB; uniform float night;','uniform vec3 colA, colB; uniform float night, shK, lampK; uniform vec4 season; uniform vec3 sunL; uniform sampler2D lamps;   // season = snow, spring, autumn, -')
s=sub(s,'  // cloud shade on the ground','''  // the seasons: fresh green, turning leaf, snow that starts on the heights and comes down
  if(season.x+season.y+season.z>.001){ float veg=sat((A.g-max(A.r*.80,A.b))*9.), hh=pos.z/max(relief,.01), nn=fbm(p*.018)-.5, n2=nz(p*.31)-.5;
    A=mix(A,vec3(.10,.20,.035)*(.55+2.2*l+.35*nn),season.y*sat(1.-hh*.34+nn)*.78); A=mix(A,mix(vec3(.42,.12,.03),vec3(.50,.27,.05),sat(.5+2.2*nn))*(.5+2.4*l),season.z*(.35+.5*veg)*sat(1.15-hh*.30));
    float cov=smoothstep(-.12,.16,hh*.30+.9*nn+.25*n2-1.+season.x*1.75-.5*(1.-N.z)); A=mix(A,vec3(.80,.86,.97)*(.92+.16*n2),cov*step(.002,season.x)); }
  // cloud shade on the ground''')
s=sub(s,'float nl=max(0.,dot(N,sun)); float lit=nl*sh*(1.-.75*cd);','float nl=max(0.,dot(N,sunL)); sh=mix(1.,sh,shK); float lit=nl*sh*(1.-.75*cd);')
s=sub(s,'  // water: sky in it','''  if(lampK>0.){ float q=texture(lamps,wu).r*wk, g=.35+1.3*nz(p*.9)*nz(p*.37+.2)*2.; C+=lampK*(vec3(1.7,1.02,.42)*q*q*g*4.+vec3(1.,.55,.20)*q*.35); }
  // water: sky in it''')
open(p,'w').write(s)
p='gfx3/terrain.py'; s=open(p).read()
s=sub(s,'''    def __init__(s, g, sun_az=248.0, sun_el=17.0, reliefs=(3.0, 15.0)):
        s.g = g;''','''    def __init__(s, g, sun_az=248.0, sun_el=17.0, reliefs=(3.0, 15.0), words=None):
        s.g = g; s.words = [tuple(w) for w in (words or s.WORDS)];''')
s=sub(s,'at, s.boxes = atlas(s.WORDS); s.T["word"] = g.tex(at, aniso=16.0)','at, s.boxes = atlas(s.words); s.T["word"] = g.tex(at, aniso=16.0); s.T["lamps"] = g.tex(cached("lamps", s._lamps))')
s=sub(s,'''    def height(s, p):''','''    @staticmethod
    def _lamps():
        """Where people live, as light: Natural Earth's populated places, each a soft uneven glow (no roads, no names)."""
        from geo_bake import LCC
        d = json.loads((ROOT / "gfx/data/map_continent.json").read_text()); q = d["proj"]; a, b = LCC(q["lon0"], q["lat0"], q["lat1"], q["lat2"], q["R_km"]), LCC()
        x0, y0, x1, y1 = SHEETS["wide"]["box"]; km = .6; w, h = int((x1 - x0) / km), int((y1 - y0) / km); o = np.zeros((h, w), np.float32); rs = np.random.RandomState(3)
        for p in d["points"]:
            x, y = b.fwd(*a.inv(float(p[0]), float(p[1]))); x, y = (x - x0) / km, (y - y0) / km
            if not (4 < x < w - 4 and 4 < y < h - 4): continue
            r = 3.5 + 9 * rs.rand() ** 3
            for _ in range(26): o[int(np.clip(y + rs.normal(0, r), 0, h - 1)), int(np.clip(x + rs.normal(0, r), 0, w - 1))] += rs.exponential(1.0)
        o = cv2.GaussianBlur(o, (0, 0), 1.3) * 3 + cv2.GaussianBlur(o, (0, 0), 5) * 9; return (np.clip(o, 0, 1) * 255).astype(np.uint8)

    def height(s, p):''')
s=sub(s,'space=0.0, night=0.0):','space=0.0, night=0.0, season=(0, 0, 0, 0), sun=None, sh_k=1.0, lamps=0.0):')
s=sub(s,'s.put(p, focus=fo,','s.put(p, season=season, sunL=s.sun if sun is None else sun, shK=sh_k, lampK=lamps); s.put(p, focus=fo,')
s=sub(s,'def bind(s, p, tex):','''def say(s, i, txt):
        """Change word i (the counter). Only its own row of the atlas is drawn again."""
        if s.words[i][0] == txt: return
        s.words[i] = (txt, *s.words[i][1:]); at, bx = atlas(s.words); s.boxes[i] = bx[i]; row = AH // max(2, len(s.words)); s.T["word"].write(np.ascontiguousarray(at[i * row:(i + 1) * row]).tobytes(), viewport=(0, i * row, AW, row)); s.T["word"].build_mipmaps()

    def bind(s, p, tex):''')
open(p,'w').write(s); print('ok')
