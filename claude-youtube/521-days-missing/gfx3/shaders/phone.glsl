#version 450
// The second phone. The wool, the phone and all of its light are three renders of one frame (display off, display white, display's
// orange); this mixes them per pixel, so what lights up in the glass is what lights the blanket. Plane space: metres, x across the
// display, y up it, z out of the glass. Bars and arcs stand on the glass as light.
in vec2 uv; out vec4 o;
uniform sampler2D pDark, pOn, pSig;
uniform vec3 eye, fwd, rt, upv; uniform float lens, aspect;                         // our camera
uniform vec3 pEye, pFwd, pRt, pUp; uniform float pLens, pAsp;                        // the camera the plates were rendered with
uniform vec2 hs; uniform float drop, onK, sigK, reach, gain, amb;                    // display half size, glass to wool, light levels
uniform vec4 bar[4];                                                                  // height now, lit part 0-1, outline, x
uniform vec4 ring[8];                                                                 // radius, width, strength, tint 0 cool - 1 signal
uniform vec4 dotK, arcK; uniform float glyphA; uniform vec2 gx, go;                         // dot: height, radius, light, tint | arcs 1-3 drawn 0-1, light | glyph's right and its foot, in the plane
const vec3 SIG=vec3(1.,.30,.03), COOL=vec3(.36,.76,1.);
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
float sat(float x){return clamp(x,0.,1.);}
float rbox(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
vec2 plate(vec3 p){vec3 d=p-pEye;float z=dot(d,pFwd);return vec2(dot(d,pRt)/z*pLens/pAsp,-dot(d,pUp)/z*pLens)*.5+.5;}   // the pictures' first row is the top
bool slab(vec3 ro,vec3 rd,vec3 c,vec3 h,out float t0,out float t1){vec3 i=1./rd,a=(c-h-ro)*i,b=(c+h-ro)*i,lo=min(a,b),hi=max(a,b);t0=max(max(lo.x,lo.y),lo.z);t1=min(min(hi.x,hi.y),hi.z);return t1>max(t0,0.);}
float edges(vec3 p,vec3 h,float w){vec3 d=h-abs(p);float a=min(d.x,min(d.y,d.z)),c=max(d.x,max(d.y,d.z)),b=d.x+d.y+d.z-a-c;return 1.-smoothstep(w*.4,w,b);}
// everything that stands on the glass, seen along one ray (glyph space: x along gx, y away from us, z up)
vec3 glyph(vec3 ro,vec3 rd,float soft){ ro.xy-=go;
  vec3 a=vec3(dot(ro.xy,gx),dot(ro.xy,vec2(-gx.y,gx.x)),ro.z), d=vec3(dot(rd.xy,gx),dot(rd.xy,vec2(-gx.y,gx.x)),rd.z); vec3 E=vec3(0.);
  float tp=-a.y/d.y; vec2 q=tp>0.?vec2(a.x+d.x*tp,a.z+d.z*tp):vec2(9.);              // where the ray meets the glyph's own upright plane
  for(int i=0;i<4;i++){ float H=bar[i].x; if(H<.0006)continue; vec3 h=vec3(.0056,.0034,H*.5),c=vec3(bar[i].w,0.,H*.5); float t0,t1;
    if(slab(a,d,c,h,t0,t1)){ vec3 p0=a+d*t0-c,p1=a+d*t1-c; float e=edges(p0,h,.00075*soft)+.45*edges(p1,h,.00075*soft); E+=COOL*e*bar[i].z*1.0; }
    float L=H*bar[i].y; if(L>.0004){ vec3 hl=vec3(h.xy-.0007,L*.5),cl=vec3(c.xy,L*.5); if(slab(a,d,cl,hl,t0,t1)){ vec3 p=a+d*t0; E+=COOL*(.85+.55*sat(p.z/.05)+1.3*smoothstep(.0022,.0,L-p.z)); }
      float g=rbox(q-vec2(bar[i].w,L*.5),vec2(h.x,L*.5),.001); E+=COOL*(.34*exp(-max(g,0.)/.0042)+.10*exp(-max(g,0.)/.017)); } }
  if(dotK.z>0.){ vec3 C=mix(COOL,SIG*1.25,dotK.w); float g=length(q-vec2(0.,dotK.x))-dotK.y; E+=dotK.z*(C*mix(2.2,1.5,dotK.w)*smoothstep(.0005*soft,-.0005*soft,g)+C*(.55*exp(-max(g,0.)/.0035)+.16*exp(-max(g,0.)/.016))); }
  for(int k=0;k<3;k++){ float u=k==0?arcK.x:k==1?arcK.y:arcK.z; if(u<=0.)continue; float R=.0135+.0100*float(k); vec2 v=q-vec2(0.,dotK.x); float an=atan(v.x,v.y),A=.80*u;
    float ca=clamp(an,-A,A); float g=length(v-R*vec2(sin(ca),cos(ca)))-.0023; float w=arcK.w; E+=w*(SIG*(1.30*smoothstep(.0005*soft,-.0005*soft,g)+.24*exp(-max(g,0.)/.0022)+.045*exp(-max(g,0.)/.018))+vec3(.35,.20,.05)*smoothstep(-.0009,-.0025,g)); }
  return E*glyphA; }
void main(){
  vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*q.x*aspect+upv*q.y);
  vec3 g=eye+d*(-eye.z/d.z); float ph=rbox(g.xy,hs+.0032,.011), sc=rbox(g.xy,hs,.0085);
  vec3 b=eye+d*(-(eye.z+drop)/d.z); vec3 P=ph<.0?g:b; vec2 s=plate(P);
  vec3 D=lin(texture(pDark,s).rgb), W=lin(texture(pOn,s).rgb), S=lin(texture(pSig,s).rgb); vec3 C;
  float r=max(0.,rbox(b.xy,hs,.02)), far=length(b.xy);
  float ink=smoothstep(.0,-.0006,sc);
  // the wool: its own light first, then the display's, white or orange, in rings that roll out from the phone's edge
  vec3 w=max(W-D,0.)*vec3(.60,1.,1.75), z=max(S-D,0.);          // the display was rendered white; the bars are blue
  float cool=onK, sg=sigK*exp(-r*r/(reach*reach)); vec3 more=vec3(0.); float chill=0.;
  for(int i=0;i<8;i++){ if(ring[i].z<=0.)continue; float u=(r-ring[i].x)/ring[i].y; float e=ring[i].z*(u<0.?exp(-u*u*.55):exp(-u*u*5.)); float a=ring[i].w; cool+=e*(1.-a)*.8; sg+=e*a*.9; more+=e*mix(COOL*.55,SIG*1.5,a); chill+=e*(1.-a); }
  C=D*amb+w*cool+z*sg*1.05+D*more*gain*smoothstep(.0,.05,r)
    +COOL*COOL*chill*dot(D,vec3(.3,.6,.1))*2.0*smoothstep(.0,.03,r);          // the fibres shine a little in the light's own color, or a cool light on yellow wool is only a duller yellow
  // the glass: the window's reflection stays, light stands on it and is mirrored in it
  vec3 gl=D*amb*(1.-.35*sat(sigK)); vec3 m=vec3(d.xy,-d.z); float fr=.16+.55*pow(1.-abs(d.z),3.);
  if(ph<0.) gl+=glyph(g+vec3(0.,0.,1e-5),m,2.6)*fr*.55; 
  gl+=(SIG*.026*sigK*(1.+.7*exp(-dot(g.xy-go,g.xy-go)/.0009))+COOL*.030*onK*(1.+1.2*exp(-dot(g.xy-go,g.xy-go)/.0012)))*ink;
  C=mix(C,gl,ink); C+=glyph(eye,d,1.);
  o=vec4(C,1.); }
