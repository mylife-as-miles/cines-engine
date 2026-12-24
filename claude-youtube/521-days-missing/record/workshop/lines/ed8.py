p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
i=s.index("  vec3 q=d*vec3(.070,.070,.085)"); j=s.index("  if(full>.5){ c+=(vec3(.75")
s=s[:i]+"""  // silk, not smoke: broad soft veils of gas, a brighter river of it across the sky, thin dark lanes in front
  vec3 q=d*vec3(.16,.16,.19)+vec3(.13,.37,.71); float a=veil(q.xz+q.y*.8), b=veil(q.yx*1.2-q.z*.9+.3), f=veil(q.zx*2.3+.6+.10*vec2(a,b));
  vec3 ax=normalize(vec3(.52,-.16,.84)); float bd=dot(d,ax)-.16+.50*(a-.5); float band=exp(-bd*bd*9.), side=smoothstep(-.62,.70,dot(d,normalize(vec3(.92,.10,-.22)))+.9*(b-.5));
  vec3 vio=mix(vec3(.115,.012,.340),vec3(.028,.036,.30),cold), tea=mix(vec3(.002,.150,.210),vec3(.004,.085,.26),cold), ros=mix(vec3(.80,.030,.42),vec3(.09,.15,.58),cold);
  vec3 c=vec3(.004,.004,.022)+mix(vio,tea,side)*(.10+.95*smoothstep(.30,.72,a)); c+=band*(mix(ros,tea*2.2,smoothstep(.35,.80,side))*(.12+.75*smoothstep(.40,.68,f))+vio*.35);
  c*=1.-.55*band*smoothstep(.50,.64,veil(q.yz*3.3+.17+.2*vec2(f,a)));
"""+s[j:]
r("vec3 sky(vec3 d,float full){","float veil(vec2 p){ return .58*textureLod(noiseT,p,4.6).r+.27*textureLod(noiseT,p*2.1+.31,4.4).r+.15*textureLod(noiseT,p*4.3+.17,3.6).r; }\nvec3 sky(vec3 d,float full){")
r("s+=pC[i].rgb*(.10+.62*pC[i].w)*dk*","vec3 pc=pK[i].x>.5&&pK[i].x<1.5?vec3(1.,.30,.03)*.55:pC[i].rgb; s+=pc*(.10+.62*pC[i].w)*dk*")
r("ab=vec3(1.5,2.6,.85)*.55;","ab=vec3(1.9,3.6,1.15)*1.1;"); r("body=vec3(.10,.035,.17)*(1.-exp(-s*2.2));","body=vec3(.050,.010,.085)*(1.-exp(-s*2.2));")
r("C+=sg*k*(20.*exp(-dh*dh*3000.)+1.9*exp(-dh*dh*170.)+.50*exp(-dh*dh*20.));","C+=sg*k*(9.*exp(-dh*dh*4200.)+1.0*exp(-dh*dh*210.)+.42*exp(-dh*dh*26.));")
r("vec3 body=col*(1.-exp(-s*3.6))*(.34+","vec3 body=col*(1.-exp(-s*3.6))*(.24+")
r("vec3(3.3,2.45,1.55)","vec3(6.0,4.6,3.1)"); r("vec3(1.5,.32,2.3),vec3(.3,.5,2.)","vec3(2.6,.45,3.8),vec3(.5,.8,3.4)"); r("vec3(.08,1.5,1.55)","vec3(.10,2.5,2.6)")
r("exp(-past*7.)","exp(-past*4.5)"); r("time>aA[i].w+aB[i].w+.55","time>aA[i].w+aB[i].w+.8"); r("float r=.0075;","float r=.0095;")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("on = (1 + .9 * math.exp(-t * 5) + 1.1 *","on = (1 + .25 * math.exp(-t * 5) + .8 *")
r("(2.2, (.1, .15, .20)), (3.1","(2.2, (.1, -.35, .30)), (3.1"); r("(2.2, 6.6), (3.1, 4.2)","(2.2, 4.9), (3.1, 3.9)"); r("(2.2, 31.), (3.1, 16.)","(2.2, 23.), (3.1, 14.)")
r("c = Camera(at(t), dist(t), head(t), pitch(t), 38, roll(t), near=.06, far=60.)","c = Camera(at(t), dist(t), head(t), pitch(t), fov(t), roll(t), near=.06, far=60.)")
r("    foc = Track(","    fov = Track((0, 40.), (1.2, 44.), (2.2, 50.), (3.1, 42.), (dur, 36.))\n    foc = Track(")
open(p,"w").write(s)
