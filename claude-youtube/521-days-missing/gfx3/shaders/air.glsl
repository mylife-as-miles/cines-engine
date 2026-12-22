#version 450
// Sky behind the land, and cloud as a stack of thin sheets the camera can fall through. SKY / CLOUDV / CLOUD
uniform mat4 cam; uniform vec3 eye, sun, fwd, rt, upv; uniform float lens, aspect, time, cloudK, haze, exposure, curv; uniform vec2 focus;
uniform sampler2D noiseT; uniform float size, space, night;
vec3 sky(vec3 d){ float s=max(0.,dot(d,sun)), az=.5+.5*dot(normalize(d.xy+1e-5),normalize(sun.xy)); float z=max(d.z,0.);
  vec3 c=mix(mix(vec3(.50,.52,.86),vec3(1.25,.66,.36),az*az),vec3(.24,.42,.88),smoothstep(-.02,.17,z)); c=mix(c,vec3(.035,.12,.42),smoothstep(.1,.55,z));
  c+=vec3(1.3,.62,.22)*pow(s,10.)*.55+vec3(2.,1.3,.7)*pow(s,300.);
  vec3 n=mix(mix(vec3(.10,.12,.38),vec3(.42,.16,.36),az*az),vec3(.012,.03,.13),smoothstep(-.02,.25,z)); return mix(c,n,night);}
#ifdef SKY
in vec2 uv; out vec4 o;
void main(){ vec2 q=uv*2.-1.; vec3 d=normalize(fwd*lens+rt*q.x*aspect+upv*q.y); vec3 c=sky(vec3(d.xy,abs(d.z))); float dn=smoothstep(.02,-.12,d.z); c=mix(c,vec3(.012,.022,.075),space*max(dn,smoothstep(.0,.5,d.z)*.8)); o=vec4(c*exposure,1.); }
#endif
#ifdef CLOUDV
in vec2 g; out vec3 pos; flat out float lay; uniform float z0, z1, slip; uniform int layers;   // slip: each moment moves the whole stack by part of one step, so the sheets melt together
void main(){ float k=(float(gl_InstanceID)+.5)/float(layers); lay=eye.z>mix(z0,z1,.5)?k:1.-k; vec2 p=focus+g*size; pos=vec3(p,mix(z0,z1,lay+slip/float(layers))); float d=length(p-focus); gl_Position=cam*vec4(p,pos.z-d*d*curv,1.); }
#endif
#ifdef BAKE
in vec2 uv; out vec4 o; uniform float lay0;
float nz(vec2 p){return texture(noiseT,p).r;}
float base(vec2 u){ return .46*nz(u)+.27*nz(u*3.+.3)+.14*nz(u*7.+.7)+.08*nz(u*17.+.1)+.05*nz(u*43.+.6); }
float den(vec2 u,float k){ float cover=nz(u+.43); float s=base(u+vec2(.0008,.0004)*k)+.045*(nz(u*31.+k*.37)-.5)+.46*(cover-.62);
  float top=.575+.17*pow(max(0.,k-.12)*1.14,1.35); return smoothstep(top,top+.11,s); }
void main(){ vec2 L=normalize(vec2(sun.x,-sun.y))/770.; float a=den(uv,lay0);
  float s=den(uv+L*5.,min(1.,lay0+.14)), s2=den(uv+L*12.,min(1.,lay0+.30)), s3=den(uv+L*24.,min(1.,lay0+.5)); o=vec4(a,exp(-1.15*s-.8*s2-.55*s3)*(.40+.60*lay0),0.,1.); }
#endif
#ifdef CLOUD
in vec3 pos; flat in float lay; out vec4 o; uniform float z0, z1; uniform int layers; uniform vec4 hole; uniform sampler2DArray cloudT;
void main(){ float dist=length(eye-pos); vec2 u=vec2(pos.x,-pos.y)*.0013+time*vec2(.00105,-.0004); vec2 c=texture(cloudT,vec3(u,lay*float(layers)-.5)).rg; if(c.r<.004)discard;
  vec3 V=normalize(pos-eye); float fw=pow(max(0.,dot(V,sun)),6.);
  vec3 C=mix(mix(vec3(.34,.42,.80),vec3(2.9,2.05,1.45),c.g)+vec3(1.6,.7,.3)*fw*(1.-c.r*.6),mix(vec3(.05,.06,.20),vec3(.26,.34,.72),c.g),night);
  float path=min(dist,60./max(.02,-V.z)); float f=1.-exp(-pow(path*haze,1.5)); C=mix(C,sky(normalize(vec3(V.xy,.035))),f*.9);
  float near=smoothstep(3.,45.,dist), far=smoothstep(1.,.6,length(pos.xy-focus)/size); float h=hole.z>0.?smoothstep(hole.z,hole.z*1.9,length((pos.xy-hole.xy)*vec2(1.,1.25))):1.;
  o=vec4(C*exposure,1.)*(1.-pow(1.-c.r*.72,14./float(layers)))*near*far*h*cloudK*smoothstep(.10,.34,abs(V.z)); }
#endif
