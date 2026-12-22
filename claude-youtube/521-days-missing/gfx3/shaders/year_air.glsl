// Sky, water, and what is in the air of each season. SKY / WATERV WATERF / FLAKEV FLAKEF
#ifdef SKY
in vec2 uv; out vec4 o; uniform vec3 fwd, rt, upv; uniform float lens, aspect, stars;
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*q.x*aspect+upv*q.y); vec3 c=sky(d);
  if(stars>0.&&d.z>0.){ vec2 u=d.xy/(1.+d.z)*60.; vec2 i=floor(u), f=fract(u)-.5; float h=hash(i.x*17.+i.y*131.); vec2 j=vec2(hash(h*91.),hash(h*57.))-.5; c+=stars*step(.86,h)*smoothstep(.055,.0,length(f-j*.7))*vec3(.7,.8,1.2)*(.3+2.*fract(h*77.))*smoothstep(.05,.4,d.z); }
  o=vec4(c*exposure,1.); }
#endif
#ifdef WATERV
in vec2 g; out vec3 wp; uniform float far_; void main(){ wp=vec3(eye.xy+g*far_,waterZ); gl_Position=cam*vec4(wp,1.); gl_ClipDistance[0]=1.; }
#endif
#ifdef WATERF
in vec3 wp; out vec4 o; uniform sampler2D reflT; uniform vec2 res; uniform vec3 body, lampP; uniform float gloss, wsh, lastK;
void main(){ vec3 v=wp-eye; float dist=length(v); vec3 V=-v/dist; vec2 p=wp.xy; float amp=calm*mix(1.,.12,ice)/(1.+dist*.020);
  vec2 a=p*.034+time*vec2(.010,.006), b=p*.083-time*vec2(.013,-.008), c=p*.31+time*vec2(.02,.03);
  vec2 s=vec2(nz(a)-nz(a+vec2(.013,0.)),nz(a+.37)-nz(a+.37+vec2(0.,.013)))*3.2+vec2(nz(b)-nz(b+vec2(.013,0.)),nz(b+.37)-nz(b+.37+vec2(0.,.013)))*1.5+vec2(nz(c+.11)-.5,nz(c+.7)-.5)*.10; s*=amp;
  vec3 n=normalize(vec3(s,1.)); float F=gloss+(1.-gloss)*pow(max(0.,1.-max(.02,dot(n,V))),5.);
  vec2 su=gl_FragCoord.xy/res+vec2(dot(s,vec2(1.,.3))*.10,dot(s,vec2(.2,1.))*.22)/(1.+dist*.01); vec3 R=texture(reflT,clamp(su,.002,.998)).rgb;
  float sh=mix(1.,shade(wp,vec3(0.,0.,1.)),wsh); vec3 B=body*(.55+.9*nz(p*.011+.2))+deep*.3; 
  if(ice>0.){ float k=nz(p*.05), cr=abs(nz(p*.027+.4)-.5), c2=abs(nz(p*.09+.1)-.5); vec3 I=mix(vec3(.10,.22,.46),vec3(.42,.62,.88),smoothstep(.35,.8,k)); I=mix(I,vec3(.85,.95,1.05),max(smoothstep(.012,.0,cr),.6*smoothstep(.010,.0,c2))*.8); B=mix(B,I*(skyM*1.1+sunC*sun.z*sh),ice*.8); }
  else B*=skyM*1.3+sunC*sun.z*sh*1.2;
  if(lastK>0.){ vec3 l=lampP-wp; float d2=dot(l,l); B+=vec3(1.,.205,.012)*lastK*.9*(.5+.8*nz(p*.21+s*2.))/(1.+d2*.10); }      // the lit day on the water
  vec3 H=normalize(V+sun); float sp=pow(max(0.,dot(n,H)),mix(420.,900.,ice)); vec3 C=air(B,wp)*exposure*(1.-F)+R*F+sunC*sp*sh*5.*exposure*exp(-dist*haze*.6);
  o=vec4(mix(C,air(vec3(0.),wp)*exposure,0.),1.); if(dist>180.){ o.rgb=mix(o.rgb,skyB(normalize(vec3(v.xy,.01)))*exposure,.72*smoothstep(180.,2200.,dist)); } o=safe(o); }
#endif
#ifdef FLAKEV
in vec2 g; out vec3 wp, N; out vec2 st; flat out float kind, hh; uniform vec4 kinds; uniform vec3 box, ctr, wind; uniform float size, amount, quiet; uniform int soft; uniform vec3 camR, camU; uniform vec4 qz[3]; uniform float qw[3];
void main(){ float i=float(gl_InstanceID); vec3 h=vec3(hash(i),hash(i+.31),hash(i+.67)); float w=hash(i+.13); hh=hash(i+.47);
  vec3 c=h*box+wind*(.6+.8*w)*time+vec3(sin(time*1.7+h.x*40.),cos(time*1.4+h.y*40.),.6*sin(time*2.1+h.z*40.))*.22; c=ctr+mod(c-ctr+box*.5,box)-box*.5;
  // kinds: cumulative shares of leaf, petal, chaff, (rest: none)
  kind=w<kinds.x?0.:w<kinds.y?1.:w<kinds.z?2.:3.; float on=(soft==1?step(w,amount):step(w,kinds.z)); float d=length(c-eye); float s=size*(.55+.9*hh)*on*smoothstep(1.1,2.2,d)*smoothstep(box.x*.52,box.x*.40,length(c.xy-ctr.xy));
  if(quiet>0.&&s>1e-4){ vec4 q=cam*vec4(c,1.), u=cam*vec4(c+camU*s*1.3,1.); if(q.w>.05&&u.w>.05){ vec2 p=q.xy/q.w; float r=length(u.xy/u.w-p);      // near the end of a hold nothing flies between the lens and the letters
    for(int j=0;j<3;j++) if(q.w<qw[j]){ vec2 e=max(qz[j].xy-p,p-qz[j].zw); s*=1.-quiet*(1.-smoothstep(0.,.07,max(e.x,e.y)-r)); } } }
  if(soft==1){ s*=.55; wp=c+(camR*g.x+camU*g.y)*s; N=-normalize(c-eye); st=g; }
  else { float y=g.y, wd=kind<.5?pow(max(0.,sin(PI*(y*.5+.5))),.8)*.52:kind<1.5?pow(max(0.,sin(PI*(y*.42+.55))),.6)*.62:.13; vec3 l=vec3(g.x*wd,y,(g.x*g.x*.35-y*y*.45)*(kind<1.5?.8:.2)); vec3 n=normalize(vec3(-g.x*.6,y*.8,1.));
    float a=time*(2.+4.*h.x)+h.y*20., b=time*(1.5+3.*h.z)+h.x*20.; mat2 A=mat2(cos(a),sin(a),-sin(a),cos(a)), B=mat2(cos(b),sin(b),-sin(b),cos(b)); l.xz=A*l.xz; l.xy=B*l.xy; n.xz=A*n.xz; n.xy=B*n.xy; wp=c+l*s; N=n; st=g; }
  gl_Position=cam*vec4(wp,1.); gl_ClipDistance[0]=wp.z-waterZ; if(s<1e-4)gl_Position=vec4(2.,2.,2.,1.); }
#endif
#ifdef FLAKEF
in vec3 wp, N; in vec2 st; flat in float kind, hh; uniform int soft; uniform vec3 softC, leafA, leafB, leafC, petA, petB, chaffC; out vec4 o;
void main(){ vec3 V=normalize(eye-wp); if(soft==1){ float r=length(st); float a=smoothstep(1.,.15,r); a*=a; vec3 C=softC*(skyM*.9+sunC*(.28+.9*pow(max(0.,-dot(V,sun)),4.))); o=vec4(air(C,wp)*exposure,1.)*a*.9; return; }
  vec3 A=kind<.5?(hh<.40?leafA:hh<.72?leafB:leafC)*(.8+.5*fract(hh*13.)):kind<1.5?mix(petA,petB,hh):chaffC; A*=1.-.35*smoothstep(.10,.0,abs(st.x))*step(kind,.5); vec3 n=normalize(N); float nl=dot(n,sun); float vs=sign(dot(n,V)); float f=max(0.,nl*vs), t=max(0.,-nl*vs);
  vec3 C=A*(mix(skyM,skyH,.5)*1.0+sunC*f+sunC*t*vec3(.95,.85,.6)*.9)+sunC*pow(max(0.,dot(normalize(V+sun),n*vs)),40.)*.35; o=safe(vec4(air(C,wp)*exposure,1.)); }
#endif
