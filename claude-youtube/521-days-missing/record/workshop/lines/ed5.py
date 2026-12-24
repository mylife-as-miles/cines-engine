p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("float hw=sA.w*pxs*px;","float hw=sA.w*pxs*px*mix(.62,1.,smoothstep(.02,.45,arcs));")
r("x=mix(x*.7,x,sharp);","x*=mix(.62,1.,sharp*sat((W-2.)/5.));")
r("vec3(.22,.24,.62)*pow(max(0.,dot(N,Hh)),60.)","vec3(.30,.34,.85)*pow(max(0.,dot(N,Hh)),38.)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("finish=dict(glow=.10, exposure=1.0)","finish=dict(glow=.10, exposure=mixf(1.0, 1.32, ss(2.6, 3.9, t)))")
r("1 + 1.6 * ss(3.5, 3.9, t)","1 + 2.6 * ss(3.5, 3.9, t)")
open(p,"w").write(s)
