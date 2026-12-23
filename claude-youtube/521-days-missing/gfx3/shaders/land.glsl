#version 450
// The land. Map space is kilometres, x east, y north, z up. Compiled three ways: VERT, FRAG, SHADOW.
uniform mat4 cam; uniform vec3 eye, sun; uniform vec2 focus, span; uniform float relief, time, haze, curv, metricK, airH;
uniform vec4 wbox, nbox, fbox;                         // west, north, width, height (km) of the two sheets
uniform sampler2D wh, wc, ww, wg, nh, nc, nw, ng, fh, fc, fw, fg, sh0, sh1, nsh, noiseT, bord, bordP;
uniform float shMix, cloudK, cloudH, exposure;
uniform vec4 stA, stB;                           // per state: line glow, drawn 0-1, lift (km), fill   (A = Oregon, B = Utah)
uniform vec3 colA, colB; uniform float night, shK, lampK; uniform vec4 season; uniform vec3 sunL; uniform sampler2D lamps;   // season = snow, spring, autumn, -
float sat(float v){return clamp(v,0.,1.);}
vec2 wuv(vec2 p){return vec2(p.x-wbox.x,wbox.y-p.y)/wbox.zw;}
vec2 nuv(vec2 p){return vec2(p.x-nbox.x,nbox.y-p.y)/nbox.zw;}
float edge(vec2 u){vec2 q=.5-abs(u-.5);return min(q.x,q.y);}
float nearK(vec2 p){return smoothstep(.0,.10,edge(nuv(p)));}
vec2 fuv(vec2 p){return vec2(p.x-fbox.x,fbox.y-p.y)/fbox.zw;}
float wideK(vec2 p){return smoothstep(.0,.05,edge(wuv(p)));}
float ground(vec2 p,float lod){
  float wk=wideK(p); float h=wk>0.?textureLod(wh,wuv(p),lod).r:0.; if(wk<1.)h=mix(textureLod(fh,fuv(p),max(0.,lod-2.4)).r,h,wk); float k=nearK(p);
  if(k>0.)h=mix(h,textureLod(nh,nuv(p),max(0.,lod+2.58)).r,k);
  return h;}
vec4 border(vec2 p){return texture(bord,wuv(p));}  // distance to Oregon's line, Utah's line, any line (km/64); inside code
float lifted(vec2 p){vec4 b=textureLod(bord,wuv(p),0.); float s=.55;
  float a=smoothstep(-s,s,(b.r-.5)*128.), u=smoothstep(-s,s,(b.g-.5)*128.); return a*stA.z+u*stB.z;}
#ifdef VERT
in vec2 g; out vec3 pos; out float up;
void main(){
  vec2 q=abs(g); vec2 p=focus+sign(g)*(span.x*q+span.y*q*q*q*q); 
  vec2 lo=vec2(wbox.x,wbox.y-wbox.w)+2., hi=vec2(wbox.x+wbox.z,wbox.y)-2.; 
  float cell=length((span.x+4.*span.y*q*q*q)*metricK);
  float h=ground(p,log2(max(1.,cell/.3)))*relief; up=lifted(p);
  float d=length(p-focus); vec3 w=vec3(p,h+up-d*d*curv); pos=vec3(p,h+up); gl_Position=cam*vec4(w,1.);
}
#endif
#ifdef SHADOW
in vec2 uv; out vec4 o; uniform vec4 box; uniform float stepKm;
void main(){
  vec2 p=vec2(box.x+uv.x*box.z,box.y-uv.y*box.w); float h=ground(p,0.)*relief, v=1., d=stepKm;
  vec2 s=normalize(sun.xy); float tanA=sun.z/length(sun.xy);
  for(int i=0;i<44;i++){ float hh=ground(p+s*d,log2(1.+d/18.))*relief; v=min(v,sat(.5+(h+d*tanA-hh)/(.10*d+.25*stepKm))); d*=1.115; d+=stepKm*.55; if(v<=0.)break; }
  o=vec4(v);
}
#endif
#ifdef FRAG
in vec3 pos; in float up; out vec4 o;
uniform sampler2DArray cloudT; uniform sampler2D word; uniform vec4 wordAt[3]; uniform vec4 wordBox[3]; uniform vec2 wordK[3]; uniform vec3 wordT;   // centre, half size, angle | atlas box | strength, reveal
uniform vec4 pin; uniform vec4 ring; uniform vec3 pinCol, ringCol;                     // x, y, strength, size | radius, width, strength, fill
uniform vec4 trace[16]; uniform vec4 traceK; uniform vec3 traceCol;                     // a curve as segments; head 0-1, width, glow, -
float nz(vec2 p){return texture(noiseT,p).r;}
float fbm(vec2 p){return .52*nz(p)+.26*nz(p*2.03+.3)+.14*nz(p*4.1+.7)+.08*nz(p*8.3+.1);}
float wordInk(int i,vec2 q,float lod){ vec2 d=q-wordAt[i].xy; float a=wordAt[i].w, s=sin(a), k=cos(a); d=vec2(k*d.x+s*d.y,-s*d.x+k*d.y);
  vec2 hs=vec2(wordAt[i].z,wordAt[i].z*wordBox[i].w/wordBox[i].z*WORDASP*wordT[i]); vec2 u=d/hs*.5+.5; if(u.x<=0.||u.x>=1.||u.y<=0.||u.y>=1.) return 0.;
  vec2 v=wordBox[i].xy+vec2(u.x,1.-u.y)*wordBox[i].zw; float t=lod>0.?textureLod(word,v,lod).r:texture(word,v).r; return t*wordK[i].x*smoothstep(0.,.06,wordK[i].y*1.06-u.x); }
vec3 sky(vec3 d){ float s=max(0.,dot(d,sun)), az=.5+.5*dot(normalize(d.xy+1e-5),normalize(sun.xy)); float z=max(d.z,0.);
  vec3 c=mix(mix(vec3(.50,.52,.86),vec3(1.25,.66,.36),az*az),vec3(.24,.42,.88),smoothstep(-.02,.17,z)); c=mix(c,vec3(.035,.12,.42),smoothstep(.1,.55,z));
  c+=vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);
  vec3 n=mix(mix(vec3(.10,.12,.38),vec3(.42,.16,.36),az*az),vec3(.012,.03,.13),smoothstep(-.02,.25,z)); return mix(c,n,night);}
void main(){
  vec2 p=pos.xy; vec3 V=eye-pos; float dist=length(V); V/=dist; vec2 wu=wuv(p); float nk=nearK(p);
  float wk=wideK(p); vec2 fu=fuv(p); vec4 c; float w, sh; vec2 gr;
  if(wk>0.){c=texture(wc,wu); w=texture(ww,wu).r; gr=texture(wg,wu).rg; sh=mix(texture(sh0,wu).r,texture(sh1,wu).r,shMix);}
  if(wk<1.){vec4 c2=texture(fc,fu); vec2 g2=texture(fg,fu).rg; float w2=texture(fw,fu).r; if(wk<=0.){c=c2;gr=g2;w=w2;sh=1.;}else{c=mix(c2,c,wk);gr=mix(g2,gr,wk);w=mix(w2,w,wk);sh=mix(1.,sh,wk);}}
  if(nk>0.){vec2 nu=nuv(p); c=mix(c,texture(nc,nu),nk); w=mix(w,texture(nw,nu).r,nk); gr=mix(gr,texture(ng,nu).rg,nk); sh=mix(sh,texture(nsh,nu).r,nk);}
  c.rgb=mix(c.rgb,vec3(.829,.399,.488),night*smoothstep(.02,.5,w)*smoothstep(95.,70.,length(p-vec2(150.,-245.))));      // by night the Great Salt Lake is one even sheet, without its deep part's blot
  vec3 N=normalize(vec3(-gr*relief,1.));
  vec3 A=c.rgb*c.rgb; float ao=c.a*1.25;
  float l=dot(A,vec3(.3,.6,.1)); A=max(vec3(0.),mix(vec3(l),A,1.28)); A=mix(A,l*vec3(.62,.80,1.45),.62*night);
  float dt=nz(p*.021)-.5, fine=dist<260.?smoothstep(260.,40.,dist)*(.6*nz(p*.33)+.4*nz(p*1.1)-.5):0.; A*=1.+.3*dt+1.1*fine;
  // the seasons: fresh green, turning leaf, snow that starts on the heights and comes down
  if(season.x+season.y+season.z>.001){ float veg=sat((A.g-max(A.r*.80,A.b))*9.), hh=(pos.z-up)/max(relief,.01), nn=fbm(p*.018)-.5, n2=nz(p*.31)-.5;
    A=mix(A,vec3(.10,.20,.035)*(.55+2.2*l+.35*nn),season.y*sat(1.-hh*.34+nn)*.78); A=mix(A,mix(vec3(.42,.12,.03),vec3(.50,.27,.05),sat(.5+2.2*nn))*(.5+2.4*l),season.z*(.35+.5*veg)*sat(1.15-hh*.30));
    float cov=smoothstep(-.12,.16,hh*.30+.9*nn+.25*n2-1.+season.x*1.75-.5*(1.-N.z)); A=mix(A,vec3(.50,.60,.80)*(.90+.25*n2+.25*nn),cov*step(.002,season.x)); }
  // cloud shade on the ground
  vec2 cs=(p+sun.xy/sun.z*cloudH)*.0026+time*vec2(.0021,.0008); float cd=cloudK>0.?texture(cloudT,vec3(cs*.5,4.)).r*cloudK:0.;
  float nl=max(0.,dot(N,sunL)); sh=mix(1.,sh,shK); float lit=nl*sh*(1.-.75*cd);
  vec3 warm=mix(vec3(3.75,2.95,1.95),vec3(.34,.56,1.25),night), blue=mix(vec3(.24,.36,.92),vec3(.075,.10,.30),night)*(.55+.45*N.z);
  vec3 C=A*(blue*mix(.55,1.,ao)+warm*lit*mix(.7,1.,ao)); 
  if(lampK>0.){ float q=texture(lamps,wu).r*wk, g=.35+1.3*nz(p*.9)*nz(p*.37+.2)*2.; C+=lampK*(vec3(1.7,1.02,.42)*q*q*g*4.+vec3(1.,.55,.20)*q*.35); }
  // water: sky in it, sun on it
  if(w>.01){ A=mix(A,l*vec3(.42,1.05,1.55)+vec3(.004,.016,.03),.55); vec2 q=p*.9+time*.05; vec3 n=normalize(vec3((nz(q)-.5)*.06,(nz(q+.37)-.5)*.06,1.)); vec3 R=reflect(-V,n);
    float F=.03+.97*pow(1.-max(0.,dot(V,n)),5.); vec3 wcOl=A*mix(vec3(.5,.62,.8)+.9*vec3(1.2,1.,.75)*sun.z*sh,vec3(.10,.16,.34),night);
    vec3 W=mix(wcOl,sky(vec3(R.xy,abs(R.z))),F*.8)+mix(vec3(3.2,2.1,1.1),vec3(.5,.7,1.2),night)*pow(max(0.,dot(R,sun)),90.)*sh; C=mix(C,W,w);}
  // the raised state: its cut side shows layers of earth, lit from the seam below
  float wall=smoothstep(.25,2.2,length(vec2(dFdx(up),dFdy(up)))/max(1e-4,length(vec2(dFdx(p.x),dFdy(p.y)))+length(vec2(dFdy(p.x),dFdx(p.y)))));
  vec4 b=border(p); float dA=(b.r-.5)*128., dB=(b.g-.5)*128., dn=b.b*64.;
  float px=max(length(dFdx(p)),length(dFdy(p)));
  vec2 par=texture(bordP,wu).rg;
  if(wall>0.&&stA.z+stB.z>.02){ float z=pos.z; vec3 st=mix(vec3(.45,.16,.07),vec3(.85,.52,.25),.5+.5*sin(z*1.9+2.*fbm(p*.02))); st*=.35+.9*sat(z/6.);
    C=mix(C,st*(.5+1.3*sat(dot(normalize(vec3(-dFdx(dA),0.,1.)),sun))),wall*.85);}
  float W0=max(1.25*px,dist*.0011); vec2 WL=clamp(vec2(fwidth(dA),fwidth(dB)),.10*px,px)*1.5; float hw=max(px*.12,min(px,dist*.0012));
  float th=smoothstep(W0*.9,W0*.35,dn)*.32; C=mix(C,mix(vec3(1.1,1.,.86),vec3(.35,.42,.7),night),th*(1.-w*.8));     // other state lines, quiet
  vec2 ld=vec2(abs(dA),abs(dB)); vec2 on=vec2(step(par.r,stA.y),step(par.g,stB.y));
  float gA=smoothstep(WL.x*1.7,WL.x*.6,ld.x)*on.x*stA.x, gB=smoothstep(WL.y*1.7,WL.y*.6,ld.y)*on.y*stB.x; gA*=1.-.85*wall; gB*=1.-.85*wall;
  C=mix(C,colA*5.,sat(gA)); C=mix(C,colB*5.,sat(gB));
  C+=colA*stA.x*on.x*(.70*exp(-ld.x/(hw*9.))+.10*exp(-ld.x/(hw*46.)))+colB*stB.x*on.y*(.70*exp(-ld.y/(hw*9.))+.10*exp(-ld.y/(hw*46.)));
  C=mix(C,C*(.55+1.0*colA)+colA*.05,stA.w*step(0.,dA)); C=mix(C,C*(.55+1.0*colB)+colB*.05,stB.w*step(0.,dB));
  // names float level above the peaks, so their edges stay clean, and drop a soft shadow on the land
  for(int i=0;i<3;i++) if(wordK[i].x>0.){ float zw=relief*2.3; vec2 pw=(pos+V*((zw-pos.z)/max(V.z,.05))).xy, ps=p+sun.xy/length(sun.xy)*(2.+.02*wordAt[i].z);
    float t=wordInk(i,pw,0.), sd=wordInk(i,ps+vec2(0.,-.01*wordAt[i].z),2.5); C*=1.-.62*sd;
    C=mix(C,mix(vec3(2.6,2.45,2.2),vec3(1.05,1.12,1.45),night)*(.90+.10*nz(pw*.013)),t); }
  if(pin.z>0.){ float d=length(p-pin.xy); C+=pinCol*pin.z*(2.6*exp(-d/(pin.w*.35))+.7*exp(-d/(pin.w*1.6))); }
  if(ring.z>0.){ float d=length(p-pin.xy); float e=exp(-pow((d-ring.x)/ring.y,2.)); C+=ringCol*ring.z*(.9*e+ring.w*.5*smoothstep(ring.x,ring.x*.2,d)*smoothstep(0.,ring.x,d)); C=mix(C,ringCol*1.75,sat(e*e*ring.z*1.2)); }
  if(traceK.z>0.){ float best=1e9, at=0.; for(int i=0;i<16;i++){ vec2 a=trace[i].xy, q=trace[i].zw-a; float u=sat(dot(p-a,q)/max(1e-5,dot(q,q))); float d=length(p-a-q*u); if(d<best){best=d;at=(float(i)+u)/16.;} }
    float on2=smoothstep(traceK.x+.002,traceK.x-.002,at); float hd=exp(-abs(at-traceK.x)*26.); 
    C+=traceCol*traceK.z*on2*(3.2*smoothstep(traceK.y*1.6,traceK.y*.5,best)*(.55+2.6*hd)+.5*exp(-best/(traceK.y*8.))*(.35+2.6*hd)); }
  float path=min(dist,airH/max(.02,V.z)); float f=1.-exp(-pow(path*haze,1.5)); C=mix(C,sky(normalize(vec3(-V.xy,.035))),f*.95);
  o=vec4(C*exposure,1.);
}
#endif
