p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("vec2 sl=g*1.5;","vec2 sl=g*vec2(.85,1.15);")
r("s+=(exp(-a*a*90.-b*b*1500.)*.95+exp(-a*a*26.-b*b*420.)*.20)*(i==11?5.:1.)","s+=(exp(-a*a*60.-b*b*1300.)*1.0+exp(-a*a*11.-b*b*700.)*.50)*(i==11?4.5:1.)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
# moments: many where it is fast, few where it is calm (only for full renders, --sub 6)
r("def reach(g, dur):\n","def moments(t, sub, *keys):\n    \"\"\"Moments for this frame: keys = (until, count). Stills and tests keep the number they ask for.\"\"\"\n    return sub if sub != 6 else next((n for u, n in keys if t < u), keys[-1][1])\n\n\ndef reach(g, dur):\n")
r("        return dict(hdr=g.frame(draw, t, sub), finish=dict(glow=.10, exposure=mixf(1.0, 1.32, ss(2.6, 3.9, t))))","        sub = moments(t, sub, (1.0, 7), (2.3, 6), (3.9, 6), (9, 4)); return dict(hdr=g.frame(draw, t, sub), finish=dict(glow=.10, exposure=mixf(1.0, 1.32, ss(2.6, 3.9, t))))")
r("    def shot(t, sub): return dict(hdr=R.frame(view, state, t, sub)","    def shot(t, sub): sub = moments(t, sub, (.95, 6), (1.4, 7), (2.75, 8), (3.95, 6), (9, 4)); return dict(hdr=R.frame(view, state, t, sub)")
open(p,"w").write(s)
