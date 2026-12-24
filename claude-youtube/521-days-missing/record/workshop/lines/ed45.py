def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
r("o=vec4(c,smoothstep(.16,.62,c.r))*ff; }","float kk=clamp(k*1.25,.22,1.); o=vec4(c,smoothstep(.10*kk,.50*kk,c.r))*ff; }   // out of focus it is thinner light, but it still covers what is behind it")
open(p,"w").write(s)
