p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))+mom*.61803399)-.5; }","float ign(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+mom*.0713); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z)-.5; }")
r("vec4 C;\n  if(d1>0.){","vec4 C; float sm=mir>.5?0.:length(dE)*length(p2.xz-eye.xz)/max(.15,sY-eye.y)*.9; float hw=.018+sm, hk=sqrt(.018/hw);\n  if(d1>0.){")
r("else if(d2>0.){ float k=sat(-d1/(-d1+d2+1e-4));","else if(d2>0.){ float k=sat(-d1/(-d1+d2+1e-4)); float mv=smoothstep(sm*1.5+.001,0.,d2);")
r("*heat+vec3(.20,.02,.55)*(1.-k)*.5,1.); }","*heat+vec3(.20,.02,.55)*(1.-k)*.5+hot*mv*.75*hk*heat*exp(-d2/hw),1.); }")
r("hot*exp(d2/.018)*.8*heat","hot*exp(d2/hw)*.8*hk*heat")
open(p,"w").write(s)
