p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("bl+=bL[i].rgb*bL[i].a/(dot(m,m)*16.+.55);","float m2=dot(m,m); bl+=bL[i].rgb*bL[i].a*exp(-m2*(bL[i].r>.9?9.:2.5))/(m2*16.+.55);")
r("float el=mix(1.05,1.6,sat(col.g));","float el=col.r>.9?.92:mix(1.05,1.6,sat(col.g));")
r("C=C*(1.-.60*sat(cm))+e+","C=C*(1.-.60*sat(cm))*(col.r>.9?.45:1.)+e+")
r("smoothstep(0.,.05,1.-p1)*1.1","smoothstep(0.,.32,1.-p1)*1.6"); r("smoothstep(0.,.05,1.-p2)*.8","smoothstep(0.,.32,1.-p2)*1.2")
open(p,"w").write(s)
