p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("tea=mix(vec3(.002,.150,.210)","tea=mix(vec3(.001,.088,.125)"); r("tea*2.2,smoothstep(.35,.80,side)","tea*2.1,smoothstep(.35,.80,side)")
r("(vec3(.75,.85,1.5)*stars(d,34.,.86)+vec3(1.4,.85,1.2)*stars(d.yzx,61.,.90)*.6)*(.45+1.3*band)*.8","(vec3(.75,.90,1.5)*stars(d,30.,.80)*1.5+vec3(1.5,.85,1.2)*stars(d.yzx,57.,.80)*1.1+vec3(.6,1.2,1.3)*stars(d.zxy,96.,.70)*.7)*(.55+1.6*band)")
r("return (.08+2.6*m)*exp(-dot(r-o,r-o)*mix(900.,160.,m)); }","return (.10+3.2*m)*exp(-dot(r-o,r-o)*mix(700.,190.,m)); }")
r("in vec2 uv; out vec4 o; uniform sampler2D refl;\nvoid main(){ vec2 q=uv*2.-1.;","""in vec2 uv; out vec4 o; uniform sampler2D refl; uniform vec4 wV[16], wC[16];
vec4 waves(vec2 p){ vec3 s=vec3(0.); vec2 g=vec2(0.); for(int i=0;i<16;i++){ float a=time-wV[i].z; if(a<0.||a>.95) continue; vec2 d=p-wV[i].xy; float r=length(d)+1e-4, x=r-.22-a*2.9; float w=.030+.05*a; float k=exp(-x*x/(w*w))+.35*exp(-pow((x+.20)/(w*1.2),2.)); float f=exp(-a*3.6)*wC[i].w; s+=wC[i].rgb*k*f; } return vec4(s,0.); }
void main(){ vec2 q=uv*2.-1.;""")
r("  C+=g*(vec3(.02,.09,.13)","  C+=waves(p).rgb*1.15;\n  C+=g*(vec3(.02,.09,.13)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("dC=D[:, 3:], aA=A, aB=B, aC=C)","dC=D[:, 3:] * 1.0, aA=A, aB=B, aC=C, **s.rings(st.get('hits', []), tt))")
r("    def frame(s, view, state, t, sub):\n","""    def rings(s, hits, t):
        \"\"\"A landing sends one ring of its colour out through the disc: hits = (time, pawn, strength).\"\"\"
        h = sorted((h for h in hits if 0 <= t - h[0] < .95), key=lambda h: -h[2] * math.exp(-3 * (t - h[0])))[:16]; V, W = np.zeros((16, 4)), np.zeros((16, 4)); V[:, 2] = 99
        for k, (a, j, c, w) in enumerate(((h[0], h[1], h[3], h[2]) for h in h)): V[k] = (*s.base[j][:2], a, 0); W[k] = (*c, w)
        return dict(wV=V, wC=W)

    def frame(s, view, state, t, sub):
""")
i=s.index("    at = Track((0, (.02, 2.60, .46))"); j=s.index("    foc = Track((0, (0, 2.6)), (.95")
s=s[:i]+"""    ey = Track((0, (-.60, 2.24, .56)), (.45, (-.74, 1.45, .74)), (1.0, (-.15, -.25, 1.06)), (1.65, (.62, -2.25, 1.38)), (2.3, (1.28, -3.75, 1.46)), (3.1, (1.15, -4.62, 1.24)), (dur, (.60, -4.68, .97)))
    at = Track((0, (.02, 2.60, .46)), (.45, (0, 2.55, .50)), (1.0, (.02, 2.3, .46)), (1.65, (-.08, 1.0, .34)), (2.3, (-.26, .1, .24)), (3.1, (-.13, -1.45, .46)), (dur, (.10, -2.05, .62)))
    roll = Track((0, -9.), (.9, 2.), (2.2, -2.5), (dur, 1.)); fov = Track((0, 40.), (1.0, 46.), (2.2, 48.), (3.1, 41.), (dur, 36.))
"""+s[j:]
r("c = Camera(at(t), dist(t), head(t), pitch(t), fov(t), roll(t), near=.06, far=60.)","c = look(ey(t), at(t), fov(t), roll(t))")
r("glow=gl, talk=talk, turn=yaw, dark=1.)","glow=gl, talk=talk, turn=yaw, dark=1., hits=hits)")
r("    foc = Track((0, (0, 2.6)), (.95","    hits = [(a + f, j, .9 if a < 2.7 else .45, SIGNAL if i == 0 else R.COL[i]) for a, i, j, f, u in talk]\n    foc = Track((0, (0, 2.6)), (.95")
r("def ringed(g, dur):","""def look(eye, at, fov, roll=0., near=.06, far=60.):
    d = np.asarray(at, float) - np.asarray(eye, float); n = float(np.linalg.norm(d)); return Camera(at, n, math.degrees(math.atan2(d[0], d[1])), -math.degrees(math.asin(d[2] / n)), fov, roll, near=near, far=far)


def ringed(g, dur):""")
open(p,"w").write(s)
