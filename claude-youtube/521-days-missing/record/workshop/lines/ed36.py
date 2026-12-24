p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("float cov=sat(ar*2.8);","float cov=sat(ar*2.8); float nb=0.; for(int i=0;i<8;i++){ float a=float(i)*.7854; nb=max(nb,-texture(src,uv+vec2(cos(a),sin(a))*(i%2==0?2.:4.)*px).a); }   // the grain of a moving edge is never left sharp beside soft glass\n ")
r("smoothstep(.8,2.2,abs(cc)))); }","max(smoothstep(1.2,2.6,nb),smoothstep(.8,2.2,abs(cc))))); }")
open(p,"w").write(s)
