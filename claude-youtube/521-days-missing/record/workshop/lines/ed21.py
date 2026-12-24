p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("o=vec4(sky(d,1.),apert/focus*Hpx); }","o=vec4(env(d,0.),apert/focus*Hpx); }     // the gas is soft: the baked picture of it is enough")
r("uniform mat3 B2; uniform float lens2;\nvoid main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); dNext=normalize(B2*vec3((q.x+jit.x)*aspect,q.y+jit.y,lens2)); if(mir>.5){ d.z=-d.z; dNext.z=-dNext.z; }","\nvoid main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(mir>.5) d.z=-d.z;")
open(p,"w").write(s)
