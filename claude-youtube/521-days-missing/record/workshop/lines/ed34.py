def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
mv="vec3 r9=r-dE-cross(dW,r); vec2 dv=(vec2(dot(r9,rt),dot(r9,upv))/max(.1,dot(r9,fwd))-vec2(dot(r,rt),dot(r,upv))/z)*lens*Hpx*.5; float st9=mir>.5?0.:abs(dot(dv,vec2(-dr.y,dr.x)))*.75; "
p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
r("float px=lens*Hpx*.5/z; float hw=.075*px, coc=apert*abs(1./focus-1./z)*Hpx;","float px=lens*Hpx*.5/z; "+mv+"float hw=.075*px, coc=length(vec2(apert*abs(1./focus-1./z)*Hpx,st9));")
open(p,"w").write(s)
p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
r("float px=lens*Hpx*.5/z, coc=apert*abs(1./focus-1./z)*Hpx, hw=.11*px;","float px=lens*Hpx*.5/z; "+mv+"float coc=length(vec2(apert*abs(1./focus-1./z)*Hpx,st9)), hw=.11*px;")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("(.03, .16, 1.0), (.52, .06, .95)","(.03, .16, 1.0), (.38, .05, 1.0)")
open(p,"w").write(s)
