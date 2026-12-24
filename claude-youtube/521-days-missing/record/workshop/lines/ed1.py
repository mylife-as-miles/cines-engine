import re
p="gfx3/shaders/lines.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:60],s.count(a)); s=s.replace(a,b)
# darker, richer sky that dims with the lines
r("vec3 horizon(float az){ float k=.5+.5*sin(az-.35); return mix(vec3(.30,.055,.30),vec3(.020,.17,.27),smoothstep(.18,.82,k)); }",
  "vec3 horizon(float az){ float k=.5+.5*sin(az+.15); return mix(vec3(.215,.022,.20),vec3(.008,.135,.20),smoothstep(.22,.74,k))*dawn; }")
r("mix(h,vec3(.060,.030,.185),smoothstep(.0,.26,z)); c=mix(c,vec3(.012,.016,.075),smoothstep(.18,.75,z));","mix(h,vec3(.034,.016,.125),smoothstep(.0,.24,z)); c=mix(c,vec3(.006,.010,.052),smoothstep(.16,.7,z));")
r("mix(h*1.05,vec3(.10,.05,.34),smoothstep(.05,.42,z))*(.45+1.1*g)","mix(h*.95,vec3(.045,.028,.21),smoothstep(.05,.42,z))*(.35+1.1*g)")
# water
i=s.index("  vec2 w=p*vec2(.055,.075);"); j=s.index("  for(int i=0;i<nrip;i++)")
s=s[:i]+"""  float ld=max(0.,log2(t*.55)); vec2 w=p*vec2(.030,.052), T=vec2(time*.006,time*.010); float e=.006;
  #define WV(q) (textureLod(noiseT,(q)+T,ld).r+.34*textureLod(noiseT,(q)*2.7-T*1.9,ld+1.4).r+.11*textureLod(noiseT,(q)*7.3+T*3.1,ld+2.4).r)
  float h0=WV(w); vec2 g=vec2(WV(w+vec2(e,0.))-h0,WV(w+vec2(0.,e))-h0)/e*.0125*(.35+.65*lod);
"""+s[j:]
r("vec3 R=texture(refl,u).rgb*.6+.2*texture(refl,clamp(u+vec2(0.,-.006),0.,1.)).rgb+.2*texture(refl,clamp(u+vec2(0.,-.014),0.,1.)).rgb;",
  "vec3 R=vec3(0.); for(int i=0;i<6;i++){ float k=(float(i)-1.5)*.0075*min(1.,2.5/t+.35); R+=texture(refl,clamp(u-vec2(k*g.x*3.,k),.002,.998)).rgb; } R/=6.;")
r("vec3 deep=vec3(.004,.020,.042);","vec3 deep=vec3(.003,.016,.036);")
r("min(1.,F*1.5+.10)","min(1.,F*1.45+.12)")
# guards
r("tang=normalize(P(a1)-P(a0));","tang=P(a1)-P(a0); tang=dot(tang,tang)>1e-9?normalize(tang):vec3(0.,0.,1.);")
r("side=normalize(cross(tang,vw));","side=cross(tang,vw); side=dot(side,side)>1e-8?normalize(side):rt;")
r("o=vec4(C*al,al); }\n#endif\n\n#ifdef LAMPV","C=min(max(C,vec3(0.)),vec3(40.)); if(any(isnan(C))) discard; o=vec4(C*al,al); }\n#endif\n\n#ifdef LAMPV")
# packets of light: soft head, long tail
r("float hd=1.-x; float pk=exp(-hd*wl*2.6)+.6*exp(-hd*wl*.75);","float hd=(1.-x)*wl; float pk=exp(-hd*1.9)*smoothstep(0.,.16,hd)*1.5+.35*exp(-hd*.6);")
r("pk+=.7*exp(-(1.-x)*wl*4.);","hd=(1.-x)*wl; pk+=.8*exp(-hd*3.)*smoothstep(0.,.10,hd);")
# strand body
r("vec3 C=body*(1.+6.*near)+(e*(.25+2.2*F)+near*(.10+1.2*F))*shade;","float lt=sat(l.x*1.6); vec3 C=body*(1.+6.*near)+(e*(.16+2.6*F)*(1.-.72*lt)+near*(.12+1.3*F))*shade; { vec3 Hh=normalize(V+normalize(vec3(-.35,.25,.9))); C+=vec3(.22,.24,.62)*pow(max(0.,dot(N,Hh)),60.)*(1.-.8*lt)*shade*dawn; }")
r("C+=col*l.x*(.42+.95*nv*nv)*mix(.55,1.,shade); C+=mix(col,vec3(1.),.42)*l.y*(.35+2.3*pow(nv,3.))*mix(.6,1.,shade);","C+=col*l.x*(.22+1.35*nv*nv)*mix(.40,1.,shade)*1.25; C+=mix(col,vec3(1.),.16+.30*pow(nv,6.))*l.y*(.25+2.7*pow(nv,3.))*mix(.5,1.,shade);")
# glass
r("rootL+=bC[i]*exp(-d2*46.); scr+=bC[i]*exp(-d2*7.5);","rootL+=bC[i]*exp(-d2*46.); scr+=bC[i]*exp(-d2*34.);")
r("scr*bord*(.055+.05*fbm(p.xy*.35+.1))*1.0; C+=(env(R,.8)*1.0+lines(wp,R)*1.35)*(F*1.25+.055);","scr*bord*.16; C+=env(R,.5)*(F*1.3+.10)+lines(wp,R)*(F*1.2+.16);")
r("vec3 m=vec3(.34,.36,.62);","vec3 m=vec3(.20,.21,.40);")
r("(.12+","(.12+") if "(.12+" in s else None
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("return (a * 255).astype(np.uint8)","return a.astype(np.float16)"); r("g.tex(noise(), repeat=True)",'g.tex(noise(), "f2", repeat=True)')
r("PER = 15","PER = 13")
r("p=[.35, .4, .25]), .0085)","p=[.35, .4, .25]) * 1.5, .0125)")
i=s.index("        p1 = p0 + n * .34;"); j=s.index("        q = np.clip(u * d / 1.1, 0, 1);")
s=s[:i]+"""        one = idx == slice(None) or s.b[idx].max() == 24; x = u * d
        ax = p0[:, None] + (e - p0)[:, None] * u + n[:, None] * .17 * (1 - np.exp(-x / .16)) * np.exp(-x / 1.3)
"""+s[j:]
r("T[:, None] * w ** 1.5 * 5.2 + cur[:, None] * np.sin(U * 7 + s.seed[:m, None, None] * 9) * np.array([.55, .55, .4])","T[:, None] * w ** 1.5 * 2.2 + cur[:, None] * np.sin(U * 5 + s.seed[:m, None, None] * 9) * np.array([.7, .7, .5])")
r("                        X[pin, 0] = pr[pin]\n","                        X[pin, 0] = pr[pin]\n                    X[:, 1:-1] += .10 * (.5 * (X[:, 2:] + X[:, :-2]) - X[:, 1:-1]) * live[:, None, None]\n")
r("V = (X - P0) / dt; first","V = (X - P0) / dt; V[:, 1:-1] += .30 * (.5 * (V[:, 2:] + V[:, :-2]) - V[:, 1:-1]); first")
r("ins[:, :1] = False","ins[:, :1] = False; over = (np.abs(Q[..., 0]) < PH[0] + .03) & (np.abs(Q[..., 1]) < PH[1] + .03) & (Q[..., 2] > 0) & (Q[..., 2] < .6); X[:, :n] += over[..., None] * (np.sign(Q[..., :1]) * R[:, 0] * .010 - R[:, 2] * .004)")
r('cached("lines_fall", run)','cached("lines_fall2", run)')
r("gain=.30, gainL=1.)","gain=.20, gainL=1., dawn=mixf(.62, 1.15, float(alive[:24].mean())))")
open(p,"w").write(s)
