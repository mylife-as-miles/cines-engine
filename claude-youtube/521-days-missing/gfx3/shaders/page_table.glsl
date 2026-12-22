#version 450
// The table the printed page lies on at night (v2-09-05): dark wood under one weak lamp, dust in its light, the air in its beam.
// Compiled four ways. TABLE: the wood (light and view depth for the lens pass, motion on screen). DUST: motes, as soft discs
// already the size the lens makes them (placed on screen by the shot), added to the light. HAZE: the lamp's light scattered
// by the air along each view ray up to the first surface, added to the picture before the lens pass.
// World units are card px (a page is 900 wide); z is up; the lamp is a point with a shade (lamp, lampD), as in page.glsl.
float sat(float v){return clamp(v,0.,1.);}
#ifdef TABLE_VERT
uniform mat4 cam, camP, camN; uniform vec4 box; uniform float tz;
in vec2 g; out vec3 wp; out vec4 q0, q1;
void main(){wp=vec3(mix(box.xy,box.zw,g),tz); gl_Position=cam*vec4(wp,1.); q0=camP*vec4(wp,1.); q1=camN*vec4(wp,1.);}
#endif
#ifdef TABLE_FRAG
in vec3 wp; in vec4 q0, q1;
layout(location=0) out vec4 o; layout(location=1) out vec2 ov;
uniform vec3 eye, camF; uniform vec2 scrn;
uniform vec4 lamp, lampD; uniform vec3 keyC, fillD, fillC, amb; uniform vec4 poolW;   // the lamp; a cold window light and where it falls (world x, y, r, floor)
uniform vec4 cards[4], cardsR[4]; uniform int ncards;                                  // pages lying on it: centre, half size; their turn (rad), how high their edges stand
uniform float grainA, wseed;                                                           // the grain's direction (rad); which boards
float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+wseed*13.1)*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5; for(int i=0;i<4;i++){s+=a*vn(p); p=p*2.03+vec2(1.7,9.2); a*=.5;} return s;}
float boxD(vec2 p, vec2 h){vec2 d=abs(p)-h; return length(max(d,0.))+min(max(d.x,d.y),0.);}
// walnut boards: growth rings drawn out along the grain, streaks, pores, the joints; the varnish worn in patches
vec3 wood(vec2 p, out float gl, out float bump){
  float ca=cos(grainA), sa=sin(grainA); vec2 r=vec2(ca*p.x+sa*p.y,-sa*p.x+ca*p.y);
  float pw=540., k=floor(r.y/pw), v=r.y-k*pw;
  vec2 q=vec2(r.x+h21(vec2(k,3.1))*5000.,v+k*37.);
  float warp=fbm(vec2(q.x*.0009,q.y*.004))*110.+fbm(vec2(q.x*.004,q.y*.02))*12.;
  float ring=fract((q.y+warp)/26.), late=smoothstep(.50,.92,ring)*(1.-smoothstep(.92,1.,ring));
  float streak=fbm(vec2(q.x*.0016,q.y*.12)), pores=smoothstep(.80,.93,vn(vec2(q.x*.09,q.y*1.7)));
  vec3 base=mix(vec3(.040,.022,.012),vec3(.058,.033,.017),h21(vec2(k,7.)));
  vec3 c=base*(.78+.40*streak)*(1.-.38*late)*(1.-.32*pores);
  float seam=smoothstep(3.5,.6,min(v,pw-v)); c*=1.-.80*seam;
  gl=(1.-.65*smoothstep(.35,.70,fbm(vec2(q.x*.0012,q.y*.008)+5.)))*(1.-seam);
  bump=(late-.5)*.03+(v<4.?-.35:v>pw-4.?.35:0.);
  return c;}
// fine scratches in the varnish: short straight lines, one or none to a cell
float scratches(vec2 p){
  float s=0.; vec2 cell=floor(p/64.);
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){vec2 c=cell+vec2(i,j); float h=h21(c*1.7+.3); if(h<.66) continue;
    vec2 a=(c+vec2(h21(c+.1),h21(c+.2)))*64.; float an=h21(c+.3)*6.2832; vec2 d=vec2(cos(an),sin(an)); float L=18.+h21(c+.4)*110.;
    vec2 pa=p-a; float t=clamp(dot(pa,d),0.,L); float e=length(pa-d*t); s=max(s,exp(-e*e/.45)*(.35+.65*h21(c+.5)));}
  return s;}
void main(){
  float gl, bp; vec3 alb=wood(wp.xy,gl,bp);
  float ca=cos(grainA), sa=sin(grainA); vec3 N=normalize(vec3(-sa*bp,ca*bp,1.)), V=normalize(eye-wp);
  vec3 Lv=lamp.xyz-wp; float dl=length(Lv); vec3 L=Lv/dl; float la=lamp.w/(dl*dl)*smoothstep(lampD.w,lampD.w+.12,dot(-L,lampD.xyz));
  // the pages on it: a soft dark round their edges where they touch, and the lamp's shadow of their raised edges
  float occ=1., sh=1.;
  for(int i=0;i<ncards;i++){vec4 C=cards[i]; float a=cardsR[i].x; mat2 Rm=mat2(cos(a),-sin(a),sin(a),cos(a));
    vec2 q=Rm*(wp.xy-C.xy); float d=max(boxD(q,C.zw),0.);
    occ*=1.-.50*exp(-d/4.)-.22*exp(-d/26.);
    vec2 sl=Rm*(L.xy/max(L.z,.08))*cardsR[i].y; sh=min(sh,smoothstep(-1.5,2.5,boxD(q+sl,C.zw)));}
  float kd=max(dot(N,L),0.)*la*sh;
  vec3 H=normalize(L+V); float nh=max(dot(N,H),0.);
  float sp=(pow(nh,mix(25.,140.,gl))*mix(.012,.050,gl)+scratches(wp.xy)*pow(nh,5.)*.022)*la*sh;
  float pf=mix(poolW.w,1.,exp(-dot(wp.xy-poolW.xy,wp.xy-poolW.xy)/(poolW.z*poolW.z)));
  vec3 c=alb*(keyC*kd+fillC*max(dot(N,fillD),0.)*pf+amb)*occ+keyC*sp+fillC*pow(max(dot(N,normalize(fillD+V)),0.),30.)*.015*gl*pf;
  o=vec4(c,dot(wp-eye,camF)); ov=(q1.xy/q1.w-q0.xy/q0.w)*.5*scrn;
}
#endif
#ifdef DUST_VERT
uniform vec2 scrn;
in vec3 p; in vec2 k; in float r; in vec3 col; out vec2 kk; out vec3 cc; out float rr;
void main(){kk=k; cc=col; rr=r; gl_Position=vec4(p.xy+k*(r+1.)*2./scrn,p.z,1.);}
#endif
#ifdef DUST_FRAG
in vec2 kk; in vec3 cc; in float rr; layout(location=0) out vec4 o;
void main(){
  float d=length(kk)*(rr+1.)/max(rr,.5);                                    // in units of the disc's radius
  float disc=smoothstep(1.,.80,d)*(.88+.12*d), dot_=exp(-d*d*2.2);           // out of focus a lens disc with a faint rim; in focus a point
  float a=mix(dot_,disc,smoothstep(1.2,3.,rr));
  o=vec4(cc*a,0.);
}
#endif
#ifdef HAZE
in vec2 uv; layout(location=0) out vec4 o;
uniform sampler2D sc; uniform vec3 fwd, rt, upv, eyeH; uniform float lens, aspect, hazeK, hseed; uniform vec3 hazeC; uniform vec4 lamp, lampD;
void main(){
  vec4 s=texture(sc,uv); vec2 q=uv*2.-1.; vec3 d=fwd*lens+rt*q.x*aspect+upv*q.y; float dn=length(d); d/=dn;
  float T=min(s.a*dn/lens,30000.);                                         // the view depth as a distance along the ray
  vec3 m=lamp.xyz-eyeH; float t0=dot(m,d), h=sqrt(max(dot(m,m)-t0*t0,1.));
  float a0=atan(-t0/h), a1=atan((T-t0)/h), j=fract(sin(dot(uv,vec2(12.9898,78.233))+hseed)*43758.5453), acc=0.;
  for(int i=0;i<12;i++){float th=mix(a0,a1,(float(i)+j)/12.); vec3 pp=eyeH+d*(t0+h*tan(th));    // samples spaced as the light falls off
    acc+=smoothstep(lampD.w,lampD.w+.12,dot(normalize(pp-lamp.xyz),lampD.xyz));}
  o=vec4(s.rgb+hazeC*hazeK*lamp.w*acc/12.*(a1-a0)/h,s.a);
}
#endif
