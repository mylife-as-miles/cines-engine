p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("max(cov*smoothstep(.9,2.,big),","max(smoothstep(.0,.22,cov)*smoothstep(.9,2.,big),")
r("  vec3 K=vec3(0.); for(int i=0;i<6;i++){","  if(kind!=1){ float cm=max(C.r,max(C.g,C.b))+1e-4, lc=lm*1.05; C*=lc*(1.-exp(-cm/lc))/cm; }\n  vec3 K=vec3(0.); for(int i=0;i<6;i++){")
r("s+=c*1.5*(1.-exp(-A/1.5))*dk;","float la=mix(.75,1.5,sat(dot(c,vec3(.3,.75,.05))*1.5)); s+=c*la*(1.-exp(-A/la))*dk;")
open(p,"w").write(s)
