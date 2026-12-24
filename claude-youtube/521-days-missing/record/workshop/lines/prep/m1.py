# builds shaders/lines_monitor.glsl out of the glass in lines_panes.glsl, with a body and a wandering reflection for the sheet
W='$WORK/lines/work/gfx3/'; s=open(W+'shaders/lines_panes.glsl').read()
head=s[:s.index('#ifdef BG')]; slab=s[s.index('#ifdef SLABV'):s.index('#ifdef THRV')]
def r(t,a,b): assert t.count(a)==1,(a[:60],t.count(a)); return t.replace(a,b)
i=head.index('// The other app'); j=head.index('uniform mat4 cam;')
head=head[:i]+"// The sheet of glass of lines_panes.glsl for the monitor in v2-06-01, seen straight on: it has a body of its own light, two long soft reflections\n// wander across it, and its bubbles shine on it. SLABV SLABF (glass) / SOFT (the far lights, out of focus)\n"+head[j:]
slab=r(slab,"C+=col*.006+col*(rimI*(.10+.25*sat(p.z/sH.z*.5+.5))+pow(rimI,4.)*(.5+1.6*pow(1.-nv,2.)))*sE.w;","""float up=sat(p.z/sH.z*.5+.5); C+=col*(.010+.034*up*up)+col*(rimI*(.16+.30*up)+pow(rimI,3.)*(.60+1.6*pow(1.-nv,2.)))*sE.w;
    float u=p.x*.78+p.z*.62, a=mod(time*.40+1.15,4.6)-2.3, b=mod(time*.40+3.10,4.6)-2.3; float sh=exp(-pow((u-a)/.30,2.))*.62+exp(-pow((u-a-.47)/.075,2.))*.50+exp(-pow((u-b)/.24,2.))*.50; C+=mix(col,vec3(.45,.75,1.),.35)*sh*.105;""")
slab=r(slab,"C+=min(bl,vec3(3.))*(.045+.35*rimI);","C+=min(bl,vec3(3.))*(.105+.38*rimI);")
soft="""#ifdef SOFT
in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec2 dirB; uniform float sig;
void main(){ vec3 c=vec3(0.); float w=0.; for(int i=-14;i<=14;i++){ float x=float(i)*sig/5., g=exp(-.5*x*x/(sig*sig)); c+=textureLod(src,uv+dirB*x,0.).rgb*g; w+=g; } o=vec4(c/w,0.); }
#endif
"""
open(W+'shaders/lines_monitor.glsl','w').write(head+slab+soft)
p=W+'shots_monitor.py'; t=open(p).read()
t=r(t,"family's dark room, where it is the light of the room. Drawn with the glass of shaders/lines_panes.glsl.","family's dark room, where it is the light of the room. The air is that of shaders/lines_panes.glsl, the glass is in shaders/lines_monitor.glsl.")
t=r(t,"from shots_lines import Panes, look, noise","from shots_lines import Kit, Panes, look, noise")
i=t.index("        # soft lights far behind"); j=t.index("        s.far = s.far[np.argsort")
t=t[:i]+"""        # soft lights far behind: across, how far, up, half width, half height, kind and seed (over 1 a round light, under 1 a plate of glass), hue, drift
        s.far = np.array([(-4.9, 9., .4, 2.0, 2.9, .30, .20, .10), (5.0, 10., .2, 2.2, 3.0, .62, .95, -.10), (-.2, 11., 2.0, 2.0, 1.5, .45, .55, .10),
                          (-4.6, 7., 1.3, 1.05, 1.05, 2.12, .10, .20), (-3.2, 8., -2.2, .80, .80, 2.55, .75, .16), (3.3, 7., 2.0, .85, .85, 2.33, .22, -.18), (5.0, 7., -1.2, 1.25, 1.25, 2.64, .95, -.20),
                          (-.7, 8., .9, 1.1, 1.1, 2.47, .30, .22), (2.7, 9., -2.7, .70, .70, 2.18, .60, .16)])
"""+t[j:]
t=r(t,"s.nc = len(s.far)\n","""s.nc = len(s.far)
        s.K = Kit(g, "lines_monitor"); s.slab, s.soft = s.K.prog("SLABV", "SLABF"), s.K.prog("SOFT"); s.V[s.soft] = g.c.vertex_array(s.soft, []); s.vs = g.c.vertex_array(s.slab, [(s.vb, "3f", "g")], s.ib)
        T = lambda: g.c.texture((g.w // 2, g.h // 2), 4, dtype="f2"); s.hT = [T(), T()]; s.h = [g.c.framebuffer([q]) for q in s.hT]
        for q in s.hT: q.repeat_x = q.repeat_y = False
""")
t=r(t,"        R = s.rows(t); q = [","        for k, (src, fb, d) in enumerate(((s.bT, s.h[0], (1 / g.w, 0.)), (s.hT[0], s.h[1], (0., 1 / g.h)), (s.hT[1], s.b, None))):     # out of focus, like a lens: wide and even\n            fb.use(); src.use(3); p = s.soft if d else s.copy; p[\"src\"] = 3\n            if d: p[\"dirB\"], p[\"sig\"] = d, 11. * g.h / 540\n            else: p[\"gainC\"] = 1.\n            s.V[p].render(moderngl.TRIANGLES, 3)\n        R = s.rows(t); q = [")
t=r(t,"    def frame(s, t, sub):\n        g, c = s.g, s.c;","    def frame(s, t, sub):\n        if min(abs(t - TOLD), abs(t - REPLY)) < .17 or t < .3: sub *= 4     # a bubble in flight needs finer steps\n        g, c = s.g, s.c;")
open(p,'w').write(t)
