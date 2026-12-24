p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
i=s.index("  vec3 q=d*vec3(.23,.23,.31)"); j=s.index("  if(full>.5){ c+=(vec3(.75")
s=s[:i]+"""  vec3 q=d*vec3(.070,.070,.085)+vec3(.13,.37,.71); vec2 w=vec2(fbm(q.xy+q.z*.7),fbm(q.yz-q.x*.6))-.5; float a=fbm(q.xz*1.1+q.y*.8+w*.10), b=fbm(q.yx*1.3-q.z*.9+w.yx*.12+.3), f=fbm(q.zx*3.1+w*.25+.6);
  vec3 ax=normalize(vec3(.52,-.12,.84)); float bd=dot(d,ax)-.12+.35*(a-.5); float band=exp(-bd*bd*7.), side=smoothstep(-.75,.75,dot(d,normalize(vec3(.80,.55,-.25)))+.5*(b-.5));
  vec3 vio=mix(vec3(.120,.018,.330),vec3(.030,.040,.30),cold), tea=mix(vec3(.004,.170,.230),vec3(.006,.10,.27),cold), ros=mix(vec3(.62,.035,.34),vec3(.09,.14,.52),cold);
  vec3 c=vec3(.006,.005,.028)+mix(vio,tea,side)*(.16+.75*smoothstep(.25,.85,a))*(.55+.45*f); c+=band*(mix(ros,tea*1.7,smoothstep(.30,.75,side+.25*(b-.5)))*smoothstep(.30,.85,b)*.75+vio*.55*smoothstep(.2,.8,f));
  c*=1.-.62*band*smoothstep(.52,.72,fbm(q.yz*2.3+w*.3+.17));                                       // dust in front of the bright band
"""+s[j:]
r("*(.5+band); }\n  return c*.80; }","*(.45+1.3*band)*.8; }\n  return c*.85; }")
r("*(.55+.9*nz(p*.9+3.)*nz(p*2.3));","*.80;")
i=s.index("float a=atan(p.x,p.y)/(2.*PI)*60.;"); j=s.index("  C+=g*(vec3(.02,.09,.13)"); s=s[:i]+"\n"+s[j:]
r("C+=sg*k*(26.*exp(-dh*dh*2600.)+3.2*exp(-dh*dh*150.)+.95*exp(-dh*dh*16.));","C+=sg*k*(20.*exp(-dh*dh*3000.)+1.9*exp(-dh*dh*170.)+.50*exp(-dh*dh*20.));")
r("vec3 body=col*(1.-exp(-s*3.2))*(.20+1.35*gl*exp(-dc*dc*9.))*(.75+.35*n.z);","vec3 body=col*(1.-exp(-s*3.6))*(.34+1.5*gl*exp(-dc*dc*9.))*(.75+.35*n.z);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("on = ss(.50, .62, t) * (1 + 1.3 * math.exp(-max(0, t - .60) * 5)) * (.94 + .06 * math.sin(t * 7))","on = (1 + .9 * math.exp(-t * 5) + 1.1 * ss(.52, .58, t) * math.exp(-max(0, t - .58) * 4)) * (.94 + .06 * math.sin(t * 7))")
r("dist = Track((0, 1.05), (.55, 1.55), (1.3, 4.3)","dist = Track((0, .72), (.45, 1.35), (1.2, 4.3)")
r("at = Track((0, (.02, 2.60, .50)), (.55, (0, 2.55, .52)), (1.3, (0, 1.4, .42))","at = Track((0, (.02, 2.60, .46)), (.45, (0, 2.55, .50)), (1.2, (0, 1.4, .42))")
r("(.55, 30.), (1.3, 12.)","(.45, 34.), (1.2, 12.)"); r("(.55, 9.), (1.3, 22.)","(.45, 9.), (1.2, 22.)")
open(p,"w").write(s)
