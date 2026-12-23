#version 450
// The two ends of a call, and a third room. Each sheet of glass is a cut through its picture's own view: behind it lies the real room, with the
// people standing free in it. Prints come off the glass and hang on her line.
// SCENE (glass, rooms, prints, floor, air: one ray for each pixel) / LINEV LINEF (her line) / OVER (scene, soft scene, line) / WIPE
uniform mat4 cam; uniform vec3 eye, fwd, rt, upv; uniform float lens, aspect, time, Hpx, focus, apert; uniform vec2 jit, nf;
uniform vec3 dE, dW; uniform float mom;                 // the eye's own travel inside one moment, another part of it for every pixel
uniform vec4 pnC[3], pnS[3]; uniform vec3 pnX[3], pnN[3];     // the sheets: centre, seen or not | half width, half height, k (room metres in one metre here), metres from the lens to the glass | across | into the room
#define PI 3.14159265
const vec3 SIG=vec3(1.,.27,.018);
float sat(float v){return clamp(v,0.,1.);}
float ign(vec2 p){ return fract(52.9829189*fract(dot(floor(p)+5.588238*mom,vec2(.06711056,.00583715))))-.5; }

#ifdef SCENE
in vec2 uv; out vec4 o;
uniform sampler2D noiseT, photoT, farT; uniform sampler2DArray picT, cleanT, maskT;
uniform vec4 pnD[3], pnL[3], pnW[3], pnH[6], vT[3];            // travel, turn | tint while it is dark, gain | the light that spreads in it: from u, v, how far, how bright before | where her line goes through | the plate's lens
uniform vec3 pnA[9], vC[3], bx0[3], bx1[3], so0[8], so1[8]; uniform mat3 vM[3]; uniform ivec4 rg[3]; uniform vec2 fg[6]; uniform float fl, TW, gls;
uniform vec4 qC[3], qX[3], qU[3], qD[3], qA[3], qB[3]; uniform float asp; uniform vec3 lnP;      // prints: centre, half width | across, white border | up, heat | travel, there | turn of the axes, bend, peg
#define NT 44
uniform vec4 tP[NT];                                       // both lines, coarse: position, how lit
#define RW .040
#define TH .055
float J; 
float rr(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
// violet night, blue where we are going, the lights of other houses far out of focus
vec3 air(vec3 d,float b){ float e=asin(clamp(d.z,-1.,1.)), a=atan(d.x,d.y); vec3 c=mix(vec3(.016,.008,.085),vec3(.002,.004,.030),smoothstep(-.05,.70,e));
  c+=vec3(.110,.014,.190)*exp(-e*e/(.040+.05*b))*(.55+.45*cos(a*1.3+.5))+vec3(.002,.075,.150)*exp(-e*e/(.022+.04*b))*exp(-a*a*1.2);
  float n=.6*textureLod(noiseT,vec2(a*.16+.2,e*.42-time*.003),3.5).r+.4*textureLod(noiseT,vec2(a*.42+.7,e*.95+time*.004),3.5).r; c*=.50+1.10*smoothstep(.32,.76,n);
  return c*.68+textureLod(farT,vec2(a/(2.*PI)+.5,(e+.12)/.6872),b*4.5).rgb*(.55+.9*n)*1.15; }
// soft boxes that are only ever seen in glass and gloss
vec3 lamps(vec3 d){ float b=smoothstep(.2,-.3,d.y); vec3 L=vec3(.75,1.05,1.35)*exp(-pow((d.z-.50-.32*d.x)/.085,2.))*smoothstep(-.95,-.3,d.x)*smoothstep(.95,.2,d.x); L+=vec3(.42,.10,1.25)*exp(-pow((d.x-.62+.2*d.z)/.10,2.))*smoothstep(-.35,.15,d.z); L+=vec3(.02,.55,.70)*exp(-pow((d.x+.70-.1*d.z)/.12,2.))*smoothstep(-.4,.1,d.z); return L*b; }
// her line, seen along a ray; and how much of it falls on a point
float glint(vec3 q,vec3 d,float w0,float wz){ float s=0.; for(int i=0;i<NT-1;i++){ float on=tP[i].w; if(on<.01) continue; vec3 A=tP[i].xyz-q, B=tP[i+1].xyz-tP[i].xyz; float bb=dot(B,B), b=dot(d,B), dd=dot(d,A), e=dot(B,A), D=bb-b*b; float u=clamp((b*dd-e)/max(D,1e-4),0.,1.), t=max(0.,dd+u*b); vec3 m=A+B*u-d*t; float w=w0+wz*t, x=dot(m,m)/(w*w); if(t<.02||x>24.) continue; s=max(s,on*(exp(-x)*1.5+.09*exp(-x*.30))/(1.+t*.5)); } return min(s,2.2); }
float near(vec3 p,float k){ float b=1e9, w=0.; for(int i=0;i<NT-1;i++){ if(tP[i].w<.01) continue; vec3 A=p-tP[i].xyz, B=tP[i+1].xyz-tP[i].xyz, m=A-B*clamp(dot(A,B)/max(dot(B,B),1e-5),0.,1.); float r=dot(m,m); if(r<b){ b=r; w=tP[i].w; } } return w*exp(-b*k)/(b*24.+.30); }

vec3 burn(vec3 c,float h){ return min(c*(1.+2.3*h)+vec3(.13,.20,.31)*h,vec3(2.6)); }
vec2 pic(int i,vec3 p){ vec2 T=vec2(vT[i].x,vT[i].x*.5625); return .5+.5*p.xy/(p.z*T)*vec2(1.,-1.)+vec2(0.,vT[i].y); }
// light of her line on a table: lying on it and mirrored in it
vec3 shine(vec3 wp,vec3 R){ return SIG*(glint(wp,R,.020,.10)*.46+min(near(wp,20.),2.)*.10); }
bool slab(vec3 o,vec3 iv,int s,out float n,out float f,out vec3 mn){ vec3 a=(so0[s]-o)*iv, b=(so1[s]-o)*iv, mx=max(a,b); mn=min(a,b); n=max(mn.x,max(mn.y,mn.z)); f=min(mx.x,min(mx.y,mx.z)); return n<f&&f>0.; }
// one ray into a room, in the glass's own axes: x across, y up, z inward
vec3 room(int i,vec3 q,vec3 d,float t0,float px,out float tw){ float k=pnS[i].z; vec3 oc=q*k+vec3(0.,0.,pnS[i].w), ow=vC[i]+vM[i]*oc, dw=vM[i]*d, iv=1./dw, mn; float tp=t0*k, t=tp+.001, n, f, un=1.; bool on=false, top=false; int hs=-1, ts=rg[i].x;
  // what stands nearer than the glass is seen on the glass, as the plate's own lens saw it
  vec3 wg=vM[i]*(oc+d*tp), ig=1./wg; for(int s=rg[i].x;s<rg[i].y;s++) if(slab(vC[i],ig,s,n,f,mn)&&n>0.&&n<un){ un=n; on=true; top=s==ts&&mn.z>=n&&wg.z<0.; }
  if(!on){ vec3 tb=(mix(bx0[i],bx1[i],greaterThan(dw,vec3(0.)))-ow)*iv; t=max(min(tb.x,min(tb.y,tb.z)),tp+.05); for(int s=rg[i].x;s<rg[i].y;s++) if(slab(ow,iv,s,n,f,mn)&&f>tp&&n<t){ top=s==ts&&mn.z>=n&&dw.z<0.; t=max(n,tp+.002); hs=s; } }
  vec3 p=oc+d*t; vec2 u=pic(i,p); float ex=length(max(abs(u-.5)-.5,0.)), lk=px*TW/(2.*vT[i].x), lod=max(0.,log2(lk*t/p.z))+ex*16.; vec3 c=textureLod(cleanT,vec3(clamp(u,.002,.998),float(i)),min(lod,8.)).rgb*exp(-ex*2.);
  // a place that the plate's lens could not see gets no second copy of what stands in front of it: soft light on a wall, the dark under a table (only the third room is seen from so far aside)
  if(!on&&i==2){ vec3 wh=ow+dw*t-vC[i], ih=1./wh; for(int s=rg[i].x;s<rg[i].y;s++) if(s!=hs&&slab(vC[i],ih,s,n,f,mn)&&n<.97){ c=textureLod(cleanT,vec3(clamp(u,.03,.97),float(i)),6.).rgb*(wh.z+vC[i].z<so0[s].z?.09:.75); top=false; break; } }
  if(i==2&&top&&tP[NT-2].w>.01){ vec3 r=vec3(dw.xy,-dw.z)*vM[i], R=pnX[i]*r.x+vec3(0.,0.,r.y)+pnN[i]*r.z, w=p*un; w.z-=pnS[i].w; c+=shine(pnC[i].xyz+(pnX[i]*w.x+vec3(0.,0.,w.y)+pnN[i]*w.z)/k,R); }
  float body=0.; for(int f=rg[i].z;f<rg[i].w;f++){ float tf=(fg[f].x-oc.z)/d.z; if(tf>=t||tf<=tp) continue; vec2 v=pic(i,oc+d*tf); if(v.y>1.&&v.y<1.09) v.y=.998; if(any(greaterThan(abs(v-.5),vec2(.5)))) continue; float l2=max(0.,log2(lk*tf/fg[f].x)); float m=textureLod(maskT,vec3(v,float(i)),l2)[int(fg[f].y)]; if(m<.02) continue; c=mix(c,textureLod(picT,vec3(v,float(i)),l2).rgb,m); body=mix(body,1.,m); if(m>.5){ t=tf; u=v; } }
  float r=length((u-pnW[i].xy)*vec2(1.,.5625)); c*=mix(pnL[i].rgb*pnW[i].w,vec3(1.),1.-smoothstep(pnW[i].z-.34,pnW[i].z,r));
  if(i==1&&fl>.001) c=burn(c,min(fl,1.)*(.55+.45*exp(-dot(u-.51,u-.51)*3.)));
  if(i==0&&fl>.001){ float g=exp(-r*r*26.); c=c*(1.+fl*(.35+2.6*g)*(1.-.80*body))+fl*vec3(.62,.86,1.25)*(g*.85+.035)*(1.-body); }     // her flash goes off in front of her: she stays dark against it
  tw=t/k; return c*pnL[i].a; }

void axes(int i,out vec3 C,out vec3 X,out vec3 N){ float a=pnD[i].w*J; C=pnC[i].xyz+pnD[i].xyz*J; X=pnX[i]-pnN[i]*a; N=pnN[i]+pnX[i]*a; }
float lvl(int i){ return mix(pnW[i].w*.8,1.,smoothstep(.1,1.,pnW[i].z))*pnL[i].a; }
vec3 edgeL(int i,vec2 p){ vec2 u=.5+.5*p/pnS[i].xy*vec2(1.,-1.); return textureLod(picT,vec3(clamp(u,.04,.96),float(i)),5.5).rgb*mix(pnL[i].rgb,vec3(1.),smoothstep(.1,1.,pnW[i].z))*lvl(i)*1.35+vec3(.010,.030,.045); }

// what the floor and the glass see of the other things: flat pictures, softer with distance
vec3 mirror(vec3 q,vec3 d,float rough,vec3 c){ for(int n=0;n<3;n++){ int i=n==0?2:n-1; if(pnC[i].w<.5) continue; vec3 C,X,N; axes(i,C,X,N); float dn=dot(d,N); if(dn<.01) continue; float t=dot(C-q,N)/dn; if(t<=0.) continue; vec3 m=q+d*t-C; vec2 p=vec2(dot(m,X),m.z); float b=rough*t+.004; vec2 a=abs(p)-pnS[i].xy-RW; float k=smoothstep(b,-b,a.x)*smoothstep(b,-b,a.y); if(k<.004) continue;
    vec2 u=.5+.5*p/pnS[i].xy*vec2(1.,-1.); float l=clamp(log2(b*TW/(2.*pnS[i].x)),0.,8.); vec3 g=textureLod(picT,vec3(clamp(u,.01,.99),float(i)),l).rgb*mix(pnL[i].rgb,vec3(1.),smoothstep(.1,1.,pnW[i].z))*lvl(i); float e=max(a.x,a.y)+RW*.5; g+=edgeL(i,p)*1.5*exp(-e*e/(b*b+.0006))*sqrt(.0006/(b*b+.0006)); c=mix(c,g,k); }
  for(int i=0;i<3;i++){ if(qD[i].w<.5) continue; vec3 N=cross(qX[i].xyz,qU[i].xyz); float dn=dot(d,N), t=dot(qC[i].xyz-q,N)/dn; if(t<=0.||t>40.) continue; vec3 m=q+d*t-qC[i].xyz; vec2 p=vec2(dot(m,qX[i].xyz),dot(m,qU[i].xyz)), h=vec2(1.,asp)*qC[i].w; float b=rough*t+.004; vec2 a=abs(p)-h-qX[i].w; float k=smoothstep(b,-b,a.x)*smoothstep(b,-b,a.y); if(k<.004) continue; vec2 u=.5+.5*p/h; vec3 g=dn<0.?textureLod(photoT,vec2(u.x,1.-u.y),4.).rgb:vec3(.10,.10,.13); float w=max(abs(p.x)-h.x,abs(p.y)-h.y); g=burn(mix(g,vec3(.34),smoothstep(-b,b,w)*.8),qU[i].w*.7); c=mix(c,g,k); }
  return c; }

vec3 ground(vec3 p,vec3 d,float t){ vec2 q=p.xy*.10+.1; float n0=textureLod(noiseT,q,4.2).r; vec2 w=vec2(n0-textureLod(noiseT,q+vec2(.018,0.),4.2).r,n0-textureLod(noiseT,q+vec2(0.,.018),4.2).r); float g=smoothstep(.25,.75,textureLod(noiseT,p.xy*.31+.4,2.5).r);      // wet stone: long, calm swells, and patches where it is less wet
  vec3 n=normalize(vec3(w*.17*(1.+.6*sat(t*.12)),1.)), R=reflect(d,n); R.z=abs(R.z); float c=sat(-d.z), F=.16+.80*pow(1.-c,3.2);
  vec3 r=mirror(p,R,.050+.05*g,air(R,.75)); r+=SIG*glint(p,R,.022,.060)*1.15; vec3 E=vec3(0.);      // light of the three pictures lying on the floor
  for(int i=0;i<3;i++){ if(pnC[i].w<.5) continue; for(int k=0;k<3;k++){ vec3 L=pnC[i].xyz+pnX[i]*(float(k)-1.)*pnS[i].x*.66-vec3(0.,0.,.25)-p; float r2=dot(L,L), q=1./sqrt(r2); E+=pnA[i*3+k]*lvl(i)*max(0.,dot(L,pnN[i]))*q*L.z*q/(r2+.25)*pnS[i].x*pnS[i].y; } }
  return r*F*(.72+.56*g)+E*vec3(.115,.10,.15)*(.55+.9*g)+SIG*min(near(p,1.6),2.)*.050+vec3(.0012,.0010,.0050); }

vec3 pane(int i,vec3 q,vec3 d,vec3 e,float t,int side,float px,out float tz){ vec3 p=q+d*t; vec2 H=pnS[i].xy+RW; tz=t; float ww=px*t*.75;
  if(side>0){ float z=p.z/TH; return edgeL(i,p.xy)*(1.2+3.2*exp(-pow((z-.16)/.10,2.))+1.6*exp(-pow((z-.86)/.10,2.)))+SIG*min(near(e,9.),2.)*.12; }
  float s=-rr(p.xy,H,.075), x=s/RW; vec3 N=pnN[i], R=reflect(d,vec3(0.,0.,1.)), Rw=pnX[i]*R.x+vec3(0.,0.,R.y)+N*R.z; float F=.040+.96*pow(max(0.,1.-abs(d.z)),5.);
  vec3 rim=vec3(0.), win=vec3(0.); float k=smoothstep(RW-ww,RW+ww,s);
  if(k<1.){ vec2 u=abs(p.xy)-H+.075; vec2 out_=(u.x>0.&&u.y>0.?normalize(u):u.x>u.y?vec2(1.,0.):vec2(0.,1.))*sign(p.xy); vec3 n=normalize(vec3(out_*(1.-2.*x)*.95,-1.)), r2=reflect(d,n), rw=pnX[i]*r2.x+vec3(0.,0.,r2.y)+N*r2.z; vec3 g=edgeL(i,p.xy); rim=g*(.60+3.0*exp(-pow((x-.18)/.12,2.))+1.9*exp(-pow((x-.86)/.09,2.)))+air(rw,.5)*.45+lamps(rw)*.55+SIG*min(near(e,14.),2.5)*.16+vec3(.7,.95,1.3)*fl*.16*(i==1?1.5:.6); }
  if(k>0.){ float tr; win=room(i,q,d,t,px,tr); if(k>.5) tz=tr; win=win*(1.-F*gls)+(air(Rw,.4)*.8+lamps(Rw)*1.1)*F*gls; 
    for(int h=0;h<2;h++){ vec4 a=pnH[i*2+h]; if(a.z<.01) continue; vec2 m=p.xy-a.xy; float r=length(m); win+=SIG*a.z*(exp(-r*r/.0024)*.50+.11*exp(-r*r/.016)+.030*exp(-r*r/.10)); } }   // her line goes through the glass and lights it there
  return mix(rim,win,k); }

vec3 print_(int i,vec2 p,vec3 n,vec3 d,vec3 wp,float w,out float cov){ float hw=qC[i].w, b=qX[i].w, heat=qU[i].w, pg=qB[i].w; vec2 h=vec2(hw,hw*asp); float top=h.y+b; float e=max(abs(p.x)-h.x-b,abs(p.y)-top), pe=max(abs(p.x)-.0125*pg,abs(p.y-top+.006)-.030*pg)+(1.-step(.05,pg));
  cov=smoothstep(w,-w,min(e,pe)); vec3 R=reflect(d,n), Ld=lamps(R); float nd=abs(dot(n,d)), F=.045+.80*pow(max(0.,1.-nd),5.);
  if(pe<w&&pg>.05){ float x=clamp(p.x/(.0125*pg),-1.,1.), y=(p.y-top+.006)/.030; float g=sqrt(1.-.96*x*x); vec3 c=vec3(.035,.030,.060)*(.4+g)+vec3(.55,.70,.95)*exp(-pow((x+.45)/.22,2.))*.42+SIG*exp(-y*y*9.)*(.25+.75*g)*.9*lnP[i]; c*=.6+.4*smoothstep(1.,.7,abs(y)); return mix(c,vec3(1.),0.); }
  float in_=max(abs(p.x)-h.x,abs(p.y)-h.y); vec2 u=.5+.5*p/h; float lit=(.62+.38*sat(dot(n,normalize(vec3(-.25,-.80,.55)))))*(1.-.10*sat(.5-.5*p.y/top)); vec3 paper=vec3(.62,.64,.66)*lit, im=textureLod(photoT,vec2(u.x,1.-u.y),0.).rgb*1.22*lit; im+=vec3(.004,.010,.014);
  vec3 c=mix(paper,im,smoothstep(w,-w,in_)); if(dot(n,d)>0.) c=vec3(.13,.14,.18)*(.7+.3*lit); c*=1.-.35*exp(-pow((in_)/.006,2.))*step(0.,in_); c+=SIG*exp(-(top-p.y)/.055)*.26*lnP[i]; c=c*(1.-F)+(Ld*1.0+air(R,.5)*.8)*(F+.020);
  return burn(c,heat); }

void main(){ J=ign(gl_FragCoord.xy); vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*(q.x+jit.x)*aspect+upv*(q.y+jit.y)), e=eye+dE*J; d=normalize(d+cross(dW,d)*J); float px=2./(lens*Hpx);
  // what this ray meets: 0-2 prints, 3-5 glass, 6 floor
  float T[7]; int sd[3]; vec3 qo[3], qd[3], nn[3]; vec2 pp[3]; vec3 po[3], pd[3]; for(int i=0;i<7;i++) T[i]=1e9;
  for(int i=0;i<3;i++){ if(qD[i].w<.5) continue; vec3 C=qC[i].xyz+qD[i].xyz*J, X=qX[i].xyz+qA[i].xyz*J, U=qU[i].xyz+qB[i].xyz*J, N=cross(X,U), m=e-C; vec3 lo=vec3(dot(m,X),dot(m,U),dot(m,N)), ld=vec3(dot(d,X),dot(d,U),dot(d,N)); if(abs(ld.z)<1e-4) continue; float hw=qC[i].w, bn=qA[i].w, t=-lo.z/ld.z; vec2 p=lo.xy+ld.xy*t; if(abs(p.x)>hw*1.8||abs(p.y)>hw*1.8) continue; float z=0., z1=0.; for(int k=0;k<4;k++){ z1=z; z=bn*(p.x*p.x/hw-.33*hw)-.35*bn*p.y*p.y/hw; t=(z-lo.z)/ld.z; p=lo.xy+ld.xy*t; }
    if(abs(z-z1)>.006||t<.06||abs(p.x)>hw+qX[i].w+.01||abs(p.y)>hw*asp+qX[i].w+.04) continue; T[i]=t; pp[i]=p; nn[i]=normalize(N-X*2.*bn*p.x/hw+U*.7*bn*p.y/hw); }
  vec3 halo=vec3(0.);
  for(int i=0;i<3;i++){ if(pnC[i].w<.5) continue; vec3 C,X,N; axes(i,C,X,N); vec3 m=e-C, lo=vec3(dot(m,X),m.z,dot(m,N)), ld=vec3(dot(d,X),d.z,dot(d,N)); po[i]=lo; pd[i]=ld; vec3 iv=1./ld, B0=vec3(-pnS[i].xy-RW,0.), B1=vec3(pnS[i].xy+RW,TH), a=(B0-lo)*iv, b=(B1-lo)*iv, mn=min(a,b), mx=max(a,b); float n=max(mn.x,max(mn.y,mn.z)), f=min(mx.x,min(mx.y,mx.z)); 
    if(n<f&&n>0.){ sd[i]=mn.z>=n?0:1; if(sd[i]==1||rr((lo+ld*n).xy,pnS[i].xy+RW,.075)<px*n){ T[3+i]=n; continue; } }
    float t=-lo.z*iv.z; if(ld.z>.02&&t>0.){ vec2 g=max(abs((lo+ld*t).xy)-pnS[i].xy,0.); float r=length(g); vec2 pc=clamp((lo+ld*t).xy,-pnS[i].xy,pnS[i].xy); halo+=edgeL(i,pc)*(exp(-r*5.)*.16+exp(-r*1.3)*.055); } }
  if(d.z<-1e-4) T[6]=-e.z/d.z;
  vec3 C=vec3(0.); float tr=1., zz=1e9; bool got=false;
  for(int n=0;n<4;n++){ int b=-1; float t=1e8; for(int i=0;i<7;i++) if(T[i]<t){ t=T[i]; b=i; } vec3 c; float cov=1., tz=t; if(b>=0) T[b]=1e9; vec3 wp=e+d*t;
    if(b<0) { c=air(d,0.)+halo; tz=70.; } else if(b<3) c=print_(b,pp[b],nn[b],d,wp,px*t*.8,cov); else if(b<6){ int i=b-3; c=pane(i,po[i],pd[i],wp,t,sd[i],px,tz); if(sd[i]==0) cov=smoothstep(px*t*.7,-px*t*.7,rr((po[i]+pd[i]*t).xy,pnS[i].xy+RW,.075)); } else { float fog=exp(-max(0.,t-7.)*.055); c=mix(air(vec3(d.xy,abs(d.z)),.5),ground(wp,d,t),fog)+halo; }
    C+=c*cov*tr; if(!got&&cov>.5){ zz=tz; got=true; } tr*=1.-cov; if(tr<.01||b<0) break; }
  if(any(isnan(C))||any(isinf(C))) C=vec3(0.); float z=min(zz*dot(d,fwd),80.); gl_FragDepth=clamp(.5+.5*((nf.y+nf.x)/(nf.y-nf.x)-2.*nf.y*nf.x/((nf.y-nf.x)*z)),0.,.9999999); o=vec4(clamp(C,vec3(0.),vec3(30.)),apert*(1./focus-1./z)*Hpx); }
#endif

#ifdef LINEV
layout(std430,binding=5) readonly buffer Th{vec4 th[];};      // position, arc length
layout(std430,binding=6) readonly buffer Tm{vec4 tm[];};      // and where the same place is one moment later
uniform int NP, first; uniform float rad, nsub; uniform vec4 inr; out vec2 ax; out float sl, fst, le; out vec3 wp;
void main(){ int k=gl_VertexID/6, v=gl_VertexID%6, e=(v==1||v==2||v==4)?1:0; float sd=(v==0||v==1||v==3)?-1.:1.; int i=k+e; vec3 p=th[first+i].xyz, a=th[first+max(i-1,0)].xyz, b=th[first+min(i+1,NP-1)].xyz; sl=th[first+i].w; le=th[first+NP-1].w-sl; wp=p; vec3 r=p-eye; float z=dot(r,fwd), z2=dot(th[first+k+1-e].xyz-eye,fwd); if(z<.12||z2<.12){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec3 ra=a-eye, rb=b-eye; float za=max(.08,dot(ra,fwd)), zb=max(.08,dot(rb,fwd)); vec2 dr=vec2(dot(rb,rt),dot(rb,upv))/zb-vec2(dot(ra,rt),dot(ra,upv))/za; dr=length(dr)>1e-7?normalize(dr):vec2(1.,0.);
  float px=lens*Hpx*.5/z; vec3 r9=r+tm[first+i].xyz-p-dE-cross(dW,r); vec2 dv=(vec2(dot(r9,rt),dot(r9,upv))/max(.1,dot(r9,fwd))-vec2(dot(r,rt),dot(r,upv))/z)*lens*Hpx*.5; fst=abs(dot(dv,vec2(-dr.y,dr.x)))*nsub/Hpx; float st9=abs(dot(dv,vec2(-dr.y,dr.x)))*1.1, coc=length(vec2(apert*abs(1./focus-1./z)*Hpx,st9)), hw=.11*px, W=sqrt(hw*hw+coc*coc)+1.; ax=vec2(sd*W/px,coc/px); vec4 g=cam*vec4(p,1.); g.xy+=vec2(-dr.y,dr.x)*sd*W*2./Hpx*vec2(1./aspect,1.)*g.w; vec4 g2=cam*vec4(p-fwd*(sl<inr.x||sl>inr.z?.045:.008),1.); g.z=g2.z/g2.w*g.w; gl_Position=g; }     // a little nearer than it is, so what it lies on does not cut it in half: in a room more than outside
#endif
#ifdef LINEF
in vec2 ax; in float sl, fst, le; in vec3 wp; out vec4 o; uniform float head, tail, rad, power, tipI; uniform vec4 inr; uniform vec2 surge;   // inr: up to where it is inside which room, from where inside which
void main(){ if(sl>head+.02||sl<tail) discard; int rm=sl<inr.x?int(inr.y):sl>inr.z?int(inr.w):-1;
  for(int i=0;i<3;i++){ if(pnC[i].w<.5){ if(rm==i) discard; continue; } vec3 q=wp-pnC[i].xyz, E=eye-pnC[i].xyz; float n=dot(q,pnN[i]), ne=dot(E,pnN[i]); if(n<.004){ if(rm==i&&n<-.03) discard; continue; } vec3 m=mix(E,q,ne/(ne-n)); bool in_=abs(dot(m,pnX[i]))<pnS[i].x&&abs(m.z)<pnS[i].y; if(in_!=(rm==i)) discard; }    // a room is only there through its own glass
  float x=abs(ax.x), b=ax.y, w1=sqrt(rad*rad+b*b*.45), k=rad/w1, body=exp(-pow(x/w1,2.)*1.1)*k, hal=exp(-x*x/(.0018+b*b))*.13*(.042/sqrt(.0018+b*b)), beh=head-sl, tip=exp(-beh*beh*60.)*smoothstep(-.02,.02,beh)*tipI, run=surge.y*exp(-pow((sl-surge.x)/.34,2.));
  if(rm==2){ hal*=smoothstep(0.,.16,le); body*=smoothstep(0.,.02,le); }     // it goes into the telephone: its glow does not end like cut off
  float I=.92+.10*sin(sl*2.3-time*2.)+tip*3.+run*1.7, core=exp(-pow(x/w1,2.)*mix(1.2,7.,smoothstep(.35,.95,k)))*k; vec3 c=SIG*(body*min(I,2.7)+hal*I*.85)+vec3(1.,.50,.16)*core*(tip*2.4+run*1.0+.05); c*=power*mix(1.,smoothstep(.0,.50,beh),smoothstep(.006,.024,fst)); float kk=clamp(k*1.25,.22,1.); o=vec4(c,smoothstep(.10*kk,.50*kk,c.r)); }
#endif

#ifdef OVER
in vec2 uv; out vec4 o; uniform sampler2D src, soft, lineT;
void main(){ vec4 a=texture(src,uv), b=texture(soft,uv), l=texture(lineT,uv); o=vec4(mix(a.rgb,b.rgb,b.a)*(1.-.94*sat(l.a))+l.rgb,1.); }
#endif
#ifdef WIPE
in vec2 uv; out vec4 o; void main(){ o=vec4(0.); }
#endif
