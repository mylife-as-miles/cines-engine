p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
i=s.index("float stars(vec3 d,float n,float th){"); j=s.index("float veil(vec2 p){")
s=s[:i]+"""vec3 dNext;               // where this pixel looks one moment later: a star is drawn along the way it travels, not as a row of dots
float stars(vec3 d,vec3 e,float n,float th){ vec3 a=abs(d); vec2 f, k; float s; if(a.x>a.y&&a.x>a.z){f=d.yz/a.x;k=e.yz/abs(e.x);s=1.;} else if(a.y>a.z){f=d.xz/a.y;k=e.xz/abs(e.y);s=2.;} else {f=d.xy/a.z;k=e.xy/abs(e.z);s=3.;} s+=d.x+d.y+d.z>0.?7.:0.;
  vec2 g=f*n+s*13.7, i=floor(g), r=fract(g)-.5, v=(k-f)*n; float h=hash(i+s); if(h<th) return 0.; vec2 o=(vec2(hash(i+3.1),hash(i+9.2))-.5)*.7; float m=pow(fract(h*917.3),6.), sg=mix(1500.,420.,m);
  vec2 q=r-o; float l=length(v), u=l>1e-5?dot(q,v)/l:0.; vec2 w=q-(l>1e-5?v/l*clamp(u,-l*.5,l*.5):vec2(0.)); return (.10+4.0*m)*exp(-dot(w,w)*sg)/(1.+l*sqrt(sg)*.55); }
"""+s[j:]
r("stars(d,30.,","stars(d,dNext,30.,"); r("stars(d.yzx,57.,","stars(d.yzx,dNext.yzx,57.,"); r("stars(d.zxy,96.,","stars(d.zxy,dNext.zxy,96.,")
r("in vec2 uv; out vec4 o;\nvoid main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(mir>.5) d.z=-d.z;","in vec2 uv; out vec4 o; uniform mat3 B2; uniform float lens2;\nvoid main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); dNext=normalize(B2*vec3((q.x+jit.x)*aspect,q.y+jit.y,lens2)); if(mir>.5){ d.z=-d.z; dNext.z=-dNext.z; }")
r("tea*2.1,smoothstep(.35,.80,side)","tea*1.65,smoothstep(.35,.80,side)")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("cam, focus, apert = view(tt); st = state(tt)","cam, focus, apert = view(tt); cm2 = view(tt + .5 / FPS / sub)[0]; st = state(tt)")
r("s.nt.use(0); s.env.use(1); s.rfT.use(2)\n","s.nt.use(0); s.env.use(1); s.rfT.use(2); s.put(s.sky, B2=np.stack([cm2.r, cm2.u, cm2.f]), lens2=cm2.lens)\n")
open(p,"w").write(s)
