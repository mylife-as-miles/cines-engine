in vec2 uv; layout(location=0) out vec4 o; uniform mat4 cam, inv; uniform vec3 eye, ph; uniform mat3 rot; uniform vec4 lit; uniform sampler2D bedN, bedF, noise; uniform float spanN, spanF, seed, tl, dead, thin, deep, cased; uniform vec2 midN, land;
const vec3 B=vec3(.0374,.0758,.0039);                                  // half sizes of a plain slab phone
vec4 bed(vec2 p){ vec2 q=(p-midN)/spanN+.5; float e=min(min(q.x,1.-q.x),min(q.y,1.-q.y)); vec4 f=textureLod(bedF,p/spanF+.5,0.); return e<0.?f:mix(f,textureLod(bedN,q,0.),smoothstep(0.,.06,e)); }
float bz(vec2 p){ return bed(p).a; }
float box(vec3 p){ vec3 q=abs(p)-vec3(B.xy-.0098,B.z-.0022); vec2 a=vec2(length(max(q.xy,0.))-.0098+min(max(q.x,q.y),0.),abs(p.z)-B.z+.0022); return length(max(a,0.))+min(max(a.x,a.y),0.)-.0022; }
float glowAt(vec3 p,vec3 n){ vec3 v=ph+rot[2]*.02-p; float d2=dot(v,v)+.0012; v/=sqrt(d2); return lit.a*.0085/d2*sat(dot(n,v)*.75+.25)*(.22+.78*sat(dot(rot[2],-v)*.7+.3)); }
void main(){
  vec4 a=inv*vec4(uv*2.-1.,-1.,1.), b=inv*vec4(uv*2.-1.,1.,1.); vec3 rd=normalize(b.xyz/b.w-a.xyz/a.w), ro=eye; float jit=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+seed*.61803);
  float tmax=7., t=tmax; vec3 C; int hit=0; vec3 F=fog(rd);
  if(rd.z>0.){ float s=(H-ro.z)/rd.z; if(s<tmax){ t=s; hit=1; } }
  // the bed: march down the stones' height field
  { float t0=rd.z<0.?max(0.,(ro.z-.36)/-rd.z):(ro.z<.36?0.:9e9), s=t0, pd=0., ps=t0; if(t0<t) for(int i=0;i<70;i++){ vec3 p=ro+rd*s; float d=p.z-bz(p.xy); if(d<.0004+.0006*s){ if(i>0&&d<0.) s=mix(ps,s,pd/(pd-d)); if(s<t){ t=s; hit=2; } break; } pd=d; ps=s; s+=max(d*.62,.0015+.0025*s); if(s>t||p.z>.40) break; } }
  // the phone
  vec3 oc=ro-ph; float bb=dot(oc,rd), cc=dot(oc,oc)-.0092, dd=bb*bb-cc; mat3 R=transpose(rot);
  if(dd>0.){ float s=max(0.,-bb-sqrt(dd)), e=-bb+sqrt(dd); vec3 lo=R*(ro-ph), ld=R*rd; for(int i=0;i<48;i++){ float d=box(lo+ld*s); if(d<.00012){ if(s<t){ t=s; hit=3; } break; } s+=d; if(s>e) break; } }
  vec3 p=ro+rd*t;
  if(hit==0){ C=F*1.0; }
  if(hit==1){ vec2 g; vec3 c; waves(p.xy,t<2.5?17:t<4.5?13:10,g,c); vec3 n=normalize(vec3(g*1.2,-1.)); float ci=-dot(rd,n), k=1.-1.777*(1.-ci*ci);
    vec3 r=reflect(rd,n), un=fog(normalize(r))*1.15; float dn=(ro.z)/max(.05,-r.z); un=mix(un,vec3(.05,.17,.14)*(.6+.9*caustic(p+r*min(1.2/max(.1,-r.z),3.),6,false)),.35*exp(-dn*.4));
    if(k>0.){ vec3 q=1.333*rd+(1.333*ci-sqrt(k))*n; float fr=pow(1.-sqrt(k),5.); C=mix(un,mix(sky(normalize(q)),un,.03+.97*fr),smoothstep(0.,.10,k)); } else C=un;
    C+=vec3(1.2,.9,.45)*.05*max(0.,1.2-abs(c.x+c.y)*.12); }
  if(hit==2){ vec4 m=bed(p.xy); float e=.0011+.0008*t; vec3 n=normalize(vec3(bz(p.xy-vec2(e,0))-bz(p.xy+vec2(e,0)),bz(p.xy-vec2(0,e))-bz(p.xy+vec2(0,e)),2.*e));
    float sh=1.; for(int i=1;i<9;i++){ float s=.004*float(i*i)*.35+.003; vec3 q=p+L*s; sh=min(sh,sat(1.+(q.z-bz(q.xy))/s*7.)); }
    { vec3 q=R*(p+n*.002-ph), d=R*L; float s=.004, k=1.; for(int i=0;i<14;i++){ float x=box(q+d*s); k=min(k,18.*x/s); s+=clamp(x,.006,.09); if(s>.7||k<.01) break; } sh*=sat(k); }
    float occ=1.-.55*exp(-max(0.,length(p-ph)-.02)*24.);
    vec3 A=m.rgb*1.25; float ca=pow(caustic(p,7,true),1.25)*1.05, nl=sat(dot(n,L)); vec3 sun=vec3(4.7,2.95,1.22)*exp(-EXT*(H-p.z)/L.z*.42);
    if(deep>0.) sun*=1.-deep*(.16+.30*exp(-dot(p.xy-ph.xy,p.xy-ph.xy)/.045));          // the day goes from round the phone as it lies dark
    C=A*(sun*ca*nl*sh+vec3(.075,.215,.26)*(.45+.55*n.z)*occ+vec3(.10,.09,.05)*sat(-dot(n,rd))*.5)+A*vec3(1.,.30,.03)*glowAt(p,n)*11.;
    vec3 hv=normalize(L-rd); C+=sun*ca*sh*pow(sat(dot(n,hv)),60.)*.16; }
  if(hit==3){ vec3 q=R*(p-ph), e=vec3(.0003,0,0), n=normalize(vec3(box(q+e.xyy)-box(q-e.xyy),box(q+e.yxy)-box(q-e.yxy),box(q+e.yyx)-box(q-e.yyx))); vec3 N=rot*n; bool front=q.z>B.z-.0012; vec2 s=abs(q.xy)-(B.xy-.0034);
    float ed=length(max(s+.006,0.))-.006; float scr=front?smoothstep(.0005,-.0005,ed):0.; vec3 r=reflect(rd,N); vec3 env; if(r.z>0.){ vec2 g; vec3 c; vec3 sp=p+r*((H-p.z)/max(r.z,.05)); waves(sp.xy,8,g,c); vec3 m=normalize(vec3(g,-1.)); float ci=-dot(r,m), k=1.-1.777*(1.-ci*ci); env=k>0.?sky(normalize(1.333*r+(1.333*ci-sqrt(k))*m)):fog(r)*1.3; env*=exp(-EXT*(H-p.z)*.5); } else env=vec3(.10,.16,.12);
    float fr=.045+.95*pow(1.-sat(-dot(rd,N)),5.), ca=caustic(p,8,true), nl=sat(dot(N,L)); vec3 sun=vec3(3.3,2.35,1.20)*exp(-EXT*(H-p.z)*.4); bool side=abs(n.z)<.8;
    // her phone's soft case, the coral red one from the quilt and the car seat: the sides, the back and a lip round the glass; wet and dull
    float cs=cased*(front?smoothstep(-.00025,.00025,length(max(abs(q.xy)-B.xy+.0098,0.))-.0078):1.);
    vec3 body=mix(side?vec3(.34,.40,.48):vec3(.030,.040,.055),vec3(.62,.105,.085),cs); C=body*(sun*ca*nl+vec3(.12,.32,.36)*(.6+.4*N.z))+env*mix(side?.45:fr,.05+.4*fr,cs)+sun*ca*pow(sat(dot(N,normalize(L-rd))),90.)*.7*(1.-.8*cs);
    if(dead>0.){                                                          // its light is out: a closed piece of black glass. No stones and no ripples show on it, only
      // the brighter water above lies on its far corner, wide and weak, and a thin line of that light runs round the rim
      float w=dot(r,L)+.050*(vn3(vec3(r.xy*vec2(11.,6.),T*.8))-.5), up=smoothstep(.825,.905,w); vec3 day=vec3(.50,.62,.52)*exp(-EXT*(H-p.z)*.35);
      float round=smoothstep(.9992,.95,abs(n.z)); vec3 G=vec3(.0008,.0013,.0016)+day*fr*(.03+2.3*up*up*(1.-.55*deep))+day*round*(.16+.42*sat(dot(N,L)))*(1.-.25*deep);
      vec3 M=body*(sun*mix(ca,.5,.35)*nl*(1.-.3*deep)+vec3(.12,.30,.33)*(.42+.3*N.z))+day*.035*(1.-.6*cs); C=mix(C,mix(side?M:G,M,cs),dead); }
    float gl=.62+.38*smoothstep(.09,-.05,length(q.xy-vec2(0,.015))); C=mix(C,C*(1.-.7*lit.a)+vec3(1.,.19,.008)*lit.a*1.75*gl,scr); }
  // the water between: absorption, the sun's shafts, the phone's own light, the silt it lifts
  vec3 tr=vec3(1.), S=vec3(0.); const int N=20; float far=min(t,4.6), ds=far/float(N); vec3 e=EXT*.58;
  float ph0=.34+1.5*pow(sat(dot(rd,L)),5.); float age=max(0.,T-tl);
  for(int i=0;i<N;i++){ float s=(float(i)+jit)*ds; vec3 q=ro+rd*s; float ca=caustic(q,6,false); vec3 v=q-ph; float r2=dot(v,v)+.0022;
    vec3 j=F*(.34+.10*ca)*e*2.0+vec3(1.30,.95,.38)*exp(-EXT*(H-q.z)*.55)*max(0.,ca-.42)*ph0*.30+vec3(1.,.30,.03)*lit.a*.0042/r2*(.3+.7*sat(dot(rot[2],v)/sqrt(r2)));
    float den=0.; if(age>0.&&age<4.){ vec3 w=q-vec3(land,.05); float rr=.05+.20*(1.-exp(-age*2.6)); float l=length(w*vec3(1.,1.,1.5)); if(l<rr*1.6){ float nn=vn3(w*26.+vec3(0,0,-age*1.6))*.6+vn3(w*61.+3.)*.4; den=5.5*smoothstep(rr*1.5,rr*.4,l+(nn-.5)*rr*1.3)*exp(-age*.8)*smoothstep(0.,.12,age)*(1.-thin*(hit==3?1.:.72)); } }
    j+=den*vec3(.50,.34,.14)*(.22+.55*ca)*exp(-EXT*(H-q.z)*.4); vec3 x=e+den; S+=tr*j*ds; tr*=exp(-x*ds); }
  tr*=exp(-e*max(0.,t-far)); C=C*tr+S+F*.42*(1.-tr);
  if(!(dot(C,vec3(1.))<1e4)) C=F;
  o=vec4(C,1.); vec4 c=cam*vec4(ro+rd*min(t,6.),1.); gl_FragDepth=sat(c.z/c.w*.5+.5); }
