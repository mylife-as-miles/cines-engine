p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
i=s.index(" float nb=0.; for(int i=0;i<8"); j=s.index("\n ",i); blk=s[i:j]; s=s[:i]+s[j:]
r("  float Rr=clamp(big*1.08,1.5,maxr); vec3 S=c.rgb; float W=1.;"," "+blk+"\n  if(nb>1.9) cc=min(cc,-nb);\n  float Rr=clamp(big*1.08,1.5,maxr); float W=1./max(1.,nb*nb*.12+.6); vec3 S=c.rgb*W;")
open(p,"w").write(s)
