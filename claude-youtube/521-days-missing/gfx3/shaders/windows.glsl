//@common
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
vec3 lampof(vec2 p){float h=hash(p*7.13),k=hash(p.yx*3.7+5.);vec3 c=h<.5?mix(vec3(1.06,.985,.84),vec3(1.03,1.,.93),h*2.):mix(vec3(1.03,1.,.93),vec3(.95,1.,1.10),h*2.-1.);if(k>.95)c=vec3(.86,1.05,1.02);return c;}   // no two lamps are the same white
uniform vec3 eye,fogc,foga;                       // where we stand; the haze: its blue, and the warmth the town gives it
uniform float fogk,snowy,amb,veil;
// what lies between us and a thing: it takes light away and puts its own dim blue in the place
vec3 haze(vec3 p){vec3 d=p-eye;float up=clamp(d.z/max(length(d.xy),1.)*2.2+.42,0.,1.);return fogc*mix(1.15,.62,up)+foga*mix(1.,.35,up);}
float clear(vec3 p){return exp(-length(p-eye)*(fogk+veil));}
vec3 sky(vec3 n){return amb*(mix(vec3(.0042,.0062,.0170),vec3(.0080,.0165,.0560),n.z*.5+.5)+vec3(.0040,.0085,.0290)*max(dot(n,normalize(vec3(-.55,-.35,.75))),0.));}

//@groundV
in vec3 pos,nor;uniform mat4 mvp;out vec3 wp,wn;void main(){wp=pos;wn=nor;gl_Position=mvp*vec4(pos,1.);}
//@groundF
in vec3 wp,wn;out vec4 o;
void main(){float px=length(wp-eye)*.0006,a=fbm(wp.xy*.16),b=px<.3?mix(fbm(wp.xy*1.7),.47,smoothstep(.1,.3,px)):.47;
  vec3 n=normalize(wn+vec3(b-.5,vn(wp.yx*1.3)-.5,0.)*.35);
  vec3 bare=mix(vec3(.030,.030,.020),vec3(.075,.062,.038),b);                              // wet autumn grass and earth
  float lie=smoothstep(.30,.46,a*.6+b*.4+.10*n.z);                                        // the snow is thin, blown off in places
  float x=wp.x+.5*sin(wp.y*.13),rut=(smoothstep(.55,.25,abs(abs(x)-.85+.12*vn(wp.yy*.9)))*.75+.35*smoothstep(3.2,2.2,abs(x))*b)*smoothstep(-4.,-9.,wp.y);     // the lane below her house: wheels and feet
  lie*=1.-rut*.5;vec3 al=mix(bare,mix(bare,vec3(.56,.68,.70)*(.7+.5*b),lie),snowy);
  vec3 c=al*sky(n)*2.4;o=vec4(mix(haze(wp),c,clear(wp)),1.);}

//@houseV
in vec3 pos,nor,col;in vec2 uv;in vec4 par,win;uniform mat4 mvp;out vec3 wp,wn;out vec2 q;flat out vec3 al;flat out vec4 pa,wi;
void main(){wp=pos;wn=nor;q=uv;al=col;pa=par;wi=win;gl_Position=mvp*vec4(pos,1.);}
//@houseF
in vec3 wp,wn;in vec2 q;flat in vec3 al;flat in vec4 pa,wi;out vec4 o;   // pa: kind, seed, width, height; wi: columns, first, step, window size code
void main(){float d=length(wp-eye),px=d*.0006,k=pa.x,s=pa.y;vec3 n=normalize(wn),c;
  if(k>.5&&k<1.5){                                                        // a roof: old shingles; thin snow, slid off in places
    float t=mix(vn(vec2(q.x*2.2+s,floor(q.y*6.)*7.1)),.5,smoothstep(.05,.2,px)),m=fbm(q*.55+s*3.);
    vec3 r=al*(.5+.7*t);float lie=smoothstep(.36,.50,m+.10*vn(q*3.+s));c=mix(r,mix(r,vec3(.30,.41,.42)*(.75+.3*m),lie),snowy);}
  else{float w=px<.14?mix(fbm(q*vec2(1.1,.35)+s*5.),.47,smoothstep(.07,.14,px)):.47,l=fract(q.y/.14),g=mix(smoothstep(0.,.16,l),.9,smoothstep(.02,.09,px));
    if(wi.w>.5&&k<.5){float row=floor(q.y/.075);vec2 b=vec2(q.x/.225+.5*mod(row,2.),q.y/.075);vec2 f=fract(b),e=min(f,1.-f)*vec2(.225,.075);float h=hash(vec2(floor(b.x),row)+s);   // bricks
      g=mix(mix(1.35,.62+.95*h*h,smoothstep(.003,.009,min(e.x,e.y))),1.,smoothstep(.015,.045,px));}
    c=al*(.42+.75*w)*(.7+.3*g);
    if(k<.5&&wi.x>.5){                                                    // the other windows of the house: nobody has a light there
      vec2 z=vec2(q.x-wi.y,q.y-1.62);float i=clamp(floor(z.x/wi.z+.5),0.,wi.x-1.),j=floor(z.y/2.75+.5);
      vec2 e=abs(z-vec2(i*wi.z,j*2.75));vec2 h=vec2(.48,.58);float fl=floor((pa.w-1.62-.75)/2.75);
      if(j>=0.&&j<=fl){float a=max(e.x-h.x,e.y-h.y),aa=px*.9+.004;
        float fr=1.-smoothstep(.09-aa,.09+aa,a),pn=1.-smoothstep(-.03-aa,-.03+aa,a);
        float bar=max(1.-smoothstep(.02,.02+aa,e.x),1.-smoothstep(.022,.022+aa,e.y));
        c=mix(c,vec3(.36,.35,.32),fr);c=mix(c,vec3(.018,.022,.030),pn*(1.-.8*bar));}}}
  c*=sky(n)*3.9+amb*vec3(.004,.007,.020)*snowy*clamp(1.4-q.y*.16,0.,1.);if(k>1.5)c=al*sky(n)*1.6;
  o=vec4(mix(haze(wp),c,clear(wp)),1.);}

//@treeV
in vec2 c;in vec4 i0,i1;uniform mat4 mvp;uniform vec3 right;out vec3 wp;out vec2 uv;flat out float k,s;
void main(){wp=i0.xyz+right*(c.x*i0.w*.5*i1.y)+vec3(0,0,(c.y*.5+.5)*i0.w);uv=vec2(c.x*.5+.5,.5-c.y*.5);k=i1.x;s=i1.z;gl_Position=mvp*vec4(wp,1.);}
//@treeF
in vec3 wp;in vec2 uv;flat in float k,s;out vec4 o;uniform sampler2DArray tree;uniform float seed;
void main(){float a=texture(tree,vec3(uv,k)).r;float m=fwidth(uv.y)*256.;if(a<mix(.40,.04+.92*fract(hash(gl_FragCoord.xy)+seed*.61803),smoothstep(.7,1.8,m)))discard;
  vec3 c=vec3(.0011,.0014,.0022)*(1.+snowy*2.2*(1.-uv.y));o=vec4(mix(haze(wp),c,clear(wp)),1.);}

//@winV
in vec2 c;in vec4 i0,i1,i2;uniform mat4 mvp;uniform float T;out vec3 wp;out vec2 p;flat out vec3 e,tn;flat out vec4 a,b;flat out vec2 hw;
void main(){tn=lampof(i0.xy);vec3 r=vec3(cos(i0.w),sin(i0.w),0.),n=vec3(r.y,-r.x,0.);p=c*T*.5;wp=i0.xyz+n*.035+r*p.x+vec3(0,0,p.y);
  vec3 q=eye-i0.xyz;e=vec3(dot(q,r),q.z,max(dot(q,n),.2));float m=i1.w;p.x*=m;e.x*=m;a=i1;b=i2;hw=b.zw;gl_Position=mvp*vec4(wp,1.);}
//@winF
in vec3 wp;in vec2 p;flat in vec3 e,tn;flat in vec4 a,b;flat in vec2 hw;out vec4 o;      // a: tile, lamp, phone, mirror; b: signal, night, half size
uniform sampler2DArray F0,F1,M0,R0;uniform sampler2DArray M1;uniform float T,R,MID,ROOM,top,dol,ap,focus,nsub,lens;uniform vec3 nightc,phonec,signal;uniform vec2 res;
vec2 at(vec2 q,float S){return vec2(q.x/S+.5,.5-q.y/S);}
vec3 dec(vec3 c){return c*c*top;}
vec3 look(vec2 q,float l,float d){
  vec2 qm=q+(q-e.xy)*MID/e.z,qr=q+(q-e.xy)*ROOM/e.z;float t=mod(a.x,32.),tm=mod(floor(a.x/32.),32.),tr=floor(a.x/1024.);      // front, curtain, room
  vec4 f=textureLod(F0,vec3(at(q,T),t),l);vec2 gq=abs(q)-hw;float o=length(max(gq,0.));f.rgb*=mix(1.,.30*exp(-max(o-.06,0.)*3.2),smoothstep(.01,.07,o));vec4 m=textureLod(M0,vec3(at(qm,T),tm),l);vec4 r=textureLod(R0,vec3(at(qr,R),tr),max(l-1.1,0.));
  vec3 nt=dec(textureLod(F1,vec3(at(q,T),t),l).rgb);float mp=textureLod(M1,vec3(at(qm,T),tm),max(l-1.,0.)).r;mp=mp*mp*top;
  float rp=r.a*r.a*top;vec3 warm=dec(f.rgb)+(1.-f.a)*(dec(m.rgb)+(1.-m.a)*dec(r.rgb));
  float cold=(1.-f.a)*(mp+(1.-m.a)*rp);
  warm*=tn;float y=dot(warm,vec3(.2126,.7152,.0722));warm=mix(vec3(y),warm,.74);warm=max(warm,warm.r*vec3(1.,.82,.52));      // nobody else has an orange lamp
  warm=mix(warm,signal*(y*1.55+cold*.0),b.x);
  vec3 ph=mix(phonec,signal*1.5,b.x);
  return warm*a.y+nt*nightc*b.y+cold*ph*a.z;}
void main(){float d=length(wp-eye),px=d/(lens*res.y*.5);                                 // metres on the wall under one pixel
  float tex=float(textureSize(F0,0).x)/T;vec2 mv=(p-e.xy)*dol/e.z;float ml=length(mv)/px;
  float bl=px*max(1.,ap*lens*res.y*.55*abs(1./d-1./focus)/sqrt(nsub));int n=int(clamp(ceil(ml/3.),1.,5.));float l=max(log2(bl*tex),0.);vec3 c=vec3(0);
  for(int i=0;i<n;i++)c+=look(p+mv*((float(i)+.5)/float(n)-.5),l,d);c/=float(n);
  vec2 g=abs(p)-hw;float q=length(max(g,0.))+min(max(g.x,g.y),0.);
  float al=1.-smoothstep(.13,.47,q+.16*(vn(p*3.1+a.x*9.)-.5));
  o=vec4(mix(haze(wp),c,clear(wp))*al,al);}

//@haloV
in vec2 c;in vec4 i0,i1,i2;uniform mat4 mvp;uniform vec3 right,up;uniform float lens,size,minpx;uniform vec2 res;out vec3 wp;out vec2 u;flat out vec4 a,b;flat out float w;flat out vec3 tn;
void main(){tn=lampof(i0.xy);vec3 n=vec3(sin(i0.w),-cos(i0.w),0.),ct=i0.xyz+n*.25;float d=length(ct-eye),r=max(size,minpx*d/(lens*res.y*.5));w=(size*size)/(r*r);
  u=c;a=i1;b=i2;wp=ct;gl_Position=mvp*vec4(ct+(right*c.x+up*c.y)*r,1.);}
//@haloF
in vec3 wp;in vec2 u;flat in vec4 a,b;flat in float w;flat in vec3 tn;out vec4 o;uniform float core;uniform vec3 phonec,signal;uniform float amt;uniform vec3 tint[32];
void main(){float r=dot(u,u);if(r>1.)discard;float f=(1.-r);f=f*f*(.25+core*exp(-r*14.));vec3 c=mix(vec3(1.,.93,.80),tint[int(a.x/1024.)],.45)*tn*a.y;c=max(c,c.r*vec3(1.,.84,.56));c=mix(c,signal*a.y*1.5,b.x)+mix(phonec,signal*1.5,b.x)*a.z;
  float k=clear(wp);o=vec4(c*f*amt*k*(1.-.55*k)*max(w,.12),0.);}

//@poolV
in vec2 c;in vec4 i0,i1,i2,i3;uniform mat4 mvp;out vec3 wp;out vec2 u;flat out vec4 a,b;
void main(){vec3 r=vec3(cos(i0.w),sin(i0.w),0.),n=vec3(r.y,-r.x,0.);vec3 g=vec3(i3.xy,-1.);u=c;a=i1;b=i2;
  vec2 q=i0.xy+(r*(c.x*2.7)+n*(2.3+c.y*2.3)).xy;wp=vec3(q,i3.z+dot(i3.xy,q-i0.xy)+.10);gl_Position=mvp*vec4(wp,1.);}
//@poolF
in vec3 wp;in vec2 u;flat in vec4 a,b;out vec4 o;uniform vec3 phonec,signal;uniform float amt;uniform vec3 tint[32];
void main(){float x=abs(u.x),y=u.y*.5+.5,wd=.38+.5*y;float f=(1.-smoothstep(wd*.35,wd,x))*smoothstep(0.,.18,y)*(1.-y)*(1.-y);
  f*=.55+.9*fbm(wp.xy*1.4);vec3 c=mix(tint[int(a.x/1024.)],signal*1.5,b.x)*a.y+mix(phonec,signal,b.x)*a.z*.35;o=vec4(c*f*amt*mix(.10,1.,snowy)*clear(wp),0.);}

//@plateV
in vec2 c;uniform mat4 mvp;uniform vec2 half_;uniform vec3 off;uniform float warp;out vec3 wp;out vec2 u;void main(){u=vec2(c.x,-c.y)*.5+.5;wp=off+vec3(c.x*half_.x,0.,c.y*half_.y);
  wp.z+=warp*max(smoothstep(2.15,2.85,abs(wp.x)),smoothstep(-.75,-1.25,wp.z))*mix(-.60,mix(.75,.40,smoothstep(-1.5,1.5,wp.x)),clamp((wp.z+1.3)/2.2,0.,1.));      // from near, the ridge stands higher and the eave lower than from far
  gl_Position=mvp*vec4(wp,1.);}
//@plateF
in vec3 wp;in vec2 u;out vec4 o;uniform sampler2D pic,matte;uniform float edge,turn,lod,gain,show;uniform vec2 hw;uniform vec3 signal;
void main(){vec3 c=textureLod(pic,u,lod).rgb;vec2 e=min(u,1.-u)*vec2(1.778,1.);float al=textureLod(matte,u,lod).r*show;if(edge>0.)al*=smoothstep(0.,edge,min(e.x,e.y));
  vec2 g=abs(wp.xz)-hw;float q=max(g.x,g.y);float y=dot(c,vec3(.2126,.7152,.0722)),k=(1.-smoothstep(0.,.10,q));k*=mix(1.,smoothstep(.0,.03,c.r-c.b*.7),turn);
  c=mix(c,signal*y*2.3,turn*k*smoothstep(.0,.10,c.r-c.b*.7));c*=mix(amb*mix(1.,.28,turn*smoothstep(.0,.03,c.r-c.b*.8)),gain,k);c*=mix(1.,min(1.,.88/max(clear(wp),.3)/(c.r+.2)),turn*k);      // the orange must stay orange: never so bright that it turns pale
  o=vec4(mix(haze(wp),c,clear(wp))*al,al);}

//@flakeV
in vec4 s;uniform mat4 mvp;uniform vec3 box,off,org,fw,right,up;uniform float lens,focus,ap,t;uniform vec2 res;out vec2 u;flat out float al,ed;
in vec2 c;
void main(){vec3 q=fract(s.xyz+off/box);vec3 r=(q-vec3(.5,0.,.5))*box;r+=vec3(sin(t*1.7+s.w*40.),0.,cos(t*1.3+s.w*70.))*.05;
  vec3 ct=org+right*r.x+fw*r.y+up*r.z;float d=max(r.y,.4),pp=lens*res.y*.5/d,rad=mix(.0028,.0062,s.w*s.w)*pp,co=ap*lens*res.y*.5*abs(1./d-1./focus);
  float R=sqrt(rad*rad+co*co)+.55;al=min(1.,rad*rad/(R*R)*1.25)*smoothstep(.6,1.6,d)*(1.-smoothstep(box.y*.75,box.y,d));ed=clamp(co/R,0.,1.);
  u=c;gl_Position=mvp*vec4(ct,1.);gl_Position.xy+=c*(R+.7)/res*2.*gl_Position.w;}
//@flakeF
in vec2 u;flat in float al,ed;out vec4 o;uniform vec3 fcol;void main(){float r=dot(u,u);if(r>1.)discard;float f=mix(1.-smoothstep(.1,1.,r),1.-smoothstep(.7,1.,r),ed);o=vec4(fcol*f*al,f*al*.55);}
