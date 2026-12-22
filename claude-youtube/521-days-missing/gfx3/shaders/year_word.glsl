// A month's name: thick cut letters, each hinged at its foot, standing up out of the road. WORDV / WORDF
uniform vec3 wO, wX, wU, wN, faceC, sideC; uniform float wS, wP, wP2, wSplit, wCount, cold, pile, shOn;   // letters from wSplit on follow wP2; pile: how much snow lies on the edges
#ifdef WORDV
in vec3 g, gn; in vec2 gt; in float gi; out vec3 wp, N; out vec2 st; out float zz; flat out float face;
float back(float x){ x=sat(x); float c=1.35; float y=x-1.; return 1.+(c+1.)*y*y*y+c*y*y; }
void main(){ float q=gi<wSplit?sat(wP*1.7-.7*gi/max(1.,min(wSplit,wCount)-1.)):sat(wP2*1.7-.7*(gi-wSplit)/max(1.,wCount-wSplit-1.)); bool cap=gt.y<-1.; float an=-(1.-back(q))*PI*.5; float c=cos(an), s=sin(an); vec3 p=g, n=gn; if(cap){ float gr=sat(pile*1.5-.5*hash(floor(g.x*7.)+gi*3.)); p.z+=gt.x*.085*smoothstep(0.,1.,gr); p.y*=.86+.14*gr; n=normalize(n); q*=step(.004,pile); }
  p.yz=vec2(p.y*c-p.z*s,p.y*s+p.z*c); n.yz=vec2(n.y*c-n.z*s,n.y*s+n.z*c); p*=wS*smoothstep(0.,.05,q); p.z+=-.0;
  wp=wO+wX*p.x-wN*p.y+wU*p.z; N=wX*n.x-wN*n.y+wU*n.z; st=gt; zz=g.z; face=cap?2.:abs(gn.y)>.5?1.:0.; gl_Position=cam*vec4(wp,1.); gl_ClipDistance[0]=wp.z-waterZ+.02; }
#endif
#ifdef WORDF
in vec3 wp, N; in vec2 st; in float zz; flat in float face; uniform sampler2D sdfT; uniform int depthOnly; uniform float emis; out vec4 o;
void main(){ float d=1.; bool fr=face>.5&&face<1.5; if(fr){ d=texture(sdfT,st).r; if(d<0.)discard; } if(depthOnly==1){o=vec4(1.);return;}
  vec3 V=normalize(eye-wp), n=normalize(N); vec3 A; float rough=.33;
  float g1=nz(wp.xz*.4+wp.y*.3), g2=nz(wp.xz*2.1+wp.y);
  if(fr){ vec2 e=1.5/vec2(textureSize(sdfT,0)); vec2 gr=vec2(texture(sdfT,st+vec2(e.x,0.)).r-texture(sdfT,st-vec2(e.x,0.)).r,texture(sdfT,st-vec2(0.,e.y)).r-texture(sdfT,st+vec2(0.,e.y)).r);
    float b=smoothstep(.034,.004,d); float l=length(gr); vec3 w=l>1e-5?-(wX*gr.x+wU*gr.y)/l:vec3(0.); n=normalize(n+w*b*1.15); A=faceC*(.93+.10*g1); }
  else if(face>1.5){ A=vec3(.86,.94,1.06); rough=.85; n=normalize(n+vec3(g2-.5,g1-.5,0.)*.35); }
  else A=sideC*(.85+.3*g1);
  float sn=cold*smoothstep(.45,.8,N.z+.25*(g2-.5)); A=mix(A,vec3(.90,.95,1.02),sn); rough=mix(rough,.7,sn);
  float sh=mix(1.,shade(wp,n),shOn), ao=mix(.45,1.,smoothstep(-.02,.22,zz)); vec3 C=lit(A,n,V,wp,rough,.05,ao,sh)+A*(face>1.5?emis*.15:emis)*(.35+.65*sat(dot(n,normalize(V+vec3(0.,0.,.5))))); o=safe(vec4(air(C,wp)*exposure,1.)); }
#endif
