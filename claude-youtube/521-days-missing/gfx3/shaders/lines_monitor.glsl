#version 450
// The sheet of glass of lines_panes.glsl for the monitor in v2-06-01, seen straight on: it has a body of its own light, two long soft reflections
// wander across it, and its bubbles shine on it. SLABV SLABF (glass) / SOFT (the far lights, out of focus)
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
  if(kindB<.5){ float up=sat(p.z/sH.z*.5+.5); C+=col*(.010+.034*up*up)+col*(rimI*(.16+.30*up)+pow(rimI,3.)*(.60+1.6*pow(1.-nv,2.)))*sE.w;
    float u=p.x*.78+p.z*.62, a=mod(time*.40+1.15,4.6)-2.3, b=mod(time*.40+3.10,4.6)-2.3; float sh=exp(-pow((u-a)/.30,2.))*.62+exp(-pow((u-a-.47)/.075,2.))*.50+exp(-pow((u-b)/.24,2.))*.50; C+=mix(col,vec3(.45,.75,1.),.35)*sh*.105; vec3 bl=vec3(0.); for(int i=0;i<nB;i++){ vec3 m=bP[i].xyz-wp; float m2=dot(m,m); bl+=bL[i].rgb*bL[i].a*exp(-m2*(bL[i].r>.9?4.5:2.5))/(m2*16.+.55); } C+=min(bl,vec3(3.))*(.17+.40*rimI); }     // its bubbles shine on it
  else { float dc=length(vec3(p.x/sH.x,p.y/sH.y*.6,p.z/sH.z)*vec3(.8,1.,.75)); float cm=sE.w*(1.75*exp(-dc*dc*6.5)+.42*exp(-dc*dc*1.6)+.05+.34*sat(-p.z/sH.z*.8)); vec3 e=col*cm; float mx=max(e.r,max(e.g,e.b))+1e-4; float el=col.r>.9?1.12:mix(1.05,1.6,sat(col.g)); e*=el*(1.-exp(-mx/el))/mx; C=C*(1.-.60*sat(cm))*(col.r>.9?.45:1.)+e+col*rimI*(.10+.5*sE.w)*(.4+pow(1.-nv,1.5)); C+=mix(col,vec3(1.),.2)*pow(max(0.,dot(-n,normalize(vec3(-.45,-.5,.74)))),4.)*(.35+.9*sE.w); }
  C=mix(C,SIG*min(g3,3.)*.34,sat(g3*.16)*(.35+.65*rimI));
  vec3 rf=air(R)*vec3(.6,1.5,1.6)+lampsB(R,.02)*1.25+glint(wp+N*.01,R,kindB>.5?.030:.150)*(kindB>.5?1.3:.62); C=C*(1.-F)+rf*(F+.018); if(any(isnan(C))) C=vec3(0.); C=clamp(C,vec3(0.),vec3(30.));
  float z=dot(wp-eye,fwd); float nr=smoothstep(.16,.55,z); C=mix(textureLod(backT,u0,0.).rgb,C,nr); o=vec4(C,apert*(1./focus-1./z)*Hpx); }
#endif

#ifdef SOFT
in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec2 dirB; uniform float sig;
void main(){ vec3 c=vec3(0.); float w=0.; for(int i=-14;i<=14;i++){ float x=float(i)*sig/5., g=exp(-.5*x*x/(sig*sig)); c+=textureLod(src,uv+dirB*x,0.).rgb*g; w+=g; } o=vec4(c/w,0.); }
#endif
