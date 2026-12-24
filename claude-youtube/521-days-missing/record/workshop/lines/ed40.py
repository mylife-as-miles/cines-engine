def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
r("mix(vio,tea,side)*cl*sqrt(cl)*.70;","mix(vio,tea,side)*cl*sqrt(cl)*(.70+.42*cold);")
r("C+=cold*deep*dark*wr*gl*2.6; }","C+=cold*mix(deep,vec3(dot(deep,vec3(.4,.3,.3))),.10)*dark*wr*gl*3.5; }")
r("body*(.22+.95*exp(-dc*dc*16.)+.55*pow(1.-nv,2.))*vec3(.9,.8,1.)","body*(.26+1.45*exp(-dc*dc*16.)+.75*pow(1.-nv,2.))*vec3(.95,.9,1.)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("finish=dict(glow=.11, exposure=1.25))","finish=dict(glow=.12, exposure=mixf(1.95, 1.75, ss(1.2, 1.7, t))))")
open(p,"w").write(s)
