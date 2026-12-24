p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("stars(d,dNext,34.,.90)","stars(d,dNext,34.,.945)"); r("stars(d.yzx,dNext.yzx,71.,.94)","stars(d.yzx,dNext.yzx,71.,.975)")
open(p,"w").write(s)
p="gfx3/shaders/lines.glsl"; s=open(p).read()
# her light on the water: every wave that leans the right way passes it on
r("  vec3 C=mix(deep,R,min(1.,F*1.45+.20)); o=","""  vec3 hc=bC[24]; if(hc.r>.002){ vec3 V=-d, w3=vec3(p,0.); float s=0.; vec2 sl=g*2.6; for(int i=0;i<9;i++){ float k=float(i)/8.; vec3 l=mix(bA[24].xyz,bB[24].xyz,k*k*.93+.07)-w3; float l2=dot(l,l); l/=sqrt(l2); vec3 H=normalize(l+V); vec2 q=H.xy/H.z+sl; float a=dot(q,q); s+=(exp(-a*420.)*2.2+exp(-a*60.)*.22)*(i==8?3.2:1.)*(.35+1./(1.+.02*l2)); }
    R+=hc*s*herW; }
  vec3 C=mix(deep,R,min(1.,F*1.45+.20)); o=""")
r("uniform vec3 glowC; uniform vec3 glowP;\nvoid main()","uniform vec3 glowC; uniform vec3 glowP; uniform float herW;\nvoid main()")
# ... on the near edge of the phone, and where it goes in
r("uniform vec4 rB[NB]; uniform float thrE;","uniform vec4 rB[NB]; uniform float herP;")
r("  vec3 C; float front=step(pH.z-.0035,p.z)*step(.024,ed);","""  vec3 hl=normalize(bB[24].xyz-bA[24].xyz); vec2 hr=rB[24].xy-p.xy; float hd=length(hr); vec3 her=bC[24]*herP*(max(0.,.30+.70*dot(N,mir>.5?vec3(hl.xy,-hl.z):hl))*(.10+1.5*exp(-hd*2.6)));
  vec3 C; float front=step(pH.z-.0035,p.z)*step(.024,ed);""")
r("lines(wp,R)*(F*1.2+.20); float hole","lines(wp,R)*(F*1.2+.20); { vec2 c=p.xy-(rB[24].xy-vec2(.080,.105)); float r2=dot(c,c); C+=bC[24]*herP*(exp(-r2*5200.)*.85+exp(-r2*420.)*.11)*bord; } float hole")
r("+rootL*.05; C+=vec3(.0,.0,.004);","+rootL*.05+her*1.15; C+=vec3(.0,.0,.004);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("(.62, .80, 1.0)])","(.92, .36, 1.0)])")
r("ap = Track((0, .020), (.9, .020), (2., .012), (3.1, .016), (dur, .022))","ap = Track((0, .020), (.9, .020), (1.4, .017), (2.0, .026), (2.45, .026), (2.8, .013), (dur, .022))")
r("glowC=glowC, glowP=co);","glowC=glowC, glowP=co, herW=.55 * ss(2.8, 3.8, t)); s.put(s.phone, herP=ss(2.9, 3.8, t));") if False else None
r("s.put(s.water, rip=r, nrip=len(k), glowC=glowC, glowP=co)","s.put(s.water, rip=r, nrip=len(k), glowC=glowC, glowP=co, herW=.30 * ss(2.7, 3.8, t))")
r("dawn=mixf(.80, 1.15, float(alive[:24].mean())))","dawn=mixf(.80, 1.15, float(alive[:24].mean())), herP=ss(2.8, 3.7, t))")
# three bundles from the knot under the phone come away and go into the water
r("np.where(nb % 3 == 1, .35, .88)), False)","np.where(nb % 3 == 1, .35, .88)) | np.isin(nb, (7, 9, 10)), False)")
r('cached("lines_fall6", run)','cached("lines_fall7", run)')
open(p,"w").write(s)
