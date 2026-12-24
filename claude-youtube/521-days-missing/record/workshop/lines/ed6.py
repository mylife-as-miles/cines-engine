p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("al=mix(blurp,cov,sharp);","al=mix(blurp,cov,sharp); if(sC.y<.5&&time>sB.z) al*=1.-smoothstep(.055,.018,abs(wpos.z))*smoothstep(.55,1.15,time-sB.z);")
r("deep+=glowC*vec3(.05,.10,.16)*L.z","deep+=glowC*vec3(.085,.10,.14)*L.z")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("amp = f[:, None, None] * .045","amp = f[:, None, None] * .020"); r("s.seed[idx][:, None, None] * 20 - u * 16)","s.seed[idx][:, None, None] * 20 - u * 9)"); r("s.seed[idx][:, None, None] * 9 - u * 13)","s.seed[idx][:, None, None] * 9 - u * 8)")
r('"lines_fall5"','"lines_fall6"')
open(p,"w").write(s)
