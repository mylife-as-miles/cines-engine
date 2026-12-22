// The year: shared light, sky, haze and shadow. World units: one tile is 1.0 across, 2.0 along; z up; still water at waterZ.
uniform mat4 cam, lightM; uniform vec3 eye, sun, glow, glowC, sunC, skyZ, skyM, skyH, skyS, deep; uniform float haze, time, exposure, waterZ, ice, mist, ridge, snow, fill, band, cloud, calm;      // glow: where the sky is bright (the sun itself, or where it has gone)
uniform sampler2D noiseT; uniform sampler2DShadow shadT; uniform vec2 shj;
const float PI=3.14159265; const vec3 SIG=vec3(1.,.30,.03);
vec4 safe(vec4 c){ float m=c.x+c.y+c.z; return isnan(m)||isinf(m)||abs(m)>2e3?vec4(0.,0.,0.,1.):c; }      // a needle-thin triangle can give a bad number; one is enough to black out a frame
float sat(float v){return clamp(v,0.,1.);}
float nz(vec2 p){return texture(noiseT,p).r;}
float hash(float n){return fract(sin(n*127.1+3.7)*43758.5453);}
vec3 skyB(vec3 d){ float az=.5+.5*dot(normalize(d.xy+1e-5),normalize(glow.xy)), s=max(0.,dot(d,glow)), z=max(d.z,0.); float a3=az*az*az;
  vec3 c=mix(mix(skyH,skyS,a3),skyM,smoothstep(-.02,band,z)); c=mix(c,skyZ,smoothstep(.10,.62,z));
  return c+glowC*vec3(1.,.72,.42)*(.30*pow(s,16.)+.07*pow(s,4.)); }
vec3 sky(vec3 d){ vec3 c=skyB(d); float s=max(0.,dot(d,glow)); c+=glowC*(9.*smoothstep(.99970,.99988,s)+.7*pow(s,420.)+.12*pow(s,60.));
  // high cloud, lit from below by the low sun
  if(d.z>.01){ vec2 u=d.xy/(d.z+.16)*.052+vec2(time*.0022,.31); u=vec2(u.x*.8+u.y*.6,u.y*.8-u.x*.6)*vec2(.55,1.25); float n=.5*textureLod(noiseT,u,1.).r+.27*textureLod(noiseT,u*2.7+.3,1.).r+.15*textureLod(noiseT,u*7.1+.6,0.).r+.08*textureLod(noiseT,u*17.+.1,0.).r;
    float k=smoothstep(.50,.74,n)*smoothstep(.02,.13,d.z)*smoothstep(1.,.45,d.z); float az=.5+.5*dot(normalize(d.xy+1e-5),normalize(glow.xy)); vec3 cc=mix(skyH*.80+skyM*.25,skyS*.95+glowC*(.12+.35*pow(s,8.)),az*az*.85); c=mix(c,cc,k*cloud); }
  // far ridges round the water
  float a=atan(d.y,d.x)/(2.*PI); vec3 hz=skyB(normalize(vec3(d.xy,.02)));
  for(int i=0;i<3;i++){ float f=float(i); vec2 u=vec2(a*(2.+f)+.37*f,.13+.27*f); float n0=textureLod(noiseT,u*.8,5.).r, n1=textureLod(noiseT,u*2.3+.2,4.5).r, n2=textureLod(noiseT,u*6.+.4,3.5).r; float h=ridge*((.080-.020*f)*smoothstep(.30,.72,n0)+.012+.030*(n1-.5)*(1.-.3*f)+.009*(.5-abs(n2-.5)*2.)+.0022*(textureLod(noiseT,u*13.,2.).r-.5));
    float e=smoothstep(h+.0016,h-.0016,d.z); vec3 rc=mix(deep*1.6+skyZ*.7,hz,.55-.20*f); rc=mix(rc,hz,.50*smoothstep(h,0.,d.z)); c=mix(c,rc,e); }
  return c; }
float shade(vec3 p,vec3 n){ vec4 q=lightM*vec4(p+n*.035,1.); vec3 s=q.xyz*.5+.5; if(any(lessThan(s,vec3(.002)))||any(greaterThan(s,vec3(.998))))return 1.;
  s.z-=.0012; vec2 e=1.1/vec2(textureSize(shadT,0)); return .25*(texture(shadT,vec3(s.xy+(vec2(-.5,-.2)+shj)*e*2.,s.z))+texture(shadT,vec3(s.xy+(vec2(.5,-.5)+shj)*e*2.,s.z))
   +texture(shadT,vec3(s.xy+(vec2(-.2,.5)+shj)*e*2.,s.z))+texture(shadT,vec3(s.xy+(vec2(.4,.4)+shj)*e*2.,s.z))); }
vec3 air(vec3 C,vec3 p){ vec3 v=p-eye; float d=length(v); v/=d; float ha=max(0.,eye.z-waterZ), hb=max(0.,p.z-waterZ);
  float k=1.3; float m=abs(ha-hb)>.05?(exp(-min(ha,hb)/k)-exp(-max(ha,hb)/k))*k/abs(ha-hb):exp(-ha/k);
  float f=1.-exp(-d*(haze+mist*m)); return mix(C,skyB(normalize(vec3(v.xy,max(.03,v.z*.4)))),f*.97); }
float ggx(float nh,float a){float a2=a*a, d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d);}
// a glazed or painted solid: diffuse under a coat
vec3 lit(vec3 A,vec3 N,vec3 V,vec3 p,float rough,float F0,float ao,float sh){
  float nl=max(0.,dot(N,sun)), nv=max(.03,dot(N,V)); vec3 H=normalize(V+sun); float nh=max(0.,dot(N,H)), vh=max(0.,dot(V,H)); float a=rough*rough;
  float F=F0+(1.-F0)*pow(max(0.,1.-nv),5.), Fs=F0+(1.-F0)*pow(max(0.,1.-vh),5.);
  vec3 up=mix(skyM,skyZ,.35)*1.05, side=mix(skyH,skyM,.4), dn=deep*2.+skyH*.12; vec3 amb=N.z>0.?mix(side,up,N.z):mix(side,dn,-N.z);
  amb+=skyS*.16*sat(.5+.5*dot(N,normalize(vec3(sun.xy,.2))));
  vec3 C=A*(amb*ao*.72*fill+sunC*1.3*nl*sh*mix(.75,1.,ao));
  vec3 R=reflect(-V,N); R.z=abs(R.z)+.02; vec3 env=skyB(normalize(R)); C=C*(1.-F)+env*F*mix(.25,1.,ao)*(1.-rough*.8);
  float vis=.25/(mix(nl,1.,a*.5)*mix(nv,1.,a*.5)+.02); C+=sunC*min(ggx(nh,max(.02,a))*vis,26.)*Fs*nl*sh; return C; }
