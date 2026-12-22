#version 450
// The other app: beyond a tear in the violet night lies a teal world of glass panes and empty bubbles. Same space, same camera as the ring.
// BG / CARDV CARDF (the far canyon) / SLABV SLABF (real glass, refracts what is behind it) / THRV THRF (her line) / SEAM (the tear) / COPY
uniform mat4 cam; uniform vec3 eye, fwd, rt, upv; uniform float lens, aspect, time, mir, Hpx, focus, apert; uniform vec2 jit, nf;
uniform sampler2D noiseT, backT; uniform float hit;
#define PI 3.14159265
float sat(float v){return clamp(v,0.,1.);}
float nz(vec2 p){return textureLod(noiseT,p,0.).r;}
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
// the eye's own travel inside one moment, a different part of it for every pixel: moments melt into real motion blur
uniform vec3 dE, dW; uniform float mom;
float ign(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+mom*.0713); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z)-.5; }
#define NT 26
uniform vec4 tP[NT];        // her line, coarse: position, how lit it is here
const vec3 SIG=vec3(1.,.27,.018);
// the air of this world: black-teal, light at the far end of the canyon, violet behind us where we came from
vec3 air(vec3 d){ float up=d.z, f=dot(d,normalize(vec3(.05,1.,.03))); vec3 c=mix(vec3(.0002,.0022,.0045),vec3(.0002,.0050,.0125),smoothstep(-.4,.7,up));
  float hk=time<hit?0.:exp(-(time-hit)*1.6)*smoothstep(0.,.12,time-hit); c+=vec3(.004,.34,.40)*(1.+2.2*hk)*pow(sat(f),60.)*.42+vec3(.001,.070,.115)*pow(sat(f),9.)*.40; float v=.58*textureLod(noiseT,vec2(d.x*.24+.1,d.z*.13-time*.002),4.).r+.42*textureLod(noiseT,vec2(d.x*.55+.6,d.z*.22+time*.003),4.).r; c*=.45+1.35*smoothstep(.32,.74,v);
  c+=vec3(.030,.006,.26)*pow(sat(d.x*.75-d.y*.05+up*.25),2.2)*.55; c+=vec3(.012,.004,.075)*smoothstep(.1,1.,-d.y); return c; }
vec3 lampsB(vec3 d,float s){ vec3 L=vec3(0.); if(d.z>.05){ vec2 q=d.xy/d.z; vec2 e=smoothstep(vec2(s+.02),vec2(-s-.02),abs(q-vec2(-.35,.10))-vec2(.62,.34)); L+=vec3(1.5,4.2,4.0)*e.x*e.y*(1.-.85*smoothstep(.05+s,.02,abs(q.x+.35))); }
  float a=atan(d.x,-d.y); L+=vec3(.08,1.7,2.4)*pow(sat(1.-abs(a+1.05)/.16),1.5)*smoothstep(-.35,-.15,d.z)*smoothstep(.75,.55,d.z); L+=vec3(.55,.05,1.9)*pow(sat(1.-abs(a-.95)/.13),2.)*smoothstep(-.5,.2,d.z)*smoothstep(.8,.3,d.z); L+=vec3(.05,.9,2.2)*smoothstep(.30+s,.15,abs(a-2.5))*smoothstep(-.2,.0,d.z)*smoothstep(.5,.3,d.z); return L; }
// her line as a lamp, seen along a ray
vec3 glint(vec3 o,vec3 d,float w0){ float s=0.; for(int i=0;i<NT-1;i++){ float on=tP[i].w; if(on<.01) continue; vec3 A=tP[i].xyz-o, B=tP[i+1].xyz-tP[i].xyz; float bb=dot(B,B), b=dot(d,B), dd=dot(d,A), e=dot(B,A), D=bb-b*b; float u=clamp((b*dd-e)/max(D,1e-4),0.,1.), t=max(0.,dd+u*b); vec3 m=A+B*u-d*t; float w=w0+.012*t, q=dot(m,m)/(w*w); if(t<.02||q>24.) continue; s+=on*(exp(-q)*1.4+.05*exp(-q*.30))/(1.+t*.35); } return SIG*min(s,2.2); }
float glow3(vec3 p){ float s=0.; for(int i=0;i<NT;i++){ vec3 m=tP[i].xyz-p; s+=tP[i].w*exp(-dot(m,m)*5.)/(dot(m,m)*22.+.35); } return s; }

#ifdef BG
in vec2 uv; out vec4 o;
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); o=vec4(air(d),apert/focus*Hpx*.9); }
#endif

#ifdef CARDV
layout(std430,binding=4) readonly buffer Cd{vec4 cd[];};      // 2 per card: centre, yaw | half width, half height, seed, hue
out vec2 lp; flat out vec4 K; out float dist; out vec3 wp;
void main(){ int i=gl_InstanceID, c=gl_VertexID%6; vec2 k=vec2((c==1||c==2||c==4)?1.:-1.,(c==2||c==4||c==5)?1.:-1.); vec4 A=cd[i*2]; K=cd[i*2+1]; lp=k*(K.xy+.45+.02*max(0.,dot(A.xyz-eye,fwd))); float s=sin(A.w), co=cos(A.w); vec3 p=A.xyz+vec3(co,s,0.)*lp.x+vec3(0.,0.,1.)*lp.y; p.z+=.12*sin(time*.7+K.z*30.);
  wp=p; dist=dot(p-eye,fwd); gl_Position=dist<.3?vec4(2.,2.,2.,1.):cam*vec4(p,1.); }
#endif
#ifdef CARDF
in vec2 lp; flat in vec4 K; in float dist; in vec3 wp; out vec4 o;      // K.z over 1: a bubble; under 1: a plate of glass. Both far out of focus: no line, no outline, nothing to read
float rr(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
void main(){ bool bub=K.z>1.; float sd=fract(K.z); vec3 hue=K.w<.42?vec3(.01,.78,.80):K.w<.66?vec3(.02,.36,1.):K.w<.86?vec3(.01,.86,.50):vec3(.30,.10,1.); vec3 c; float a;
  float wv=time<hit?0.:exp(-pow((wp.y-13.-(time-hit)*30.)/7.,2.))*exp(-(time-hit)*.9);
  if(bub){ float w=(.10+.006*dist)*(.7+.6*sd), d=rr(lp,K.xy,min(K.x,K.y)); float in_=smoothstep(w,-w,d), e=length(lp/K.xy); float ph=fract(time*.21+sd*7.); float on=.34+.9*exp(-ph*4.)*smoothstep(0.,.06,ph)+1.9*wv;
    c=hue*on*(in_*(.30+.55*exp(-e*e*1.6))+.34*exp(-d*d/(w*w*1.2)))+mix(hue,vec3(1.),.35)*on*.30*in_*exp(-dot(lp-K.xy*vec2(-.25,.42),lp-K.xy*vec2(-.25,.42))/(K.y*K.y*.16)); a=in_*.35; }
  else { float w=.20+.012*dist, d=rr(lp,K.xy,.42); float in_=smoothstep(w,-w,d); float sh=sat(.5+.5*(lp.y/K.y*.8+lp.x/K.x*.5)); float bd=exp(-pow((lp.x/K.x*.8-lp.y/K.y*.5-.7+1.4*sd)/.34,2.)); c=hue*in_*(.020+.070*sh*sh+.055*bd)*(1.+3.*wv)+hue*.05*exp(-d*d/(w*w*2.))*(1.+4.*wv); a=in_*.50; }
  float fog=exp(-max(0.,dist-6.)*.040*(1.-.45*wv)); float nr=smoothstep(.8,3.,dist); o=vec4(c*fog*nr*1.15,a*fog*nr); }
#endif

#ifdef SLABV
in vec3 g; uniform vec4 sC, sH, sE; out vec3 lp;          // centre, yaw | half size, corner radius | light: colour, power
void main(){ lp=g*(sH.xyz+.02+min(.12,length(dE)*1.2)); float s=sin(sC.w), c=cos(sC.w); vec3 w=vec3(c*lp.x-s*lp.y,s*lp.x+c*lp.y,lp.z)+sC.xyz; gl_Position=cam*vec4(w,1.); }
#endif
#ifdef SLABF
in vec3 lp; out vec4 o; uniform vec4 sC, sH, sE; uniform float kindB; uniform int nB; uniform vec4 bP[6], bL[6];
mat3 M;
float map(vec3 p){ vec2 q=abs(p.xz)-sH.xz+sH.w; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-sH.w; float re=min(sH.y*.92,kindB>.5?.5:.035); vec2 w=vec2(d,abs(p.y)-sH.y)+re; return min(max(w.x,w.y),0.)+length(max(w,0.))-re; }
vec3 nrm(vec3 p){ vec2 e=vec2(.0012,0.); return normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx))); }
vec2 scr(vec3 w){ vec3 v=w-eye; float z=max(.05,dot(v,fwd)); return vec2(dot(v,rt)/aspect,dot(v,upv))*lens/z*.5+.5; }
void main(){ float s=sin(sC.w), c=cos(sC.w); M=mat3(c,s,0.,-s,c,0.,0.,0.,1.); vec3 o0=(eye-sC.xyz)*M, d=normalize(lp-o0); { float j=ign(gl_FragCoord.xy); o0+=(dE*j)*M; d=normalize(d+(cross(dW,M*d)*j)*M); } vec3 iv=1./d, B=sH.xyz+.02, m0=(-B-o0)*iv, m1=(B-o0)*iv, mn=min(m0,m1); vec3 mx3=max(m0,m1); float t=max(0.,max(mn.x,max(mn.y,mn.z))); if(t>min(mx3.x,min(mx3.y,mx3.z))) discard; vec3 p=o0+d*t; float h=1., px=1.1/(lens*Hpx);
  for(int i=0;i<44;i++){ h=map(p); if(h<px*t*.4) break; p+=d*h; t+=h; if(any(greaterThan(abs(p),B+.05))) break; } if(h>px*t*1.3) discard;
  vec3 n=nrm(p); float nv=max(0.,-dot(n,d)), F=min(.7,.045+.955*pow(1.-nv,5.)); vec3 wp=M*p+sC.xyz, N=M*n, D=M*d, R=reflect(D,N);
  vec3 T=refract(d,n,1./1.48), q=p-n*.004; float l=0.; for(int i=0;i<22;i++){ float m=-map(q); if(m<.0008&&l>.004) break; m=max(m,.003); q+=T*m; l+=m; if(l>3.) break; }
  vec3 n2=-nrm(q), O=refract(T,n2,1.48); float tir=0.; if(dot(O,O)<.01){ O=reflect(T,n2); tir=1.; } vec3 wq=M*q+sC.xyz, wo=M*O; float far=kindB>.5?1.1:1.7; vec2 u0=gl_FragCoord.xy/vec2(Hpx*aspect,Hpx), u1=scr(wq+wo*far), du=u1-u0; float dl=length(du); du*=min(1.,.16/max(dl,1e-4));
  // glass splits what it bends: the three colours leave at slightly different angles; a little frost on the big panes
  vec3 bk=vec3(0.); for(int i=0;i<4;i++){ vec2 j=(vec2(float(i&1),float(i>>1))-.5)*(kindB>.5?.0012:.0030)*vec2(1./aspect,1.); bk.r+=textureLod(backT,clamp(u0+du*.955+j,.001,.999),0.).r; bk.g+=textureLod(backT,clamp(u0+du+j,.001,.999),0.).g; bk.b+=textureLod(backT,clamp(u0+du*1.045+j,.001,.999),0.).b; } bk*=.25;
  if(tir>.5) bk=mix(bk,air(wo)*2.+lampsB(wo,.1)*.25,.6);
  vec3 col=sE.rgb; float ed=-map(vec3(p.x,0.,p.z)); vec3 ab=(1.-col)*(kindB>.5?2.6:1.5); vec3 tr=exp(-ab*l*(kindB>.5?2.2:4.5))*(kindB>.5?vec3(1.):vec3(.55,.92,.96));
  float rimI=exp(-max(0.,ed)*(kindB>.5?16.:22.)); float g3=glow3(wp); vec3 C=bk*tr*mix(.35,1.,smoothstep(.0,.30,nv));
  if(kindB<.5){ C+=col*.006+col*(rimI*(.10+.25*sat(p.z/sH.z*.5+.5))+pow(rimI,4.)*(.5+1.6*pow(1.-nv,2.)))*sE.w; vec3 bl=vec3(0.); for(int i=0;i<nB;i++){ vec3 m=bP[i].xyz-wp; float m2=dot(m,m); bl+=bL[i].rgb*bL[i].a*exp(-m2*(bL[i].r>.9?9.:2.5))/(m2*16.+.55); } C+=min(bl,vec3(3.))*(.045+.35*rimI); }     // its bubbles shine on it
  else { float dc=length(vec3(p.x/sH.x,p.y/sH.y*.6,p.z/sH.z)*vec3(.8,1.,.75)); float cm=sE.w*(1.75*exp(-dc*dc*6.5)+.42*exp(-dc*dc*1.6)+.05+.34*sat(-p.z/sH.z*.8)); vec3 e=col*cm; float mx=max(e.r,max(e.g,e.b))+1e-4; float el=col.r>.9?1.12:mix(1.05,1.6,sat(col.g)); e*=el*(1.-exp(-mx/el))/mx; C=C*(1.-.60*sat(cm))*(col.r>.9?.45:1.)+e+col*rimI*(.10+.5*sE.w)*(.4+pow(1.-nv,1.5)); C+=mix(col,vec3(1.),.2)*pow(max(0.,dot(-n,normalize(vec3(-.45,-.5,.74)))),4.)*(.35+.9*sE.w); }
  C=mix(C,SIG*min(g3,3.)*.34,sat(g3*.16)*(.35+.65*rimI));
  vec3 rf=air(R)*vec3(.6,1.5,1.6)+lampsB(R,.02)*1.25+glint(wp+N*.01,R,kindB>.5?.030:.150)*(kindB>.5?1.3:.62); C=C*(1.-F)+rf*(F+.018); if(any(isnan(C))) C=vec3(0.); C=clamp(C,vec3(0.),vec3(30.));
  float z=dot(wp-eye,fwd); float nr=smoothstep(.16,.55,z); C=mix(textureLod(backT,u0,0.).rgb,C,nr); o=vec4(C,apert*(1./focus-1./z)*Hpx); }
#endif

#ifdef THRV
layout(std430,binding=5) readonly buffer Th{vec4 th[];};      // position, arc length
uniform int NP; out vec2 ax; out float sl, zz; uniform float rad;
void main(){ int k=gl_VertexID/6, v=gl_VertexID%6; int e=(v==1||v==2||v==4)?1:0; float sd=(v==0||v==1||v==3)?-1.:1.; int i=k+e; vec3 p=th[i].xyz, a=th[max(i-1,0)].xyz, b=th[min(i+1,NP-1)].xyz; sl=th[i].w; if(mir>.5){p.z=-p.z;a.z=-a.z;b.z=-b.z;} vec3 r=p-eye; float z=dot(r,fwd); zz=z; float z2=dot(th[k+1-e].xyz-eye,fwd); if(z<.10||z2<.10){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 ra=a-eye, rb=b-eye; float za=max(.08,dot(ra,fwd)), zb=max(.08,dot(rb,fwd)); vec2 dr=vec2(dot(rb,rt),dot(rb,upv))/zb-vec2(dot(ra,rt),dot(ra,upv))/za; dr=length(dr)>1e-7?normalize(dr):vec2(1.,0.);
  float px=lens*Hpx*.5/z; vec3 r9=r-dE-cross(dW,r); vec2 dv=(vec2(dot(r9,rt),dot(r9,upv))/max(.1,dot(r9,fwd))-vec2(dot(r,rt),dot(r,upv))/z)*lens*Hpx*.5; float st9=mir>.5?0.:abs(dot(dv,vec2(-dr.y,dr.x)))*.75; float coc=length(vec2(apert*abs(1./focus-1./z)*Hpx,st9)), hw=.11*px; float W=sqrt(hw*hw+coc*coc)+1.; ax=vec2(sd*W/px,coc/px); vec4 g=cam*vec4(p,1.); g.xy+=vec2(-dr.y,dr.x)*sd*W*2./Hpx*vec2(1./aspect,1.)*g.w; gl_Position=g; }
#endif
#ifdef THRF
in vec2 ax; in float sl, zz; out vec4 o; uniform float head, rad, tail, power; uniform vec3 fade; // head: how far the light has run
void main(){ if(sl>head+.02||sl<tail) discard; float x=abs(ax.x), b=ax.y; float r=rad; float w1=sqrt(r*r+b*b*.45), k=r/w1; float body=exp(-pow(x/w1,2.)*1.1)*k; float hal=exp(-x*x/(.0022+b*b))*.13*(.047/sqrt(.0022+b*b));
  float beh=head-sl; float p1=fract((sl-time*5.2)/1.7), p2=fract((-sl-time*3.9)/2.3+.4); float pk=exp(-(1.-p1)*7.)*smoothstep(0.,.32,1.-p1)*1.6+exp(-(1.-p2)*9.)*smoothstep(0.,.32,1.-p2)*1.2; float tip=exp(-beh*beh*70.)*smoothstep(-.02,.02,beh);
  float I=.72+pk*1.5+tip*3.2; float core=exp(-pow(x/w1,2.)*7.)*k; vec3 c=SIG*(body*min(I,2.6)+hal*(I*.8))+vec3(1.,.50,.16)*core*(pk*.9+tip*2.5+.04); c*=power*smoothstep(tail,tail+.5,sl); float ff=smoothstep(fade.x,fade.y,sl); ff=fade.z>0.?ff:1.-ff; float kk=clamp(k*1.25,.22,1.); o=vec4(c,smoothstep(.10*kk,.50*kk,c.r))*ff; }   // out of focus it is thinner light, but it still covers what is behind it
#endif

#ifdef SEAM
in vec2 uv; out vec4 o; uniform float sY, sW, sH1, sX, sZ, heat;
float wv(float z,float s){ return .52*sin(z*1.7+s)+.30*sin(z*3.9+s*2.3+.7*sin(z*1.3))+.16*sin(z*8.3+s*4.1); }
float mid(float z){ return sX+.18*(z-sZ)+.13*wv(z,.6)*min(1.,sH1); }
float sdS(vec2 q){ float v=(q.y-sZ)/max(sH1,1e-3); float pr=sW*pow(max(0.,1.-v*v),.72); float n1=wv(q.y,1.9)*.5, n2=wv(q.y,5.2)*.5; float c=mid(q.y); float k=min(pr,.55);
  float d=max(c-pr-k*.62*n1-q.x,q.x-c-pr-k*.62*n2); return abs(v)>1.?length(vec2(max(d,0.),(abs(v)-1.)*sH1)):d; }
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(d.y<.02) discard; float jj=mir>.5?0.:ign(gl_FragCoord.xy); vec3 eye=eye+dE*jj; d+=cross(dW,d)*jj; float t=(sY-eye.y)/d.y; if(t<=0.) discard; vec3 p=eye+d*t; if(mir<.5&&d.z<0.){ float td=-eye.z/d.z; if(td<t&&length(eye.xy+d.xy*td)<3.60) discard; }
  float th=.05+.50*smoothstep(0.,.6,sW); vec3 p2=eye+d*(sY+th-eye.y)/d.y; if(mir>.5){ p.z=-p.z; p2.z=-p2.z; } float d1=sdS(p.xz), d2=sdS(p2.xz); float w=t/(lens*Hpx*.5)*.8;
  vec3 hot=vec3(.35,2.6,2.5), tl=vec3(.01,.62,.70); vec4 C; float sm=mir>.5?0.:length(dE)*length(p2.xz-eye.xz)/max(.15,sY-eye.y)*.9; float hw=.018+sm, hk=sqrt(.018/hw);
  if(d1>0.){ float I=exp(-d1/(.010+w))*2.0+exp(-d1/.060)*.70+exp(-d1/.42)*.15; float ra=textureLod(noiseT,vec2(p.z*.09,atan(p.z-sZ,p.x-sX)*.5),2.).r; C=vec4((hot*exp(-d1/(.012+w))*1.6+tl*I*(.55+.9*ra))*heat,0.); }
  else if(d2>0.){ float k=sat(-d1/(-d1+d2+1e-4)); float mv=smoothstep(sm*1.5+.001,0.,d2); float st=textureLod(noiseT,vec2(p.z*.9,k*.10+.3),1.).r, s2=textureLod(noiseT,vec2(p.z*.12,k*.05+.7),1.).r; C=vec4(mix(hot*1.1,vec3(.004,.16,.26),sqrt(k))*(.10+1.5*st*st*s2+.9*exp(-k*14.))*heat+vec3(.20,.02,.55)*(1.-k)*.5+hot*mv*.75*hk*heat*exp(-d2/hw),1.); }
  else { float e=exp(d2/.16); float mm=p2.x-mid(p2.z); vec2 dir=vec2(mm/(abs(mm)-d2+1e-4),0.); vec3 b=mir>.5?vec3(.004,.24,.28):textureLod(backT,clamp(uv+dir*e*.030,.001,.999),0.).rgb; C=vec4(b*(1.+.5*e)+tl*e*.35*heat+hot*exp(d2/hw)*.8*hk*heat,1.); }
  float z=t*dot(d,fwd); gl_FragDepth=clamp(.5+.5*((nf.y+nf.x)/(nf.y-nf.x)-2.*nf.y*nf.x/((nf.y-nf.x)*z)),0.,1.); o=C; }
#endif
#ifdef COPY
in vec2 uv; out vec4 o; uniform sampler2D src; uniform float gainC;
void main(){ vec4 c=textureLod(src,uv,0.); o=vec4(c.rgb*gainC,c.a); }
#endif
