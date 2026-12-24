p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("c+=band*(mix(ros,tea*2.1,smoothstep(.45,.90,side))*","vec3 mid=mix(vec3(.085,.030,.80),vec3(.05,.06,.75),cold); float sd=smoothstep(.40,.95,side)*2.; vec3 rc=sd<1.?mix(ros,mid,sd):mix(mid,tea*2.1,sd-1.); c+=band*(rc*")   # magenta to teal by way of blue, never grey
r("float lm=mix(.80,1.45,","float lm=mix(1.0,1.75,")
open(p,"w").write(s)
