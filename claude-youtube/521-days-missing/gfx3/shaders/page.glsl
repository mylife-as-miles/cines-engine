#version 450
// The page: one sheet of paper the size of a building, printed with an article card. Card space is the 2D page's pixels
// (x right, y down; gfx/articles.html lays the type out), the sheet's own space is (x, -y, z off the paper) and the world
// is the model matrix's. Compiled two ways, VERT and FRAG. Writes light (rgb) and the view depth (a) for the lens pass, and
// each point's motion on screen over the shutter (pixels) for its blur.
// The same sheet can also be: a small lit screen showing part of a card (scr), one word lifted off the paper (flt),
// a word whose letters open onto the land (win), or a page folding along a crease (fold).
// A page that has been used: an old fold opened out (crs), a worn corner (wear); a lamp near it (lamp, lampD).
uniform mat4 cam, model, camP, camN, modelP, modelN; uniform vec3 eye, camF; uniform vec2 size, scrn;
uniform vec4 reg;                                                       // the mesh covers this card rect (x0, y0, x1, y1)
uniform vec4 curl;                                                      // bow across, curl up at the foot, ripple height, ripple length
uniform sampler2D cov, sdf, hsdf, fib, land;                            // coverage (ink, date) | ink distance (card px) | close-up distance | fibre | the land
uniform float covS, sdS, hOn, hRelief, relief; uniform vec4 hbox;       // the close-up's rect (x, y, w, h); ink height (card px)
uniform vec4 fold;                                                      // crease at card x, folded by (rad)
uniform vec4 flt;                                                       // a lifted word: height (card px), tilt (rad), its baseline y, on
uniform vec4 peel;                                                      // it peels off from its left: x0, x1, progress 0-1, softness (card px)
uniform vec4 crs;                                                       // an old fold opened out: a point on the crease (card px), its angle (rad), how high the paper stands beside it
uniform vec4 wear;                                                      // a worn corner: which (0 top left, 1 top right, 2 bottom right, 3 bottom left), radius, lift (card px), grime
float sat(float v){return clamp(v,0.,1.);}
float peelF(vec4 q, float x){return q.w<=0.?1.:sat((q.z*(q.y-q.x+q.w)-(x-q.x))/q.w);}
vec2 huv(vec2 p){return (p-hbox.xy)/hbox.zw;}
vec2 cornerP(float k){return k<.5?vec2(0.):k<1.5?vec2(size.x,0.):k<2.5?size:vec2(0.,size.y);}
float inkH(float sd){return smoothstep(-.42,.42,sd);}                   // printed ink: a body with a soft shoulder
vec3 bend(vec2 p){
  vec2 u=p/size-.5;
  float z=curl.x*u.x*u.x*size.x+curl.y*(u.y+.5)*(u.y+.5)*(u.y+.5)*size.y+curl.z*sin(p.x/curl.w*6.2832+p.y/curl.w*2.1);
  return vec3(p.x,-p.y,z);}
vec3 place(vec2 p){                                                     // the surface: curl, a lifted word's tilt, the fold
  vec3 s=bend(p);
  if(crs.w!=0.){float d=abs(dot(p-crs.xy,vec2(-sin(crs.z),cos(crs.z)))); s.z+=crs.w*(1.-exp(-d/220.))+.16*crs.w*(1.-exp(-d/7.));}   // a valley: the halves rise a little from the crease
  if(wear.y>0.){float d=length(p-cornerP(wear.x)); s.z+=wear.z*pow(sat(1.-d/(wear.y*7.)),2.);}                              // the worn corner lifts
  if(flt.w>0.){float f=peelF(peel,p.x), v=flt.z-p.y, a=flt.y*f; s=vec3(p.x,-(flt.z-v*cos(a)),s.z+.05+flt.x*f+v*sin(a));}
  if(fold.y!=0.&&p.x>fold.x){float dx=s.x-fold.x, z=s.z; s.x=fold.x+dx*cos(fold.y)-z*sin(fold.y); s.z=dx*sin(fold.y)+z*cos(fold.y);}
  return s;}
#ifdef VERT
in vec2 g; out vec3 wp; out vec2 cp; out vec4 q0, q1;
void main(){
  vec2 p=mix(reg.xy,reg.zw,g); vec3 s=place(p);
  if(hRelief>0.) s.z+=hRelief*inkH(textureLod(hsdf,huv(p),0.).r);
  vec4 w=model*vec4(s,1.); wp=w.xyz; cp=p; gl_Position=cam*w;
  q0=camP*(modelP*vec4(s,1.)); q1=camN*(modelN*vec4(s,1.));
}
#endif
#ifdef FRAG
in vec3 wp; in vec2 cp; in vec4 q0, q1;
layout(location=0) out vec4 o; layout(location=1) out vec2 ov;
uniform vec4 hole;                                                      // a rect the close-up mesh draws instead (x, y, w, h)
uniform vec4 photo; uniform vec4 bars[8]; uniform int nbars;            // the photo slot (x, y, w, h); the redaction bars (x0, y0, x1, y1)
uniform vec4 hero, heat;                                                // her bar; heat: front 0-1, inner light, light on the paper, contour
uniform vec4 line[16]; uniform int nline; uniform vec3 lineK;           // her line (card x, y); head (segments), strength, half width
uniform vec3 keyD, keyC, fillD, fillC, amb, keyS; uniform vec4 pool, poolF; // key and fill (world); key in the sheet's space; where each falls (x, y, r, floor)
uniform vec4 lamp, lampD;                                               // the key as a lamp: its place (world) and strength (w: the distance squared at which it is keyC; 0 = no lamp); its shade: where it points, the cosine where its light ends
uniform vec4 print;                                                     // the photo printed dull: the print's cold grey, how much of the colour is left (1 = all)
uniform vec4 glowR; uniform float glowK; uniform vec3 glowA, glowB, glowC;  // light through the paper from behind: rect, strength; lamp gold, rose, blue-violet
uniform vec2 glowL;                                                     // where the gold begins (card x) and how far the colours run
uniform float dim, emK, seed, paperK, shK, inkK; uniform vec3 paperC, sig;
uniform vec4 scr, crop;                                                 // a small lit screen: tint, brightness; the card rect it shows (x0, y0, x1, y1)
uniform vec4 lift[3], liftK[3], liftP[3]; uniform int nlift;            // words lifted off this sheet: rect; height, tilt, baseline y; peel
uniform vec4 win;                                                       // a lifted word opening: the front (card px into the letters), strength
uniform vec4 rim;                                                       // light on contact along the sheet's edge: colour, strength
float boxD(vec2 p, vec4 r){vec2 c=(r.xy+r.zw)*.5, h=(r.zw-r.xy)*.5; vec2 d=abs(p-c)-h; return length(max(d,0.))+min(max(d.x,d.y),0.);}
float segD(vec2 p, vec2 a, vec2 b){vec2 ab=b-a; float h=sat(dot(p-a,ab)/max(dot(ab,ab),1e-6)); return length(p-a-ab*h);}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+seed*17.)*43758.5453);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float sdC(vec2 p){return texture(sdf,p/size).r;}
float hsd(vec2 p){return texture(hsdf,huv(p)).r;}
vec3 hot(float k){return mix(vec3(1.,.075,.010),sig,smoothstep(.15,.85,k));}   // a bar heating: from dark through deep red-orange to the signal
vec3 photoCol(vec2 u){                                                  // a masked photograph: soft coloured light and nothing in it
  float a=vnoise(u*vec2(2.3,1.6)+seed*1.3), b=vnoise(u*vec2(1.7,2.9)-seed*.7+3.1), c=vnoise(u*3.3+7.7+seed);
  vec3 rose=vec3(.80,.22,.50), teal=vec3(.03,.40,.46), gold=vec3(.92,.70,.26), vio=vec3(.28,.16,.66);
  vec3 col=mix(mix(teal,vio,a),mix(rose,gold,b),smoothstep(.25,.75,c))*(.50+.50*smoothstep(.1,.9,a*b*2.));
  vec3 dull=print.rgb*(.16+.78*dot(col,vec3(.30,.55,.15)))*(.94+.12*c);  // a dull print: the same light and shade in one cold grey
  return mix(dull,col,print.w);}
void main(){
  if(hole.z>0.&&all(greaterThan(cp,hole.xy))&&all(lessThan(cp,hole.xy+hole.zw))) discard;
  vec2 uv=cp/size; float m=max(length(fwidth(cp))*.7071,1e-4), aa=.6*m;        // card px per screen px
  float grime=0.;                                                       // a used page: the worn corner is rounded and frayed, the edges are grey with handling
  if(wear.y>0.){vec2 c0=cornerP(wear.x), dr=sign(size*.5-c0), cc=c0+dr*wear.y, q=(cp-c0)*dr;
    if(q.x<wear.y&&q.y<wear.y){float fr=(vnoise(cp*.45+seed)-.5)*2.4+(vnoise(cp*1.9)-.5)*1.0; if(length(cp-cc)>wear.y+fr) discard;}
    float e=min(min(cp.x,size.x-cp.x),min(cp.y,size.y-cp.y));
    grime=wear.w*(.75*exp(-e/11.)+.9*exp(-length(cp-c0)/(wear.y*3.5)))*(.55+.45*vnoise(cp/13.+seed));}
  // a screen: rounded glass in a dark bezel
  bool bez=false;
  if(scr.w>0.){vec2 c=(reg.xy+reg.zw)*.5, h=(reg.zw-reg.xy)*.5; float rr=min(h.x,h.y)*.16; vec2 d=abs(cp-c)-h+rr; if(length(max(d,0.))>rr) discard;
    bez=any(lessThan(cp,crop.xy))||any(greaterThan(cp,crop.zw));}
  // ink: the coverage map far away, its distance field near, the close-up field closest
  vec4 cv=texture(cov,uv); vec2 sd=texture(sdf,uv).rg;
  float near=1.-smoothstep(.35,.9,m*covS);
  float grow=hRelief>0.?.46:0.;                                         // ink stands up: its walls are ink too
  float ink=mix(cv.r,smoothstep(-aa,aa,sd.r+grow),near), dink=mix(cv.g,smoothstep(-aa,aa,sd.g),near);
  float e=1./sdS, sdv=sd.r;
  vec2 gs=vec2(sdC(cp+vec2(e,0))-sdC(cp-vec2(e,0)),sdC(cp+vec2(0,e))-sdC(cp-vec2(0,e)))/(2.*e)*near;
  float hk=0.;
  if(hOn>0.){vec2 u=huv(cp); vec2 q=min(u,1.-u)*hbox.zw; hk=smoothstep(0.,2.,min(q.x,q.y));}
  if(hk>0.){float h=hsd(cp), eh=.035; ink=mix(ink,smoothstep(-aa,aa,h+grow),hk); sdv=mix(sdv,h,hk);
    vec2 gh=vec2(hsd(cp+vec2(eh,0))-hsd(cp-vec2(eh,0)),hsd(cp+vec2(0,eh))-hsd(cp-vec2(0,eh)))/(2.*eh); gs=mix(gs,gh,hk);}
  // a lifted word is only its ink; where its letters open, the land shows through them
  float wn=0.;
  if(flt.w>0.){float bodyT=win.z>0.?min(0.,win.x-.7):0.; if(sd.r<bodyT) discard; ink=1.; if(win.z>0.) wn=smoothstep(win.x-.25,win.x+.25,sd.r);}
  // words lifted off this paper leave only a faint impression
  float gh=0.;
  for(int i=0;i<nlift;i++) if(liftK[i].x>0.&&boxD(cp,lift[i])<0.) gh=max(gh,sat(liftK[i].x*peelF(liftP[i],cp.x)/3.));
  ink*=1.-.94*gh; gs*=1.-.94*gh;
  // the bars: square, flat and solid, from their rectangles at any distance
  float bar=0.; for(int i=0;i<nbars;i++) bar=max(bar,smoothstep(aa,-aa,boxD(cp,bars[i])));
  if(flt.w>0.) bar=0.;
  // paper: fibre at two scales, a slow mottle; the photo slot
  float f1=texture(fib,cp/38.).r, f2=texture(fib,cp/170.+.37).g, mot=vnoise(cp/90.);
  vec3 paper=paperC*(.90+.10*f1+.06*f2+.05*mot); paper=mix(paper,paper*vec3(.80,.75,.66),sat(grime));
  float ph=0.; vec3 phc=vec3(0);
  if(photo.z>0.){ph=smoothstep(aa,-aa,boxD(cp,vec4(photo.xy,photo.xy+photo.zw))); vec2 pu=(cp-photo.xy)/photo.w;
    phc=photoCol(pu*.9); float dots=.5+.5*cos(6.2832*(pu.x+pu.y)*photo.w/3.4)*cos(6.2832*(pu.x-pu.y)*photo.w/3.4);
    phc*=mix(1.,.72+.56*dots,1.-smoothstep(.15,.5,m));}               // its print screen shows only up close
  vec3 A=mix(paper,phc*(.55+.20*f1),ph);
  vec3 inkC=vec3(.014,.013,.017), dateC=vec3(.03,.055,.36);
  A=mix(A,dateC,dink); A=mix(A,inkC,ink*inkK); A=mix(A,vec3(.004,.004,.005),bar);
  if(bez) A=vec3(.010,.010,.013);
  // normal: the sheet's surface, the ink's printed body, a fibre tooth
  vec3 s0=place(cp), Ts=normalize(place(cp+vec2(1,0))-s0), Bs=normalize(s0-place(cp+vec2(0,1))), Ns=normalize(cross(Ts,Bs));
  float sh=relief*(inkH(sdv+.03)-inkH(sdv-.03))/.06;
  vec2 gp=gs*sh*sat(1.-ph)+vec2(f1-texture(fib,(cp+vec2(.7,0))/38.).r,f1-texture(fib,(cp+vec2(0,.7))/38.).r)*paperK*(1.-.75*max(ink,bar));
  if(scr.w>0.) gp=vec2(0);
  mat3 M3=mat3(model); vec3 N=normalize(M3*normalize(Ns-Ts*gp.x+Bs*gp.y)), V=normalize(eye-wp);
  if(dot(N,V)<0.)N=-N;
  // shadows on the key: the ink's own, cast across the paper by the low key; the lifted words'
  float shade=1.;
  if(shK>0.&&hk>0.){vec2 d2=normalize(vec2(keyS.x,-keyS.y)); float tanE=keyS.z/max(length(keyS.xy),1e-3), h0=relief*inkH(sdv), L=relief/tanE*1.3;
    for(int i=1;i<=14;i++){float s=L*pow(float(i)/14.,1.4); float hq=relief*inkH(hsd(cp+d2*s)); shade=min(shade,1.-.85*sat((hq-h0-s*tanE)/(.12*relief)));}}
  for(int i=0;i<nlift;i++){vec4 k=liftK[i]; if(k.x<=0.) continue;
    vec3 Ls=normalize(keyS); float v=k.z-cp.y, x=cp.x, y=cp.y;
    for(int it=0;it<3;it++){float f=peelF(liftP[i],x), a=k.y*f, Z=k.x*f+v*sin(a), s=Z/max(Ls.z,.05); x=cp.x+s*Ls.x; float Yw=-cp.y+s*Ls.y; v=(k.z+Yw)/max(cos(a),.2); y=k.z-v;}
    if(boxD(vec2(x,y),lift[i])>1.5) continue;
    float f=peelF(liftP[i],x), Z=k.x*f+(k.z-y)*sin(k.y*f), soft=.35+.09*Z;
    shade=min(shade,1.-.78*smoothstep(-soft,soft,sdC(vec2(x,y)))*sat(k.x*f/1.2));}
  float pk=mix(pool.w,1.,exp(-dot(cp-pool.xy,cp-pool.xy)/(pool.z*pool.z))), pf=mix(poolF.w,1.,exp(-dot(cp-poolF.xy,cp-poolF.xy)/(poolF.z*poolF.z)));
  vec3 kD=keyD; float la=1.;
  if(lamp.w>0.){vec3 Lv=lamp.xyz-wp; float dl=length(Lv); kD=Lv/dl; la=lamp.w/(dl*dl)*smoothstep(lampD.w,lampD.w+.12,dot(-kD,lampD.xyz));}
  float kd=max(dot(N,kD),0.)*shade*pk*la, fd=max(dot(N,fillD),0.)*pf;
  float gloss=mix(mix(.05,.55,ink*inkK),.10,bar), hard=mix(12.,70.,max(ink,bar));      // the bars are matte black: they never take a colour
  if(bez){gloss=.7; hard=90.;} else if(scr.w>0.){gloss=.25; hard=140.;}
  vec3 c=A*(keyC*kd+fillC*fd+amb)+keyC*pow(max(dot(N,normalize(kD+V)),0.),hard)*gloss*shade*pk*la
        +fillC*pow(max(dot(N,normalize(fillD+V)),0.),hard*.6)*gloss*.4*pf;
  vec3 em=vec3(0);
  // a screen's own light: the card it shows, in light; its ink and bars stay dark
  if(scr.w>0.&&!bez){vec3 S=mix(scr.rgb*(.92+.08*f2),vec3(.012,.014,.03),max(ink,dink*.85)); S=mix(S,phc*1.25,ph); S=mix(S,vec3(.002),bar);
    c*=.10; em+=S*scr.w;}
  // her bar heats from inside; its light falls on the paper round it, never on the ink
  if(heat.y>0.||heat.w>0.||heat.z>0.){
    vec2 hc=(hero.xy+hero.zw)*.5, hh=(hero.zw-hero.xy)*.5; float inside=smoothstep(aa,-aa,boxD(cp,hero));
    vec2 q=(cp-hc)/hh; float r=length(q*vec2(1.,.55)), n=vnoise(cp*.11+seed*3.), n2=vnoise(cp*.37-seed);
    float R=heat.x*1.50+(n-.5)*.12*sat(heat.x*4.);
    float fill=(.18*sat(heat.x*3.)+.82*smoothstep(R,R-.45,r))*inside, band=exp(-pow((r-R)/.12,2.))*inside*(1.-sat(heat.x*1.15-.15));
    float edge=exp(-pow(boxD(cp,hero)/max(1.2,1.6*m),2.));
    float core=.58+.55*exp(-r*r*1.8);
    float I=(fill*core*(.93+.07*n+.04*n2)+band*.7)*heat.y;
    c=mix(c,c*.02,fill); em+=hot(I)*I*(1.+1.4*(1.-smoothstep(.15,.85,I)))+sig*edge*heat.w*1.6;   // half lit it glows deep red-orange, never brown
    vec2 qn=clamp(cp,hero.xy,hero.zw), dv=qn-cp; float dl=length(dv);
    vec3 Ls=normalize(M3*vec3(dv.x,-dv.y,5.)); float ndl=max(dot(N,Ls),0.);
    float fall=1.45/(1.+pow(dl/30.,2.))+.62/(1.+pow(dl/180.,2.));
    em+=A*hot(heat.z)*heat.z*(.30+1.6*ndl)*fall*(1.-inside)*(1.-.94*max(ink*inkK,bar));
  }
  // her line: a filament of the same light, run out from the bar
  if(nline>1&&lineK.y>0.){
    float d=1e9, hd=1e9;
    for(int i=0;i<nline-1;i++){float k=sat(lineK.x-float(i)); if(k<=0.)break; vec2 a=line[i].xy, b=mix(a,line[i+1].xy,k); d=min(d,segD(cp,a,b)); if(k<1.){hd=length(cp-b);}}
    float w=lineK.z, core=smoothstep(w+aa,w-aa,d);
    float fall=1.2/(1.+pow(d/(w*4.),2.))+.40/(1.+pow(d/60.,2.));
    c=mix(c,c*.15,core); em+=sig*lineK.y*(core*1.25+exp(-pow(hd/(w*2.5),2.))*1.6)+A*sig*lineK.y*fall*(1.-.94*max(ink*inkK,bar));
  }
  // light coming up through the paper from behind: dusk, lamp gold near through rose to blue-violet far; fibre shows in it, ink stops it
  if(glowK>0.){vec2 q=(cp-glowR.xy)/glowR.zw; float rr=length(q*2.-1.); float k=glowK*sat(1.-rr*rr);
    float s=sat((cp.x-glowL.x)/glowL.y-.30*(q.y-.5));
    vec3 gc=s<.5?mix(glowA,glowB,smoothstep(0.,.5,s)):mix(glowB,glowC,smoothstep(.5,1.,s));
    gc=mix(vec3(dot(gc,vec3(.30,.55,.15))),gc,.66);                    // less chroma: dusk, not candy
    float fm=texture(fib,cp/16.+.21).r, fs=texture(fib,cp/55.+.63).g;   // fibre, not cloud
    c+=gc*k*(1.-.42*s)*(.80+.20*(fm-.5)+.10*(fs-.5)+.10*(f1-.5))*(1.-.985*ink)*(1.-bar);}
  // light on contact: the edge charges, then falls away
  if(rim.w>0.){float d=min(min(cp.x-reg.x,reg.z-cp.x),min(cp.y-reg.y,reg.w-cp.y)); em+=rim.rgb*rim.w*(exp(-d/(2.5+2.*m))+.22*exp(-d/45.));}
  // a lifted word's letters opening onto the land: the land below, seen through them, and a lit cut edge
  if(win.z>0.&&flt.w>0.){vec3 Lc=texture(land,gl_FragCoord.xy/scrn).rgb*win.z; float cut=exp(-pow((sd.r-win.x)/.35,2.))*(1.-wn);
    c=mix(c,vec3(0),wn); em=mix(em,Lc,wn)+vec3(1.,.86,.62)*cut*.55*win.z;}
  o=vec4(c*dim+em*emK,dot(wp-eye,camF));
  ov=(q1.xy/q1.w-q0.xy/q0.w)*.5*scrn;
}
#endif
