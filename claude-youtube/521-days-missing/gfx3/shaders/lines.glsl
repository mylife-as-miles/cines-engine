#version 450
// The lines between people: one phone held in the air by its lines. A night lake, z up, metres of no particular size.
// SKY / BAKE / WATER / STRANDV STRANDF / LAMPV LAMPF / HAZEV HAZEF / PHONEV PHONEF
uniform mat4 cam; uniform vec3 eye, fwd, rt, upv; uniform float lens, aspect, time, mir, Hpx, focus, apert, dawn; uniform vec2 jit;
uniform sampler2D noiseT, envT;
#define PI 3.14159265
float sat(float v){return clamp(v,0.,1.);}
float nz(vec2 p){return texture(noiseT,p).r;}
float fbm(vec2 p){return .50*nz(p)+.27*nz(p*2.03+.31)+.15*nz(p*4.1+.17)+.08*nz(p*8.7+.53);}
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 horizon(float az){ float k=.5+.5*sin(az+.15); return mix(vec3(.215,.022,.20),vec3(.008,.135,.20),smoothstep(.22,.74,k))*dawn; }
vec3 sky(vec3 d,float full){
  float az=atan(d.x,d.y), z=max(d.z,0.); vec3 h=horizon(az);
  vec3 c=mix(h,vec3(.034,.016,.125),smoothstep(.0,.24,z)); c=mix(c,vec3(.006,.010,.052),smoothstep(.16,.7,z));
  vec2 q=vec2(az*.42,1./(z+.16)*.13); float f=fbm(q*vec2(.55,1.)+vec2(time*.0016,0.)), g=fbm(q*vec2(1.1,2.3)+.4);
  float band=smoothstep(.46,.78,f)*smoothstep(.0,.10,z)*smoothstep(1.,.25,z);
  c+=band*mix(h*.95,vec3(.045,.028,.21),smoothstep(.05,.42,z))*(.35+1.1*g);
  c*=1.-.45*smoothstep(.55,.30,f)*smoothstep(.02,.2,z);
  if(full>.5){ vec2 s=vec2(az*90.,asin(clamp(d.z,-1.,1.))*90.), i=floor(s), r=fract(s)-.5; float n=hash(i); if(n>.90){ vec2 o=(vec2(hash(i+7.1),hash(i+3.7))-.5)*.7; float m=pow(fract(n*91.7),5.);
      c+=mix(vec3(.55,.75,1.4),vec3(1.3,.8,1.2),hash(i+1.3))*(.10+1.9*m)*exp(-dot(r-o,r-o)*(900.-500.*m))*smoothstep(.05,.3,z); } }
  // three ridges of far hills, the nearer the darker, mist between them
  if(d.z<.10) for(int k=0;k<3;k++){ float fk=float(k); float rh=(.066-.019*fk)*(.35+1.3*fbm(vec2(az*(.21+.13*fk)+fk*.37,.13+fk*.21)))+(.004)*(nz(vec2(az*3.1+fk,.7))-.5);
    float m=smoothstep(rh+.0016,rh-.0016,d.z); vec3 rc=mix(h*.62,vec3(.010,.012,.050),.42+.26*fk); rc=mix(rc,h*.95,smoothstep(rh,-.004,d.z)*(.75-.17*fk)); c=mix(c,rc,m); }
  return c; }
vec3 env(vec3 d,float lod){ d=normalize(d); return textureLod(envT,vec2(atan(d.x,d.y)/(2.*PI)+.5,acos(clamp(d.z,-1.,1.))/PI),lod).rgb; }
// 32 bundle lines as light sources: root, end, colour*alive
#define NB 25
uniform vec4 bA[NB]; uniform vec4 bB[NB]; uniform vec3 bC[NB];
vec3 mist(vec3 c,float dist,vec3 d){ float f=1.-exp(-pow(max(0.,dist-3.)*.030,1.25)); return mix(c,horizon(atan(d.x,d.y))*.85,f); }

#ifdef SKY
in vec2 uv; out vec4 o;
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(mir>.5) d.z=-d.z; if(d.z<-.004){ o=vec4(0.,0.,0.,1.); return; } o=vec4(sky(vec3(d.xy,abs(d.z)),1.),1.); }   // below the horizon the water covers it
#endif
#ifdef BAKE
in vec2 uv; out vec4 o;
void main(){ float a=(uv.x-.5)*2.*PI, b=uv.y*PI; vec3 d=vec3(sin(a)*sin(b),cos(a)*sin(b),cos(b)); vec3 c=sky(vec3(d.xy,abs(d.z)),0.); if(d.z<0.) c*=mix(.75,.22,smoothstep(0.,-.5,d.z)); o=vec4(c,1.); }
#endif
#ifdef WATER
in vec2 uv; out vec4 o; uniform sampler2D refl; uniform vec4 rip[24]; uniform int nrip; uniform vec3 glowC; uniform vec3 glowP; uniform float herW;
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(d.z>-.0004) discard;
  float t=eye.z/-d.z; vec2 p=eye.xy+d.xy*t; float lod=sat(1.-t/60.);
  float ld=max(0.,log2(t*.55)); vec2 w=p*vec2(.030,.052), T=vec2(time*.006,time*.010); float e=.006;
  #define WV(q) (textureLod(noiseT,(q)+T,ld).r+.34*textureLod(noiseT,(q)*2.7-T*1.9,ld+1.4).r+.11*textureLod(noiseT,(q)*7.3+T*3.1,ld+2.4).r)
  float h0=WV(w); vec2 g=vec2(WV(w+vec2(e,0.))-h0,WV(w+vec2(0.,e))-h0)/e*.0125*(.35+.65*lod);
  for(int i=0;i<nrip;i++){ vec2 r=p-rip[i].xy; float a=time-rip[i].z, D=length(r)+1e-3; if(a>0.&&D<a*2.6+.5){ float x=D-a*1.7; g+=r/D*sin(x*24.)*exp(-x*x*9.)*rip[i].w*.20*exp(-a*1.5); } }
  vec3 N=normalize(vec3(-g,1.)); float c=max(0.,dot(-d,N)); float F=.035+.965*pow(1.-c,5.);
  vec2 off=vec2(g.x*.55,abs(g.y)*-1.2+g.y*.8)*min(1.6,3./t+.35); vec2 u=clamp(vec2(uv.x,uv.y)+off*vec2(.16,.20),.002,.998);
  vec3 R=vec3(0.); for(int i=0;i<6;i++){ float k=(float(i)-1.5)*.0075*min(1.,2.5/t+.35); R+=texture(refl,clamp(u-vec2(k*g.x*3.,k),.002,.998)).rgb; } R/=6.;
  vec3 deep=vec3(.003,.016,.036); vec3 L=vec3(glowP.xy-p,glowP.z); float l2=dot(L,L); deep+=glowC*vec3(.085,.10,.14)*L.z/(l2*sqrt(l2)+2.);
  vec3 hc=bC[24]; if(hc.r>.002&&herW>.001){ vec3 V=-d, w3=vec3(p,0.); vec2 vh=normalize(d.xy), vn=vec2(-vh.y,vh.x); float s=0.; vec2 sl=g*vec2(.85,1.15); for(int i=0;i<12;i++){ float k=float(i)/11.; vec3 l=mix(bA[24].xyz,bB[24].xyz,pow(k,1.6)*.96+.04)-w3; float l2=dot(l,l); l/=sqrt(l2); vec3 H=normalize(l+V); vec2 q=H.xy/H.z+sl; float a=dot(q,vh), b=dot(q,vn);
      s+=(exp(-a*a*60.-b*b*1300.)*1.0+exp(-a*a*11.-b*b*700.)*.50)*(i==11?4.5:1.)*(.45+1./(1.+.05*l2)); }
    R+=hc*s*herW; }
  vec3 C=mix(deep,R,min(1.,F*1.45+.20)); o=vec4(mist(C,t*.8,d),1.); }
#endif

#if defined(STRANDV)||defined(HAZEV)
layout(std430,binding=0) readonly buffer Nd{vec4 nd[];};       // xyz, speed
layout(std430,binding=1) readonly buffer St{vec4 st[];};       // 3 per strand: colour, radius | seed, way, death, length | shade, kind, bundle, front speed
layout(std430,binding=2) readonly buffer Or{uint ord[];};
layout(std430,binding=3) readonly buffer Ar{float arc[];};
uniform int NN; uniform float pxs, dtsub;
out vec2 ax; out float vk, arcs, dist; flat out vec4 sA, sB, sC; out vec3 side, wpos, tang;
vec3 P(uint i){ vec3 p=nd[i].xyz; if(mir>.5) p.z=-p.z; return p; }
vec3 V3(vec3 p){ p-=eye; return vec3(dot(p,rt),dot(p,upv),dot(p,fwd)); }
void main(){
  int c=gl_VertexID%6; uint s=ord[gl_VertexID/6]; uint k=s/uint(NN), i=s-k*uint(NN); int e=(c==1||c==2||c==4)?1:0; float sd=(c==0||c==1||c==3)?-1.:1.; if(c==4) sd=1.;
  uint base=k*uint(NN); uint a=base+i+uint(e); uint a0=base+(i+uint(e)>0u?i+uint(e)-1u:0u), a1=base+min(i+uint(e)+1u,uint(NN)-1u);
  sA=st[k*3u]; sB=st[k*3u+1u]; sC=st[k*3u+2u]; vec3 p=P(a), q=P(e==1?a-1u:a+1u); vec3 v=V3(p), vq=V3(q); arcs=arc[a];
  const float NR=.12; if(v.z<NR){ if(vq.z<NR){ gl_Position=vec4(2.,2.,2.,1.); return; } float f=(NR-v.z)/(vq.z-v.z); p=mix(p,q,f); v=V3(p); arcs=mix(arcs,arc[e==1?a-1u:a+1u],f); }
  vec3 A=V3(P(a0)), B=V3(P(a1)); A.z=max(A.z,NR); B.z=max(B.z,NR); vec2 sa=A.xy/A.z, sb=B.xy/B.z; vec2 dir=sb-sa; float dl=length(dir); dir=dl>1e-7?dir/dl:vec2(1.,0.); vec2 nr=vec2(-dir.y,dir.x);
  float px=lens*Hpx*.5/v.z; float hw=sA.w*pxs*px*mix(.62,1.,smoothstep(.02,.45,arcs)); float coc=apert*abs(1./focus-1./v.z)*Hpx; float mb=nd[a].w*dtsub*px*.32; float W=sqrt(hw*hw+coc*coc+mb*mb+.30)+.55;
#ifdef HAZEV
  W=hw;
#endif
  vk=hw/W; ax=vec2(sd,W); dist=v.z; vec4 g=cam*vec4(p,1.); g.xy+=nr*sd*W*2./Hpx*vec2(1./aspect,1.)*g.w; gl_Position=g;
  tang=P(a1)-P(a0); tang=dot(tang,tang)>1e-9?normalize(tang):vec3(0.,0.,1.); vec3 vw=normalize(eye-p); side=cross(tang,vw); side=dot(side,side)>1e-8?normalize(side):rt; side*=sign(dot(side,rt*nr.x+upv*nr.y)); wpos=p; }
#endif
#if defined(STRANDF)||defined(HAZEF)
in vec2 ax; in float vk, arcs, dist; flat in vec4 sA, sB, sC; in vec3 side, wpos, tang; out vec4 o; uniform float thrT, gain; uniform vec2 nf;
float h1(float x){return fract(sin(x*127.1)*43758.5453);}
float flick(float t){ if(t<thrT) return 1.; float x=t*15.; float i=floor(x), f=fract(x); float a=h1(i), b=h1(i+1.); float v=mix(a,b,smoothstep(.55,.95,f)); return .16+.95*smoothstep(.22,.55,v); }
// the light in a line at arc length s: a steady core, packets running both ways, and, when it is cut, the last light running out to the end
vec2 light(float s){ float L=sB.w, sg=sB.y, sp=8.+7.*fract(sB.x*7.13), wl=3.2+4.*fract(sB.x*3.77);
  float x=fract((s*sg-time*sp)/wl+sB.x*17.); float hd=(1.-x)*wl; float pk=exp(-hd*1.9)*smoothstep(0.,.16,hd)*1.5+.35*exp(-hd*.6); x=fract((-s*sg-time*sp*.7)/(wl*1.7)+sB.x*5.); hd=(1.-x)*wl; pk+=.8*exp(-hd*3.)*smoothstep(0.,.10,hd);
  float E=.34+.10*sin(s*2.1+sB.x*40.+time*3.); float td=sB.z;
  if(sC.y==1.){ float f=flick(time-s/34.); return vec2((.62+.8*pk*.7)*f,pk*f*.7); }
  if(time>td){ float fr=(time-td)*sC.w; float on=smoothstep(fr-.05,fr+.35,s); float tail=exp(-max(0.,fr-s)/.55)*step(s,fr); float sprk=exp(-pow((s-fr)/.32,2.)); return vec2(E*on+(1.6*tail+2.2*sprk)*step(fr,L+1.5),pk*on+.8*sprk*step(fr,L)); }
  return vec2(E,pk); }
void main(){ float a=abs(ax.x), W=ax.y;
#ifdef HAZEF
  vec2 hl=light(arcs); float g=exp(-a*a*4.5)-.0111; float len=arcs; o=vec4(sA.rgb*(hl.x*.8+hl.y*.55)*g*gain*sC.x*smoothstep(.12,.9,dist),0.); o.rgb*=exp(-dist*.035); return;
#endif
  float cov=min(1.,(1.-a)*W)*min(1.,vk*W/.62); if(sC.y>1.5) cov*=1.-smoothstep(.30,.85,time-sB.z); float blurp=pow(max(0.,1.-a*a),1.4)*1.45*vk; float sharp=smoothstep(.35,.85,max(vk,1.-smoothstep(1.3,2.2,W))); if(sC.y>1.5) blurp*=1.-smoothstep(.30,.85,time-sB.z); float al=mix(blurp,cov,sharp); if(sC.y<.5&&time>sB.z) al*=1.-smoothstep(.055,.018,abs(wpos.z))*smoothstep(.55,1.15,time-sB.z); if(al<.003) discard;
  float x=clamp(ax.x/max(vk,.35),-1.,1.); x*=mix(.62,1.,sharp*sat((W-2.)/5.)); float nv=sqrt(max(0.,1.-x*x)); vec3 V=normalize(eye-wpos); vec3 N=normalize(side*x+V*nv);
  vec2 l=light(arcs); vec3 col=sA.rgb; float F=.05+.95*pow(1.-nv,4.); vec3 R=reflect(-V,N); vec3 e=env(R,3.2);
  float shade=sC.x; vec3 body=mix(vec3(.006,.007,.020),col*.05,.5)*(.5+.5*N.z);
  vec3 near=vec3(0.); vec3 toP=bA[0].xyz-wpos; // neighbours' light on the shell
  { vec3 s0=vec3(0.); for(int i=0;i<NB;i+=1){ if(bC[i].r+bC[i].g+bC[i].b<.01) continue; vec3 m=mix(bA[i].xyz,bB[i].xyz,.10)-wpos; if(mir>.5) m.z=-(m.z+wpos.z)-wpos.z; float d2=dot(m,m)+.12; s0+=bC[i]*max(0.,.25+.75*dot(m,N)/sqrt(d2))/d2; } near=s0*.05; }
  float lt=sat(l.x*1.6); vec3 C=body*(1.+6.*near)+(e*(.16+2.6*F)*(1.-.72*lt)+near*(.12+1.3*F))*shade; { vec3 Hh=normalize(V+normalize(vec3(-.35,.25,.9))); C+=vec3(.30,.34,.85)*pow(max(0.,dot(N,Hh)),38.)*(1.-.8*lt)*shade*dawn; }
  C+=col*l.x*(.22+1.35*nv*nv)*mix(.40,1.,shade)*1.25; C+=mix(col,vec3(1.),.16+.30*pow(nv,6.))*l.y*(.25+2.7*pow(nv,3.))*mix(.5,1.,shade);
  C=mix(C,mist(C,dist,-V),1.); C=min(max(C,vec3(0.)),vec3(40.)); if(any(isnan(C))) discard; o=vec4(C*al,al);
  float zz=max(.02,dist-sA.w*nv*sharp+.12*(1.-sharp)); gl_FragDepth=clamp(.5+.5*((nf.y+nf.x)/(nf.y-nf.x)-2.*nf.y*nf.x/((nf.y-nf.x)*zz)),0.,1.); }
#endif

#ifdef LAMPV
in vec4 lp; in vec4 lc;              // position, size | colour*power, -
out vec2 q; out vec3 lcol; out float soft; uniform float gainL;
void main(){ int c=gl_VertexID%6; vec2 k=vec2((c==1||c==2||c==4)?1.:-1.,(c==2||c==4||c==5)?1.:-1.); vec3 p=lp.xyz; if(mir>.5) p.z=-p.z; vec3 v=p-eye; float z=dot(v,fwd);
  if(z<.2||lc.r+lc.g+lc.b<.0005){ gl_Position=vec4(2.,2.,2.,1.); return; } float px=lens*Hpx*.5/z, r=lp.w*px, coc=apert*abs(1./focus-1./z)*Hpx; float R=sqrt(r*r+coc*coc)+.8;
  soft=coc/R; q=k*2.4; lcol=lc.rgb*gainL*min(3.,(r*r+.35)/(R*R)*2.6+.02)*exp(-z*.012); vec4 g=cam*vec4(p,1.); g.xy+=k*2.4*R*2./Hpx*vec2(1./aspect,1.)*g.w; gl_Position=g; }
#endif
#ifdef LAMPF
in vec2 q; in vec3 lcol; in float soft; out vec4 o;
void main(){ float r=length(q); float disc=smoothstep(1.04,.90,r)*(.72+.45*r*r*r); float core=exp(-r*r*3.2)*1.5; float hal=.09*exp(-r*1.9)*smoothstep(2.4,1.,r); o=vec4(lcol*(mix(core,disc,soft)+hal),0.); }
#endif

#ifdef PHONEV
in vec3 g; out vec3 lp; uniform mat3 pR; uniform vec3 pC, pH;
void main(){ lp=g*(pH+.03); vec3 w=pC+pR*lp; if(mir>.5) w.z=-w.z; gl_Position=cam*vec4(w,1.); }
#endif
#ifdef PHONEF
in vec3 lp; out vec4 o; uniform mat3 pR; uniform vec3 pC, pH; uniform vec4 rB[NB]; uniform float herP;  // rB: root in phone space, -
const float RC=.115, RE=.017;
float map(vec3 p){ vec2 q=abs(p.xy)-pH.xy+RC; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-RC; vec2 w=vec2(d,abs(p.z)-pH.z)+RE; float b=min(max(w.x,w.y),0.)+length(max(w,0.))-RE;
  vec3 k=abs(p-vec3(pH.x,.26,0.))-vec3(.008,.11,.016); float bt=length(max(k,0.))-.006; k=abs(p-vec3(pH.x,.50,0.))-vec3(.008,.055,.016); return min(b,min(bt,length(max(k,0.))-.006)); }
vec3 lines(vec3 p,vec3 R){ vec3 s=vec3(0.); for(int i=0;i<NB;i++){ if(bC[i].r+bC[i].g+bC[i].b<.004) continue; vec3 A=bA[i].xyz-p, B=bB[i].xyz-bA[i].xyz; // closest approach of the mirrored ray to a line of light
    float bb=dot(B,B), b=dot(R,B), d=dot(R,A), e=dot(B,A), D=bb-b*b; float u=clamp((b*d-e)/max(D,1e-4),0.03,1.), t=max(0.,d+u*b); vec3 m=A+B*u-R*t; float w=.012+.040*t; float q=dot(m,m)/(w*w); if(t<.02||q>30.) continue;
    float str=.55+.45*sin(dot(m,cross(R,normalize(B)))/w*9.); s+=bC[i]*(exp(-q)*str*1.5+.10*exp(-q*.12))/(1.+t*.22); } return s; }
vec3 sheen(vec3 R){ float a=degrees(atan(R.x,R.y))+R.z*38.; float v=smoothstep(-.25,.1,R.z)*smoothstep(.95,.35,R.z);   // two soft lights standing behind the camera
  return v*dawn*(vec3(.26,.40,1.10)*smoothstep(5.2,4.0,abs(a-152.))*(.55+.45*smoothstep(-5.,5.,a-152.))*1.5+vec3(.75,.12,.70)*smoothstep(1.5,.9,abs(a-142.))*.55+vec3(.15,.55,.80)*smoothstep(3.,1.5,abs(a-100.))*.7); }
void main(){ vec3 E=eye; vec3 w=pC+pR*lp; vec3 o0=transpose(pR)*((mir>.5?vec3(E.xy,-E.z):E)-pC); vec3 d=normalize(lp-o0); vec3 p=lp; float t=0., h=1.; for(int i=0;i<40;i++){ h=map(p); if(h<.0004) break; p+=d*h; t+=h; if(t>3.) break; }
  if(h>.004) discard; vec2 e=vec2(.0012,0.); vec3 n=normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));
  vec3 wp=pC+pR*p, N=pR*n, V=-(pR*d); vec3 R=reflect(-V,N); float nv=max(0.,dot(N,V)), F=.045+.955*pow(1.-nv,5.);
  vec2 q=abs(p.xy)-pH.xy+RC; float ed=-(length(max(q,0.))+min(max(q.x,q.y),0.)-RC);        // distance in from the outline
  vec3 rootL=vec3(0.), scr=vec3(0.); for(int i=0;i<NB;i++){ if(bC[i].r+bC[i].g+bC[i].b<.004) continue; vec3 m=rB[i].xyz-p; float d2=dot(m,m); rootL+=bC[i]*exp(-d2*46.); scr+=bC[i]*exp(-d2*34.); }
  vec3 hl=normalize(bB[24].xyz-bA[24].xyz); vec2 hr=rB[24].xy-p.xy; float hd=length(hr); vec3 her=bC[24]*herP*(max(0.,.30+.70*dot(N,mir>.5?vec3(hl.xy,-hl.z):hl))*(.10+1.5*exp(-hd*2.6)));
  vec3 C; float front=step(pH.z-.0035,p.z)*step(.024,ed);
  if(front>.5){ // black glass over a dark panel that only ever holds colour, never a picture
    float bord=smoothstep(.040,.046,ed); C=vec3(.0025,.003,.008)+scr*bord*.16; C+=(env(R,.5)*1.2+sheen(R)*.8)*(F*1.3+.13)+lines(wp,R)*(F*1.2+.20); { vec2 c=p.xy-(rB[24].xy-vec2(.080,.105)); float r2=dot(c,c); C+=bC[24]*herP*(exp(-r2*5200.)*.85+exp(-r2*420.)*.11)*bord; } float hole=length(p.xy-vec2(0.,pH.y-.105)); C=mix(C,vec3(.001,.0012,.003)+env(R,2.)*F,smoothstep(.0225,.019,hole)); C+=vec3(.05,.06,.14)*smoothstep(.0035,.0,abs(hole-.0215))*.35; }
  else { float br=.75+.5*nz(vec2(p.x*3.+p.y*.02,p.y*7.)); vec3 m=vec3(.30,.33,.62); vec3 r=env(R,1.6)*2.1+lines(wp,R)*.9+sheen(R); C=m*(r*(.45+.55*F)*br+rootL*(.35+1.1*abs(p.z)/pH.z))+rootL*.05+her*1.15; C+=vec3(.0,.0,.004); float band=smoothstep(.0035,.0015,abs(abs(p.y)-(pH.y-.20)))*step(abs(p.z),pH.z-.012)*step(.0,abs(n.x)-.8); C*=1.-.6*band; }
  float dist=length(wp-(mir>.5?vec3(E.xy,-E.z):E)); vec3 ww=mir>.5?vec3(wp.xy,-wp.z):wp; vec4 c=cam*vec4(ww,1.); gl_FragDepth=c.z/c.w*.5+.5; o=vec4(mist(C,dist,-V),1.); }
#endif
