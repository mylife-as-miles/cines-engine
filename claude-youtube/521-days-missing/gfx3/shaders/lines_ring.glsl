#version 450
// The ring: ten pawns of coloured glass on a disc of dark glass, in a violet and teal night. z up, a pawn is 1 high.
// SKY / BAKE / DISC / PAWNV PAWNF / ARCV ARCF / BLUR / JOIN
uniform mat4 cam; uniform vec3 eye, fwd, rt, upv; uniform float lens, aspect, time, mir, Hpx, focus, apert, cold; uniform vec2 jit, nf;
uniform sampler2D noiseT, envT;
#define PI 3.14159265
#define NP 10
uniform vec4 pA[NP];                      // foot position, yaw
uniform vec4 pC[NP];                      // glass colour, light inside
uniform vec3 dE, dW; uniform float mom;   // the eye's travel and turn inside one moment: every pixel takes a different part of it, so moments melt into real blur
float ign(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+mom*.0713); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z)-.5; }
uniform vec4 pK[NP];                      // kind (0 glass, 1 hers, 2 dark behind), dark amount, lean, -
uniform vec4 dP[6]; uniform vec3 dC[6];   // the lights now in the air: position, -, colour*power
float sat(float v){return clamp(v,0.,1.);}
float nz(vec2 p){return texture(noiseT,p).r;}
float fbm(vec2 p){return .50*nz(p)+.27*nz(p*2.03+.31)+.15*nz(p*4.1+.17)+.08*nz(p*8.7+.53);}
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 oct(vec3 d){ d/=abs(d.x)+abs(d.y)+abs(d.z); vec2 q=d.z>=0.?d.xy:(1.-abs(d.yx))*vec2(d.x<0.?-1.:1.,d.y<0.?-1.:1.); return q; }
vec3 dNext; uniform float nsub;               // where this pixel looks one moment later; moments in a frame
float stars(vec3 d,vec3 e,float n,float th){ vec3 a=abs(d); vec2 f, k; float s; if(a.x>a.y&&a.x>a.z){f=d.yz/a.x;k=e.yz/abs(e.x);s=1.;} else if(a.y>a.z){f=d.xz/a.y;k=e.xz/abs(e.y);s=2.;} else {f=d.xy/a.z;k=e.xy/abs(e.z);s=3.;} s+=d.x+d.y+d.z>0.?7.:0.;
  float P=lens*Hpx*.5/n; vec2 g=f*n+s*13.7, i=floor(g), r=fract(g)-.5; float h=hash(i+s); if(h<th) return 0.; vec2 o=(vec2(hash(i+3.1),hash(i+9.2))-.5)*.7, q=(r-o)*P; float m=pow(fract(h*917.3),5.); float run=length((k-f)*n)*P*nsub;
  return (.35+7.*m)*exp(-dot(q,q)/(.42+.35*m))*exp(-run*run*.10); }
float veil(vec2 p){ return .58*textureLod(noiseT,p,4.6).r+.27*textureLod(noiseT,p*2.1+.31,4.4).r+.15*textureLod(noiseT,p*4.3+.17,3.6).r; }
vec3 sky(vec3 d,float full){
  // silk, not smoke: a few broad soft veils of gas on black, one brighter river of it across the sky
  vec3 w=d; d.xy=mat2(.77,.64,-.64,.77)*d.xy; vec3 q=d*vec3(.13,.13,.16)+vec3(.13,.37,.71); float a=veil(q.xz+q.y*.8), b=veil(q.yx*1.2-q.z*.9+.3), f=veil(q.zx*1.9+.6+.10*vec2(a,b));
  vec3 ax=normalize(vec3(.52,-.16,.84)); float bd=dot(d,ax)-.10+.42*(a-.5); float band=exp(-bd*bd*13.), side=smoothstep(-.55,.75,dot(d,normalize(vec3(.92,.10,-.22)))+.7*(b-.5));
  vec3 vio=mix(vec3(.115,.010,.400),vec3(.075,.018,.42),cold), tea=mix(vec3(.000,.085,.140),vec3(.000,.120,.20),cold), ros=mix(vec3(.95,.020,.46),vec3(.22,.05,.95),cold);
  float cl=smoothstep(.40,.82,a); vec3 c=vec3(.0003,.0004,.0026)*(1.-.62*cold)+mix(vio,tea,side)*cl*sqrt(cl)*(.70+.42*cold); float rv=smoothstep(.40,.74,f); vec3 mid=mix(vec3(.085,.030,.80),vec3(.05,.06,.75),cold); float sd=smoothstep(.40,.95,side)*2.; vec3 rc=sd<1.?mix(ros,mid,sd):mix(mid,tea*2.1,sd-1.); c+=band*(rc*(.02+.85*rv*rv)+vio*.26*(1.-.85*side));
  c*=1.-.65*smoothstep(.50,.78,veil(q.yz*2.1+.17)); 
  return c*.85; }
vec3 env(vec3 d,float lod){ return textureLod(envT,vec2(atan(d.x,d.y)/(2.*PI)+.5,acos(clamp(d.z,-1.,1.))/PI),lod).rgb; }
// the lamps of this place: only seen in the glass. A pale gold window high on the left, a tall violet one, a thin teal one low behind
vec3 lamps(vec3 d,float s){ vec3 L=vec3(0.); vec3 k=normalize(vec3(-.62,-.45,.66)), kx=normalize(cross(k,vec3(0,0,1.))), ky=cross(kx,k); vec3 g=vec3(dot(d,kx),dot(d,ky),dot(d,k));
  if(g.z>0.){ vec2 q=g.xy/g.z; float bar=smoothstep(.012,.0,abs(q.x)-.0)*0.; vec2 e=smoothstep(vec2(s+.004),vec2(-s-.004),abs(q)-vec2(.30,.42)); L+=mix(vec3(6.0,4.6,3.1),vec3(.12,1.0,2.6),cold)*e.x*e.y*(1.-.9*smoothstep(.022+s*.4,.010,abs(q.x)))*(.6+.6*q.y); }
  float a=atan(d.x,d.y); L+=mix(vec3(2.6,.45,3.8),vec3(.55,.12,3.2),cold)*smoothstep(.17+s,.11-s*.3,abs(a-1.75))*smoothstep(-.12,.05,d.z)*smoothstep(.80,.6,d.z);
  L+=vec3(.10,2.5,2.6)*smoothstep(.055+s,.030-s*.2,abs(a+2.65))*smoothstep(-.3,-.1,d.z)*smoothstep(.6,.4,d.z); L+=vec3(.10,.55,.9)*smoothstep(.10+s,.05-s*.3,abs(a-.35))*smoothstep(-.1,.05,d.z)*smoothstep(.5,.35,d.z); return L; }
float cone(vec2 q){ // the body: a leg that sweeps in from the foot to the neck
  float h=clamp(q.y,.09,.63), u=(h-.09)/.54; float r=mix(.215,.082,1.-pow(1.-u,1.55)); return (q.x-r)*.93; }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float prof(vec2 q){ // r, z
  vec2 b=abs(q-vec2(0.,.072))-vec2(.292,.052)+.050; float foot=length(max(b,0.))+min(max(b.x,b.y),0.)-.050;
  float leg=max(cone(q),max(.06-q.y,q.y-.66)); vec2 c=abs(q-vec2(0.,.640))-vec2(.150,.026)+.024; float col=length(max(c,0.))+min(max(c.x,c.y),0.)-.024;
  float head=length(q-vec2(0.,.822))-.172; return smin(smin(smin(foot,leg,.075),col,.030),head,.022); }
float map(vec3 p){ return prof(vec2(length(p.xy),p.z)); }
vec3 nrm(vec3 p){ float r=max(length(p.xy),1e-4); vec2 q=vec2(r,p.z), e=vec2(.0015,0.); vec2 g=vec2(prof(q+e.xy)-prof(q-e.xy),prof(q+e.yx)-prof(q-e.yx)); return normalize(vec3(p.xy/r*g.x,g.y)); }
vec3 pool(vec2 p){ vec3 s=vec3(0.); for(int i=0;i<NP;i++){ vec2 d=p-pA[i].xy; float r2=dot(d,d); float dk=pK[i].x>1.5?1.-.85*pK[i].y:1.; vec3 pc=pK[i].x>.5&&pK[i].x<1.5?vec3(1.,.27,.02)*.42:pC[i].rgb; s+=pc*(.10+.62*pC[i].w)*dk*(exp(-r2*5.5)*1.1+exp(-r2*1.3)*.13); } for(int i=0;i<6;i++){ vec3 d=vec3(p,0.)-dP[i].xyz; s+=dC[i]*.045/(dot(d,d)+.10); } return s; }
vec3 caus(vec2 p){ vec3 s=vec3(0.); const vec2 L=vec2(.81,.587); for(int i=0;i<NP;i++){ vec2 d=p-pA[i].xy; float r=length(d); if(r>1.55) continue; float dk=pK[i].x>1.5?1.-.9*pK[i].y:1.; float gl=pC[i].w; vec3 c=pK[i].x>.5&&pK[i].x<1.5?vec3(1.,.25,.015):pC[i].rgb; c=c*c*.55+c*.55;
    float u=dot(d,L), v=abs(dot(d,vec2(-L.y,L.x))); float w=.27*pow(max(0.,1.-u/1.02),1.7), th=.011+.012*u; float I=exp(-pow((v-w)/th,2.))*smoothstep(.22,.42,u)*smoothstep(1.25,.85,u)*1.25+exp(-(u-.94)*(u-.94)*42.-v*v*1100.)*1.8+.42*exp(-pow((v-w*.52)/(th*1.3),2.))*smoothstep(.3,.5,u)*smoothstep(1.05,.7,u);
    I+=1.15*exp(-pow((r-.340)/.013,2.))+.50*exp(-pow((r-.455-.03*sin(atan(d.y,d.x)*5.+float(i)))/.017,2.)); vec2 wq=p*.13+float(i)*.17; float n=textureLod(noiseT,wq+vec2(time*.005,0.),4.2).r+.45*textureLod(noiseT,wq*2.3+.4-vec2(0.,time*.007),4.4).r-.225; float web=1.-abs(2.*fract(n*2.2)-1.); web=smoothstep(.70,1.,web); I+=web*web*web*exp(-r*r*2.9)*1.1*smoothstep(.30,.5,r);
    float A=I*(.16+1.15*gl); float la=mix(.75,1.5,sat(dot(c,vec3(.3,.75,.05))*1.5)); s+=c*la*(1.-exp(-A/la))*dk; } return s; }
// what a ray meets on its way out: the other pawns as simple bodies, the disc, the night
vec3 trace(vec3 o,vec3 d,int me,float s){ float best=60.; vec3 C=env(d,s*18.)+lamps(d,s); if(d.z<-.001){ float t=-o.z/d.z; vec2 q=o.xy+d.xy*t; float r=length(q); if(r<3.55&&t>0.){ best=t; C=C*.0+env(reflect(d,vec3(0,0,1.)),2.)*.5+vec3(.0008,.002,.005)+pool(q)*1.5; } }
  for(int i=0;i<NP;i++){ if(i==me) continue; vec3 oc=o-pA[i].xyz-vec3(0.,0.,.5); float b=dot(oc,d), c=dot(oc,oc)-.36; if(b*b-c<0.||(-b<0.&&c>0.)) continue;
    float t=1e9; vec3 n=vec3(0.); vec3 h=o-pA[i].xyz-vec3(0,0,.822); b=dot(h,d); c=dot(h,h)-.0296; float D=b*b-c; if(D>0.){ t=-b-sqrt(D); n=normalize(h+d*t); if(t<0.) t=1e9; }
    vec3 a=pA[i].xyz+vec3(0,0,.06), ba=vec3(0,0,.56); oc=o-a; float bb=dot(ba,ba), bd=dot(ba,d), bo=dot(ba,oc), r=.185; // cone as a slanted cylinder: radius shrinks with height
      float A=bb-bd*bd, B=bb*dot(d,oc)-bo*bd, Q=bb*dot(oc,oc)-bo*bo-r*r*bb; D=B*B-A*Q; if(D>0.){ float u=(-B-sqrt(D))/A, y=bo+u*bd; if(u>0.&&y>0.&&y<bb&&u<t){ t=u; n=normalize(vec3((oc+d*u).xy,.10)); } }
    if(t<best){ best=t; vec3 R=reflect(d,n); float F=.05+.95*pow(1.-max(0.,-dot(d,n)),5.); float dk=pK[i].x>1.5?1.-.9*pK[i].y:1.; C=pC[i].rgb*(.30+1.7*pC[i].w+.25*max(0.,n.z))*dk*(.55+.6*max(0.,-dot(d,n)))+(env(R,3.5)*1.2+lamps(R,.08)*.7)*F; } }
  return C; }

#ifdef SKY
in vec2 uv; out vec4 o; 
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(mir>.5) d.z=-d.z; o=vec4(env(d,0.),apert/focus*Hpx); }     // the gas is soft: the baked picture of it is enough
#endif
#ifdef STAR
in vec2 uv; out vec4 o; uniform mat3 B2; uniform float lens2;    // a pass of its own: points stay points, whatever the lens is focused on
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(d.z<-.0004){ vec2 p=eye.xy-d.xy*eye.z/d.z; if(length(p)<3.62) discard; } dNext=normalize(B2*vec3((q.x+jit.x)*aspect,q.y+jit.y,lens2));
  vec3 c=vec3(.75,.90,1.5)*stars(d,dNext,34.,.945)+vec3(1.5,.90,1.2)*stars(d.yzx,dNext.yzx,71.,.975)*.8; if(c.b<.002) discard; vec3 g=sky(d,0.); o=vec4(c*(.45+3.*dot(g,vec3(.6,.6,.3))),0.); }
#endif
#ifdef BAKE
in vec2 uv; out vec4 o;
void main(){ float a=(uv.x-.5)*2.*PI, b=uv.y*PI; o=vec4(sky(vec3(sin(a)*sin(b),cos(a)*sin(b),cos(b)),0.),1.); }
#endif
#ifdef DISC
in vec2 uv; out vec4 o; uniform sampler2D refl; uniform vec4 wV[16], wC[16];
vec4 waves(vec2 p){ vec3 s=vec3(0.); vec2 g=vec2(0.); for(int i=0;i<16;i++){ float a=time-wV[i].z; if(a<0.||a>.95) continue; vec2 d=p-wV[i].xy; float r=length(d)+1e-4, x=r-.22-a*2.9; float w=.030+.05*a; float k=exp(-x*x/(w*w))+.35*exp(-pow((x+.20)/(w*1.2),2.)); float f=exp(-a*3.6)*wC[i].w; s+=wC[i].rgb*k*f; } return vec4(s,0.); }
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)); if(d.z>-.0004) discard; float t=eye.z/-d.z; vec2 p=eye.xy+d.xy*t; float r=length(p); const float RD=3.55, TH=.11;
  vec4 col; float z=t*dot(d,fwd);
  if(r>RD){ // the outer edge of the disc, seen below its top
    float A=dot(d.xy,d.xy), B=dot(eye.xy,d.xy), C=dot(eye.xy,eye.xy)-RD*RD, D=B*B-A*C; if(D<0.) discard; float u=(-B-sqrt(D))/A; vec3 w=eye+d*u; if(u<0.||w.z>0.||w.z<-TH) discard; float y=-w.z/TH, a=atan(w.x,w.y);
    vec3 n=vec3(w.xy/RD,(.5-y)*.9); vec3 R=reflect(d,normalize(n)); vec3 c=vec3(.004,.05,.06)+vec3(.02,.42,.46)*(.22+.5*pow(1.-abs(y-.5)*2.,2.)); c+=pool(w.xy*.80)*.55*(1.-y)+(lamps(R,.05)+env(R,2.))*.35; c+=vec3(.3,.9,1.)*smoothstep(.10,.0,y)*.35; z=u*dot(d,fwd); o=vec4(c,apert*(1./focus-1./z)*Hpx); return; }
  vec3 N=vec3((nz(p*.05)-.5)*.010,(nz(p*.05+.4)-.5)*.010,1.); float c=-d.z; float F=.06+.94*pow(1.-c,5.); vec2 u=clamp(uv+N.xy*.35,.002,.998); vec4 R0=texture(refl,u); vec3 R=R0.rgb*.5+.25*texture(refl,u+vec2(0.,.004)).rgb+.25*texture(refl,u-vec2(0.,.004)).rgb;
  vec3 T=refract(d,vec3(0,0,1.),1./1.5); vec3 thru=env(normalize(vec3(T.xy*1.35,d.z)),0.)*vec3(.05,.11,.14); vec3 C=thru+pool(p)*.62+caus(p)*1.25; 
  // grooves cut in the glass: a ring under the pawns, and fine hours
  float w=.7*z/(lens*Hpx*.5)/max(.12,c); float g=0.; g+=.8*smoothstep(.012+w,.012-w*.3,abs(r-2.98))+.45*smoothstep(.006+w,.0,abs(r-2.22)); 
  C+=waves(p).rgb*1.7;
  C+=g*(vec3(.02,.12,.18)+pool(p)*2.2+.35*R); C+=R*min(1.,F*1.25+.05); float ed=smoothstep(RD-.05-w,RD-.005,r); C=mix(C,C*.5+vec3(.02,.42,.50)*.80+R*.4,ed);
  o=vec4(C,apert*(1./focus-1./z)*Hpx); vec4 cl=cam*vec4(p,0.,1.); }
#endif

#ifdef PAWNV
in vec3 g; out vec3 lp; flat out int id;
void main(){ id=gl_InstanceID; lp=vec3(g.xy*.33,g.z*.52+.5); float a=pA[id].w; vec3 w=lp; float le=pK[id].z; w.x+=le*w.z*.0; w+=pA[id].xyz; if(mir>.5) w.z=-w.z; gl_Position=cam*vec4(w,1.); }
#endif
#ifdef PAWNF
in vec3 lp; flat in int id; out vec4 o;
float core(vec3 a,vec3 b,vec3 c,out float along){ vec3 v=b-a; float l=length(v); v/=max(l,1e-4); along=clamp(dot(c-a,v),0.,l); return length(a+v*along-c); }
void main(){ vec3 E=eye; if(mir>.5) E.z=-E.z; vec3 o0=E-pA[id].xyz; vec3 d=normalize(lp-o0); if(mir<.5){ float j=ign(gl_FragCoord.xy); o0+=dE*j; d=normalize(d+cross(dW,d)*j); } vec3 iv=1./d, a0=(vec3(-.33,-.33,-.02)-o0)*iv, a1=(vec3(.33,.33,1.02)-o0)*iv, mn=min(a0,a1); float t=max(0.,max(mn.x,max(mn.y,mn.z))); vec3 p=o0+d*t; float h=1.; 
  float px=t*1.1/(lens*Hpx); for(int i=0;i<64;i++){ h=map(p); if(h<px*.35) break; p+=d*h*.96; t+=h*.96; if(p.z<-.05||dot(p,p)>1.6) break; } if(h>px*1.2) discard;
  vec3 n=nrm(p), wp=p+pA[id].xyz, V=-d; float nv=max(0.,dot(n,V)), F=min(.62,.045+.955*pow(1.-nv,5.)), edge=smoothstep(.02,.34,nv); vec3 col=pC[id].rgb; float gl=pC[id].w; int kind=int(pK[id].x+.5); float ya=pA[id].w; vec2 bk=vec2(sin(ya),cos(ya)); // bk: the way its back looks
  float side=dot(p.xy,bk); float dark=kind==2?smoothstep(-.004,.004,side)*pK[id].y:0.; 
  vec3 R=reflect(d,n); vec3 refl=min(trace(wp+n*.004,R,id,mix(.09,.006,edge)),vec3(5.));
  vec3 C;
  // through the glass: in, across, out the other side
  vec3 T=refract(d,n,1./1.46); vec3 q=p-n*.006; float s=0.; for(int i=0;i<26;i++){ float m=-map(q); if(m<.0012&&s>.01) break; m=max(m,.004); q+=T*m; s+=m; if(s>1.3) break; }
  vec3 n2=-nrm(q); vec3 O=refract(T,n2,1.46); bool tir=dot(O,O)<.01; vec3 back; float s2=s; if(tir){ O=reflect(T,n2); back=trace(wp+(q-p),O,id,.05)*.7; s2+=.25; } else back=trace(q+pA[id].xyz,O,id,.012);
  vec3 ab=-log(max(col,vec3(.004)))*1.7; if(kind==1) ab=vec3(1.9,3.6,1.15)*1.1; vec3 tr=exp(-ab*s2);
  float along; float dc=core(p,q,vec3(0.,0.,.30),along); 
  const vec3 KL=vec3(-.614,-.446,.653); float dn=core(p,q,vec3(0.,0.,.56),along); vec3 deep=mix(col,col*col*1.15,.45);     // saturated in the depth
  vec3 body=deep*(1.-exp(-s*4.2))*(.20+.55*exp(-max(0.,p.z)*5.5)+gl*(2.5*exp(-dc*dc*22.)+1.15*exp(-dc*dc*5.)+.8*exp(-dn*dn*60.))); 
  float ex=max(0.,dot(-n,KL)); body+=mix(col,vec3(1.),.10)*pow(ex,3.5)*(1.1+.8*gl)*(1.-exp(-s*6.));            // the lamp comes through and lights the far shoulder from inside
  float bm=max(body.r,max(body.g,body.b))+1e-4; float lm=mix(1.0,1.75,sat(dot(col,vec3(.30,.75,.05))*1.5)); body*=lm*(1.-exp(-bm/lm))/bm*(1.-.45*min(col.r,min(col.g,col.b)));
  if(kind==1) body=vec3(.075,.008,.150)*(1.-exp(-s*2.6))*(.7+1.6*pow(ex,3.));
  C=back*tr*.95*mix(.25,1.,edge)+body*mix(.55,1.,edge);          // glass goes dark at its rim, where the way through is long
  if(kind==1){ // hers: clear plum glass with one small light in it
    vec3 sg=vec3(1.,.30,.03); float dh=core(p,q,vec3(0.,0.,.36),along); float k=gl; float pw=t*2./(lens*Hpx); float hl=k*(1.55*exp(-dh*dh*170.)+.62*exp(-dh*dh*22.)); hl=1.9*(1.-exp(-hl/1.9)); C=C*(1.-.80*sat(hl))+vec3(1.,.27,.018)*hl+vec3(1.,.55,.22)*k*7.*exp(-dh*dh/(pw*pw*5.+.00002)); }
  if(kind==2){ // the far half of the glass is black: nothing passes it
    float qs=dot(q.xy,bk); float dq=smoothstep(-.02,.02,qs)*pK[id].y; vec3 lit=mix(C,mix(body*1.25+back*tr*.12,body*(.26+1.45*exp(-dc*dc*16.)+.75*pow(1.-nv,2.))*vec3(.95,.9,1.)+back*tr*.35+trace(wp+n*.004,reflect(T,vec3(bk,0.)),id,.03)*tr*.55,cold),dq); vec3 ob=(vec3(.0015,.0018,.006)+vec3(.006,.008,.03)*(.5+.5*n.z))*(1.-.93*cold); C=mix(lit,ob,dark); float sm=exp(-pow(side/.010,2.))*pK[id].y; C+=col*sm*.9; float rl=pow(1.-nv,2.6)*(.35+.65*smoothstep(-.4,.7,dot(n.xy,-normalize(d.xy+1e-5))*-1.+.3)); C+=col*dark*rl*gl*1.3; float wr=pow(1.-nv,3.6)*(.45+.75*sat(1.-p.z*.9)); C+=cold*mix(deep,vec3(dot(deep,vec3(.4,.3,.3))),.10)*dark*wr*gl*3.5; }
  if(kind!=1){ float cm=max(C.r,max(C.g,C.b))+1e-4, lc=lm*mix(1.05,.56+.34*sat(col.g*1.6),cold); C*=lc*(1.-exp(-cm/lc))/cm; }
  vec3 K=vec3(0.); for(int i=0;i<6;i++){ if(dC[i].r+dC[i].g+dC[i].b<.002) continue; vec3 L=dP[i].xyz-wp; float d2=dot(L,L); L/=sqrt(d2); vec3 H=normalize(L+V); K+=dC[i]/(d2+.03)*(pow(max(0.,dot(n,H)),260.)*1.6+(1.-dark)*col*max(0.,.35+.65*dot(n,L))*.09); }
  C=C*(1.-F)+refl*F*(1.+.35*dark)*mix(vec3(1.),vec3(.45,.8,1.35),cold*dark)+K; 
  // clear coat: the window seen once more, soft and wide, for the lacquer look
  C+=lamps(R,.05)*.020*(1.-.8*cold*dark); float z=dot(wp-E,mir>.5?vec3(fwd.xy,-fwd.z):fwd); if(any(isnan(C))) C=vec3(0.); C=clamp(C,vec3(0.),vec3(40.));
  gl_FragDepth=clamp(.5+.5*((nf.y+nf.x)/(nf.y-nf.x)-2.*nf.y*nf.x/((nf.y-nf.x)*z)),0.,1.); o=vec4(C,apert*(1./focus-1./z)*Hpx); }
#endif

#ifdef ARCV
#define NA 40
#define SG 44
uniform vec4 aA[NA], aB[NA], aC[NA];   // from, start time | to, time of flight | colour, lift
out vec2 ax; out float u; flat out vec4 cc; flat out vec2 tt;
vec3 at(int i,float s){ vec3 a=aA[i].xyz, b=aB[i].xyz; vec3 p=mix(a,b,s); p.z+=4.*s*(1.-s)*aC[i].w; p.xy*=1.+.0*s; return p; }
void main(){ int i=gl_InstanceID, v=gl_VertexID%6, k=gl_VertexID/6; int e=(v==1||v==2||v==4)?1:0; float sd=(v==0||v==1||v==3)?-1.:1.; float age=(time-aA[i].w)/aB[i].w; tt=vec2(age,aB[i].w); cc=aC[i]; if(age<0.||time>aA[i].w+aB[i].w+.8){ gl_Position=vec4(2.,2.,2.,1.); return; }
  u=float(k+e)/float(SG); vec3 p=at(i,u), q=at(i,u+.01)-at(i,u-.01); if(mir>.5){p.z=-p.z;q.z=-q.z;} vec3 r=p-eye; float z=dot(r,fwd); if(z<.15){ gl_Position=vec4(2.,2.,2.,1.); return; } vec3 c1=vec3(dot(r,rt),dot(r,upv),z), c2=vec3(dot(r+q,rt),dot(r+q,upv),dot(r+q,fwd)); vec2 dr=c2.xy/c2.z-c1.xy/c1.z; dr=length(dr)>1e-7?normalize(dr):vec2(1.,0.);
  float px=lens*Hpx*.5/z; vec3 r9=r-dE-cross(dW,r); vec2 dv=(vec2(dot(r9,rt),dot(r9,upv))/max(.1,dot(r9,fwd))-vec2(dot(r,rt),dot(r,upv))/z)*lens*Hpx*.5; float st9=mir>.5?0.:abs(dot(dv,vec2(-dr.y,dr.x)))*.75; float hw=.075*px, coc=length(vec2(apert*abs(1./focus-1./z)*Hpx,st9)); float W=sqrt(hw*hw+coc*coc)+1.; ax=vec2(sd,W/px); vec4 g=cam*vec4(p,1.); g.xy+=vec2(-dr.y,dr.x)*sd*W*2./Hpx*vec2(1./aspect,1.)*g.w; cc.w=coc/px; gl_Position=g; }
#endif
#ifdef ARCF
in vec2 ax; in float u; flat in vec4 cc; flat in vec2 tt; out vec4 o;
void main(){ float x=abs(ax.x)*ax.y; float age=tt.x; float b=cc.w; float hd=age-u; float past=max(0.,age-1.)*tt.y; float r=.0095; float c1=r/(sqrt(r*r+b*b)); float s1=sqrt(r*r+b*b*.35), s2=.032+b*.6; float line=exp(-x*x/(s1*s1))*c1, hal=exp(-x*x/(s2*s2))*.12*(.032/s2);
  float tail=hd<0.?0.:exp(-hd*2.6)*exp(-past*4.5); float tip=exp(-pow(hd/.035,2.))*step(age,1.02); float I=tail*1.3+tip*3.2; vec3 c=mix(cc.rgb,vec3(1.),.35*tip+.12*exp(-x*x/(s1*s1)*3.)); float ed=smoothstep(1.,.75,abs(ax.x)); o=vec4(c*(line*I*2.3+hal*(I*.9+tip*2.5))*ed*smoothstep(0.,.02,u)*smoothstep(1.,.98,u),0.); }
#endif

#ifdef BLUR
in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec2 px; uniform float maxr;
void main(){ vec4 c=texture(src,uv); float cc=c.a; float big=abs(cc); for(int i=0;i<12;i++){ float r=(i<6?.35:.85)*maxr, a=float(i)*1.0472+(i<6?0.:.52); big=max(big,abs(texture(src,uv+vec2(cos(a),sin(a))*r*px).a)); }
  float nb=0.; for(int i=0;i<8;i++){ float a=float(i)*.7854; nb=max(nb,-texture(src,uv+vec2(cos(a),sin(a))*(i%2==0?2.:4.)*px).a); }   // the grain of a moving edge is never left sharp beside soft glass
  if(nb>1.9) cc=min(cc,-nb);
  float Rr=clamp(big*1.08,1.5,maxr); float W=1./max(1.,nb*nb*.12+.6); vec3 S=c.rgb*W; vec3 Nn=vec3(0.); float Wn=0., ar=0.;
  for(int i=0;i<56;i++){ float r=sqrt((float(i)+.5)/56.)*Rr, a=float(i)*2.39996; vec4 s=texture(src,uv+vec2(cos(a),sin(a))*r*px); float k=s.a; float rs=k>cc+.5?min(abs(k),abs(cc)):abs(k); // what lies behind may not spill over what is sharp in front
    float w=smoothstep(r-1.5,r+1.,rs)/max(1.,rs*rs*.06+.6); S+=s.rgb*w; W+=w; if(k<-.6){ float g=smoothstep(r-1.5,r+1.,-k); Nn+=s.rgb*g; Wn+=g; ar+=g*min(.04,Rr*Rr/(k*k+1.)/56.); } }     // ar: how much of this pixel the near glass covers
  vec3 far=S/W; float cov=sat(ar*2.8);
  o=vec4(Wn>0.?mix(far,Nn/Wn,cov):far,max(smoothstep(.0,.22,cov)*smoothstep(.9,2.,big),max(smoothstep(1.2,2.6,nb),smoothstep(.8,2.2,abs(cc))))); }
#endif
#ifdef JOIN
in vec2 uv; out vec4 o; uniform sampler2D src, soft, arcT;
void main(){ vec4 a=texture(src,uv), b=texture(soft,uv); o=vec4(mix(a.rgb,b.rgb,b.a)+texture(arcT,uv).rgb,1.); }
#endif
