p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
# stars: points smaller than a pixel, gone when the camera is fast or the sky is out of focus
i=s.index("vec3 dNext;"); j=s.index("float veil(vec2 p){")
s=s[:i]+"""vec3 dNext; uniform float nsub;               // where this pixel looks one moment later; moments in a frame
float stars(vec3 d,vec3 e,float n,float th){ vec3 a=abs(d); vec2 f, k; float s; if(a.x>a.y&&a.x>a.z){f=d.yz/a.x;k=e.yz/abs(e.x);s=1.;} else if(a.y>a.z){f=d.xz/a.y;k=e.xz/abs(e.y);s=2.;} else {f=d.xy/a.z;k=e.xy/abs(e.z);s=3.;} s+=d.x+d.y+d.z>0.?7.:0.;
  float P=lens*Hpx*.5/n; vec2 g=f*n+s*13.7, i=floor(g), r=fract(g)-.5; float h=hash(i+s); if(h<th) return 0.; vec2 o=(vec2(hash(i+3.1),hash(i+9.2))-.5)*.7, q=(r-o)*P; float m=pow(fract(h*917.3),5.); float run=length((k-f)*n)*P*nsub;
  return (.35+7.*m)*exp(-dot(q,q)/(.42+.35*m))*exp(-run*run*.10); }
"""+s[j:]
i=s.index("  vec3 c=vec3(.004,.004,.022)+mix(vio"); j=s.index("  return c*.85; }")
s=s[:i]+"""  float cl=smoothstep(.36,.80,a); vec3 c=vec3(.0004,.0005,.0030)+mix(vio,tea,side)*cl*sqrt(cl)*.95; band*=band; c+=band*(mix(ros,tea*1.9,smoothstep(.35,.80,side))*(.03+1.05*smoothstep(.42,.70,f))+vio*.30*(1.-.85*side));
  c*=1.-.80*smoothstep(.47,.62,veil(q.yz*3.3+.17+.2*vec2(f,a)));                                     // black lanes in front
  if(full>.5&&mir<.5){ float fz=smoothstep(2.4,.9,apert/focus*Hpx); if(fz>0.) c+=fz*(vec3(.75,.90,1.5)*stars(d,dNext,34.,.90)+vec3(1.5,.90,1.2)*stars(d.yzx,dNext.yzx,71.,.935)*.8)*(.5+1.2*band); }
"""+s[j:]
# light on the disc: a soft pool, and the sharp folded light that glass throws
r("exp(-r2*4.2)*.9+exp(-r2*1.1)*.16","exp(-r2*5.5)*1.1+exp(-r2*1.3)*.13")
r("// what a ray meets on its way out","""vec3 caus(vec2 p){ vec3 s=vec3(0.); const vec2 L=vec2(.81,.587); for(int i=0;i<NP;i++){ vec2 d=p-pA[i].xy; float r=length(d); if(r>1.55) continue; float dk=pK[i].x>1.5?1.-.9*pK[i].y:1.; float gl=pC[i].w; vec3 c=pK[i].x>.5&&pK[i].x<1.5?vec3(1.,.25,.015):pC[i].rgb; c=c*c*.55+c*.55;
    float u=dot(d,L), v=abs(dot(d,vec2(-L.y,L.x))); float w=.27*pow(max(0.,1.-u/1.02),1.7), th=.011+.012*u; float I=exp(-pow((v-w)/th,2.))*smoothstep(.22,.42,u)*smoothstep(1.25,.85,u)*1.25+exp(-(u-.94)*(u-.94)*42.-v*v*1100.)*1.8+.42*exp(-pow((v-w*.52)/(th*1.3),2.))*smoothstep(.3,.5,u)*smoothstep(1.05,.7,u);
    I+=1.15*exp(-pow((r-.340)/.013,2.))+.50*exp(-pow((r-.455-.03*sin(atan(d.y,d.x)*5.+float(i)))/.017,2.)); float n=textureLod(noiseT,p*.21+float(i)*.17+vec2(time*.004,0.),1.2).r+.35*textureLod(noiseT,p*.57-float(i)*.31,1.2).r-.175; float web=1.-abs(2.*n-1.); web*=web; web*=web; I+=web*web*web*exp(-r*r*2.6)*1.5;
    s+=c*I*(.16+1.15*gl)*dk; } return s; }
// what a ray meets on its way out""")
r("env(reflect(d,vec3(0,0,1.)),2.)*.5+vec3(.004,.010,.020)+pool(q)*.9;","env(reflect(d,vec3(0,0,1.)),2.)*.5+vec3(.0008,.002,.005)+pool(q)*1.5;")
r("C=pC[i].rgb*(.16+.9*pC[i].w+.22*max(0.,n.z))*dk","C=pC[i].rgb*(.30+1.7*pC[i].w+.25*max(0.,n.z))*dk")
r("vec3(.16,.34,.42); vec3 C=thru+pool(p)*.80;","vec3(.05,.11,.14); vec3 C=thru+pool(p)*.62+caus(p)*1.25;")
r("  C+=waves(p).rgb*1.15;","  C+=waves(p).rgb*1.7;")
r("vec3(.02,.09,.13)+pool(p)*1.3+.35*R","vec3(.02,.12,.18)+pool(p)*2.2+.35*R")
r("C=mix(C,C*.5+vec3(.03,.38,.44)*.55+R*.4,ed);","C=mix(C,C*.5+vec3(.02,.42,.50)*.80+R*.4,ed);")
# the glass: clear, with a light of its own inside
r("vec3 ab=-log(max(col,vec3(.004)))*2.3;","vec3 ab=-log(max(col,vec3(.004)))*1.7;")
i=s.index("  vec3 body=col*(1.-exp(-s*3.6))"); j=s.index("  C=back*tr*.95*mix(.25,1.,edge)")
s=s[:i]+"""  const vec3 KL=vec3(-.614,-.446,.653); float dn=core(p,q,vec3(0.,0.,.56),along); vec3 deep=mix(col,col*col*1.15,.45);     // saturated in the depth
  vec3 body=deep*(1.-exp(-s*4.2))*(.20+.55*exp(-max(0.,p.z)*5.5)+gl*(2.5*exp(-dc*dc*22.)+1.15*exp(-dc*dc*5.)+.8*exp(-dn*dn*60.))); 
  float ex=max(0.,dot(-n,KL)); body+=mix(col,vec3(1.),.10)*pow(ex,3.5)*(1.1+.8*gl)*(1.-exp(-s*6.));            // the lamp comes through and lights the far shoulder from inside
  if(kind==1) body=vec3(.075,.008,.150)*(1.-exp(-s*2.6))*(.7+1.6*pow(ex,3.));
"""+s[j:]
r("C+=sg*k*(9.*exp(-dh*dh*4200.)+1.0*exp(-dh*dh*210.)+.42*exp(-dh*dh*26.)); }",
  "float pw=t*2./(lens*Hpx); float hl=k*(1.55*exp(-dh*dh*170.)+.62*exp(-dh*dh*22.)); hl=1.9*(1.-exp(-hl/1.9)); C=C*(1.-.80*sat(hl))+vec3(1.,.27,.018)*hl+vec3(1.,.55,.22)*k*7.*exp(-dh*dh/(pw*pw*5.+.00002)); }")
r("C+=col*dark*rl*gl*.95; }","C+=col*dark*rl*gl*1.3; }")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("aA=A, aB=B, aC=C, **s.rings","aA=A, aB=B, aC=C, nsub=float(sub), **s.rings")
i=s.index("    ey = Track((0, (-.60, 2.24, .56))"); j=s.index("    hits = [(a + f, j, .9")
s=s[:i]+"""    # out from her light, round the inside of the ring, through the gap between two pawns, and on past their glass to the front
    ey = Track((0, (-.60, 2.24, .56)), (.45, (-1.00, 1.45, .60)), (.95, (-1.42, .10, .58)), (1.35, (-1.72, -.85, .56)), (1.70, (-2.08, -1.62, .60)), (2.05, (-2.15, -2.70, .80)), (2.5, (-1.62, -3.95, 1.06)), (3.1, (-1.18, -4.62, 1.10)), (dur, (-.62, -4.66, .92)))
    at = Track((0, (.02, 2.60, .46)), (.45, (0, 2.55, .48)), (.95, (-.30, 2.45, .42)), (1.35, (-.45, 1.95, .40)), (1.70, (-.35, 1.40, .38)), (2.05, (-.20, .90, .34)), (2.5, (.02, -.35, .34)), (3.1, (.13, -1.45, .46)), (dur, (-.10, -2.05, .60)))
    roll = Track((0, -9.), (.6, -2.), (1.35, 5.), (1.9, 3.), (2.6, -2.), (dur, -1.)); fov = Track((0, 40.), (.95, 46.), (1.7, 50.), (2.4, 48.), (3.1, 41.), (dur, 36.))
"""+s[j:]
r("yaw[5] = math.radians(-48 + 212 * u)","yaw[5] = math.radians(48 - 212 * u)")
i=s.index("on = (1 + .25 * math.exp(-t * 5)"); j=s.index("gl[0] = .03 + on")
s=s[:i]+"""on = (1 + .25 * math.exp(-t * 5) + .6 * ss(.52, .58, t) * math.exp(-max(0, t - .58) * 4)) * (.94 + .06 * math.sin(t * 7))
        # behind the dark one her light gutters, sinks to a third, and beats once more on the cut
        if t > 3.42: h = lambda x: math.modf(abs(math.sin(math.floor(x) * 127.1) * 43758.5))[0]; g_ = ss(3.42, 3.95, t); on *= mixf(1, .33, g_) * (1 - .62 * (h(t * 17) > .52) * (1 - ss(3.80, 3.95, t))) ; on += 1.15 * ss(dur - .17, dur - .05, t)
        """+s[j:]
open(p,"w").write(s)
