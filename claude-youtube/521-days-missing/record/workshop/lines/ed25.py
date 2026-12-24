p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# the tear: smooth, flowing lips
r("float mid(float z){ return sX+.20*(z-sZ)+.34*(textureLod(noiseT,vec2(z*.031+.21,.37),2.).r-.5)*min(1.,sH1); }",
  "float wv(float z,float s){ return .52*sin(z*1.7+s)+.30*sin(z*3.9+s*2.3+.7*sin(z*1.3))+.16*sin(z*8.3+s*4.1); }\nfloat mid(float z){ return sX+.18*(z-sZ)+.13*wv(z,.6)*min(1.,sH1); }")
i=s.index("float n1=textureLod(noiseT,vec2(q.y*.060+.1"); j=s.index("float c=mid(q.y);"); s=s[:i]+"float n1=wv(q.y,1.9)*.5, n2=wv(q.y,5.2)*.5; "+s[j:]
r("k*(.95*n1+.09*f1)-q.x,q.x-c-pr-k*(.95*n2+.09*f2)","k*.62*n1-q.x,q.x-c-pr-k*.62*n2")
# lamps: soft gradients, so flat glass never shows a flat slab of colour
r("L+=vec3(1.7,.25,3.6)*smoothstep(.10+s,.05-s*.3,abs(a-.95))*smoothstep(-.5,-.3,d.z)*smoothstep(.7,.5,d.z);","L+=vec3(.55,.05,1.9)*pow(sat(1.-abs(a-.95)/.13),2.)*smoothstep(-.5,.2,d.z)*smoothstep(.8,.3,d.z);")
r("L+=vec3(.25,2.6,3.2)*smoothstep(.13+s,.07-s*.3,abs(a+1.05))*","L+=vec3(.08,1.7,2.4)*pow(sat(1.-abs(a+1.05)/.16),1.5)*")
r("c+=vec3(.10,.008,.26)*smoothstep(.1,1.,-d.y);","c+=vec3(.012,.004,.075)*smoothstep(.1,1.,-d.y);")
r("c+=vec3(.055,.008,.30)*pow(","c+=vec3(.030,.006,.26)*pow(")
# panes: deep teal in the body
r("*(kindB>.5?1.:.86);","*(kindB>.5?vec3(1.):vec3(.55,.92,.96));")
# a lit bubble: a hot heart, deep at the walls
r("float cm=sE.w*(1.15*exp(-dc*dc*3.4)+.16+.30*sat(-p.z/sH.z*.7+.1));","float cm=sE.w*(1.75*exp(-dc*dc*6.5)+.42*exp(-dc*dc*1.6)+.05+.34*sat(-p.z/sH.z*.8));")
open(p,"w").write(s)
